#!/usr/bin/env bash
# ABOUTME: Runs the whole suite once for each conversational style, so each style's own copy of the offer rules, facts
# ABOUTME: and question rule is proven on its own with the shared safety. Run from backend/ with the venv active.
status=0
for style in directive supportive reflective; do
  echo "== $style"
  MANI_TEST_STYLE=$style python -m pytest -q "$@" || status=1
done
exit $status
