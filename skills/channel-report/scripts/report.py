#!/usr/bin/env python3
"""Turn analytics CSV files into a report you can act on.

  python report.py youtube.csv tiktok.csv --as-of 2026-12-29T21:00
  python report.py all.csv --html dashboard.html --out report.md
  python report.py all.csv --history history.csv        # compare with the last reading, then save this one
  python report.py export.csv --platform facebook --map "Plays=views" --map "Avg play=avg_view_s"

Standard library only. Reads local files, never the network.
"""
import argparse
import csv
import html
import re
import statistics
import sys
from datetime import datetime, timedelta
from pathlib import Path

MATURE_HOURS = 48   # younger videos are listed, never judged
MIN_VIEWS = 100     # below this, retention percentages are a handful of people
MIN_GROUP = 3       # fewer videos than this is an anecdote
MIN_CORR = 10       # fewer pairs than this and we do not print a correlation

FIELDS = {
    "platform": ["platform"],
    "id": ["content", "video id", "post id", "id"],
    "title": ["title", "video title", "description", "caption"],
    "published": ["published", "video publish time", "publish time", "post time", "date"],
    "age_days": ["age days", "age (days)", "age", "days"],
    "duration_s": ["duration", "duration (sec)", "length"],
    "views": ["views", "video views", "total views", "plays"],
    "watch_hours": ["watch time (hours)", "watch time"],
    "avg_view_s": ["average view duration", "avg view duration", "avg watch time", "average watch time", "average play time", "average seconds viewed"],
    "avg_viewed_pct": ["average percentage viewed (%)", "average percentage viewed", "average percent viewed", "avg percent viewed", "avg % viewed", "% viewed"],
    "stayed_pct": ["stayed to watch (%)", "stayed to watch", "viewed (vs. swiped away) (%)"],
    "views_3s": ["3-second views", "3-second video views"],
    "impressions": ["impressions"],
    "ctr_pct": ["impressions click-through rate (%)", "ctr", "ctr (%)"],
    "likes": ["likes", "total likes", "reactions"],
    "comments": ["comments", "comments added", "total comments"],
    "shares": ["shares", "total shares"],
    "saves": ["saves", "favorites"],
    "followers": ["subscribers", "new followers", "follows", "followers gained"],
    "search_pct": ["search %", "search (%)", "traffic source: search"],
    "topic": ["topic"],
    "format": ["format"],
}
NAMES = {"youtube": "YouTube", "tiktok": "TikTok", "facebook": "Facebook"}
TEXT = {"platform", "id", "title", "published", "topic", "format"}
SECONDS = {"duration_s", "avg_view_s"}
SIGNALS = {"avg_view_s": "average view duration", "avg_viewed_pct": "average percentage viewed",
           "stayed_pct": "stayed to watch", "search_pct": "share from search", "ctr_pct": "click-through rate"}
DATES = ["%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d", "%b %d, %Y", "%m/%d/%Y %H:%M"]


def number(text):
    """'1,865' -> 1865, '12.9K' -> 12900, '47.7%' -> 47.7, '' or '-' -> None."""
    t = (text or "").strip().replace("%", "").replace("\u00a0", "").replace(" ", "")
    m = re.fullmatch(r"(-?\d[\d,]*\.?\d*)([KMB]?)", t, re.I)
    if not m:
        return None
    return float(m[1].replace(",", "")) * {"": 1, "K": 1e3, "M": 1e6, "B": 1e9}[m[2].upper()]


def seconds(text):
    """'0:29' -> 29, '0:01:49' -> 109, '34' or '34s' -> 34."""
    t = (text or "").strip().rstrip("s")
    if ":" in t:
        try:
            parts = [float(x) for x in t.split(":")]
        except ValueError:
            return None
        return sum(v * 60 ** i for i, v in enumerate(reversed(parts)))
    return number(t)


