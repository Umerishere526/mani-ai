# E is complete once the belief is accepted; absolute rules from single tests; changes checked against the specifications

- **From:** Lolly (email to muhammad; the send time is not in the source material; muhammad gave it to Claude on
  2026-12-11).
- **Answers:** the question muhammad added to his end-of-day update of 2026-12-10, raised by manasa's reply
  ([the E correction confirmed](2026-12-11-manasa-e-feeling-remains.md)): what MANI does when the person accepts the
  new belief and the original feeling remains. It also responds to the list of changes in that update.
- **Requirements drawn from it:** R401 to R409 in [requirements.md](../requirements.md).
- **What it overrides:** three Decisions in force of 2026-12-10; see "Conflicts with specs or Decisions in force" in
  [requirements.md](../requirements.md).
- **Left out for privacy:** nothing.

## Lolly's email

~~~~text
Muhammad,

Thank you for raising this question.

There is an important distinction we need to preserve within the ABCDE framework: cognitive change, emotional change and behavioral change do not necessarily occur simultaneously.

1. Step E: Effective New Belief

The objective of Step E within our framework is to help the person establish a healthier, more realistic belief. It does not require an immediate emotional shift.

A person can genuinely accept a new belief and continue to experience anxiety, sadness, anger or fear. This does not mean the new belief is ineffective or that the person has not successfully completed Step E.

Therefore, the following direction should apply:

If the person accepts the new belief, Step E is complete.

If the person accepts the new belief but the original emotion remains, MANI should acknowledge that feelings can take time to respond to a change in thinking.

MANI should not automatically offer a smaller belief, modify the accepted belief or question its validity.

MANI should not automatically return to exploring the emotion, unless the person expresses a desire or need to do so.

MANI should proceed to Phase 4, asking permission to introduce practical options that can help the person manage what they are still experiencing.

For example:

Person: Yes, I can believe that. But I still feel anxious about it.

MANI: You can recognize a different perspective and still feel anxious. Changing how you think about something does not necessarily change how you feel immediately. Would you like to explore some practical ways to manage the anxiety you are still experiencing?

The language should naturally reflect the person's chosen conversation style.

2. A broader concern regarding testing feedback and engineering changes

Having reviewed the latest changes, I want to raise an important consideration about how we are interpreting testing feedback and converting it into engineering rules.

Not every observation made during an individual test represents a flaw in the conversation. Equally, a response that one tester would personally prefer to receive does not necessarily establish the correct response for every person.

We need to differentiate between:

A genuine conversation error.

A misunderstanding of the psychological framework.

A personal communication preference.

An inconsistency in the established conversation style.

A situation that requires contextual judgment.

An actual engineering issue.

For example, I would be cautious about establishing rules such as:

Every question must ask about the person's situation.

Questions serve different purposes. Some gather information, others encourage self-awareness, challenge assumptions, clarify beliefs, assess emotional responses or help someone move forward. Restricting the purpose of questions could compromise the effectiveness of the conversation, particularly in the Reflective style.

The new belief must cover every belief explored at D.

This should not become an absolute requirement. Exploring several connected beliefs does not necessarily mean that every belief must be resolved within one conversation. A meaningful shift in the central belief may be sufficient for the person to progress.

E stays until the person has a new belief that feels true enough.

We must be careful that MANI does not pressure the person into accepting a belief or prolong the framework unnecessarily. Uncertainty is a legitimate human response. Progress does not require complete resolution.

When the person is not sure, MANI always offers a possibility.

Sometimes uncertainty requires clarification, sometimes it requires encouragement, and sometimes it requires allowing the person to sit with what they have recognized. There should be contextual flexibility rather than an automatic response to every expression of uncertainty.

3. Preserving the integrity of what we have developed

The threshold conversations establish the quality, structure, psychological reasoning and progression we want MANI to achieve. They are reference conversations, not exhaustive scripts for every possible human response.

We cannot anticipate every expression, emotional reaction or variation in human behavior. What we can establish are the underlying principles that allow MANI to respond appropriately.

My concern is that if we continue introducing absolute rules based on isolated testing observations, we risk creating the very issues we have been working to eliminate: repetition, excessive questioning, unnecessary exploration, rigid conversations and a lack of natural progression.

The same consideration applies to safety-related changes, which must be checked against the established safety protocol before implementation. We should not inadvertently change intervention criteria or approved safety language based on an individual test.

I welcome testing feedback. However, changes affecting psychological methodology, framework progression, conversation styles or safety decisions should be reviewed against the established specifications before becoming permanent engineering rules.

Ultimately, MANI should consistently accomplish three things:

Hear the person.

Meet the person where they are.

Help the person move forward.

We should evaluate every proposed change against these three objectives while preserving the integrity of the frameworks and conversation styles we have developed.

Lolly
~~~~

## What it settles

- **E:** accepting the new belief completes it. A feeling that remains is acknowledged ("feelings can take time to
  respond to a change in thinking"), with no smaller belief, no change to or questioning of the accepted belief, and
  no return to the emotion unless the person wants it. MANI then asks permission to introduce practical options for
  what they are still experiencing, in the person's style.
- **Four rules from the update of 2026-12-10 are not to stand as absolutes:** questions limited to the person's
  situation; the new belief covering every belief explored at D; E staying until a belief feels true enough; a
  possibility always offered when the person is not sure.
- **How a test finding is handled:** it is sorted first (a conversation error, a misunderstanding of the framework, a
  personal preference, a style inconsistency, a matter of contextual judgment, an engineering issue), and a change to
  methodology, framework progression, styles or safety is reviewed against the specifications before it becomes
  permanent. Safety changes are checked against the protocol before implementation.

## Still open

- Her email does not say which safety changes of 2026-12-10 she has in mind. Two of them rest on muhammad's reading
  of the protocol (a fear of acting on thoughts of ending their life, and not feeling safe alone: 911 and a
  restriction at once). A message asking her to confirm them is drafted and not sent; see "Open questions for the
  client" in [requirements.md](../requirements.md).
