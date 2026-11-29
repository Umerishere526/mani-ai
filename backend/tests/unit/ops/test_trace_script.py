# ABOUTME: The trace script prints each turn's decisions as the turn writes them today, and any key it has no label
# ABOUTME: for, so a new trace key is never silently hidden. Pure formatting; no database.

from scripts.trace import turn_lines


def test_a_turn_prints_what_it_decided_and_never_hides_a_key():
    """It read the keys of a turn shape retired in November, so every turn printed '?' and most decisions not at all."""
    trace = {"where": "core", "action": "offer", "framework": "abcde", "stage": "belief", "latency_ms": 6400,
             "safety": {"level": "none"}, "refused": "offer", "question_cut": "question in the text",
             "plan_mismatch": ["asked on a give move"], "sentences": 3, "buttons": ["Not sure"],
             "prompts": {"mani": 4}, "something_new": 1}
    lines = turn_lines(2, trace)
    assert lines[0] == "#2  core · offer abcde · stage belief (6.4 s)"
    shown = "\n".join(lines[1:])
    for expected in ("refused: offer", "question cut: question in the text", "plan mismatch: asked on a give move",
                     "sentences: 3", "buttons: Not sure", "prompts: mani 4", "safety: level none", "something_new: 1"):
        assert expected in shown, expected
