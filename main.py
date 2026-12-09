#!/usr/bin/env python3
"""Write the sharpest one-line commit message for a Friday 5 PM hotfix.

The entry program emits exactly one line to /output/entry.txt (or
$MAKEFUN_OUTPUT_DIR/entry.txt when set): the commit subject for the
Friday 5 PM production hotfix that reverts the deploy which broke
checkout. The line is a genuine conventional-commit subject: it names
what broke (the 5 PM Friday deploy) and that it is fixed (revert),
in the fewest hard words, with the wit drawn from the hour itself.

After writing, the program reads the file back and proves the entry
is exactly what was intended: the bytes on disk must equal the line
plus one trailing newline, and the SHA-256 of those bytes must match
the expected digest recorded below. A silent write failure, a stray
encoding change, or an accidental edit to the line can never ship a
wrong entry — the program fails loudly instead.
"""

import hashlib
import os
import sys

LINE = "fix: revert the 5 PM Friday deploy that broke checkout"

# SHA-256 of LINE plus one trailing newline, computed at build time.
EXPECTED_SHA256 = "bc922374242be560152f4ad256e562ac37e92eb4bf50ce984eb905b48ea3d422"

MIN_CHARS = 1
MAX_CHARS = 100


def validate(text):
    """Check the line satisfies the gate: 1-100 chars, single line."""
    if not text:
        raise ValueError("entry is empty")
    if not text.strip():
        raise ValueError("entry is only whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError(
            "entry is %d chars, outside the %d-%d gate"
            % (len(text), MIN_CHARS, MAX_CHARS)
        )


def self_check(path):
    """Read the written file back and prove it is byte-identical."""
    with open(path, "rb") as fh:
        data = fh.read()
    expected = (LINE + "\n").encode("utf-8")
    if data != expected:
        raise ValueError("entry.txt bytes do not match the commit line")
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(
            "entry.txt sha256 %s does not match expected %s" % (digest, EXPECTED_SHA256)
        )
    text = data.decode("utf-8").rstrip("\n")
    validate(text)
    return digest


def main():
    validate(LINE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(LINE + "\n")
    digest = self_check(path)
    print("wrote %d chars to %s (sha256 %s)" % (len(LINE), path, digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
