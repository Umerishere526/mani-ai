# ABOUTME: The latency report's --since: a time with no offset is read as UTC, and one with an offset keeps it.
# ABOUTME: Pure parsing; no database.

import datetime as dt

from scripts import latency_report


def test_since_keeps_an_offset_given_and_reads_a_bare_time_as_utc():
    """The offset was overwritten with UTC, so '--since 2026-11-05T09:00+05:00' read five hours late."""
    assert latency_report.since_utc("2026-11-05T09:00+05:00") == dt.datetime(2026, 11, 5, 4, 0, tzinfo=dt.UTC)
    assert latency_report.since_utc("2026-11-05") == dt.datetime(2026, 11, 5, tzinfo=dt.UTC)
