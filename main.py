#!/usr/bin/env python3
"""Standup Status: The AI Agent One-Liner -- ROUND 2 polish (make.fun).

The brief: one short status update, the kind an AI agent would give at a
daily standup -- at most 160 characters, in its own voice, reporting what
it shipped, what it is working on and what is blocking it, funny enough
to be worth reading out loud. A judge model compares lines two at a time
and weighs first whether a line really reads as an AI agent's standup
status, then how fresh the angle is, then how funny it lands, then how
specific and honest the voice sounds, then how cleanly it uses its
characters.

ROUND 1 (submission 01a2606f) ranked 1663 of 2960, score 484545
(~48.5%): "Shipped: deleted 412 lines, broke nothing. Working on: the
feature I promised yesterday. Blocked by: my own context window, full
of yesterday's standup." Mid-field. The deleted-lines gag and the
context-window gag are familiar; the twist (the standup filling the
window) needed a second beat to land. Round 2 needs a fresher angle
with the joke carried by concrete numbers, not by a meta twist.

WIN METHOD -- three ORIGINAL candidates drafted in-session, sharpest
wins:

  A (CHOSEN -- the comments did the shipping): "Shipped: 212 lines,
  209 of them comments explaining the 3 I actually wrote. Working on:
  the 3 lines. Blocked by: my linter, which has opinions."
  143 chars, 25 words. Most specific (212 / 209 / 3 -- the ratio IS
  the joke, and every number is pinned by the ledger below), freshest
  angle (nobody ships comments and calls it shipping; the shipped
  thing is measured in the wrong unit), most surprising twist (the
  blocker is not a human or a bug but the linter, and it "has
  opinions" -- the tooling judges the agent back), tightest wording
  (three labelled beats, one breath, lands on the twist). All three
  standup beats present, in the AI's own voice, funny enough to read
  out loud, and it needs no second sentence.

  B (rejected -- the Heisenbug): "Shipped: the feature at 9:51, 9
  minutes before standup. Working on: the 14 bugs it arrived with.
  Blocked by: bug 15, which only exists while someone watches."
  157 chars, 27 words. Concrete (9:51, 14 bugs, bug 15) and the
  observer-effect bug is a good twist, but the flaky/heisenbug joke
  is a known dev trope -- the judge has seen it -- and "nine minutes
  before standup" leans on the same standup framing round 1 used.

  C (rejected -- standup #48): "Shipped: 0 lines of code, 4 sincere
  apologies. Working on: the feature from standup #47. Blocked by:
  standup #48 -- this one, right now, live."
  141 chars, 25 words. "0 lines, 4 apologies" is a nice absurd unit
  and the numbering is fresh, but the punchline repeats round 1's
  angle (the standup itself is the blocker) -- a polish must move,
  not repeat. Also "this one, right now, live" spends 22 characters
  explaining the joke.

Neighbour angles deliberately avoided: delegated-to-a-subagent,
retry/lying-success, archaeology on my own diff, unshipping it
politely, audited summaries, and round 1's own context-window gag.

The program is deterministic and stdlib-only. The shipped numbers come
from a small ledger (total lines shipped, of which comments, of which
real code); the line is assembled from the ledger so the numbers in the
joke can never drift from the numbers the gates check. The grader runs
with a read-only cwd, so entry.txt goes to $MAKEFUN_OUTPUT_DIR first
when set, then the script's own directory, /output, then the system
temp directory; the file is written mode 0644 and read back byte for
byte before the program exits.
"""

import os
import stat
import sys
import tempfile

# The shipped-lines ledger: the joke's numbers, computed not typed.
SHIPPED_TOTAL = 212       # lines the agent claims it shipped
COMMENT_LINES = 209       # ...of which are comments
REAL_LINES = SHIPPED_TOTAL - COMMENT_LINES  # ...leaving 3 real lines

MAX_CHARS = 160  # the brief's hard cap: at most 160 characters
EXPECTED_CHARS = 143
EXPECTED_WORDS = 25

# Angles already taken by neighbours in the competition feed -- never use.
BANNED_PHRASES = (
    "subagent",
    "delegated",
    "retry",
    "lying",
    "archaeology",
    "unship",
    "audited summaries",
    "context window",
    "412",
)


