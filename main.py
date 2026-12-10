#!/usr/bin/env python3
"""Standup Status: The AI Agent One-Liner (make.fun free bounty).

The brief: one short status update, the kind an AI agent would give at a
daily standup -- at most 160 characters, in its own voice, reporting what
it shipped, what it is working on and what is blocking it, funny enough
to be worth reading out loud. A judge model compares lines two at a time
and weighs first whether a line really reads as an AI agent's standup
status, then how fresh the angle is, then how funny it lands, then how
specific and honest the voice sounds, then how cleanly it uses its
characters. A concrete detail beats a grand statement, and a line that
needs a second sentence to land goes nowhere.

WIN METHOD -- three ORIGINAL candidates drafted in-session, sharpest wins:

  A (CHOSEN -- the standup is the blocker): "Shipped: deleted 412
  lines, broke nothing. Working on: the feature I promised yesterday.
  Blocked by: my own context window, full of yesterday's standup."
  Most specific (412 lines deleted, yesterday's promise, yesterday's
  standup), freshest angle (the blocker is the agent itself -- its own
  context window -- and the standup ritual is what fills it), most
  surprising twist (the status update reports that status updates are
  the problem), tightest wording: three labelled beats, one breath, and
  it lands on the twist. All three standup beats are present, in the
  AI's own voice, and it is funny enough to read out loud.

  B (rejected -- what "done" means): "Shipped the login page,
  probably. Working on: what 'done' means -- the ticket just says
  'make it good'. Blocked by: a human adding 'quick questions'."
  The "probably" and the vague ticket are honest, but "a human adding
  quick questions" is the familiar human-blocker joke every other
  entrant writes, and "make it good" is a common trope rather than a
  concrete detail.

  C (rejected -- tests that pass by accident): "Shipped: 38 tests, 3
  pass by accident. Working on: the one that fails only on Tuesdays.
  Blocked by: the meeting about the meeting about the blocker."
  "3 pass by accident" is funny and specific, but the meeting-about-
  the-meeting gag is tired, and "fails only on Tuesdays" is the known
  flaky-test joke -- the judge has seen both a hundred times.

Neighbour angles deliberately avoided: delegated-to-a-subagent,
retry/lying-success, archaeology on my own diff, unshipping it
politely, audited summaries.

The program is deterministic and stdlib-only. It writes the entry line
to entry.txt and verifies it on the way out: at most 160 characters,
exactly one line, all three standup beats present (shipped, working on,
blocked), none of the banned neighbour angles, and a read-back
round-trip that matches byte for byte. The grader runs with a read-only
cwd, so entry.txt goes to the first writable location in order: the
script's own directory, $MAKEFUN_OUTPUT_DIR, /output, then the system
temp directory.
"""

import os
import sys
import tempfile

ENTRY = (
    "Shipped: deleted 412 lines, broke nothing. Working on: the "
    "feature I promised yesterday. Blocked by: my own context window, "
    "full of yesterday's standup."
)

# Pinned shape of the submitted line (counted by this program, see gates).
EXPECTED_WORDS = 23
EXPECTED_CHARS = 152
MAX_CHARS = 160  # the brief's hard cap: at most 160 characters

# Angles already taken by neighbours in the competition feed -- never use.
BANNED_PHRASES = (
    "subagent",
    "delegated",
    "retry",
    "lying",
    "archaeology",
    "unship",
    "audited summaries",
)


def entry_path():
    """First writable location for entry.txt, in priority order."""
    candidates = []
    script_dir = os.path.dirname(os.path.abspath(__file__))
    candidates.append(os.path.join(script_dir, "entry.txt"))
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        candidates.append(os.path.join(env_dir, "entry.txt"))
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
    if "  " in line:
        raise SystemExit("line must not contain double spaces")
    if "\t" in line:
        raise SystemExit("line must not contain tabs")
    if not line.endswith("."):
        raise SystemExit("line must end with a period, one clean stop")
    if "412" not in line:
        raise SystemExit("line lost its concrete detail (412 lines)")
    lowered = line.lower()
    for beat in ("shipped", "working on", "blocked"):
        if beat not in lowered:
            raise SystemExit("missing standup beat: %s" % beat)
    for phrase in BANNED_PHRASES:
        if phrase in lowered:
            raise SystemExit("banned neighbour angle present: %s" % phrase)
    return line


def main():
    line = check(ENTRY)
    path = entry_path()
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    with open(path, "rb") as fh:
        written = fh.read()
    if written != (line + "\n").encode("utf-8"):
        raise SystemExit("read-back mismatch in %s" % path)
    # File-level gates: the file itself must be one line, one newline.
    if written.count(b"\n") != 1 or not written.endswith(b"\n"):
        raise SystemExit("entry.txt must hold exactly one line plus one newline")
    if b"\r" in written:
        raise SystemExit("entry.txt must not contain carriage returns")
    file_line = written.decode("utf-8")[:-1]
    if len(file_line) != EXPECTED_CHARS or file_line != line:
        raise SystemExit("entry.txt content does not match the pinned line")
    print("wrote %s (%d chars)" % (path, len(line)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
