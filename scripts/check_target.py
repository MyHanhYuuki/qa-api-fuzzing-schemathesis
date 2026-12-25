#!/usr/bin/env python3
"""Target guard (C-47): python scripts/check_target.py <url> [<url> ...]

Exit 0 when every URL is in qa-targets.json, 1 when one is not, 2 on wrong input (no URL, or a list that is malformed
or names a host other than 127.0.0.1). The scripts, the property tests and repro.py call the same check
(lib/env.py assert_target) before every request; run this before any other tool (curl, a browser) touches a target.
Adapted from the database-sql starter of the kit (scripts/check_target.py): HTTP origins instead of PostgreSQL ones."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import env  # noqa: E402


def main(argv=None, root=env.ROOT):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print("Cần ít nhất một URL: python scripts/check_target.py http://127.0.0.1:8091")
        return 2
    try:
        origins = env.load_targets(root)
    except env.TargetError as e:
        print(f"❌ {e}")
        return 2
    bad = 0
    for url in argv:
        ok = env.allowed(url, root)
        bad += not ok
        print(f"{'✅ được phép' if ok else '❌ CHẶN'}  {url}")
    if bad:
        print(f"Được phép: {', '.join(origins)}")
    return 1 if bad else 0


if __name__ == "__main__":
    env.utf8_console()
    sys.exit(main())
