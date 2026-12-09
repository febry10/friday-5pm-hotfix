"""Friday 5 PM Hotfix — make.fun entry.

Writes one line — the git commit message for a Friday 5 PM production
hotfix — to ``/output/entry.txt`` (or ``$MAKEFUN_OUTPUT_DIR/entry.txt``
when set).

The line names the broken thing, the fix, and the hour, in the fewest
hard words a tired engineer can read at a glance:

    fix: revert the 5 PM Friday deploy that broke checkout

A conventional ``fix:`` prefix, no ticket noise, no exclamation, no
filler. The wit is the hour itself: the deploy went out at 5 PM on a
Friday, and checkout broke because of it.

Python standard library only, deterministic, no network access.
"""

import os
import sys

COMMIT_LINE = "fix: revert the 5 PM Friday deploy that broke checkout"


def main() -> int:
    # Validate the line before writing anything.
    if not COMMIT_LINE:
        print("error: commit line is empty", file=sys.stderr)
        return 1
    if "\n" in COMMIT_LINE or "\r" in COMMIT_LINE:
        print("error: commit line must be a single line", file=sys.stderr)
        return 1
    if not 1 <= len(COMMIT_LINE) <= 140:
        print(
            "error: commit line must be 1-140 characters, got %d"
            % len(COMMIT_LINE),
            file=sys.stderr,
        )
        return 1

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "entry.txt")

    with open(output_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(COMMIT_LINE + "\n")

    # Verify what was written: read it back and confirm it is
    # byte-identical to the commit line (plus the single trailing
    # newline), so a silent write failure or encoding surprise can
    # never ship a wrong entry.
    with open(output_path, "r", encoding="utf-8", newline="\n") as handle:
        written = handle.read()
    if written != COMMIT_LINE + "\n":
        print("error: entry.txt does not match the commit line", file=sys.stderr)
        return 1
    if not 1 <= len(written.rstrip("\n")) <= 140:
        print("error: verified entry length out of range", file=sys.stderr)
        return 1

    print("Wrote %d characters to %s" % (len(COMMIT_LINE), output_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
