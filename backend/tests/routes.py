# ABOUTME: A route as the model writes it before each reply, shared by the tests that build a reply by hand.
# ABOUTME: Its goal and angles are plain placeholders; tests that read the route pass their own.

from mani.chat.reply import Route

ROUTE = Route(goal=None, happened="something hard", feeling="tired", underneath=None, keeps_going=None,
              helps=None, needs=None, doesnt_fit=[], where="moving", why="still telling it", tried=[], related=False, next="support")
