#!/usr/bin/env python3
"""Two public signals for topic research. Reads feeds, posts nothing, needs no account.

  python trends.py searches --geo US                     Google's daily search trends for a country
  python trends.py searches --geo VN --match "ai,zalo"   only those that contain a word
  python trends.py outliers --channel UC... --channel UC...
        recent videos that beat the median of the same channel (YouTube public feeds)

Add --json for machine-readable output. Standard library only.
"""
import argparse
import json
import re
import statistics
import sys
import unicodedata
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

SEARCHES = "https://trends.google.com/trending/rss?geo={}"
FEED = "https://www.youtube.com/feeds/videos.xml?channel_id={}"
NS = {"a": "http://www.w3.org/2005/Atom", "m": "http://search.yahoo.com/mrss/", "yt": "http://www.youtube.com/xml/schemas/2015",
      "ht": "https://trends.google.com/trending/rss"}
MIN_AGE_H = 48


def get(url):
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            return r.read(3_000_000)
    except urllib.error.HTTPError as e:
        hint = {404: "nothing public there. Check the id; new or empty channels have no feed",
                400: "Google does not know this country code"}.get(e.code, "try again later")
        raise RuntimeError(f"{url}: HTTP {e.code}, {hint}") from None
    except (urllib.error.URLError, TimeoutError) as e:
        raise RuntimeError(f"{url}: {e}") from None


def tidy(text):
    """Titles come from strangers: one line, no control characters, limited length."""
    return " ".join("".join(c if unicodedata.category(c)[0] != "C" else " " for c in text or "").split())[:160]


def read_searches(xml, words=()):
    out = []
    for item in ET.fromstring(xml).iter("item"):
        news = [tidy(n.findtext("ht:news_item_title", "", NS)) for n in item.findall("ht:news_item", NS)]
        row = {"search": tidy(item.findtext("title")), "traffic": item.findtext("ht:approx_traffic", "", NS),
               "started": item.findtext("pubDate", ""), "news": news[:2]}
        text = " ".join([row["search"], *news]).lower()
        if not words or any(re.search(rf"(?<!\w){re.escape(w)}(?!\w)", text) for w in words):
            out.append(row)
    return out


def read_channel(xml, now):
    root = ET.fromstring(xml)
    videos = []
    for e in root.findall("a:entry", NS):
        stats = e.find("m:group/m:community/m:statistics", NS)
        if stats is None:
            continue
        published = datetime.fromisoformat(e.findtext("a:published", "", NS).replace("Z", "+00:00"))
        videos.append({"channel": tidy(root.findtext("a:title", "", NS)), "title": tidy(e.findtext("a:title", "", NS)),
                       "views": int(stats.get("views", 0)), "days": round((now - published).total_seconds() / 86400, 1),
                       "url": "https://www.youtube.com/watch?v=" + e.findtext("yt:videoId", "", NS)})
    return videos


def outliers(videos, times=3.0):
    """Videos at `times` the median of the OTHER videos of their channel. Needs 5 others."""
    out = []
    for v in videos:
        others = [x["views"] for x in videos if x is not v and x["days"] * 24 >= MIN_AGE_H]
        if len(others) < 5:
            continue
        usual = statistics.median(others)
        if usual and v["views"] / usual >= times:
            out.append({**v, "usual": round(usual), "times": round(v["views"] / usual, 1)})
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("searches", help="Google daily search trends")
    s.add_argument("--geo", required=True, help="two-letter country code, e.g. US, VN, GB")
    s.add_argument("--match", default="", help="comma-separated words to keep")
    o = sub.add_parser("outliers", help="videos that beat their channel's median")
    o.add_argument("--channel", action="append", required=True, help="YouTube channel id (UC...), repeatable")
    o.add_argument("--times", type=float, default=3.0, help="how many times the median (default 3)")
    for x in (s, o):
        x.add_argument("--json", action="store_true")
    a = p.parse_args(argv)

    if a.command == "searches":
        if not re.fullmatch(r"[A-Za-z]{2}", a.geo):
            p.error("--geo is a two-letter country code")
        rows = read_searches(get(SEARCHES.format(a.geo.upper())), [w.strip().lower() for w in a.match.split(",") if w.strip()])
        if a.json:
            print(json.dumps(rows, ensure_ascii=False, indent=2))
        else:
            for r in rows:
                print(f"{r['traffic']:>8}  {r['search']}" + (f"  ({r['news'][0]})" if r["news"] else ""))
            if a.match and not rows:
                print("Nothing matches. Run it without --match to see the whole list; a small niche is often missing from it.")
            print(f"\n{len(rows)} searches, {a.geo.upper()}. Rounded volumes from Google; most are sport and entertainment.")
        return 0

    for c in a.channel:
        if not re.fullmatch(r"UC[\w-]{22}", c):
            p.error(f"{c}: a channel id is 24 characters and starts with UC (on the channel page: About > Share > Copy channel ID)")
    now, found, notes = datetime.now(timezone.utc), [], []
    for c in dict.fromkeys(a.channel):
        try:
            videos = read_channel(get(FEED.format(c)), now)
        except (RuntimeError, ET.ParseError) as e:
            notes.append(f"could not read {c}: {e}")
            continue
        if len(videos) < 6:
            notes.append(f"{c}: only {len(videos)} recent videos, too few to compare")
        found += outliers(videos, a.times)
    found.sort(key=lambda v: -v["times"])
    if a.json:
        print(json.dumps({"outliers": found, "notes": notes}, ensure_ascii=False, indent=2))
    else:
        for v in found:
            print(f"{v['times']:>6}x  {v['views']:>10,} views (usual {v['usual']:,}), {v['days']:.0f} d  {v['channel']}: {v['title']}\n         {v['url']}")
        print(f"\n{len(found)} outlier(s) at {a.times:g}x or more, from up to 15 recent uploads per channel. The feed does not say which are Shorts.")
        for n in notes:
            print("note:", n)
    return 1 if len(notes) == len(set(a.channel)) and not found else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except RuntimeError as e:
        sys.exit(str(e))
