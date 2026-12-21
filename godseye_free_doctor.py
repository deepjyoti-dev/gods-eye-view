#!/usr/bin/env python3
"""Doctor check for gods-eye-view free local-first overlay."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import urllib.request
from pathlib import Path


def check_url(url: str, timeout: float = 3.0) -> tuple[bool, str]:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return True, f"HTTP {resp.status}"
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ollama-url", default="http://127.0.0.1:11434")
    parser.add_argument("--cache-url", default="http://127.0.0.1:8787")
    parser.add_argument("--archive", type=Path, default=Path("gods-eye-view-main.zip"))
    args = parser.parse_args()

    checks = []
    for tool in ("node", "npm", "docker"):
        checks.append(("tool:" + tool, shutil.which(tool) is not None, shutil.which(tool) or "not on PATH"))

    ok_ollama, msg_ollama = check_url(f"{args.ollama_url.rstrip('/')}/api/tags")
    checks.append(("ollama_tags", ok_ollama, msg_ollama))

    ok_cache, msg_cache = check_url(f"{args.cache_url.rstrip('/')}/health")
    checks.append(("cache_proxy_health", ok_cache, msg_cache))

    if args.archive.exists():
        digest = hashlib.sha256(args.archive.read_bytes()).hexdigest()
        checks.append(("archive_sha256", True, f"{args.archive.name}: {digest}"))
    else:
        checks.append(("archive_sha256", False, f"missing {args.archive}"))

    report = {
        "ok": all(c[1] for c in checks),
        "checks": [{"name": n, "ok": ok, "detail": d} for n, ok, d in checks],
    }
    print(json.dumps(report, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
