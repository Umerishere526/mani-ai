# ABOUTME: The legal documents in force (Terms & Conditions, Privacy Policy) and each person's acceptance of them.
# ABOUTME: The documents' versions and addresses are settings; an acceptance is recorded per document and version.

import datetime as dt
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from mani.auth.deps import CurrentUser
from mani.config import get_settings
from mani.db import acceptances
from mani.db.deps import UserConn
from mani.errors import ErrorCategory, ServiceError

router = APIRouter(prefix="/v1", tags=["documents"])

DocumentName = Literal["terms", "privacy"]


class DocumentOut(BaseModel):
    """A document in force: the version a person is asked to accept and where anyone can read it."""

    document: DocumentName
    version: str
    url: str


class AcceptanceOut(DocumentOut):
    # Null while they have not accepted the version in force, which is when the app asks them to.
    accepted_at: dt.datetime | None = None


class AcceptanceIn(BaseModel):
    document: DocumentName
    version: str = Field(min_length=1, max_length=40)


class AcceptancesIn(BaseModel):
    documents: list[AcceptanceIn] = Field(min_length=1, max_length=2)


@router.get("/documents", response_model=list[DocumentOut])
async def documents_in_force() -> list[DocumentOut]:
    """The documents in force. Open to anyone: they are read before an account exists."""
    return [DocumentOut(document=name, version=version, url=url)
            for name, (version, url) in get_settings().documents().items()]


@router.get("/account/acceptances", response_model=list[AcceptanceOut])
async def my_acceptances(user: CurrentUser, conn: UserConn) -> list[AcceptanceOut]:
    """Each document in force with when they accepted that version, or null when they have not."""
    accepted = await acceptances.accepted(conn, user.user_id)
    return [AcceptanceOut(document=name, version=version, url=url, accepted_at=accepted.get((name, version)))
            for name, (version, url) in get_settings().documents().items()]


@router.post("/account/acceptances", response_model=list[AcceptanceOut])
async def accept(user: CurrentUser, conn: UserConn, body: AcceptancesIn) -> list[AcceptanceOut]:
    """Record their acceptance of the versions they were shown, each document on its own. A version no longer in
    force is refused, so nothing records agreement to a document that has since changed."""
    in_force = get_settings().documents()
    for item in body.documents:
        if in_force.get(item.document, ("", ""))[0] != item.version:
            raise ServiceError(
                f"{item.document} version {item.version!r} is not the version in force",
                ErrorCategory.CONFLICT,
                user_message="That document has been updated. Please read the current version.",
            )
    for item in body.documents:
        await acceptances.record(conn, user.user_id, item.document, item.version)
    return await my_acceptances(user, conn)
