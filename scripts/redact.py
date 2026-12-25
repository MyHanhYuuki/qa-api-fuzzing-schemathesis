#!/usr/bin/env python3
"""Token redaction of a report folder: python scripts/redact.py <report-dir>

The debug error page of Toolshop (Laravel, HTTP 500 / 415) prints the request headers, Authorization: Bearer <JWT>
included, so the VCR cassette, the HAR file and the ndjson events of Schemathesis hold an admin token (FG-15). Every
text file under the folder (yaml, json, ndjson, xml, txt, har) is rewritten with each JWT replaced by [REDACTED-JWT];
run_tests.py calls this before check_fuzz and before anything is copied to schemathesis-report/.
Exit 0 no token left; 1 a token is left after redaction (or a file could not be rewritten); 2 wrong input."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import report  # noqa: E402

TEXT = (".yaml", ".yml", ".json", ".ndjson", ".xml", ".txt", ".har", ".log")


def redact_dir(folder):
    """(replaced, left) over every text file of the folder."""
    replaced = left = 0
    for p in sorted(Path(folder).rglob("*")):
        if not p.is_file() or p.suffix not in TEXT:
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        new, n = report.redact_text(text)
        if n:
            p.write_text(new, encoding="utf-8", newline="\n")
            replaced += n
        left += report.count_jwts(p.read_text(encoding="utf-8", errors="replace"))
    return replaced, left


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1 or not Path(argv[0]).is_dir():
        print("Dùng: python scripts/redact.py <thư mục báo cáo>")
        return 2
    replaced, left = redact_dir(argv[0])
    print(f"redact: đã che {replaced} token, còn {left}")
    return 1 if left else 0


if __name__ == "__main__":
    import env
    env.utf8_console()
    sys.exit(main())
