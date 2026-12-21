# ABOUTME: Application settings loaded from the environment and backend/.env.
# ABOUTME: Import get_settings() rather than reading os.environ anywhere else.

import json
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, computed_field, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

DEV_PROMPT_CACHE_TTL = 1
PROD_PROMPT_CACHE_TTL = 300

# Named so the production boot check can compare against it directly rather than drifting
# from whatever the field's own default happens to say.
_DEFAULT_CORS_ORIGINS = ["http://localhost:3000"]


class Settings(BaseSettings):
    # str_strip_whitespace: a value piped into a hosting dashboard keeps its trailing newline,
    # and a URL carrying one cannot be requested at all.
    model_config = SettingsConfigDict(
        env_file=Path(__file__).parent.parent / ".env", extra="ignore",
        str_strip_whitespace=True,
    )

    environment: Literal["development", "test", "production"] = "development"

    # Postgres, reached directly rather than through PostgREST, so the chat turn
    # can hold its writes in one transaction.
    #
    # Every secret below is repr=False. An AttributeError on Settings prints the whole object,
    # and that text lands in logs, tracebacks and Sentry events - confirmed live, where it
    # printed the OpenRouter key. The URL carries the database password.
    database_url: str = Field(repr=False)

    # Supabase hosts Auth and Storage; the database is addressed via database_url.
    supabase_url: str
    supabase_service_role_key: str = Field(repr=False)

    # Supabase signs JWTs either with the project secret (HS256) or with a
    # rotating key pair published as JWKS. Set whichever the project uses.
    supabase_jwt_secret: str = Field(default="", repr=False)
    supabase_jwks_url: str = ""

    # OpenRouter is the only model provider. Its key lives here and never in the
    # database, so it is not decrypted per request and cannot reach a client.
    # The OpenAI SDK is the client because OpenRouter speaks that protocol.
    openrouter_api_key: str = Field(default="", repr=False)
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    llm_timeout_seconds: float = 60.0
    # The longest a chat reply may take in all. The timeout above bounds each wait for data, not the
    # call: a provider that keeps the connection open sent a reply after 102 s (2026-10-14), past
    # the chat tester's 90. A reply past this fails as "took too long", and a resend is safe. 45 because at 30
    # three messages were lost at exactly 30.0 s while the slowest reply that made it took 29.2 s (2026-11-05).
    chat_deadline_seconds: float = 45.0
    # How long a chat call may send nothing before it is cut and tried once more. A reasoning model
    # thinks before its first token, and the longest of those silences ran past 20 s while its
    # neighbours took 5 (2026-10-21), so a second try usually answers faster than waiting.
    chat_first_token_seconds: float = 15.0
    # How long a chat call may send nothing before a second request starts on the prompt row's other host, beside
    # the first; whichever answers first is the reply and the other is cancelled. Providers slowed to 20 to 27 s,
    # first chunk past 15 s, where 104 turns had their first chunk at p50 2.2 s and p95 4.2 s (2026-11-25), so a race
    # starts only for a stalled host. No other host, no race.
    chat_hedge_seconds: float = Field(default=8.0, gt=0)
    # Both attempts of a chat call together, so a retry gets only what the first left. Every wait on a turn's
    # path adds up under the chat-tester's 90 s (PORT-STATUS, "Every wait on a turn adds up under 90 s").
    chat_budget_seconds: float = 65.0
    # Model calls one instance may have in flight, chat and background alike. A call that finds no slot
    # within the wait is refused as busy rather than queued behind the provider.
    model_calls_in_flight: int = Field(default=100, ge=1)
    model_slot_wait_seconds: float = 2.0

    # Connections one instance holds to the database, through Supabase's transaction pooler. No turn
    # holds one across a model call, so a few serve many turns; every instance multiplies the max.
    # The minimum is opened when the app starts, so the first turn on an instance finds a connection already made
    # rather than paying the connect and TLS handshake itself. Where an instance starts for the request that wakes it
    # (Vercel), that wait moves into the start rather than going away; where instances start ahead of traffic it is
    # gone. asyncpg closes a connection idle for 300 s, minimum included, so a quiet instance connects again.
    db_pool_min_size: int = Field(default=1, ge=0)
    db_pool_max_size: int = Field(default=5, ge=1)
    # How long a request waits for a free connection before it is refused as busy, never left hanging.
    db_acquire_timeout_seconds: float = 5.0
    # How long the JWKS fetch may take when the key cache misses. PyJWT's own default is 30 s.
    jwks_timeout_seconds: float = 5.0

    # Used when a prompt row names no model of its own.
    default_chat_model: str = "openai/gpt-6-luna"
    default_summary_model: str = "openai/gpt-6-luna"
    # The reply check (mani/chat/check.py): a second short call on the chat's model that rewrites figures of
    # speech and the like before a reply is sent. It adds a second or two to a turn; off sends replies as written.
    reply_check_enabled: bool = True
    reply_check_seconds: float = 8.0

    # How much of a thread the model is shown, in characters of message content. Within it the
    # whole thread is sent, so nothing said earlier has to be guessed into a store ahead of time
    # (2026-10-13). Lowering it is the way back to a short window.
    context_budget_chars: int = 40_000

    # How hard a reasoning model thinks before it answers. Sent only to models that read
    # it; the rest reject the key. Costs reasoning tokens on every turn at the output rate.
    reasoning_effort: Literal["low", "medium", "high", "xhigh", "max"] = "high"

    # Speech-to-text goes through OpenRouter too, via its separate /audio/transcriptions
    # endpoint - same key, same base_url, same bill as chat. Not a second provider.
    whisper_model: str = "openai/whisper-large-v3"

    # Sent as OpenRouter routing preferences on every call. Conversations are
    # special-category health data, so upstream training use is refused here
    # rather than relying on a provider's default terms.
    openrouter_data_collection: Literal["deny", "allow"] = "deny"
    # Only endpoints that keep no copy of a prompt or its reply may serve a call. Refusing training use
    # does not stop a provider retaining what it was sent for its own review.
    openrouter_zdr: bool = True

    # The only companies a conversation may go to. Without this OpenRouter may route it to any
    # provider serving the model, under whatever terms that provider applies. A base slug
    # matches every region of that provider and never a tier endpoint such as `openai/flex`.
    # A prompt row's `routing` column overrides these when it needs to. Not Azure as a first host: its
    # content filter, which OpenRouter configures and we cannot, stops replies to ordinary conversations,
    # and a filtered reply is not an error, so nothing falls back. The chat prompt names it second, for
    # the request made when OpenAI fails or stalls (llm.client._first_host).
    openrouter_providers: list[str] = Field(
        default_factory=lambda: ["openai"]
    )
    # Among those, the fastest endpoint by OpenRouter's recent measurements goes first. A
    # pinned order sent turns to whichever endpoint it named, however slow it was at the time.
    openrouter_sort: Literal["latency", "throughput", "price"] = "latency"
    # A turn the first endpoint cannot serve goes to the next rather than failing.
    # data_collection stays "deny" on every one, so training use is refused there too.
    openrouter_allow_fallbacks: bool = True
    # The tier a chat reply, the call the person waits on, asks for. `priority` is OpenAI's faster tier at
    # twice the price: 109 against 65 tokens a second, about $0.06 a day more at the traffic of 2026-11-05.
    # Background calls always use the default tier. `default` turns it off with no change to code.
    openrouter_chat_service_tier: Literal["priority", "default"] = "priority"

    def documents(self) -> dict[str, tuple[str, str]]:
        """Each published document's version and address, by its name."""
        named = {"terms": (self.terms_version, self.terms_url), "privacy": (self.privacy_version, self.privacy_url)}
        return {name: found for name, found in named.items() if found[0]}

    def data_policy(self) -> dict:
        """What OpenRouter is told about keeping and using what a call sends, on every call."""
        return {"data_collection": self.openrouter_data_collection, "zdr": self.openrouter_zdr}

    def routing(self, overrides: dict | None = None, *, priority: bool = False) -> dict:
        """OpenRouter `provider` options for a call, with per-prompt overrides applied.

        With `priority`, each allowed provider's priority endpoint is allowed beside it. A base slug never
        matches a tier endpoint, so `openai/priority` (OpenRouter's other name for `openai/fast`) has to be
        named; the standard endpoint stays allowed so the call falls back to it rather than failing. Never
        an order: an order turns off sticky routing.
        """
        provider = {
            "only": self.openrouter_providers,
            "sort": self.openrouter_sort,
            "allow_fallbacks": self.openrouter_allow_fallbacks,
        } | self.data_policy() | (overrides or {})
        if priority:
            provider["only"] = [*provider["only"], *(f"{slug}/priority" for slug in provider["only"])]
        return provider

    # Browsers refuse a cross-origin request unless the server names the origin, so
    # web/ cannot call this at all until its origin is listed. Native mobile is not
    # subject to it. Comma-separated; no wildcard, because requests carry a token.
    # NoDecode: pydantic-settings otherwise JSON-decodes a list field from the environment,
    # and a plain comma-separated string - what a host's env var UI actually holds - crashes
    # Settings() at import instead of reaching the validator below.
    cors_origins: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: list(_DEFAULT_CORS_ORIGINS)
    )

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _comma_separated(cls, value: object) -> object:
        if isinstance(value, str):
            stripped = value.strip()
            if stripped.startswith("["):
                return json.loads(stripped)
            return [origin.strip() for origin in stripped.split(",") if origin.strip()]
        return value

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    sentry_dsn: str = Field(default="", repr=False)

    # Compared against the Authorization header Vercel Cron sends automatically when this
    # is set as the CRON_SECRET env var on the project. Empty means the endpoint refuses
    # every request - there is no host where an unset secret should mean "open".
    cron_secret: str = Field(default="", repr=False)

    # Seconds ordinary chatting stays restricted after an identified danger: 30 for testing, 86400 (24 hours) in
    # production (the client's V2 safety protocol, Part Two 1).
    crisis_pause_seconds: int = Field(default=30, ge=1)
    # Whether a danger to their own life or body more serious than the one a restriction rests on, told during it
    # (an act during a restriction for a plan, or "I'm going to do it tonight"), starts the restriction over for its
    # full length. The emergency words go out either way; a danger from outside, distress, or the same danger said
    # again never restarts it (V2, Part Two 1, which asks for this to be a setting until clinical review settles it).
    crisis_pause_restarts_on_emergency: bool = False
    # Whether a message during a restriction that explains a genuine misreading of what they said lifts it at once.
    # "I'm fine now" never does. Off until the client's clinical review sets the criteria (Lolly, 2026-12-04).
    crisis_pause_lifts_on_clarification: bool = False
    # The dangers that suspend ordinary chatting only while they are unresolved, with no fixed period (chat/danger.Row
    # values, comma-separated): a danger from outside the person. Every other restriction runs crisis_pause_seconds.
    # A setting because the client's clinical review may change which danger gets which (Lolly, 2026-12-04).
    crisis_until_resolved: str = "medical,from_someone,to_someone,physical"

    @field_validator("crisis_until_resolved")
    @classmethod
    def _known_dangers(cls, value: str) -> str:
        """Every name is a danger the app knows, so a typing mistake stops the app at startup, not every chat turn."""
        from mani.chat.danger import Row

        unknown = [name.strip() for name in value.split(",") if name.strip() and name.strip() not in set(Row)]
        if unknown:
            raise ValueError(f"crisis_until_resolved names no known danger: {', '.join(unknown)}")
        return value

    # The Terms & Conditions and the Privacy Policy in force: the version a person is asked to accept and the public
    # address it is read at. A version left empty means that document is not published, and nothing asks for or
    # records its acceptance. Changing a version asks everyone to accept again, so change it only for a material
    # change (Manasa, 2026-12-21).
    terms_version: str = Field(default="", max_length=40)
    terms_url: str = ""
    privacy_version: str = Field(default="", max_length=40)
    privacy_url: str = ""

    # Days a safety alert and its restriction are kept once the alert is resolved and the restriction has ended;
    # past them the schedule removes both (catch_up.expired_safety_records). 0 keeps them: the period is the
    # client's to set (Manasa asked for a defined one, 2026-12-21).
    safety_record_retention_days: int = Field(default=0, ge=0)

    # Paid replies one person may get in 24 hours (muhammad's number). 0 turns it off. Only turns that call the
    # model count, and it never applies while a safety worry is open or a return check is owed.
    daily_message_limit: int = Field(default=300, ge=0)
    # Paid replies one person may get in a minute, counted the same way. 0 turns it off.
    minute_message_limit: int = Field(default=10, ge=0)

    prompt_cache_ttl_seconds: int = Field(default=0)

    @field_validator("prompt_cache_ttl_seconds", mode="before")
    @classmethod
    def _blank_means_unset(cls, value: object) -> object:
        # `KEY=` in a .env arrives as an empty string. For an optional override that
        # should mean "use the default", not refuse to start.
        if isinstance(value, str) and not value.strip():
            return 0
        return value

    @model_validator(mode="after")
    def _production_needs_its_secrets(self) -> "Settings":
        """Refuse to start a production process that cannot do its job.

        These all default to something that lets local development and the test suite run
        without configuring them. In production those defaults are the dangerous answer: the
        process boots, /health and /health/ready both report ok because neither touches the
        provider, verifies a token, or calls a browser, and every real request fails - a chat
        turn at the model call, an authenticated request at the JWKS fetch, a browser request
        at CORS silently only ever allowing localhost. Failing at import is the difference
        between a deploy that never goes live and one that looks healthy while serving
        nothing.
        """
        if self.environment != "production":
            return self
        missing = [
            name
            for name, value in (
                ("OPENROUTER_API_KEY", self.openrouter_api_key),
                ("SUPABASE_JWT_SECRET or SUPABASE_JWKS_URL", self.supabase_jwt_secret or self.supabase_jwks_url),
            )
            if not value.strip()
        ]
        if self.cors_origins == _DEFAULT_CORS_ORIGINS:
            missing.append("CORS_ORIGINS")
        if missing:
            raise ValueError(f"production requires: {', '.join(missing)}")
        return self

    @property
    def jwt_issuer(self) -> str:
        """The `iss` Supabase Auth puts on every token it issues: the project's API URL with /auth/v1."""
        return f"{self.supabase_url.rstrip('/')}/auth/v1"

    @computed_field
    @property
    def jwks_url(self) -> str:
        if self.supabase_jwks_url:
            return self.supabase_jwks_url
        return f"{self.jwt_issuer}/.well-known/jwks.json"

    @computed_field
    @property
    def prompt_cache_ttl(self) -> int:
        if self.prompt_cache_ttl_seconds:
            return self.prompt_cache_ttl_seconds
        if self.environment == "development":
            return DEV_PROMPT_CACHE_TTL
        return PROD_PROMPT_CACHE_TTL


@lru_cache
def get_settings() -> Settings:
    return Settings()
