#!/usr/bin/env python3
"""Zero-dependency uptime monitor: HTTP(S) and TCP checks with logging.

Usage:
    python3 uptime_monitor.py                 # check everything in targets.json once
    python3 uptime_monitor.py --watch 60      # repeat every 60 seconds
    python3 uptime_monitor.py --config my.json --log uptime.log
"""
import argparse
import json
import socket
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


def check_http(url: str, timeout: float, expect_status: int) -> tuple[bool, str, float]:
    start = time.monotonic()
    req = urllib.request.Request(url, headers={"User-Agent": "uptime-monitor/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            elapsed = (time.monotonic() - start) * 1000
            ok = resp.status == expect_status
            return ok, f"HTTP {resp.status}", elapsed
    except urllib.error.HTTPError as e:
        elapsed = (time.monotonic() - start) * 1000
        return e.code == expect_status, f"HTTP {e.code}", elapsed
    except Exception as e:  # DNS, TLS, timeout, connection refused...
        elapsed = (time.monotonic() - start) * 1000
        return False, f"{type(e).__name__}: {e}", elapsed


def check_tcp(host: str, port: int, timeout: float) -> tuple[bool, str, float]:
    start = time.monotonic()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            elapsed = (time.monotonic() - start) * 1000
            return True, f"TCP {host}:{port} open", elapsed
    except Exception as e:
        elapsed = (time.monotonic() - start) * 1000
        return False, f"{type(e).__name__}: {e}", elapsed


def run_once(targets: list[dict], log_path: Path | None) -> int:
    failures = 0
    lines = []
    for t in targets:
        name = t.get("name", t.get("url") or f"{t.get('host')}:{t.get('port')}")
        timeout = float(t.get("timeout", 5))
        if "url" in t:
            ok, detail, ms = check_http(t["url"], timeout, int(t.get("expect_status", 200)))
        else:
            ok, detail, ms = check_tcp(t["host"], int(t["port"]), timeout)
        status = "UP  " if ok else "DOWN"
        if not ok:
            failures += 1
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        line = f"{ts} [{status}] {name} - {detail} ({ms:.0f} ms)"
        print(line)
        lines.append(line)
    total = len(targets)
    print(f"Summary: {total - failures}/{total} up")
    if log_path:
        with log_path.open("a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    return failures


def main() -> int:
    ap = argparse.ArgumentParser(description="Zero-dependency uptime monitor")
    ap.add_argument("--config", default="targets.json", help="targets file (default: targets.json)")
    ap.add_argument("--log", default="uptime.log", help="log file, empty to disable")
    ap.add_argument("--watch", type=int, default=0, help="repeat every N seconds (0 = run once)")
    args = ap.parse_args()

    targets = json.loads(Path(args.config).read_text(encoding="utf-8"))["targets"]
    log_path = Path(args.log) if args.log else None

    if args.watch <= 0:
        return 1 if run_once(targets, log_path) else 0
    try:
        while True:
            run_once(targets, log_path)
            time.sleep(args.watch)
    except KeyboardInterrupt:
        print("\nStopped.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
