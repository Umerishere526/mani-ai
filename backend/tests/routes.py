# ABOUTME: A route as the model writes it before each reply, shared by the tests that build a reply by hand.
# ABOUTME: A plain reading of the moment; tests that read the route pass their own.

from mani.chat.reply import Route

ROUTE = Route(situation="understand", core=None, core_confirmed=False, wants=None)
