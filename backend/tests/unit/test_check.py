# ABOUTME: The British spellings code makes American before a reply is sent: each listed word with its case kept,
# ABOUTME: and words that only look British left alone.

from mani.chat.check import americanize


def test_british_spellings_become_american_with_their_case_kept():
    assert americanize("She criticised your work, in her favour. Behaviour you'd recognise.") == (
        "She criticized your work, in her favor. Behavior you'd recognize.")
    assert americanize("Criticised. I realise it. A neighbour's colour. Judgement.") == (
        "Criticized. I realize it. A neighbor's color. Judgment.")


def test_a_users_own_word_and_a_past_tense_are_not_damaged():
    assert americanize("You said your mum was centred on the family.") == "You said your mum was centered on the family."


def test_words_that_only_look_british_are_left_alone():
    text = "I promise to exercise advice, not surprise. A rise in demand, the enterprise."
    assert americanize(text) == text
