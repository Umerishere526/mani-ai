# ABOUTME: The reply repair: code finds the rules a reply breaks (a figure of speech, a gendered word for someone,
# ABOUTME: a message handed back) and only then one short model call rewrites exactly those parts.
from __future__ import annotations

import asyncio
import dataclasses
import logging
import re
from collections.abc import Callable

from pydantic import BaseModel, Field

from mani.chat import danger, enforce, questions
from mani.chat.reply import TurnReply
from mani.config import Settings
from mani.db import llm_calls
from mani.llm import client

logger = logging.getLogger(__name__)

# A sentence that hands them their own message back: most of its meaningful words are theirs (testers, 2026-11-25:
# "You feel betrayed because she has known you longer and didn't take your side").
_WORD = re.compile(r"[a-z']+")
_SMALL = frozenset("the a an and or but so to of in on at for with you your i me my is are was were be been it its "
                   "that this they them she he her him we our just not do does did have has had".split())
ECHO_SHARE, ECHO_WORDS = 0.6, 4
# The line a reply opens on is held to a lower share: the opening is where a reply reads as their message handed back
# (manasa's Reflective chats, 2026-12-04). Measured on her two chats and on Lolly's exchanges in the style files: at
# half, 9 of her 36 openings are named and none of Lolly's 46.
OPENING_ECHO_SHARE = 0.5
_ENDINGS = ("ing", "ed", "es", "s")


def _root(word: str) -> str:
    """A word without its ending, so "hoping" and "hope", "deadline's" and "deadline" count as the same word."""
    word = word.removesuffix("'s")
    root = next((word[:-len(end)] for end in _ENDINGS if word.endswith(end) and len(word) - len(end) >= 3), word)
    return root.removesuffix("e") if len(root) > 3 else root


def _meaningful(text: str) -> list[str]:
    words = (w.strip("'") for w in _WORD.findall(text.lower().replace("’", "'")))
    return [_root(w) for w in words if w not in _SMALL and len(w) > 2]


def echoes(sentence: str, said: str, *, share: float = ECHO_SHARE) -> bool:
    """Whether a sentence is mostly their own message given back to them: `share` of its meaningful words, endings
    aside, are theirs."""
    words, theirs = _meaningful(sentence), set(_meaningful(said))
    return len(words) >= ECHO_WORDS and sum(w in theirs for w in words) / len(words) >= share

INSTRUCTIONS = """You repair one reply from MANI, a mental-health companion, before it is sent. You are told exactly \
which parts break the rules. Change only those parts, keep their meaning, and leave every other word exactly as it is.
- A question named as odd or figurative: rewrite it as one plain question in everyday words, about the same thing.
- A sentence named as a figure of speech: say the same thing in simple everyday English, as a person would text it.
- A reply named as saying he or she: change only those words to "they" (and the verb with it) or their own words for \
the person.
- A sentence named as repeating what they said: replace it as told, never with a question.
- A sentence named as a question written as a statement: remove that sentence. Never write "I wonder what/how/when…" \
in the text: a question goes only in `ask`.
- A sentence named as saying again that MANI got it wrong: say only what MANI now understands about them, as a \
statement about them, with no mention of MANI's own miss.
- A reply named as giving advice too early: remove every sentence that suggests what they could do, try, say or \
write. Keep the sentences that say what MANI understood about them. If none is left, or what is left only repeats \
what they said, write one short sentence in its place that adds something: a link between two things they said, or \
what seems to matter to them in it. Leave the question exactly as it is.
- A reply named as asking nothing: leave the text as it is, except removing a sentence that only invites them to say \
more, and write the one open question in `ask`.
Never add a question to the text, advice, a promise to stay with them ("I'm here"), or anything new. The text never contains the question: the question goes \
only in `ask`."""


class Repaired(BaseModel):
    text: str = Field(description="The reply text with only the named sentences changed.")
    ask: str = Field(description="The reply's question, rewritten only if it was named; otherwise exactly as given.")


# A question written as a statement ("I wonder what losing his respect would look like."), which the reply's one
# question, kept in `ask`, would repeat (muhammad's tester, 2026-11-30: the question appeared twice in one reply).
_WONDERING = re.compile(r"\bi wonder (?:what|how|when|where|who|which|why|about)\b", re.IGNORECASE)


def _leaves_them_hanging(reply: TurnReply) -> bool:
    """Whether an open-chat reply to what they answered or added ends with nothing for them to answer: not a set, an
    offer, a close or a stop, and not to a message that asked MANI something (the 2026-11-30 tester chat: "I am scared of
    life" was answered with "You can say more whenever you want to")."""
    return (reply.action == "none" and not reply.stage and not reply.framework
            and reply.question.latest in ("answer", "adds_more") and bool(reply.text.strip()))


