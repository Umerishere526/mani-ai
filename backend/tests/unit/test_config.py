# ABOUTME: Checks Settings rejects unusable configuration before the app starts.
# ABOUTME: Covers required values, the derived JWKS url, and the cache TTL default.

import pytest
from pydantic import ValidationError

from mani.config import DEV_PROMPT_CACHE_TTL, PROD_PROMPT_CACHE_TTL, Settings

REQUIRED = {
    "database_url": "postgresql://postgres:postgres@127.0.0.1:5432/postgres",
    "supabase_url": "http://192.168.1.10:54331",
    "supabase_service_role_key": "service-role-key",
}


# What a production process must also carry. Kept separate from REQUIRED because these
# are required only in production - development and the test suite run without them.
PRODUCTION = {
    "openrouter_api_key": "sk-test",
    "supabase_jwt_secret": "jwt-secret",
    "cors_origins": ["https://example.com"],
}


def build(**overrides) -> Settings:
    values = REQUIRED | overrides
    if values.get("environment") == "production":
        values = PRODUCTION | values
    return Settings(_env_file=None, **values)


def test_defaults_are_the_safe_choice():
    settings = build()
    assert settings.crisis_pause_seconds == 30
    assert settings.ai_debug_mode is False
    assert settings.openrouter_data_collection == "deny"
    assert settings.daily_message_limit == 300, "spend per account is capped unless turned off on purpose"


@pytest.mark.parametrize("missing", sorted(REQUIRED))
def test_missing_required_value_is_rejected(missing, monkeypatch):
    # conftest exports these for the app, so the omitted one must also leave the
    # environment or Settings would simply read it from there.
    monkeypatch.delenv(missing.upper(), raising=False)
    values = {k: v for k, v in REQUIRED.items() if k != missing}
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **values)


def test_jwks_url_is_derived_from_supabase_url():
    assert build().jwks_url == (
        "http://192.168.1.10:54331/auth/v1/.well-known/jwks.json"
    )


def test_explicit_jwks_url_wins():
    settings = build(supabase_jwks_url="https://example.test/keys")
    assert settings.jwks_url == "https://example.test/keys"


def test_trailing_slash_does_not_double_up():
    settings = build(supabase_url="http://192.168.1.10:54331/")
    assert "//auth" not in settings.jwks_url


def test_prompt_cache_ttl_follows_environment():
    assert build(environment="development").prompt_cache_ttl == DEV_PROMPT_CACHE_TTL
    assert build(environment="production").prompt_cache_ttl == PROD_PROMPT_CACHE_TTL
    assert build(environment="production", prompt_cache_ttl_seconds=42).prompt_cache_ttl == 42


def test_unknown_environment_is_rejected():
    with pytest.raises(ValidationError):
        build(environment="staging")


@pytest.mark.parametrize(
    ("blank", "expected"),
    [
        ({"openrouter_api_key": ""}, "OPENROUTER_API_KEY"),
        ({"supabase_jwt_secret": "", "supabase_jwks_url": ""}, "SUPABASE_JWT_SECRET"),
        ({"cors_origins": ["http://localhost:3000"]}, "CORS_ORIGINS"),
    ],
)
def test_production_refuses_to_start_without_the_secrets_it_needs(blank, expected, monkeypatch):
    """Both default to empty so local development runs without them. In production that
    default boots a process where /health says ok and every real request fails - a chat
    turn at the provider call, an authenticated request at the JWKS fetch."""
    for name in blank:
        monkeypatch.delenv(name.upper(), raising=False)
    with pytest.raises(ValidationError, match=expected):
        build(environment="production", **blank)


def test_production_accepts_jwks_in_place_of_the_shared_secret():
    """Supabase signs with either. Requiring both would refuse a valid configuration."""
    settings = build(
        environment="production", supabase_jwt_secret="", supabase_jwks_url="https://x/keys"
    )
    assert settings.jwks_url == "https://x/keys"


@pytest.mark.parametrize("environment", ["development", "test"])
def test_everything_below_production_still_runs_with_neither(environment):
    settings = build(environment=environment, openrouter_api_key="", supabase_jwt_secret="")
    assert settings.openrouter_api_key == ""


def test_cors_origins_reads_as_comma_separated_from_the_environment(monkeypatch):
    """The field's own comment promises comma-separated values, but pydantic-settings'
    default env parsing for a list field is JSON only - a bare comma-separated string
    from a host's env var UI crashes Settings() at import, taking the whole app down."""
    for key, value in REQUIRED.items():
        monkeypatch.setenv(key.upper(), value)
    monkeypatch.setenv("CORS_ORIGINS", "https://a.example.com,https://b.example.com")
    settings = Settings(_env_file=None)
    assert settings.cors_origins == ["https://a.example.com", "https://b.example.com"]


