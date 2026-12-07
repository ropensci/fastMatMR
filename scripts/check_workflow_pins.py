#!/usr/bin/env python3
"""Fail if any external GitHub Actions reference is not pinned to a 40-char SHA."""
import pathlib
import re
import sys

USES_RE = re.compile(r"^\s*-?\s*uses:\s*([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*)@([^\s#]+)")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")


def main() -> int:
    root = pathlib.Path(__file__).resolve().parent.parent / ".github"
    files = sorted(
        list((root / "workflows").glob("*.yml"))
        + list((root / "workflows").glob("*.yaml"))
        + list((root / "actions").glob("*/action.y*ml"))
    )
    bad = []
    for path in files:
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            m = USES_RE.match(line)
            if m and not SHA_RE.match(m.group(2)):
                bad.append(f"{path}:{lineno}: {m.group(1)}@{m.group(2)}")
    if bad:
        print("Unpinned workflow action references found:", file=sys.stderr)
        for item in bad:
            print(f"  {item}", file=sys.stderr)
        return 1
    print(f"All external workflow/action refs pinned to 40-char SHAs across {len(files)} files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
