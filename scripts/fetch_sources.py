#!/usr/bin/env python3
"""Downloads the pinned sources of sut/sources.json into sut/downloads/: python scripts/fetch_sources.py [--check]

  --check  download nothing: every file must be present with the pinned SHA-256 (stack.py and run_tests.py use it)
A file already present with the right SHA-256 is not downloaded again; retries and messages: lib/sources.py.
Exit 0 every file present and good; 1 a file is missing, mismatched or could not be downloaded; 2 wrong input."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import env  # noqa: E402
import sources  # noqa: E402


def main(argv=None, root=env.ROOT):
    argv = sys.argv[1:] if argv is None else argv
    if any(a != "--check" for a in argv):
        print("Dùng: python scripts/fetch_sources.py [--check]")
        return 2
    try:
        files, problems = sources.fetch(root, check="--check" in argv)
    except (OSError, ValueError) as e:
        print(f"❌ {e}")
        return 2
    for path, status in files:
        print(f"✅ {path} {status}")
    for p in problems:
        print(f"❌ {p}")
    print(f"fetch_sources: {len(files)} file đúng SHA-256, {len(problems)} lỗi")
    return 1 if problems else 0


if __name__ == "__main__":
    env.utf8_console()
    sys.exit(main())
