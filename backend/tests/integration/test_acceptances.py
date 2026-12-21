# ABOUTME: Proves a person's acceptance of the Terms & Conditions and the Privacy Policy is recorded per document
# ABOUTME: and version, that a changed version asks again, and that the earlier acceptance stays on record.

import pytest

from mani.config import get_settings
from mani.db import pool
from mani.errors import ErrorCategory, ServiceError
from mani.routers import documents
from tests.integration.fixtures import ALICE


def publish(monkeypatch, *, terms: str, privacy: str) -> None:
    settings = get_settings()
    monkeypatch.setattr(settings, "terms_version", terms)
    monkeypatch.setattr(settings, "terms_url", "https://example.test/terms")
    monkeypatch.setattr(settings, "privacy_version", privacy)
    monkeypatch.setattr(settings, "privacy_url", "https://example.test/privacy")


async def accept(alice, *pairs):
    body = documents.AcceptancesIn(documents=[documents.AcceptanceIn(document=d, version=v) for d, v in pairs])
    async with pool.as_user(alice) as conn:
        return await documents.accept(alice, conn, body)


async def pending(alice) -> list[str]:
    async with pool.as_user(alice) as conn:
        return [a.document for a in await documents.my_acceptances(alice, conn) if a.accepted_at is None]


async def test_each_document_is_accepted_on_its_own_and_a_changed_version_asks_again(alice, monkeypatch):
    """Manasa, 2026-12-21: the accepted version and date of each document are recorded separately, a material
    change can ask for acceptance again, and the version accepted before stays identifiable."""
    publish(monkeypatch, terms="2026-12-22", privacy="2026-12-22")
    assert await pending(alice) == ["terms", "privacy"]

    await accept(alice, ("terms", "2026-12-22"))
    assert await pending(alice) == ["privacy"]
    await accept(alice, ("privacy", "2026-12-22"), ("terms", "2026-12-22"))
    assert await pending(alice) == []

    publish(monkeypatch, terms="2027-03-01", privacy="2026-12-22")
    assert await pending(alice) == ["terms"]
    with pytest.raises(ServiceError) as stale:
        await accept(alice, ("terms", "2026-12-22"))
    assert stale.value.category is ErrorCategory.CONFLICT
    await accept(alice, ("terms", "2027-03-01"))

    async with pool.as_admin() as conn:
        kept = await conn.fetch("select document, version from public.document_acceptances where user_id = $1 "
                                "order by document, version", ALICE)
    assert [tuple(r) for r in kept] == [("privacy", "2026-12-22"), ("terms", "2026-12-22"), ("terms", "2027-03-01")]


async def test_a_document_with_no_version_is_not_published_and_nothing_is_asked(alice, monkeypatch):
    publish(monkeypatch, terms="", privacy="")
    assert await documents.documents_in_force() == [] and await pending(alice) == []
