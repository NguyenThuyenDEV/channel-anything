#!/usr/bin/env python3
"""Print the dashboard links for a YouTube, Facebook or TikTok channel.

Nothing is opened or fetched. The script only fills placeholders in
assets/dashboards.json, so you (signed in) can click the result.

  python links.py                                   # whole map, placeholders kept
  python links.py --platform youtube --channel UCxxxxxxxxxxxxxxxxxxxxxx
  python links.py --platform youtube --video abcdefghijk --scope video
  python links.py --platform facebook --page 1234567890 --authuser 1
"""
import argparse
import json
import re
import sys
from pathlib import Path

MAP = Path(__file__).resolve().parent.parent / "assets" / "dashboards.json"
CHECKS = {
    "CHANNEL_ID": (r"UC[\w-]{22}", "a YouTube channel id is 24 characters and starts with UC"),
    "PAGE_ID": (r"\d{5,}", "a Facebook Page id is digits only"),
    "CONTENT_ID": (r"\d{5,}(_\d+)?", "a Facebook content id is digits"),
}


def build(platform=None, scope=None, ids=None, authuser=None):
    """Return the matching links with every known placeholder filled."""
    ids = {k: v for k, v in (ids or {}).items() if v}
    for name, value in ids.items():
        pattern, hint = CHECKS.get(name, (r"[\w-]{6,}", "unexpected characters in the id"))
        if not re.fullmatch(pattern, value):
            raise ValueError(f"{name}={value!r}: {hint}")
    out = []
    for link in json.loads(MAP.read_text(encoding="utf-8"))["links"]:
        if platform and link["platform"] != platform:
            continue
        if scope and link["scope"] != scope:
            continue
        url = link["url"]
        for name, value in ids.items():
            url = url.replace("{" + name + "}", value)
        if authuser is not None and link["platform"] == "youtube":
            url += ("&" if "?" in url else "?") + f"authuser={authuser}"
        out.append({**link, "url": url, "missing": re.findall(r"\{(\w+)\}", url)})
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--platform", choices=["youtube", "facebook", "tiktok"])
    p.add_argument("--scope", choices=["channel", "page", "account", "video"])
    p.add_argument("--channel", help="YouTube channel id")
    p.add_argument("--video", help="YouTube or TikTok video id")
    p.add_argument("--page", help="Facebook Page id (asset_id)")
    p.add_argument("--content", help="Facebook content id")
    p.add_argument("--authuser", type=int, help="Google account number when several are signed in (0, 1, 2...)")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    if a.video and a.platform not in ("youtube", "tiktok"):
        p.error("--video needs --platform youtube or tiktok")
    ids = {"CHANNEL_ID": a.channel, "VIDEO_ID": a.video, "PAGE_ID": a.page, "CONTENT_ID": a.content}
    try:
        links = build(a.platform, a.scope, ids, a.authuser)
    except ValueError as e:
        p.error(str(e))
    if a.json:
        print(json.dumps(links, indent=2, ensure_ascii=False))
        return 0
    last = None
    for l in links:
        if (l["platform"], l["scope"]) != last:
            last = (l["platform"], l["scope"])
            print(f"\n{l['platform'].upper()} / {l['scope']}")
        print(f"  {l['key']}: {l['question']}\n    {l['url']}")
        if l["missing"]:
            print(f"    fill in: {', '.join(l['missing'])}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
