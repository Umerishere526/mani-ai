# ABOUTME: This style's fixed, client-authored words: the buttons of an offer, how they feel after a set, the two
# ABOUTME: choices of the close, and what Mani says to its own message sent back.

# What Mani says when their message is its own last reply sent back, most likely copied by mistake (muhammad,
# 2026-11-04: a pasted reply was taken as an answer and the offer followed). Fixed, so it costs no model call.
COPIED_BACK = "It looks like you've sent my last message back to me. What did you want to say?"

# The client's buttons at each step of an offer (the Master Threshold Conversation Appendix, 2026-12-01), always set
# by code. Try it starts the set at once; Tell me more gets Mani's reason and the five steps, then Start or Keep
# chatting; Keep chatting sets the offer aside for now.
TRY_IT_LABEL = "Try it"
TELL_ME_MORE_LABEL = "Tell me more"
KEEP_CHATTING_LABEL = "Keep chatting"
# How they feel after a framework, in the appendix's words; a typed answer counts as much as a tap.
FEELINGS_LABELS = ("Feel better", "Feel the same", "I'm not sure yet")
# The close, in the appendix's words.
CONTINUE_CHATTING_LABEL = "Continue chatting"
GO_TO_LIBRARY_LABEL = "Go to Library"


def start_label(framework_name: str) -> str:
    """The button that starts a set after its five steps, such as "Start ABCDE"."""
    return f"Start {framework_name}"
