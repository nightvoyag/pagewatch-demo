#!/usr/bin/env python3
"""PageWatch - a tiny page-change monitor (demo of the monitoring service).

Monitors a list of URLs, keeps a fingerprint of each page, and reports
what changed since the last run. Stdlib only.
"""
import hashlib
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SNAPSHOT_FILE = Path(__file__).parent / "snapshot.json"
UA = {"User-Agent": "Mozilla/5.0 (compatible; PageWatch/1.0)"}


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", errors="replace")


def normalize(html: str) -> list[str]:
    """Extract meaningful text lines from HTML, in order."""
    html = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", html)
    text = re.sub(r"(?s)<[^>]+>", "\n", html)
    text = text.replace("\u00a0", " ")
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in text.splitlines()]
    lines = [ln for ln in lines if len(ln) >= 12]
    return lines


def fingerprint(lines: list[str]) -> str:
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()


def diff(old: list[str], new: list[str]) -> dict:
    old_set, new_set = set(old), set(new)
    return {
        "added": [l for l in new if l not in old_set][:15],
        "removed": [l for l in old if l not in new_set][:15],
    }


def main(urls: list[str]) -> int:
    snapshot = {}
    if SNAPSHOT_FILE.exists():
        snapshot = json.loads(SNAPSHOT_FILE.read_text(encoding="utf-8"))

    report = []
    for url in urls:
        entry = {"url": url, "time": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        try:
            html = fetch(url)
        except Exception as e:
            entry.update(ok=False, error=str(e))
            report.append(entry)
            continue
        lines = normalize(html)
        prev = snapshot.get(url, {}).get("lines", [])
        changed = not (prev and fingerprint(prev) == fingerprint(lines))
        entry.update(ok=True, chars=len(html), lines=len(lines), changed=changed,
                     diff=(diff(prev, lines) if changed and prev else None))
        snapshot[url] = {"lines": lines, "fp": fingerprint(lines)}
        report.append(entry)

    SNAPSHOT_FILE.write_text(json.dumps(snapshot), encoding="utf-8")

    # Markdown digest
    ts = datetime.now().strftime("%Y-%m-%d %H:%M UTC")
    out = [f"# PageWatch digest - {ts}", ""]
    for e in report:
        if not e.get("ok"):
            out.append(f"- [!] {e['url']}: fetch failed ({e.get('error', '?')})")
            continue
        flag = "CHANGED" if e["changed"] else "no change"
        out.append(f"- {e['url']} -> {flag} ({e['lines']} text lines)")
        if e.get("diff"):
            for a in e["diff"]["added"][:6]:
                out.append(f"    + {a[:110]}")
            for r in e["diff"]["removed"][:6]:
                out.append(f"    - {r[:110]}")
    digest = "\n".join(out)
    print(digest)
    Path(__file__).parent.joinpath("digest.md").write_text(digest, encoding="utf-8")
    return 0


if __name__ == "__main__":
    targets = sys.argv[1:] or [
        "https://news.ycombinator.com/",
        "https://www.python.org/news/",
        "https://blog.cloudflare.com/",
    ]
    sys.exit(main(targets))