def test_cors_origins_still_accepts_a_json_array_from_the_environment(monkeypatch):
    for key, value in REQUIRED.items():
        monkeypatch.setenv(key.upper(), value)
    monkeypatch.setenv("CORS_ORIGINS", '["https://a.example.com"]')
    settings = Settings(_env_file=None)
    assert settings.cors_origins == ["https://a.example.com"]


def test_routing_sends_a_turn_only_to_openai_fastest_first():
    # Unrestricted, OpenRouter may send a conversation to any provider serving the model.
    # Azure's content filter stopped replies to ordinary conversations (2026-10-26).
    # A pinned order waited out whichever endpoint it named, however slow it was at the time.
    # The chat reply may also use OpenAI's priority endpoint (2026-11-05), named beside the standard one so it
    # falls back there; still OpenAI alone, never flex, never an order, which turns off sticky routing.
    for routing, only in ((build().routing(), ["openai"]),
                          (build().routing(priority=True), ["openai", "openai/priority"])):
        assert routing["only"] == only
        assert routing["sort"] == "latency"
        assert "order" not in routing
        assert routing["allow_fallbacks"] is True
        assert routing["data_collection"] == "deny"
    assert build().openrouter_chat_service_tier == "priority"


def test_a_chat_reply_may_take_45_seconds_and_its_first_token_15():
    """2026-11-05: three messages were lost at exactly 30.0 s while the slowest reply that made it took 29.2 s.
    The first-token cut never fired in that window, so it stays."""
    assert build().chat_deadline_seconds == 45.0
    assert build().chat_first_token_seconds == 15.0


def test_a_fallback_never_loosens_the_data_policy():
    """The fallback exists so one slow or down endpoint does not take chat down. It must not
    become a route to a provider that may train on the conversation."""
    routing = build().routing()
    assert routing["allow_fallbacks"] is True
    assert routing["data_collection"] == "deny"


def test_a_prompt_can_override_routing_without_losing_the_data_policy():
    routing = build().routing({"sort": "throughput"})
    assert routing["sort"] == "throughput"
    assert routing["only"] == ["openai"]
    assert routing["data_collection"] == "deny"
    assert routing["zdr"] is True


def test_every_call_goes_only_to_endpoints_that_keep_no_data_unless_a_prompt_says_otherwise():
    """A prompt with no routing of its own, the summary's, gets the default. Refusing training use does not stop a
    provider keeping what it was sent, so zero data retention is asked for on every call, not only the chat's."""
    for routing in (build().routing(), build().routing(priority=True), build().routing({"only": ["deepinfra"]})):
        assert routing["zdr"] is True
    assert build().routing({"zdr": False})["zdr"] is False


def test_secrets_never_appear_when_the_settings_are_printed():
    """An AttributeError on Settings prints the whole object - into a log line, a traceback,
    a Sentry event. The keys that open the database, the model provider and the admin API
    must not be in that text."""
    s = Settings(
        _env_file=None,
        database_url="postgresql://mani:db-password-123@db.example.com/mani",
        supabase_url="https://example.supabase.co",
        supabase_service_role_key="service-role-secret-123",
        supabase_jwt_secret="jwt-secret-123",
        openrouter_api_key="sk-or-secret-123",
        sentry_dsn="https://sentry-secret-123@o0.ingest.sentry.io/0",
    )
    printed = repr(s) + str(s)
    for secret in ("db-password-123", "service-role-secret-123", "jwt-secret-123",
                   "sk-or-secret-123", "sentry-secret-123"):
        assert secret not in printed, secret


def test_a_value_pasted_with_a_trailing_newline_is_trimmed(monkeypatch):
    """Piping a value into a hosting dashboard (`echo url | vercel env add`) stores its
    newline too. Production then built every Storage URL with it and crashed signing."""
    monkeypatch.setenv("SUPABASE_URL", "https://heqenombgkihfeggrxqc.supabase.co\n")
    monkeypatch.setenv("SUPABASE_SERVICE_ROLE_KEY", " sb_secret_example\n")
    monkeypatch.setenv("DATABASE_URL", REQUIRED["database_url"])

    s = Settings(_env_file=None)

    assert s.supabase_url == "https://heqenombgkihfeggrxqc.supabase.co"
    assert s.supabase_service_role_key == "sb_secret_example"


def test_a_pause_of_no_seconds_is_refused():
    with pytest.raises(ValidationError):
        build(crisis_pause_seconds=0)


def test_a_danger_the_app_does_not_know_in_the_until_resolved_setting_stops_it_at_startup():
    """Review of PR 66, 2026-12-04: a typing mistake there failed every chat turn, safety turns included."""
    assert build(crisis_until_resolved="medical, from_someone").crisis_until_resolved == "medical, from_someone"
    with pytest.raises(ValidationError, match="crisis_until_resolved"):
        build(crisis_until_resolved="medical,form_someone")
