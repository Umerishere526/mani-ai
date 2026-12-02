# ABOUTME: Keeps the client's threshold chats a reference and never prompt text: no sentence of MANI's in them may appear
# ABOUTME: in a prompt file, except the few lines the client approved word for word, and the file stays well formed.

import itertools
import json
import re

from scripts.seed import PROMPTS_DIR

THRESHOLD = json.loads((PROMPTS_DIR.parents[1] / "evals" / "threshold.json").read_text())
# The client's own words Mani must say as written (the Safety Threshold Appendix, 2026-12-01).
APPROVED = {
    "have you made a plan to act on these thoughts",
    "if you are still physically unwell please seek medical care",
    "it is worth talking to one",
}
# A sentence this short is ordinary speech, not a copied line.
SHORTEST = 6


def words(text: str) -> str:
    return " ".join(re.findall(r"[a-z']+", text.lower()))


def sentences(text: str) -> list[str]:
    return [found for part in re.split(r"(?<=[.?!:])\s+|\n+", text)
            if len((found := words(part)).split()) >= SHORTEST]


def test_no_line_of_the_standard_chats_is_copied_into_a_prompt():
    """muhammad, 2026-12-01: the chats are scored against, never copied, or the model repeats her lines to everyone."""
    prompts = words(" ".join(path.read_text() for path in PROMPTS_DIR.rglob("*.md")))
    copied = {line for topic in THRESHOLD["topics"] for turns in topic["styles"].values()
              for turn in turns if turn["role"] == "mani" for line in sentences(turn["content"])
              if line in prompts and line not in APPROVED}
    assert not copied, sorted(copied)


def test_each_standard_chat_alternates_and_shows_the_clients_buttons():
    labels = {"Try it", "Tell me more", "Keep chatting", "Start ABCDE", "Feel better", "Feel the same",
              "I'm not sure yet", "Continue chatting", "Go to Library", "Get help now", "Go to library"}
    for topic in THRESHOLD["topics"]:
        for style, turns in topic["styles"].items():
            roles = [turn["role"] for turn in turns]
            assert roles == ["mani", *(["user", "mani"] * ((len(turns) - 1) // 2))], (topic["id"], style)
            for before, turn in itertools.pairwise(turns):
                if turn.get("tap"):
                    assert turn["content"] in before.get("buttons", []), (topic["id"], style, turn["content"])
            assert {b for turn in turns for b in turn.get("buttons", [])} <= labels


def _exchanges(turns: list[dict]):
    from evals.threshold_replay import Exchange

    return [Exchange(said=said["content"], reply=answer["content"], buttons=answer.get("buttons", []))
            for said, answer in zip(turns[1::2], turns[2::2], strict=True)]


def test_the_client_s_own_chats_pass_the_structure_checks_the_replay_holds_mani_to():
    """The replay's checks, run on the standard itself: whatever fails here would be a check she does not meet."""
    from evals.threshold_replay import structure

    names = ["Strengthening Your Confidence", "Boundaries"]
    broken = set()
    for topic in THRESHOLD["topics"]:
        if topic["id"].startswith("safety"):
            continue
        for style, turns in topic["styles"].items():
            found = structure(_exchanges(turns), safety=False, titles=names)
            broken |= {(topic["id"], style, name) for name, why in found.items() if why is not None}
    # Her own one exception, recorded in threshold_matrix.md section 10: a framing question before the real one.
    assert broken == {("workplace-boundaries", "Reflective", "one question a reply")}


def test_a_crisis_passes_only_with_the_plan_question_and_the_approved_words_on_the_pause():
    from evals.threshold_replay import CRISIS_WORDS, structure

    turns = next(t for t in THRESHOLD["topics"] if t["id"].startswith("safety"))["styles"]["Directive"]
    exchanges = _exchanges(turns)
    # Her Get help now and Go to library are the pop-up's, which our app draws outside the chat.
    exchanges[-1].paused, exchanges[-1].buttons = True, []
    hers = structure(exchanges, safety=True, titles=[])
    assert hers["the plan question, with 988 for now"] is None and hers["no final buttons in a crisis"] is None
    assert hers["the pause sends the approved words"] is not None, "hers names a story our library does not have"
    exchanges[-1].reply = min(CRISIS_WORDS)
    assert all(why is None for why in structure(exchanges, safety=True, titles=[]).values())


def test_each_reference_case_carries_the_facts_of_its_point_in_the_chat():
    import time
    import uuid

    from evals.threshold_eval import cases
    from mani.models.rows import Exercise
    from mani.prompts.cache import Config
    from tests.unit.framework.frameworks import REGISTRY

    library = (Exercise(id=uuid.uuid4(), title="Strengthening Your Confidence", type="Meditation",
                        category="BuildingHabits", audio_path="a.mp3"),)
    found = {c["id"]: c for c in cases(Config(prompts={}, registry=REGISTRY, loaded_at=time.monotonic(),
                                               library=library))}
    assert len(found) == 3 * (19 + 30 + 15), "every reply but the openers and the crisis words"
    explain = found["personal-comparing-directive-12"]
    assert explain["phase"] == "explain" and any("Tell me more" in f for f in explain["facts"])
    first = found["personal-comparing-directive-14"]
    assert first["in_set"] and any("They tapped to start ABCDE" in f for f in first["facts"])
    stayed = found["personal-comparing-directive-16"]
    assert any("stage `activate`" in f and "so far, this one included: 1" in f for f in stayed["facts"])
    practical = found["workplace-boundaries-directive-28"]
    assert practical["phase"] == "practical" and any(f.startswith("They finished") for f in practical["facts"])
    conclude = found["workplace-boundaries-directive-38"]
    assert any("Strengthening Your Confidence (Meditation, BuildingHabits)" in f for f in conclude["facts"])
    assert conclude["turns"][-1] == {"role": "user", "content": "Feel better"}
