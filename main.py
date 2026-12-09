#!/usr/bin/env python3
"""Funniest "I'm Not a Robot" Proof Wins — make.fun entry.

Writes exactly one sentence to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output/entry.txt). The sentence is proof its writer is a
human: a knee that forecasts rain, earned on wet gravel in 1998.

Python 3.13 standard library only. Deterministic: the same bytes on
every run. A gate self-check validates the line against the bounty
rules before anything is written and verifies the bytes afterwards;
it only ever validates, it never changes the output bytes.
"""

import os
import re
import sys

LINE = (
    "My knee predicts rain better than the forecast, because in 1998 "
    "I left my skin on wet gravel and the scar kept the weather report."
)

MAX_WORDS = 25


def gate_check(line):
    """Validate the line against the bounty rules. Returns a list of violations."""
    violations = []
    if not line:
        violations.append("line is empty")
        return violations
    if line != line.strip():
        violations.append("line has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        violations.append("line is not a single line")
    words = line.split()
    if not 1 <= len(words) <= MAX_WORDS:
        violations.append(
            "word count is %d, must be between 1 and %d" % (len(words), MAX_WORDS)
        )
    # Exactly one sentence terminator in total: count every sentence-ending
    # mark ('.', '!', '?') and require exactly one, and require it to be
    # the terminal period. A single check, so no terminator can slip
    # through by being counted in one place and missed in another.
    terminators = sum(line.count(mark) for mark in ".!?")
    if terminators != 1:
        violations.append(
            "line must contain exactly one sentence terminator, found %d"
            % terminators
        )
    elif not line.endswith("."):
        violations.append("line must end with a terminal period")
    # The proof must be anchored in a real lived year: a 4-digit year.
    if not re.search(r"\b\d{4}\b", line):
        violations.append("line must contain a 4-digit year")
    return violations


def main():
    violations = gate_check(LINE)
    if violations:
        for violation in violations:
            print("gate failed: %s" % violation, file=sys.stderr)
        return 1

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    output_path = os.path.join(output_dir, "entry.txt")

    os.makedirs(output_dir, exist_ok=True)
    payload = (LINE + "\n").encode("utf-8")
    with open(output_path, "wb") as handle:
        handle.write(payload)
    # Only ever chmod the file this program creates, never the directory.
    os.chmod(output_path, 0o644)

    # Verify the bytes on disk are exactly the payload, byte for byte.
    with open(output_path, "rb") as handle:
        written = handle.read()
    if written != payload:
        print("gate failed: bytes on disk do not match the validated line",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