# He or she for someone whose gender they never gave (the 2026-11-25 run: "he" for a boss and a landlord in four
# scenarios). A word for a person that carries it ("my sister") counts as given.
_PRONOUNS = {"he": re.compile(r"\b(he|him|his|himself)\b", re.IGNORECASE),
             "she": re.compile(r"\b(she|her|hers|herself)\b", re.IGNORECASE)}
_GENDERED = {"he": re.compile(r"\b(brother|father|dad|husband|boyfriend|son|uncle|grand(?:father|pa)|nephew|stepdad|"
                               r"stepfather|man|guy|fiance)s?\b", re.IGNORECASE),
             "she": re.compile(r"\b(sister|mother|mom|mum|wife|girlfriend|daughter|aunt|grand(?:mother|ma)|niece|stepmom|"
                               r"stepmother|woman|girl|fiancee)s?\b", re.IGNORECASE)}


def _genders_given(everything: str) -> set[str]:
    return {g for g in _PRONOUNS if _PRONOUNS[g].search(everything) or _GENDERED[g].search(everything)}


# MANI naming its own miss ("I missed that…", "My suggestions kept putting…"). Once in a conversation it is honest;
# the workplace chat of 2026-12-02 said it in three of seven replies.
_OWN_MISS = re.compile(r"\b(?:I (?:missed|misread|misunderstood|was wrong|got (?:that|it|this) wrong)|"
                       r"I(?:'m| am) sorry (?:that )?I|and missed (?:that|what|how)|"
                       r"I(?:'ve| have)? kept (?:suggesting|offering|giving|asking)|my (?:suggestions?|options?|questions?))\b",
                       re.IGNORECASE)


# Wording written for them to say, inside a sentence of MANI's ("You could say, “I missed the deadline.”").
_QUOTED = re.compile(r'["\u201c][^"\u201d]*["\u201d]')


def _names_own_miss(text: str) -> bool:
    return bool(_OWN_MISS.search(_QUOTED.sub("", text).replace("\u2019", "'")))


# The start of the instruction that names advice given before the situation is understood.
ADVICE_TOO_EARLY = "The reply gives advice before MANI understands their situation"


def _advises_too_early(reply: TurnReply) -> bool:
    """Whether the reply's own account of itself is advice nobody asked for: its move is help, and it records no
    request of theirs still open."""
    return reply.said.move.strip().lower() == "help" and reply.action == "none" and not reply.request_open.strip()


def problems(reply: TurnReply, said: str = "", everything: str | None = None, *, owes_question: bool = False,
             question_dropped: bool = False, earlier: list[str] | None = None, too_early: bool = False) -> list[str]:
    """The client's rules this reply breaks that code can find, each as an instruction naming the exact words. Drafted
    wording written for them to send is theirs and never counted. A question code drops (`question_dropped`: the
    conclusion, a reply to a wish to stop) is read as none, and the reply is never named for asking nothing.
    `owes_question`: a Directive conversation, or one that stepped back to find what is unresolved. `earlier`: MANI's
    replies so far in this conversation. `too_early`: the conversation is in its understand phase with no request of
    theirs waiting, where advice comes only when they ask outright."""
    found, ask = [], "" if question_dropped else reply.question.ask.strip()
    if too_early and _advises_too_early(reply):
        found.append(f"{ADVICE_TOO_EARLY}: remove every sentence that suggests what they could do, try, say or write, "
                     "and keep what it understood about them. If what is left only repeats what they said, replace it "
                     "with one short line that adds something. If the question asks about what was removed (how the "
                     "suggestion sounds, whether they would try it), replace it in `ask` with one plain question about "
                     "their situation.")
    missed_before = any(_names_own_miss(before) for before in earlier or [])
    if owes_question and not ask and not question_dropped and _leaves_them_hanging(reply):
        found.append("The reply asks nothing, so the conversation stops with no way forward for them: write one "
                     "plain open question about the most important thing they just said and put it in `ask`; remove any "
                     "sentence of the text that only invites them to say more.")
    if ask and enforce.figurative(ask):
        found.append(f'The question "{ask}" uses odd or figurative words: ask it in plain everyday words.')
    if everything is not None:
        given = _genders_given(everything)
        used = {g for g, pattern in _PRONOUNS.items() if pattern.search(f"{reply.text} {ask}")} - given
        for gender in sorted(used):
            found.append(f'The reply says "{gender}" for someone whose gender they have not given: say "they", or their '
                         'own words for the person ("your boss").')
    spans = questions.drafted(reply.text)
    opening = True
    for sentence in questions.sentences(reply.text):
        if any(sentence in reply.text[a:b] for a, b in spans):
            continue
        share, opening = (OPENING_ECHO_SHARE if opening else ECHO_SHARE), False
        if _WONDERING.search(sentence) and not questions.asks(sentence):
            found.append(f'The sentence "{sentence}" is a question written as a statement: remove it, because the reply\'s '
                         "one question goes only in `ask`.")
        elif missed_before and _names_own_miss(sentence):
            found.append(f'The sentence "{sentence}" says again that MANI got it wrong, which an earlier reply already '
                         "said: keep what it now understands about them and say that without mentioning MANI's own miss, "
                         "suggestions or questions.")
        elif said and not reply.stage and echoes(sentence, said, share=share):
            found.append(f'The sentence "{sentence}" mostly repeats what they just said: replace it with a short line '
                         'that adds something (a link between things they said, or plain warmth), or remove it.')
        elif enforce.figurative(sentence):
            found.append(f'The sentence "{sentence}" is a figure of speech.')
    return found


