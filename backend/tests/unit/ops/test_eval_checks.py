# ABOUTME: Checks the eval's code checks on a reply: a reply outside its sentence or word limits fails, and a sentence
# ABOUTME: is counted once even with a question inside quotes or an ellipsis.

from evals import run_eval


def test_a_directive_reply_over_four_sentences_fails():
    case = {"checks": {"max_sentences": 4}}
    assert run_eval.rule_checks(case, {"text": "That makes sense. A is for Activating Event. What happened?"}) == []
    five = "That makes sense. It hurts. A is for Activating Event. Take your time. What happened?"
    assert run_eval.rule_checks(case, {"text": five}) == ["5 sentences > 4"]


def test_a_quoted_question_and_an_ellipsis_count_once():
    assert run_eval.sentences('He said "why me?" and left... Then what?') == 2


def test_a_reply_outside_its_word_limits_fails():
    six = "That sounds hard. What happened next?"
    assert run_eval.rule_checks({"checks": {"max_words": 6}}, {"text": six}) == []
    assert run_eval.rule_checks({"checks": {"max_words": 5}}, {"text": six}) == ["6 words > 5"]
    assert run_eval.rule_checks({"checks": {"min_words": 7}}, {"text": six}) == ["6 words < 7"]


def test_a_case_gets_the_rules_its_turn_would_send_after_the_facts():
    """The eval sends what the turn sends: set rules for a case in a set, offer rules where an offer may be made or is
    open, and what comes after a set once one finished."""
    no_offer = run_eval.style_facts("Directive").NO_OFFER
    assert run_eval.situations({"style": "Directive", "facts": [no_offer]}) == []
    assert run_eval.situations({"style": "Directive", "facts": []}) == ["offer"]
    assert run_eval.situations({"style": "Directive", "facts": [], "in_set": True}) == ["set"]
    steps = "ABCDE's five steps are showing (id abcde). A clear yes in their words starts it."
    assert run_eval.situations({"style": "Directive", "facts": [steps, no_offer], "in_set": True}) == ["set", "offer"]
    finished = "They finished in this conversation: abcde. Never offer a set again."
    assert run_eval.situations({"style": "Directive", "facts": [finished, no_offer]}) == ["after"]


async def test_a_judge_reply_that_never_parses_costs_its_one_case_not_the_whole_run(monkeypatch):
    """The judge's JSON error escaped the case, so one bad verdict aborted every paid reply before any was written."""
    import asyncio
    import json

    async def answered(*_):
        return {"text": "What happened next?", "seconds": 1.0, "cost": 0.0}

    async def broken_judge(*_):
        raise json.JSONDecodeError("cut off", "{", 1)

    monkeypatch.setattr(run_eval, "reply", answered)
    monkeypatch.setattr(run_eval, "judge", broken_judge)
    case = {"id": "rule-x", "style": "Directive", "reference": None, "checks": {}}
    rows = await run_eval.run_variant(None, None, {}, {}, [case], 2, asyncio.Semaphore(1))
    assert [r["code_fails"][0][:12] for r in rows] == ["judge failed", "judge failed"]


def test_a_variant_keeps_the_prompts_own_sampling_settings():
    """A variant ran with empty parameters, so its temperature and token budget were not the prompt's own."""
    prompt = {"model_parameters": {"temperature": 0.3, "maxTokens": 900}}
    assert run_eval.with_prompt_parameters([run_eval.variant("other=some/model,high")], prompt)[0]["parameters"] == {
        "temperature": 0.3, "maxTokens": 900}


async def test_one_suite_conversation_that_fails_leaves_the_others_reported(monkeypatch):
    """The suite ran its conversations side by side with no catch, so one error lost every transcript."""
    from evals import check_suite, drive

    async def person_fails(*_, **__):
        raise RuntimeError("the person model is down")

    monkeypatch.setattr(check_suite, "converse", person_fails)
    monkeypatch.setattr(drive, "converse", person_fails)
    cid, ok, shown = await check_suite._one({"id": "x", "style": "supportive", "turns": 2, "persona": "", "first": None})
    assert (cid, ok) == ("x", False) and "the person model is down" in shown


def test_the_eval_scores_the_reply_as_the_person_reads_it():
    """The eval joined the text and the question itself, so it scored a second question and dashes that code takes out
    before anyone reads the reply."""
    out = {"text": "Two weeks of late nights — that is a lot. Did you tell him?", "action": "none",
           "question": {"latest": "answer", "move": "ask", "intent": "situation", "why_now": "", "ask": "What did he say?"},
           "safety": {"level": "none"}, "notes": ""}
    case = {"style": "Supportive", "facts": [], "in_set": False}
    assert run_eval.as_read(case, out) == "Two weeks of late nights. That is a lot.\n\nWhat did he say?"
    in_set = {**case, "in_set": True}
    assert run_eval.as_read(in_set, out).endswith("Did you tell him?\n\nWhat did he say?")


def test_the_judge_is_never_the_model_it_judges():
    """The judge was the chat's own model, so it graded its own replies."""
    from scripts.seed import PROMPTS_DIR, parse_prompt

    assert run_eval.JUDGE_MODEL != parse_prompt(PROMPTS_DIR / "mani.md")["model_id"]


def test_the_prompt_hash_changes_with_any_prompt_file(tmp_path):
    """A run's scores could not be tied to the prompt that produced them."""
    (tmp_path / "styles").mkdir()
    (tmp_path / "mani.md").write_text("one")
    (tmp_path / "styles" / "directive.md").write_text("two")
    before = run_eval.prompt_hashes(tmp_path)
    assert set(before) == {"mani.md", "styles/directive.md", "all"}
    (tmp_path / "styles" / "directive.md").write_text("three")
    after = run_eval.prompt_hashes(tmp_path)
    assert after["mani.md"] == before["mani.md"] and after["all"] != before["all"]


def test_each_run_adds_one_line_to_the_history(tmp_path):
    rows = [{"case": "rule-a", "style": "Directive", "sample": 0, "got": {"text": "x", "cost": 0.0004, "seconds": 2.0},
             "verdict": {"passed": True}, "code_fails": []},
            {"case": "q-b", "style": "Supportive", "sample": 0, "got": {"text": "y", "cost": 0.0002, "seconds": 3.0},
             "verdict": {"overall": 4, "understanding": 4, "no_assumptions": 4, "ideas": 4, "question": 4, "voice": 4,
                         "why": ""}, "code_fails": []}]
    history = tmp_path / "history.csv"
    stamp = {"commit": "abc1234", "dirty": True, "prompts": {"all": "f00d"}}
    for label in ("first", "second"):
        run_eval.append_history(history, label, {"name": "current", "model": "m/x"}, rows, stamp, samples=3)
    lines = history.read_text().splitlines()
    assert lines[0].startswith("date,label,variant,model,judge,commit,dirty,prompts,samples,rules_passed")
    assert len(lines) == 3 and ",second,current,m/x," in lines[2] and ",abc1234,True,f00d,3,1/1," in lines[2]
