# ABOUTME: Where a message enters a turn, shared by every style: the arrival, the fixed replies, the hand-off to the
# ABOUTME: conversation's style (chat/styles), and the follow-up. The public surface the endpoints and the runner call.

from mani.chat.entry.after_reply import FollowedUp, follow_up, link_call, record_trace
from mani.chat.entry.dispatch import send
from mani.chat.entry.opening import opening_greeting, start_thread
from mani.chat.entry.result import Turn

__all__ = ["FollowedUp", "Turn", "follow_up", "link_call", "opening_greeting", "record_trace", "send", "start_thread"]