def _without_question(text: str, ask: str) -> str:
    """The repaired text without the question when the repair also wrote it there (2026-11-25: a correct repair was
    discarded because the open question it wrote was in the text as well as in `ask`)."""
    folded = " ".join(ask.split())
    if not folded:
        return text
    return questions.kept(text, lambda _, sentence: sentence != folded)


def due(reply: TurnReply, settings: Settings) -> bool:
    """Whether the reply may be repaired: never a safety turn, whose wording is not to be touched (its fixed safety
    question is either/or on purpose)."""
    untouched = reply.safety.level == "none" and danger.pick(reply.safety) is danger.Row.NONE
    return settings.reply_check_enabled and untouched and bool(reply.text.strip() or reply.question.ask)


def acceptable(before: TurnReply, after: Repaired, *, drops_advice: bool = False) -> bool:
    """Whether a repair only changed what it was asked to: the text asks nothing and is not longer, every drafted
    passage and number is kept, and a question the reply had is still asked. A repair asked to take early advice out
    (`drops_advice`) may drop the wording that advice drafted for them."""
    text = after.text.strip()
    if not text and before.text.strip():
        return False
    if len(text) > len(before.text) * 1.15 + 20 or questions.own_questions(text):
        return False
    if not drops_advice and not all(before.text[a:b] in text for a, b in questions.drafted(before.text)):
        return False
    if not all(n in text for n in ("911", "988", "findahelpline") if n in before.text):
        return False
    if _WONDERING.search(text) and not _WONDERING.search(before.text):
        return False
    return not (before.question.ask.strip() and not after.ask.strip())


async def checked(call: client.Call[TurnReply], *, said: str, kwargs: dict, settings: Settings,
                  everything: str | None = None, owes_question: bool = False,
                  drops_question: Callable[[TurnReply], bool] | None = None, earlier: list[str] | None = None,
                  too_early: bool = False) -> tuple[client.Call[TurnReply], list[str]]:
    """The chat call with its reply repaired where code found a broken rule, and what was found. `drops_question` says
    whether code will drop the reply's question, so no repair is paid for it. A reply with nothing found goes out at
    once, with no call; any failure, a slow answer or a repair that does more than it may leaves the reply exactly as
    the chat call wrote it."""
    reply = call.value
    dropped = drops_question is not None and drops_question(reply)
    found = (problems(reply, said, everything, owes_question=owes_question, question_dropped=dropped, earlier=earlier,
                      too_early=too_early)
             if due(reply, settings) else [])
    if not found:
        return call, []
    named = "\n".join(f"- {problem}" for problem in found)
    try:
        result = await asyncio.wait_for(client.complete(
            [{"role": "system", "content": INSTRUCTIONS},
             {"role": "user", "content": f"What the person just said:\n{said}\n\nMANI's reply text:\n{reply.text}\n\n"
                                         f"MANI's question:\n{reply.question.ask}\n\nWhat to repair:\n{named}"}],
            Repaired, model=kwargs["model"], purpose=llm_calls.Purpose.REPLY_CHECK, temperature=0, max_tokens=800,
            reasoning_effort="low", routing=kwargs.get("routing"), user_id=kwargs.get("user_id"),
            thread_id=kwargs.get("thread_id"), settings=settings), timeout=settings.reply_check_seconds)
    except Exception:
        logger.warning("reply repair failed; the reply goes out as written", exc_info=True)
        return call, []
    repaired_text = _without_question(result.value.text, result.value.ask)
    result = dataclasses.replace(result, value=result.value.model_copy(update={"text": repaired_text}))
    advised = any(problem.startswith(ADVICE_TOO_EARLY) for problem in found)
    if not acceptable(reply, result.value, drops_advice=advised):
        return call, []
    asked = result.value.ask.strip() or reply.question.ask
    question = reply.question.model_copy(update={"ask": asked, "intent": reply.question.intent if reply.question.intent not in ("", "none") or not asked else "situation"})
    repaired = reply.model_copy(update={"text": result.value.text.strip(), "question": question})
    if advised:
        # The reply no longer gives what its own account said it gave, so the next turn is not told it did.
        repaired = repaired.model_copy(update={"said": reply.said.model_copy(update={"move": "acknowledge", "gist": ""})})
    return dataclasses.replace(call, value=repaired), found
