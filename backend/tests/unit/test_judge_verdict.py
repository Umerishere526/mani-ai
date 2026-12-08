# ABOUTME: Checks what the judge's verdict does to a reply, that the judge and the writer are told one definition of
# ABOUTME: each decision, and which turns ask the judge at all.

import time

from mani.chat import judge, phase
from mani.chat.judge import Verdict
from mani.chat.reply import Safety, Signals, TurnReply
from mani.chat.techniques import Registry
from mani.config import Settings, get_settings
from mani.models.rows import Prompt
from mani.prompts.cache import Config


class Asker:
    async def judge(self, *_, **__):
        return None


def config(*names: str) -> Config:
    prompts = {name: Prompt(id="10000000-0000-0000-0000-000000000031", name=name, content="JUDGE") for name in names}
    return Config(prompts=prompts, registry=Registry([]), loaded_at=time.monotonic())


def reply(**fields) -> TurnReply:
    return TurnReply(text="x", safety=Safety(level="none"), notes="", **fields)


def switched(on: bool) -> Settings:
    return get_settings().model_copy(update={"judge_enabled": on})


def test_the_judge_s_decisions_stand_in_place_of_the_reply_s_own_and_its_bar_is_never_kept():
    """A bar the reply sets is kept on the record for good; the judge decides afresh each turn, so what it holds back
    reaches code as not-now only."""
    own = reply(stage="belief", signals=Signals(asks_for_help=True, framework_barred=True))
    held = judge.ruled(own, Verdict(framework_barred=True), in_stage=False)
    assert not held.signals.asks_for_help and not held.signals.framework_barred and held.signals.framework_unfit
    clear = judge.ruled(own, Verdict(), in_stage=True)
    assert not clear.signals.framework_unfit and clear.stage == "belief" and clear.action == "none"


def test_help_asked_for_inside_a_stage_ends_the_framework_whatever_the_reply_set():
    staged = reply(stage="belief")
    ended = judge.ruled(staged, Verdict(asks_for_help=True), in_stage=True)
    assert ended.action == "finish" and ended.stage is None and ended.signals.asks_for_help
    outside = judge.ruled(staged, Verdict(asks_for_help=True), in_stage=False)
    assert outside.action == "none" and outside.signals.asks_for_help


def test_the_judge_and_the_writer_are_told_one_definition_of_each_decision():
    """Two prompts holding the same rule drift apart (the overseer branch, 2026-11-25)."""
    for name in ("asks_for_help", "framework_barred", "framework_unfit"):
        assert Verdict.model_fields[name].description == Signals.model_fields[name].description


def test_the_judge_is_asked_only_when_switched_on_seeded_and_the_turn_depends_on_it():
    seeded, asker = config(judge.PROMPT), Asker()
    assert not get_settings().judge_enabled, "off until it is measured by hand"
    assert judge.wanted(switched(True), seeded, asker, now=phase.UNDERSTAND, tapped=False)
    assert judge.wanted(switched(True), seeded, asker, now=phase.ABCDE, tapped=False)
    assert not judge.wanted(switched(False), seeded, asker, now=phase.UNDERSTAND, tapped=False)
    assert not judge.wanted(switched(True), config(), asker, now=phase.UNDERSTAND, tapped=False)
    assert not judge.wanted(switched(True), seeded, object(), now=phase.UNDERSTAND, tapped=False)
    assert not judge.wanted(switched(True), seeded, asker, now=phase.UNDERSTAND, tapped=True)
    assert not judge.wanted(switched(True), seeded, asker, now=phase.PRACTICAL, tapped=False)
