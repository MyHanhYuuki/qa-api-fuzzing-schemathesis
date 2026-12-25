#!/usr/bin/env python3
"""Toolshop stacks: python scripts/stack.py up [--version=with-bugs|sprint5|both] | seed [--version=…] | down [--version=…] | status

  up      one compose project per version (API pinned in sut/sources.json, nginx and MariaDB pinned in
          docker-compose.yml, port 127.0.0.1:<port> only), containers and anonymous volumes recreated, wait until
          healthy; then check every container digest and port, compare SHA-256 of GET /docs with the pinned spec, seed
  seed    php artisan migrate:fresh --seed --force, then cache:clear (the API caches GET answers; FG-11)
  down    compose down -v --remove-orphans, NC-2 proxy removed; images are kept
  status  containers, digests, ports, SHA-256 of GET /docs, NC-2 proxy left
Default version: both. Docker context: QA_DOCKER_CONTEXT (default "default").
Exit 0 done and checked; 1 a step failed or a check found a problem; 2 wrong input."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import env  # noqa: E402
import sources  # noqa: E402
import sut  # noqa: E402

ROOT = env.ROOT
COMMANDS = ("up", "seed", "down", "status")


def parse(argv):
    cmd = [a for a in argv if not a.startswith("--")]
    flags = [a for a in argv if a.startswith("--")]
    if len(cmd) != 1 or cmd[0] not in COMMANDS or any(not f.startswith("--version=") for f in flags) or len(flags) > 1:
        return None, None
    v = flags[0].split("=", 1)[1] if flags else "both"
    if v != "both" and v not in env.VERSIONS:
        return None, None
    return cmd[0], list(env.VERSIONS) if v == "both" else [v]


def checks(version, root):
    problems = sut.container_issues(version, root)
    try:
        entry = sources.spec_entry(version, root)
        have = sut.docs_sha(version, root)
        if have != entry["sha256"]:
            problems.append(f"{version}: GET /docs SHA-256 {have} khác bản ghim {entry['sha256']} (FG-07)")
    except (OSError, ValueError, sut.SutError, env.TargetError) as e:
        problems.append(f"{version}: GET /docs không đọc được ({e})")
    return problems


def main(argv=None, root=ROOT):
    cmd, versions = parse(sys.argv[1:] if argv is None else argv)
    if cmd is None:
        print("Dùng: python scripts/stack.py up|seed|down|status [--version=with-bugs|sprint5|both]")
        return 2
    problems = []
    for v in versions:
        try:
            if cmd == "up":
                print(f"[{v}] compose up ({env.project(v)}, {env.origin(v)}) …", flush=True)
                sut.up(v, root)
                problems += checks(v, root)
                print(f"[{v}] seed: {sut.seed(v, root)}")
            elif cmd == "seed":
                print(f"[{v}] seed: {sut.seed(v, root)}")
            elif cmd == "down":
                print(f"[{v}] down: {'xong' if sut.down(v, root) else 'lỗi'}")
            else:
                for c in sut.containers(v, root):
                    print(f"[{v}] {c.get('service')}: {c.get('health') or '-'} {', '.join(c.get('repo_digests') or [])} "
                          f"{c.get('ports') or ''}")
                problems += checks(v, root)
                left = sut.leftover_proxies(v)
                if left:
                    problems.append(f"{v}: proxy NC-2 còn chạy: {', '.join(left)}")
        except (sut.SutError, ValueError, OSError) as e:
            problems.append(f"{v}: {e}")
    for p in problems:
        print(f"❌ {p}")
    if cmd in ("up", "status") and not problems:
        print(f"✅ {', '.join(versions)}: digest, cổng 127.0.0.1, GET /docs khớp đặc tả ghim")
    return 1 if problems else 0


if __name__ == "__main__":
    env.utf8_console()
    sys.exit(main())
