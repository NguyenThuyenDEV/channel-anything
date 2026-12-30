#!/usr/bin/env python3
"""Ask every web address in this repository whether it still answers.

A sign-in page, a redirect or "too many requests" is normal for dashboards and counts as alive.
Only "not found", "gone" and a host that does not exist are failures. No account is used, so this
cannot tell whether a dashboard shows the right tab after signing in.
"""
import json
import re
import socket
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILL = {"CHANNEL_ID": "UC" + "x" * 22, "VIDEO_ID": "00000000000", "PAGE_ID": "100000", "CONTENT_ID": "100000"}
AGENT = {"User-Agent": "Mozilla/5.0 (compatible; link-check)"}


def collect():
    """{url: file it came from}"""
    found = {}
    for link in json.loads((ROOT / "skills/channel-dashboards/assets/dashboards.json").read_text(encoding="utf-8"))["links"]:
        url = link["url"]
        for name, value in FILL.items():
            url = url.replace("{" + name + "}", value)
        found.setdefault(url, "dashboards.json")
    for doc in ROOT.rglob("*.md"):
        if "evals" in doc.parts or "node_modules" in doc.parts:
            continue
        for url in re.findall(r"\]\((https?://[^)\s]+)\)", doc.read_text(encoding="utf-8")):
            found.setdefault(url.split("#")[0], doc.relative_to(ROOT).as_posix())
    return found


def verdict(status):
    """'ok', 'dead', or 'unsure' for an HTTP status or an exception."""
    if isinstance(status, int):
        return "ok" if status < 400 else "dead" if status in (404, 410) else "unsure"
    reason = getattr(status, "reason", status)
    return "dead" if isinstance(reason, socket.gaierror) else "unsure"


def ask(url, tries=3):
    status = None
    for n in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=15) as r:
                return r.status
        except urllib.error.HTTPError as e:
            status = e.code
        except (OSError, ValueError) as e:
            status = e
        if verdict(status) != "dead" and isinstance(status, int):
            return status
        time.sleep(2 * (n + 1))
    return status


def main():
    links = collect()
    with ThreadPoolExecutor(8) as pool:
        results = dict(zip(links, pool.map(ask, links)))
    count = {"ok": 0, "unsure": 0, "dead": 0}
    for url, status in results.items():
        v = verdict(status)
        count[v] += 1
        if v != "ok":
            print(f"{v:6} {status}  {url}  ({links[url]})")
    print(f"{count['ok']} answered, {count['unsure']} refused to say, {count['dead']} dead")
    return 1 if count["dead"] else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
