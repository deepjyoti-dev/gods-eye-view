#!/usr/bin/env python3
"""Local-first SQLite WAL caching proxy with rate-limit guardrails for free OSINT/geo feeds."""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ALLOWED_HOSTS = {
    "api.open-notify.org",
    "celestrak.org",
    "overpass-api.de",
    "api.open-meteo.com",
    "opensky-network.org",
}


class CacheStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.execute("PRAGMA journal_mode=WAL;")
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS feed_cache (
                cache_key TEXT PRIMARY KEY,
                target_url TEXT NOT NULL,
                status_code INTEGER NOT NULL,
                content_type TEXT NOT NULL,
                body BLOB NOT NULL,
                expires_at REAL NOT NULL,
                updated_at REAL NOT NULL
            )
            """
        )
        self.conn.commit()

    def get(self, key: str) -> tuple[int, str, bytes] | None:
        now = time.time()
        row = self.conn.execute(
            "SELECT status_code, content_type, body, expires_at FROM feed_cache WHERE cache_key = ?",
            (key,),
        ).fetchone()
        if not row:
            return None
        status_code, content_type, body, expires_at = row
        if expires_at < now:
            return None
        return int(status_code), str(content_type), bytes(body)

    def put(self, key: str, url: str, status: int, ctype: str, body: bytes, ttl: int) -> None:
        now = time.time()
        self.conn.execute(
            """
            INSERT INTO feed_cache (cache_key, target_url, status_code, content_type, body, expires_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(cache_key) DO UPDATE SET
                status_code=excluded.status_code,
                content_type=excluded.content_type,
                body=excluded.body,
                expires_at=excluded.expires_at,
                updated_at=excluded.updated_at
            """,
            (key, url, status, ctype, body, now + ttl, now),
        )
        self.conn.commit()


def make_handler(store: CacheStore, default_ttl: int):
    class ProxyHandler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path == "/health":
                self._send_json(200, {"ok": True, "allowed_hosts": sorted(ALLOWED_HOSTS)})
                return
            if parsed.path != "/fetch":
                self._send_json(404, {"error": "use /fetch?url=...&ttl=120"})
                return

            qs = urllib.parse.parse_qs(parsed.query)
            target = (qs.get("url") or [""])[0]
            ttl = int((qs.get("ttl") or [str(default_ttl)])[0])
            target_parsed = urllib.parse.urlparse(target)
            host = (target_parsed.hostname or "").lower()

            if target_parsed.scheme not in {"http", "https"} or host not in ALLOWED_HOSTS:
                self._send_json(403, {"error": "host not in free allowlist", "host": host})
                return

            cache_key = hashlib.sha256(target.encode("utf-8")).hexdigest()
            cached = store.get(cache_key)
            if cached:
                status, ctype, body = cached
                self.send_response(status)
                self.send_header("Content-Type", ctype)
                self.send_header("X-Cache", "HIT")
                self.end_headers()
                self.wfile.write(body)
                return

            req = urllib.request.Request(
                target,
                headers={"User-Agent": "GodsEyeFreeCache/1.0 (+local-first)"},
            )
            try:
                with urllib.request.urlopen(req, timeout=12) as resp:
                    body = resp.read()
                    ctype = resp.headers.get("Content-Type", "application/json")
                    status = resp.status
                store.put(cache_key, target, status, ctype, body, ttl)
                self.send_response(status)
                self.send_header("Content-Type", ctype)
                self.send_header("X-Cache", "MISS")
                self.end_headers()
                self.wfile.write(body)
            except urllib.error.HTTPError as exc:
                self._send_json(exc.code, {"error": exc.reason, "url": target})
            except Exception as exc:
                self._send_json(502, {"error": str(exc), "url": target})

        def _send_json(self, code: int, payload: dict) -> None:
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def log_message(self, fmt: str, *args) -> None:
            return

    return ProxyHandler


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8787)
    parser.add_argument("--db", type=Path, default=Path("godseye_cache.db"))
    parser.add_argument("--ttl", type=int, default=120)
    args = parser.parse_args()

    store = CacheStore(args.db)
    server = ThreadingHTTPServer((args.host, args.port), make_handler(store, args.ttl))
    print(f"GodsEye free cache proxy listening on http://{args.host}:{args.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