def when(text):
    t = re.sub(r"(Z|[+-]\d\d:?\d\d)$", "", (text or "").strip()) if "T" in (text or "") else (text or "").strip()
    for f in DATES:
        try:
            return datetime.strptime(t, f)
        except ValueError:
            pass
    return None


def load(path, platform=None, mapping=None):
    """Read one CSV. Returns (rows, notes)."""
    mapping = {k.lower(): v for k, v in (mapping or {}).items()}
    notes = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        columns, unknown = {}, []
        for h in reader.fieldnames or []:
            key = h.strip().lower()
            plain = key.replace("_", " ")
            field = mapping.get(key) or next((k for k, names in FIELDS.items() if key == k or plain in names), None)
            if field and field not in columns.values():
                columns[h] = field
            else:
                unknown.append(h)
        raw = list(reader)
    name = Path(path).name
    if "views" not in columns.values():
        raise SystemExit(f"{name}: no views column. Found: {', '.join(unknown) or 'nothing'}. "
                         f'Name it with --map "Your header=views".')
    if unknown:
        notes.append(f"{name}: ignored columns {', '.join(unknown)}")
    rows, bad_dates = [], 0
    for r in raw:
        v = {}
        for h, field in columns.items():
            cell = r.get(h) or ""
            v[field] = cell.strip() if field in TEXT else seconds(cell) if field in SECONDS else number(cell)
        if "total" in ((v.get("id") or "").lower(), (v.get("title") or "").lower()):
            notes.append(f"{name}: removed the Total row")
            continue
        if v.get("views") is None:
            notes.append(f"{name}: skipped a row without views ({v.get('title') or v.get('id') or 'untitled'})")
            continue
        v["platform"] = (v.get("platform") or platform or "unknown").lower()
        v["title"] = v.get("title") or v.get("id") or "untitled"
        published = v.get("published")
        v["published"] = when(published)
        if published and v["published"] is None:
            bad_dates += 1
        if v.get("avg_viewed_pct") is None and v.get("avg_view_s") and v.get("duration_s"):
            v["avg_viewed_pct"] = round(100 * v["avg_view_s"] / v["duration_s"], 1)
        rows.append(v)
    if bad_dates:
        notes.append(f"{name}: could not read {bad_dates} date(s); those videos are treated as 'age unknown'")
    return rows, notes


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    out, i = [0.0] * len(xs), 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2
        i = j + 1
    return out


def spearman(xs, ys):
    """Rank correlation, or None when one side is constant."""
    a, b = ranks(xs), ranks(ys)
    ma, mb = statistics.mean(a), statistics.mean(b)
    d = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / d if d else None


def key(v):
    return f"{v['platform']}|{v.get('id') or v['title']}"


def compare(rows, history, as_of):
    """Add views gained and views per hour since the most recent earlier reading."""
    seen = {}
    for h in history:
        t = when(h.get("read_at"))
        if t and t < as_of and (h["key"] not in seen or t > seen[h["key"]][0]):
            seen[h["key"]] = (t, number(h["views"]) or 0)
    for v in rows:
        if key(v) in seen:
            t, before = seen[key(v)]
            v["gained"] = v["views"] - before
            v["per_hour"] = v["gained"] / ((as_of - t).total_seconds() / 3600)
            v["since"] = t


def trend(rows, history, as_of):
    """Views gained between consecutive readings: {platform: [(time, gained), ...]}."""
    readings = {}
    for h in history:
        t = when(h.get("read_at"))
        if t and t < as_of:
            readings.setdefault(t, {})[h["key"]] = number(h["views"]) or 0
    readings[as_of] = {key(v): v["views"] for v in rows}
    out, times = {}, sorted(readings)
    for before, after in zip(times, times[1:]):
        gained = {}
        for k, views in readings[after].items():
            platform = k.split("|", 1)[0]
            # a video missing from the earlier reading was published in between
            gained[platform] = gained.get(platform, 0) + views - readings[before].get(k, 0)
        for platform, g in gained.items():
            out.setdefault(platform, []).append((after, g))
    return out


