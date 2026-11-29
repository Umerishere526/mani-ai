# ABOUTME: One scheduled catch-up run ends inside a function's time limit whatever its jobs do.
# ABOUTME: The two jobs are faked; what is under test is the run's own budget and what it reports.

import asyncio
import time

from mani import catch_up, summarize


def test_a_job_that_runs_past_the_budget_is_stopped_and_the_others_still_report(monkeypatch):
    """Vercel ends the function at its limit and loses whatever the run had not reported; the run ends first."""

    async def stuck(**_):
        await asyncio.sleep(5)
        return 1

    async def quick(**_):
        return 2

    monkeypatch.setattr(catch_up, "RUN_SECONDS", 0.05)
    monkeypatch.setattr(summarize, "reconcile_due", stuck)
    monkeypatch.setattr(catch_up, "follow_ups", quick)

    started = time.monotonic()
    done = asyncio.run(catch_up.run())

    assert time.monotonic() - started < 1
    assert done == {"summaries": None, "follow_ups": 2}


def test_a_job_that_fails_is_logged_and_the_other_still_reports(monkeypatch, caplog):
    """One job raising failed the whole run, so the other job's count was lost and the scheduler saw a 500."""

    async def broken(**_):
        raise RuntimeError("database went away")

    async def quick(**_):
        return 2

    monkeypatch.setattr(summarize, "reconcile_due", broken)
    monkeypatch.setattr(catch_up, "follow_ups", quick)

    done = asyncio.run(catch_up.run())

    assert done == {"summaries": None, "follow_ups": 2}
    assert "catch-up summaries failed" in caplog.text
