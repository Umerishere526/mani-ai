# ABOUTME: The whole-conversation test's own logic: each check is counted once per judged chat for its persona, and the
# ABOUTME: judge reads only what was said, with Mani's route shown only when asked for.

from evals import chat_suite


def verdict(**fails) -> dict:
    return {"why": "w", **{key: key not in fails for key in chat_suite.CHECKS}}


def test_a_chat_score_counts_each_check_once_per_chat():
    scored = [{"persona": "stuck", "verdict": verdict()},
              {"persona": "stuck", "verdict": verdict(reroutes_after_stuck=True)},
              {"persona": "practical", "verdict": None, "error": "judge failed"}]
    counts = chat_suite.tally(scored)
    assert counts["stuck"]["chats"] == 2 and counts["stuck"]["reroutes_after_stuck"] == 1
    assert counts["stuck"]["no_same_subject_twice"] == 2 and "practical" not in counts


def test_the_route_is_shown_when_asked_for():
    route = {"goal": "talk to him again", "where": "stuck", "why": "guilt twice", "next": "angle"}
    chat = {"exchanges": [{"said": "hi", "tapped": False, "reply": "Go on.", "trace": {"route": route}},
                          {"said": "ok", "tapped": False, "reply": "Sure.", "trace": {}}]}
    text = chat_suite.shown(chat, with_route=True)
    assert "goal talk to him again; stuck (guilt twice); next angle" in text and text.count("Mani's route") == 1


def test_the_judge_does_not_see_the_route_unless_asked():
    """The baseline has no route, so a judge that read the new prompt's stated intent would not compare like with like
    (the final review, 2026-11-19)."""
    chat = {"exchanges": [{"said": "hi", "tapped": False, "reply": "Go on.", "trace": {"route": {"goal": "rest"}}}]}
    assert "Mani's route" not in chat_suite.shown(chat)