def analyse(rows, as_of):
    result = {}
    for platform in sorted({v["platform"] for v in rows}):
        items = [v for v in rows if v["platform"] == platform]
        for v in items:
            v["age_h"] = ((as_of - v["published"]).total_seconds() / 3600 if v["published"]
                          else v["age_days"] * 24 if v.get("age_days") is not None else None)
        young = [v for v in items if v["age_h"] is not None and v["age_h"] < MATURE_HOURS]
        judged = [v for v in items if v not in young]
        # a video nobody was shown says nothing about its topic, so it stays out of medians and groups
        shown = [v for v in judged if v["views"] >= MIN_VIEWS]
        basis = shown if len(shown) >= MIN_GROUP else judged
        median = statistics.median(v["views"] for v in basis) if basis else None
        for v in judged:
            v["times"] = v["views"] / median if median else None
        judged.sort(key=lambda v: -v["views"])
        groups = {}
        for field in ("topic", "format"):
            found = {}
            for v in basis:
                if v.get(field):
                    found.setdefault(v[field], []).append(v["views"])
            groups[field] = sorted(((k, len(x), statistics.median(x), max(x)) for k, x in found.items()), key=lambda g: -g[2])
        signals = []
        for field, label in SIGNALS.items():
            pairs = [(v[field], v["views"]) for v in judged if v.get(field) is not None and v["views"] >= MIN_VIEWS]
            if len(pairs) >= MIN_CORR:
                rho = spearman(*zip(*pairs))
                if rho is not None:
                    signals.append((label, rho, len(pairs)))
        result[platform] = {
            "items": items, "basis": len(basis), "undated": sum(v["age_h"] is None for v in items), "young": sorted(young, key=lambda v: -v["views"]), "judged": judged, "median": median,
            "winners": [v for v in judged if v["times"] and v["times"] >= 2],
            "starved": [v for v in judged if v["views"] < MIN_VIEWS],
            "weak": [v for v in judged if v["views"] >= MIN_VIEWS and v["times"] is not None and v["times"] <= 0.5],
            "groups": groups, "signals": signals,
        }
    return result


def next_steps(p):
    out = []
    solid = [g for g in p["groups"]["topic"] + p["groups"]["format"] if g[1] >= MIN_GROUP]
    if solid and p["median"]:
        best = max(solid, key=lambda g: g[2])
        if best[2] >= 1.5 * p["median"]:
            out.append(f"Make another \"{best[0]}\": median {best[2]:,.0f} views over {best[1]} videos, against {p['median']:,.0f} for the channel.")
    lone = [v for v in p["winners"] if not any(v.get(f) and any(g[0] == v[f] and g[1] >= MIN_GROUP for g in p["groups"][f]) for f in ("topic", "format"))]
    if lone:
        v = lone[0]
        out.append(f"\"{v['title']}\" got {v['times']:.1f}x the median but nothing similar has been tried {MIN_GROUP} times. Repeat the idea twice before calling it a pattern.")
    if p["weak"]:
        v = p["weak"][-1]
        held = v.get("avg_viewed_pct")
        base = [x["avg_viewed_pct"] for x in p["judged"] if x.get("avg_viewed_pct") is not None]
        if held is not None and len(base) >= 5:
            usual = statistics.median(base)
            if held < usual:
                out.append(f"\"{v['title']}\" was shown but people watched {held:.0f}% of it, against your usual {usual:.0f}%. Look at the second where they leave before changing the topic.")
            else:
                out.append(f"\"{v['title']}\" held viewers as well as your other videos ({held:.0f}%, usual {usual:.0f}%) and still got few views. Do not blame the opening; test topic, title or posting gap.")
    top = p["judged"][0] if p["judged"] else None
    if not out or (not solid and not lone):
        if top and p["median"] and top["views"] >= MIN_VIEWS and top["times"] > 1:
            out.insert(0, f"\"{top['title']}\" leads with {top['views']:,.0f} views ({top['times']:.1f}x the median). That is one video, so make two more like it before calling it a pattern.")
    return out[:3]


