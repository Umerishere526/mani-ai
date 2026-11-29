# ABOUTME: The time zone a client sends with a message: only a name from the time zone database is accepted, so the
# ABOUTME: header can carry nothing else into a turn.

from zoneinfo import ZoneInfo

from mani.clock import zone_named


def test_a_known_zone_name_is_accepted_and_anything_else_is_ignored():
    assert zone_named("America/Chicago") == ZoneInfo("America/Chicago")
    for refused in (None, "", "Mars/Olympus", "../../etc/passwd", "America/Chicago" + "x" * 60, "UTC; drop table"):
        assert zone_named(refused) is None, refused
