#!/usr/bin/env python3
"""Remove the HTML debug pages of the system under test from published cassettes: python tools/strip_debug_pages.py
[<file> ...] (default: every schemathesis-report/*/*/vcr-failures.yaml).

Toolshop runs in debug mode: a 500 answered as HTML is the Laravel error page, which embeds source code of the
application and framework paths. Toolshop is "all rights reserved", so a published cassette must not keep that body.
Each response body string that starts with "<!DOCTYPE html" is replaced by a one-line placeholder with its size; the
request, status code and headers stay, so scripts/repro.py (status only) still works. Lives outside scripts/ so the
code hash of the official run (scripts/lib/record.py CODE_PATHS) does not change. Exit 0; prints the count."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BODY = re.compile(r'^(\s+string: )"<!DOCTYPE html.*"$')


def strip(path):
    lines = Path(path).read_text(encoding="utf-8").split("\n")
    n = 0
    for i, line in enumerate(lines):
        m = BODY.match(line)
        if m:
            size = len(line) - len(m.group(1)) - 2
            lines[i] = f'{m.group(1)}"[HTML debug page of the system under test removed: {size} characters; holds its source code]"'
            n += 1
    if n:
        Path(path).write_bytes("\n".join(lines).encode("utf-8"))
    return n


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    files = argv or sorted(str(p) for p in ROOT.glob("schemathesis-report/*/*/vcr-failures.yaml"))
    total = 0
    for f in files:
        n = strip(f)
        total += n
        print(f"{Path(f).relative_to(ROOT).as_posix() if Path(f).is_absolute() else f}: {n} trang lỗi debug đã gỡ")
    print(f"strip_debug_pages: {total}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