def leave_alone(p):
    """What the numbers cannot say yet."""
    out = []
    if p["starved"]:
        out.append(f"{len(p['starved'])} video(s) stayed under {MIN_VIEWS} views. Too few people saw them to judge the content. Check the gap between posts and whether the video is restricted.")
    if p["young"]:
        wait = MATURE_HOURS - max(v["age_h"] for v in p["young"])
        out.append(f"{len(p['young'])} video(s) are under {MATURE_HOURS} hours old. The first can be judged in {max(1, round(wait))} hours.")
    if any(v.get("avg_viewed_pct") is not None and v.get("duration_s") is None for v in p["items"]):
        out.append("Some lengths are missing. Longer videos get a lower percentage viewed, so compare only similar lengths.")
    return out


def fmt(v, unit=""):
    return "-" if v is None else f"{v:,.0f}{unit}"


def clock(s):
    return "-" if s is None else f"{int(s // 60)}:{int(s % 60):02d}"


def video_table(rows):
    out = ["| Video | Age | Views | x median | Avg view | % viewed | Stayed |", "|---|---|---|---|---|---|---|"]
    for v in rows:
        age = "?" if v["age_h"] is None else f"{v['age_h']:.0f} h" if v["age_h"] < 72 else f"{v['age_h'] / 24:.0f} d"
        times = f"{v['times']:.1f}" if v.get("times") is not None else "-"
        title = v["title"].replace("|", "/")
        out.append(f"| {title} | {age} | {fmt(v['views'])} | {times} | {clock(v.get('avg_view_s'))} | {fmt(v.get('avg_viewed_pct'), '%')} | {fmt(v.get('stayed_pct'), '%')} |")
    return out


def to_markdown(result, as_of, notes):
    out = [f"# Channel report, read {as_of:%Y-%m-%d %H:%M}", "",
           f"Videos younger than {MATURE_HOURS} h are not judged. Groups under {MIN_GROUP} videos are anecdotes. "
           "Everything here is association, not cause.", ""]
    for name, p in result.items():
        line = f"{len(p['items'])} videos, {len(p['judged'])} old enough to judge."
        if p["median"] is not None:
            line += f" Median {fmt(p['median'])} views over the {p['basis']} " + (f"with at least {MIN_VIEWS} views." if p["basis"] < len(p["judged"]) else "judged.")
        if p["undated"]:
            line += f" **{p['undated']} have no date, so new ones may be judged too early.** Add a Published or Age (days) column."
        out += [f"## {NAMES.get(name, name)}", "", line, ""]
        steps = next_steps(p)
        if steps:
            out += ["**Candidates for next** (choose one or two)", ""] + [f"{i}. {s}" for i, s in enumerate(steps, 1)] + [""]
        if leave_alone(p):
            out += ["**No verdict yet**", ""] + [f"- {s}" for s in leave_alone(p)] + [""]
        moved = sorted((v for v in p["items"] if v.get("gained")), key=lambda v: -v["gained"])[:5]
        if moved:
            out += ["**Moving since the last reading**", ""]
            out += [f"- {v['title']}: +{v['gained']:,.0f} views since {v['since']:%m-%d %H:%M} ({v['per_hour']:,.1f}/hour)" for v in moved] + [""]
        if p["judged"]:
            shown = p["judged"] if len(p["judged"]) <= 10 else p["judged"][:5] + p["judged"][-5:]
            out += ["**Videos**" if len(p["judged"]) <= 10 else "**Top 5 and bottom 5**", ""] + video_table(shown) + [""]
        for field in ("topic", "format"):
            if p["groups"][field]:
                out += [f"**By {field}**", "", f"| {field.title()} | Videos | Median views | Best | |", "|---|---|---|---|---|"]
                out += [f"| {g} | {n} | {fmt(m)} | {fmt(b)} | {'anecdote' if n < MIN_GROUP else ''} |" for g, n, m, b in p["groups"][field]] + [""]
        if p["signals"]:
            out += ["**Moves together with views** (rank correlation, -1 to 1)", ""]
            for label, rho, n in p["signals"]:
                word = "no clear link" if abs(rho) < 0.3 else "weak link" if abs(rho) < 0.5 else "link"
                out.append(f"- {label}: {rho:+.2f} over {n} videos, {word}")
            out.append("")
        if p["young"]:
            out += ["**Too new to judge**", ""] + video_table(p["young"]) + [""]
    if notes:
        out += ["## Data notes", ""] + [f"- {n}" for n in dict.fromkeys(notes)] + [""]
    return "\n".join(out)


