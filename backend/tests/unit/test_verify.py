# ABOUTME: The verifier's findings as code keeps them: a miss stands only on words copied from the chat, and the
# ABOUTME: kept misses become the block the writer reads and the numbered list the overseer answers.

from openai.lib._pydantic import to_strict_json_schema

from mani.chat import verify
from mani.chat.verify import Miss, Verification

CHAT = ["Stress had been building, and the game was where it came out.",
        "So it was the game that set you off?",
        "My brother said I never show up for him."]


def test_a_miss_whose_quote_is_not_in_the_chat_is_dropped():
    v = Verification(misses=[Miss(kind="misremembered", what="said the game", quote="the game was where it came out",
                                  hint="he said his brother"),
                             Miss(kind="stuck", what="asked how it sits twice", quote="not in the chat", hint="x")])
    kept = verify.kept_misses(v, ["Stress had been building, and the game was where it came out."])
    assert [m.kind for m in kept] == ["misremembered"]


def test_a_stuck_miss_needs_its_angle_in_the_chat_too():
    stuck = Miss(kind="stuck", what="three questions on the game", quote="the game that set you off",
                 hint="ask about his brother", angle_quote="never show up for him")
    unfounded = stuck.model_copy(update={"angle_quote": "he never calls"})
    kept = verify.kept_misses(Verification(misses=[stuck, unfounded]), CHAT)
    assert kept == [stuck]


def test_no_misses_give_no_hints():
    assert verify.writer_hints([]) is None and verify.overseer_hints([]) is None


def test_the_writer_and_the_overseer_read_each_miss_numbered_with_its_quote_and_what_to_do():
    misses = [Miss(kind="misremembered", what="Mani said the game set him off", quote="the game that set you off",
                   hint="Take the stress as his reason."),
              Miss(kind="stuck", what="Three questions on the game", quote="the game was where it came out",
                   hint="Ask about his brother.", angle_quote="never show up for him")]
    writer = verify.writer_hints(misses)
    overseer = verify.overseer_hints(misses)
    assert writer.startswith(verify.WRITER_HEADING) and overseer.startswith(verify.OVERSEER_HEADING)
    assert overseer.endswith(verify.OVERSEER_ASK)
    for text in (writer, overseer):
        first, second = text.index("\n1. "), text.index("\n2. ")
        assert first < text.index('"the game that set you off"') < text.index("Take the stress as his reason") < second
        assert second < text.index('"never show up for him"')


def test_the_verifiers_findings_are_accepted_as_a_strict_json_schema():
    schema = to_strict_json_schema(Verification)
    assert set(schema["properties"]) == {"misses"}
    assert set(schema["$defs"]["Miss"]["properties"]) == {"kind", "what", "quote", "hint", "angle_quote"}