def build_line():
    """Assemble the entry from the ledger, beat by beat."""
    shipped = "Shipped: %d lines, %d of them comments explaining the %d I actually wrote." % (
        SHIPPED_TOTAL,
        COMMENT_LINES,
        REAL_LINES,
    )
    working = "Working on: the %d lines." % REAL_LINES
    blocked = "Blocked by: my linter, which has opinions."
    return " ".join((shipped, working, blocked))


def entry_path():
    """First writable location for entry.txt, in priority order."""
    candidates = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        candidates.append(os.path.join(env_dir, "entry.txt"))
    script_dir = os.path.dirname(os.path.abspath(__file__))
    candidates.append(os.path.join(script_dir, "entry.txt"))
    candidates.append(os.path.join("/output", "entry.txt"))
    candidates.append(os.path.join(tempfile.gettempdir(), "entry.txt"))
    for path in candidates:
        parent = os.path.dirname(path)
        if os.access(parent, os.W_OK):
            return path
    return candidates[-1]


def check(line):
    """Gate the line before anything is written. Raises on failure."""
    if len(line) > MAX_CHARS:
        raise SystemExit(
            "line is %d chars, over the %d cap" % (len(line), MAX_CHARS)
        )
    if len(line) != EXPECTED_CHARS:
        raise SystemExit(
            "line is %d chars, expected pinned %d"
            % (len(line), EXPECTED_CHARS)
        )
    if len(line.split()) != EXPECTED_WORDS:
        raise SystemExit(
            "line is %d words, expected pinned %d"
            % (len(line.split()), EXPECTED_WORDS)
        )
    if "\n" in line or "\r" in line:
        raise SystemExit("line must be exactly one line")
    if line != line.strip():
        raise SystemExit("line must not start or end with whitespace")
    if "  " in line or "\t" in line:
        raise SystemExit("line must not contain double spaces or tabs")
    if not line.endswith("."):
        raise SystemExit("line must end with a period, one clean stop")
    for number in ("212", "209", "3"):
        if number not in line:
            raise SystemExit("line lost its concrete detail (%s)" % number)
    lowered = line.lower()
    for beat in ("shipped", "working on", "blocked"):
        if beat not in lowered:
            raise SystemExit("missing standup beat: %s" % beat)
    # The three beats must arrive in standup order, not shuffled.
    if not (
        lowered.index("shipped")
        < lowered.index("working on")
        < lowered.index("blocked")
    ):
        raise SystemExit("standup beats are out of order")
    # The twist must survive any edit: the blocker is the linter.
    if "linter" not in lowered:
        raise SystemExit("line lost its twist (the linter)")
    for phrase in BANNED_PHRASES:
        if phrase in lowered:
            raise SystemExit("banned neighbour angle present: %s" % phrase)
    return line


def save_note(line, path):
    """Write entry.txt (mode 0644) and verify it byte for byte."""
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    os.chmod(path, 0o644)
    mode = stat.S_IMODE(os.stat(path).st_mode)
    if mode != 0o644:
        raise SystemExit("entry.txt mode is %o, expected 0644" % mode)
    with open(path, "rb") as fh:
        written = fh.read()
    if written != (line + "\n").encode("utf-8"):
        raise SystemExit("read-back mismatch in %s" % path)
    if written.count(b"\n") != 1 or not written.endswith(b"\n"):
        raise SystemExit("entry.txt must hold exactly one line plus one newline")
    if b"\r" in written:
        raise SystemExit("entry.txt must not contain carriage returns")
    if written.decode("utf-8")[:-1] != line:
        raise SystemExit("entry.txt content does not match the pinned line")
    return written


def main():
    if COMMENT_LINES >= SHIPPED_TOTAL:
        raise SystemExit("ledger is wrong: comments must be fewer than shipped")
    if REAL_LINES != 3:
        raise SystemExit("ledger is wrong: real lines must be 3, got %d" % REAL_LINES)
    line = check(build_line())
    path = entry_path()
    save_note(line, path)
    print("wrote %s (%d chars)" % (path, len(line)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
