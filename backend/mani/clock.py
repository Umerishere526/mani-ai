# ABOUTME: The person's time zone as their app reports it with each message, for the date a turn's facts give. Only a
# ABOUTME: name from the time zone database is accepted, and it is neither stored nor logged.

from __future__ import annotations

import functools
import zoneinfo
from typing import Annotated
from zoneinfo import ZoneInfo

from fastapi import Depends, Header

# The longest name in the database is about 30 characters; anything longer is refused before it is looked up.
LONGEST_NAME = 64


@functools.cache
def _known() -> frozenset[str]:
    return frozenset(zoneinfo.available_timezones())


def zone_named(name: str | None) -> ZoneInfo | None:
    """The zone a name gives, or None for a missing, overlong or unknown one: the facts then give the date in UTC."""
    if not name or len(name) > LONGEST_NAME or name not in _known():
        return None
    return ZoneInfo(name)


def client_zone(x_time_zone: Annotated[str | None, Header()] = None) -> ZoneInfo | None:
    """The `X-Time-Zone` header a client sends with a message, as an IANA name such as America/Chicago."""
    return zone_named(x_time_zone)


ClientZone = Annotated[ZoneInfo | None, Depends(client_zone)]
