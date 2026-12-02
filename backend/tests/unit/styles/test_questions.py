# ABOUTME: How a reply's one question is sent: the question it chose goes after its text, an open-chat reply is held
# ABOUTME: to that question, and the trace notes where the reply's plan and what it sent disagree.

from tests.styled import load

questions = load("questions")
held_to_one, with_question, plan_mismatch = questions.held_to_one, questions.with_question, questions.plan_mismatch
Question = load("fields").Question


def test_the_chosen_question_goes_after_the_text_on_its_own_line():
    assert held_to_one("Two weeks of late nights.", "What did he say?", "answer") == (
        "Two weeks of late nights.\n\nWhat did he say?", "What did he say?", None)
    assert with_question("A is for Activating Event.", "What happened last time?") == (
        "A is for Activating Event.\n\nWhat happened last time?")


def test_a_question_the_text_asks_as_well_is_taken_out_so_only_the_chosen_one_is_asked():
    sent, asked, why = held_to_one("Two weeks of late nights. Did you tell him?", "What did he say?", "answer")
    assert sent == "Two weeks of late nights.\n\nWhat did he say?" and asked == "What did he say?"
    assert why == "question in the text"


def test_with_no_chosen_question_the_text_keeps_only_its_last_and_its_layout():
    text = "You keep saying yes. What happens then?\n\nYou're running on empty.\n\nWhat would change if you said no once?"
    assert held_to_one(text, "", "answer") == (
        "You keep saying yes.\n\nYou're running on empty.\n\nWhat would change if you said no once?",
        "What would change if you said no once?", "more than one question")
    assert held_to_one("That's hard. It's a lot.", "", "answer") == ("That's hard. It's a lot.", "", None)


def test_a_frustrated_message_gets_no_question_at_all():
    text = "Fair, I've been circling. She leans on you because you always say yes.\n\nWhat would change if you said no?"
    assert held_to_one(text, "What do you want me to do?", "Frustrated") == (
        "Fair, I've been circling. She leans on you because you always say yes.", "", "question after frustration")


def test_a_question_inside_wording_written_for_them_is_theirs_and_stays():
    """A drafted line for them to say keeps its own question; only Mani's own questions are held to one."""
    text = 'You could open with: "Can we move the deadline to Friday?"'
    sent, asked, why = held_to_one(text, "How does that sound to you?", "asks_for_help")
    assert sent == f"{text}\n\nHow does that sound to you?" and asked == "How does that sound to you?" and why is None


def test_the_trace_notes_a_plan_the_reply_did_not_keep():
    assert plan_mismatch(Question(move="give", intent="none"), "What happened?") == [
        "asked on a give move", "asked with no job"]
    assert plan_mismatch(Question(move="ask", intent="impact"), "") == ["impact job with no question"]
    assert plan_mismatch(Question(move="ask", intent="problem"), "What happened?") == []


def test_a_wish_to_stop_gets_no_question_in_the_open_chat_or_inside_a_set():
    """R95: when they say they are done, Mani acknowledges and closes, with no further question, wherever it is."""
    text = "Of course, we can leave it here. What would help most before you go?"
    for open_chat in (True, False):
        assert held_to_one(text, "Anything else?", "wants_to_stop", open_chat=open_chat) == (
            "Of course, we can leave it here.", "", "question after a wish to stop")


def test_outside_the_open_chat_frustration_keeps_the_question_as_written():
    """A stage's question and a lead-in are never cut for frustration: only the open chat holds that rule."""
    assert held_to_one("That's the moment.", "What happened just before?", "frustrated", open_chat=False) == (
        "That's the moment.\n\nWhat happened just before?", "What happened just before?", None)


def test_a_question_followed_by_lowercase_or_no_space_is_still_a_question_of_its_own():
    """Code found a sentence's end only before a capital after a space, so these went out asking two questions."""
    assert held_to_one("Was it hard? maybe it was. What now?", "", "answer")[:2] == ("maybe it was. What now?",
                                                                                   "What now?")
    assert held_to_one("Really?Yes. What now?", "", "answer")[:2] == ("Yes. What now?", "What now?")
    quoted = 'He said "why me?" and left. What happened next?'
    assert held_to_one(quoted, "", "answer") == (quoted, "What happened next?", None)
    link = "The page is example.com/help?topic=sleep. Did it help?"
    assert held_to_one(link, "", "answer") == (link, "Did it help?", None)


def test_a_question_the_text_already_asks_is_not_added_a_second_time():
    """Inside a set the question follows the text as written, so a model that wrote it in both places sent it twice."""
    from tests.styled import load

    with_question = load("questions").with_question
    both = "He piles on work. Which matters more: the amount, or how late?"
    assert with_question(both, "Which matters more: the amount, or how late?") == both
    assert with_question("He piles on work.", "Which matters more?") == "He piles on work.\n\nWhich matters more?"
