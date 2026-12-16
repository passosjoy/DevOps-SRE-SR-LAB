#!/usr/bin/env python3
"""
check_health.py - Verifica saúde de endpoints HTTP (automação operacional).

Uso:
  python scripts/check_health.py --url http://localhost:8080/health --url http://localhost:8080/ready
  python scripts/check_health.py --file urls.txt --timeout 3 --retries 2

Exit code:
  0 = todos saudáveis
  1 = alguma falha
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass


@dataclass
class CheckResult:
    url: str
    ok: bool
    status: int | None
    latency_ms: float | None
    error: str | None = None


def check_url(url: str, timeout: float) -> CheckResult:
    req = urllib.request.Request(url, method="GET", headers={"User-Agent": "sre-lab-healthcheck/1.0"})
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            latency_ms = (time.perf_counter() - start) * 1000
            body = resp.read(2048).decode("utf-8", errors="replace")
            ok = 200 <= resp.status < 300
            return CheckResult(url=url, ok=ok, status=resp.status, latency_ms=latency_ms, error=None if ok else body)
    except urllib.error.HTTPError as e:
        latency_ms = (time.perf_counter() - start) * 1000
        return CheckResult(url=url, ok=False, status=e.code, latency_ms=latency_ms, error=str(e))
    except Exception as e:  # noqa: BLE001 (script didático)
        latency_ms = (time.perf_counter() - start) * 1000
        return CheckResult(url=url, ok=False, status=None, latency_ms=latency_ms, error=str(e))


def check_with_retries(url: str, timeout: float, retries: int, backoff: float) -> CheckResult:
    last: CheckResult | None = None
    for attempt in range(retries + 1):
        last = check_url(url, timeout)
        if last.ok:
            return last
        if attempt < retries:
            time.sleep(backoff * (attempt + 1))
    assert last is not None
    return last


def load_urls(args: argparse.Namespace) -> list[str]:
    urls = list(args.url or [])
    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    urls.append(line)
    # dedupe preservando ordem
    seen = set()
    out = []
    for u in urls:
        if u not in seen:
            out.append(u)
            seen.add(u)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="HTTP health checker")
    parser.add_argument("--url", action="append", help="URL to check (can be repeated)")
    parser.add_argument("--file", help="File with URLs (one per line)")
    parser.add_argument("--timeout", type=float, default=5.0, help="Timeout in seconds")
    parser.add_argument("--retries", type=int, default=1, help="Retries on failure")
    parser.add_argument("--backoff", type=float, default=0.5, help="Backoff base seconds")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    urls = load_urls(args)
    if not urls:
        print("No URLs provided. Use --url or --file.", file=sys.stderr)
        return 2

    results = [check_with_retries(u, args.timeout, args.retries, args.backoff) for u in urls]
    all_ok = all(r.ok for r in results)

    if args.json:
        print(json.dumps({
            "ok": all_ok,
            "results": [r.__dict__ for r in results],
        }, indent=2, ensure_ascii=False))
    else:
        for r in results:
            status = r.status if r.status is not None else "-"
            latency = f"{r.latency_ms:.1f}ms" if r.latency_ms is not None else "-"
            mark = "OK" if r.ok else "FAIL"
            print(f"[{mark}] {r.url} status={status} latency={latency}")
            if r.error and not r.ok:
                print(f"       error={r.error}")

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
