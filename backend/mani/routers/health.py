# ABOUTME: Liveness and readiness endpoints for the container platform.
# ABOUTME: Neither calls a model provider; readiness checks the database and that every prompt a turn needs is seeded.

import logging

from fastapi import APIRouter, Response, status
from pydantic import BaseModel

from mani.db import pool
from mani.errors import ServiceError
from mani.prompts import cache

logger = logging.getLogger(__name__)

router = APIRouter(tags=["health"])


class Health(BaseModel):
    status: str


class Readiness(BaseModel):
    status: str
    database: bool
    prompts: bool


@router.get("/health")
def health() -> Health:
    """Is the process alive. Answers from process state only."""
    return Health(status="ok")


@router.get("/health/ready")
async def ready(response: Response) -> Readiness:
    """Is the process able to serve. A container platform should route on this; on Vercel, a check after a deploy
    shows a project that was never seeded. Which prompts are missing goes to the log, not to an unauthenticated caller."""
    database = await pool.ping()
    prompts = False
    if database:
        try:
            await cache.load()
            prompts = True
        except ServiceError as exc:
            logger.error("not ready: %s", exc)
    if not (database and prompts):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return Readiness(status="ok" if database and prompts else "degraded", database=database, prompts=prompts)