CSS = """
:root{--bg:#f6f4ef;--card:#fff;--ink:#1d1b18;--dim:#6b665e;--line:#e2ddd3;--bar:#2f6f5e;--low:#c9c2b4;--new:#d98e2b}
@media(prefers-color-scheme:dark){:root{--bg:#171614;--card:#22201d;--ink:#f2eee6;--dim:#a8a196;--line:#37332d;--bar:#6cc0a6;--low:#575147;--new:#e6a94f}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,"Segoe UI",sans-serif}
main{max-width:1080px;margin:0 auto;padding:32px 20px 64px}h1{font-size:26px;margin:0 0 4px}h2{font-size:20px;margin:40px 0 12px}
p.sub{color:var(--dim);margin:0}.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-bottom:12px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px}.tile b{display:block;font-size:26px;font-variant-numeric:tabular-nums}.tile span{color:var(--dim);font-size:13px}
ol{margin:8px 0 0;padding-left:20px}.card+.card{margin-top:12px}.tiles .card{margin:0}h3{font-size:14px;margin:0 0 10px;color:var(--dim);font-weight:600}
.row{display:grid;grid-template-columns:minmax(120px,280px) 1fr 76px;gap:12px;align-items:center;padding:5px 0}.row .t{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.track{height:14px;position:relative}.fill{height:100%;border-radius:3px;background:var(--bar);min-width:2px}.fill.low{background:var(--low)}.fill.new{background:var(--new)}
.cols{display:flex;gap:8px;align-items:flex-end}.cols div{flex:1;max-width:72px;text-align:center;font-size:12px;color:var(--dim);font-variant-numeric:tabular-nums}.cols i{display:block;background:var(--bar);border-radius:3px 3px 0 0;margin:4px 0}.cols b{color:var(--ink);font-weight:600}
.v{text-align:right;font-variant-numeric:tabular-nums}.key{color:var(--dim);font-size:13px;margin-top:10px}.key i{display:inline-block;width:10px;height:10px;border-radius:2px;margin:0 5px 0 12px}.key i:first-child{margin-left:0}
"""


