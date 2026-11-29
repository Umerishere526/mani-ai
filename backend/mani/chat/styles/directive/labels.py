# ABOUTME: This style's fixed, client-authored words: the buttons of an offer, how they feel after a set, the three
# ABOUTME: choices after its last stage, and what Mani says to its own message sent back.

# What Mani says when their message is its own last reply sent back, most likely copied by mistake (muhammad,
# 2026-11-04: a pasted reply was taken as an answer and the offer followed). Fixed, so it costs no model call.
COPIED_BACK = "It looks like you've sent my last message back to me. What did you want to say?"

# The client's buttons at each step of an offer (her sequence document, 2026-11-18), always set by code. Any of the
# lead-in's three shows the five steps; Talk more first sets the offer aside for now.
LEAD_IN_LABELS = ("Not sure", "Show me how", "Give me a tool")
EXAMPLE_LABEL = "I need an example"
TALK_MORE_FIRST_LABEL = "Talk more first"
# How they feel after a framework's last stage, asked before the close (the client's sequence document, 2026-11-18;
# the words changed by muhammad, 2026-11-24: "Still a bit tired" put a feeling in their mouth).
FEELINGS_LABELS = ("Feel stronger", "Feel more focused", "I'm not sure yet")
# The three choices after a framework's last stage, in the client's words.
CLOSING_KEEP_CHATTING_LABEL = "Keep Chatting"
GO_TO_LIBRARY_LABEL = "Go to Library"
FINISH_LABEL = "Finish for Now"


def start_label(framework_name: str) -> str:
    """The button that starts a set after its five steps, such as "Start ABCDE"."""
    return f"Start {framework_name}"