def to_html(result, as_of, trends=None):
    e = html.escape
    out = [f"<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>Channel report {as_of:%Y-%m-%d}</title><style>{CSS}</style><main>",
           f"<h1>Channel report</h1><p class=sub>Read {as_of:%Y-%m-%d %H:%M}. Videos younger than {MATURE_HOURS} hours are shown, not judged.</p>"]
    for name, p in result.items():
        top = p["judged"][0] if p["judged"] else None
        points = (trends or {}).get(name, [])[-14:]
        tiles = [(fmt(p["median"]), "median views per video"), (fmt(top["views"]) if top else "-", "best video"),
                 (str(len(p["winners"])), "at 2x the median or more"), (str(len(p["starved"])), f"under {MIN_VIEWS} views")]
        if points:
            tiles.append((f"{points[-1][1]:+,.0f}", "views since last reading"))
        out.append(f"<h2>{e(NAMES.get(name, name))}</h2><div class=tiles>" + "".join(f"<div class='card tile'><b>{b}</b><span>{s}</span></div>" for b, s in tiles) + "</div>")
        steps = next_steps(p)
        if steps:
            out.append("<div class=card><h3>Candidates for next (choose one or two)</h3><ol>" + "".join(f"<li>{e(s)}</li>" for s in steps) + "</ol></div>")
        if leave_alone(p):
            out.append("<div class=card><h3>No verdict yet</h3><ol>" + "".join(f"<li>{e(s)}</li>" for s in leave_alone(p)) + "</ol></div>")
        if len(points) >= 2:
            high = max(g for _, g in points) or 1
            out.append("<div class=card><h3>Views gained between readings</h3><div class=cols>" + "".join(
                f"<div><b>{fmt(g)}</b><i style='height:{max(2, 90 * g / high):.0f}px'></i><span>{t:%m-%d}</span></div>" for t, g in points) + "</div></div>")
        shown = sorted(p["items"], key=lambda v: -v["views"])[:20]
        peak = max((v["views"] for v in shown), default=0) or 1
        out.append(f"<div class=card><h3>Views by video{' (top 20)' if len(p['items']) > 20 else ''}</h3>")
        for v in shown:
            kind = " new" if v in p["young"] else " low" if v["views"] < MIN_VIEWS else ""
            out.append(f"<div class=row><div class=t title=\"{e(v['title'], quote=True)}\">{e(v['title'])}</div><div class=track><div class='fill{kind}' style='width:{100 * v['views'] / peak:.1f}%'></div></div><div class=v>{fmt(v['views'])}</div></div>")
        out.append(f"<div class=key><i style='background:var(--bar)'></i>judged<i style='background:var(--low)'></i>under {MIN_VIEWS} views<i style='background:var(--new)'></i>under {MATURE_HOURS} h old</div></div>")
    return "".join(out) + "</main></html>"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv", nargs="+")
    p.add_argument("--platform", help="for files without a platform column")
    p.add_argument("--map", action="append", default=[], metavar="HEADER=FIELD", help=f"fields: {', '.join(FIELDS)}")
    p.add_argument("--as-of", help="when you read the numbers, e.g. 2026-12-29T21:00 (default: now)")
    p.add_argument("--history", help="CSV of earlier readings; created if missing, this reading is added")
    p.add_argument("--out", help="write Markdown here instead of the screen")
    p.add_argument("--html", help="also write a one-file dashboard")
    a = p.parse_args(argv)
    as_of = when(a.as_of) if a.as_of else datetime.now()
    if as_of is None:
        p.error("--as-of: use a date like 2026-12-29T21:00")
    mapping = {}
    for m in a.map:
        header, _, field = m.rpartition("=")
        if field not in FIELDS or not header:
            p.error(f"--map {m}: use HEADER=FIELD with one of {', '.join(FIELDS)}")
        mapping[header.strip()] = field
    rows, notes, unique = [], [], {}
    for path in a.csv:
        r, n = load(path, a.platform, mapping)
        rows += r
        notes += n
    for v in rows:
        if key(v) in unique:
            notes.append(f"duplicate kept once: {v['title']}")
        unique[key(v)] = v
    rows = list(unique.values())
    if not rows:
        raise SystemExit("No videos found in the file(s).")
    future = [v["title"] for v in rows if v["published"] and v["published"] > as_of + timedelta(minutes=5)]
    if future:
        notes.append(f"{len(future)} video(s) published after the reading time; check --as-of and the timezone")
    trends = {}
    if a.history:
        h = Path(a.history)
        past = list(csv.DictReader(h.read_text(encoding="utf-8").splitlines())) if h.exists() else []
        compare(rows, past, as_of)
        trends = trend(rows, past, as_of)
        with h.open("a", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            if not past:
                w.writerow(["read_at", "key", "views"])
            w.writerows([f"{as_of:%Y-%m-%dT%H:%M}", key(v), int(v["views"])] for v in rows)
    result = analyse(rows, as_of)
    text = to_markdown(result, as_of, notes)
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    else:
        print(text)
    if a.html:
        Path(a.html).write_text(to_html(result, as_of, trends), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
