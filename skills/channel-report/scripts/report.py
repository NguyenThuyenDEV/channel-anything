#!/usr/bin/env python3
"""Turn analytics CSV files into a report you can act on.

  python report.py youtube.csv tiktok.csv --as-of 2026-12-29T21:00
  python report.py all.csv --html dashboard.html --out report.md
  python report.py all.csv --history history.csv        # compare with the last reading, then save this one
  python report.py export.csv --platform facebook --map "Plays=views" --map "Avg play=avg_view_s"

Comma, semicolon and tab files work, and so do 1,865 / 1.865 / 1 865 and English or Vietnamese headers.
Standard library only. Reads local files, never the network.
"""
import argparse
import csv
import html
import io
import re
import statistics
import sys
import unicodedata
from datetime import datetime, timedelta
from pathlib import Path

MATURE_HOURS = 48   # younger videos are listed, never judged
MIN_VIEWS = 100     # below this, retention percentages are a handful of people
MIN_GROUP = 3       # fewer videos than this is an anecdote
MIN_CORR = 10       # fewer pairs than this and we do not print a correlation
CHANGE_SPAN = 5     # how many of the newest videos are compared with the ones before them

# Headers are compared without case, accents and unit suffixes such as "(%)"; see tidy_header().
# The Vietnamese names use the wording of YouTube's Vietnamese Help pages and common dashboard labels.
FIELDS = {
    "platform": ["platform", "nen tang"],
    "id": ["content", "video id", "post id", "id", "noi dung", "id video", "ma video", "video link", "permalink"],
    "title": ["title", "video title", "caption", "description", "tieu de", "tieu de video", "chu thich", "video", "ten video"],
    "published": ["published", "video publish time", "publish time", "post time", "date",
                  "thoi gian xuat ban video", "thoi gian xuat ban", "thoi gian dang", "ngay dang", "ngay xuat ban"],
    "age_days": ["age", "days", "tuoi", "so ngay"],
    "duration_s": ["duration", "length", "thoi luong", "do dai", "dai"],
    "views": ["views", "video views", "total views", "plays", "so luot xem", "luot xem", "xem"],
    "watch_hours": ["watch time", "thoi gian xem", "gio xem"],
    "avg_view_s": ["average view duration", "avg view duration", "avg watch time", "average watch time", "average play time", "average seconds viewed",
                   "thoi luong xem trung binh", "thoi gian xem trung binh", "xem trung binh", "xem tb", "tb xem"],
    "avg_viewed_pct": ["average percentage viewed", "average percent viewed", "avg percent viewed", "avg % viewed", "% viewed",
                       "ty le phan tram da xem trung binh", "phan tram da xem trung binh", "ty le phan tram xem trung binh", "da xem trung binh", "phan tram xem tb", "pct xem tb", "pct tb"],
    "stayed_pct": ["stayed to watch", "viewed (vs. swiped away)", "o lai xem", "da o lai xem"],
    "views_3s": ["3-second views", "3-second video views"],
    "impressions": ["impressions", "so luot hien thi", "luot hien thi", "hien thi"],
    "ctr_pct": ["impressions click-through rate", "ctr", "ty le nhap cua so luot hien thi"],
    "likes": ["likes", "total likes", "reactions", "luot thich", "so luot thich", "thich"],
    "comments": ["comments", "comments added", "total comments", "binh luan", "so binh luan"],
    "shares": ["shares", "total shares", "luot chia se", "so luot chia se", "chia se"],
    "saves": ["saves", "favorites", "luot luu", "so luot luu", "luu"],
    "followers": ["subscribers", "new followers", "follows", "followers gained", "so nguoi dang ky", "nguoi dang ky", "nguoi theo doi moi", "theo doi moi", "sub moi"],
    "search_pct": ["search %", "search", "traffic source: search"],
    "topic": ["topic", "chu de"],
    "format": ["format", "dinh dang"],
}
NAMES = {"youtube": "YouTube", "tiktok": "TikTok", "facebook": "Facebook"}
TEXT = {"platform", "id", "title", "published", "topic", "format"}
SECONDS = {"duration_s", "avg_view_s"}
COUNTS = {"views", "views_3s", "impressions", "likes", "comments", "shares", "saves", "followers"}  # whole numbers
TOTALS = {"total", "tong", "tong cong", "tong so"}
UNITS = {"": 1, "K": 1e3, "N": 1e3, "M": 1e6, "TR": 1e6, "B": 1e9}  # 12.9K, or 12,9 N and 1,2 Tr in Vietnamese
SIGNALS = {"avg_view_s": "average view duration", "avg_viewed_pct": "average percentage viewed",
           "stayed_pct": "stayed to watch", "search_pct": "share from search", "ctr_pct": "click-through rate"}
DATES = ["%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d", "%Y/%m/%d %H:%M", "%Y/%m/%d",
         "%b %d, %Y", "%B %d, %Y", "%d %b %Y", "%d %B %Y"]
CLOCKS = ["", " %H:%M", " %H:%M:%S", " %I:%M %p"]
MONTH_FIRST = ["%m/%d/%Y" + c for c in CLOCKS]
DAY_FIRST = ["%d/%m/%Y" + c for c in CLOCKS]


def plain(text):
    """Lower case, no accents, single spaces: 'Số lượt xem' -> 'so luot xem'."""
    t = unicodedata.normalize("NFD", (text or "").lower().replace("\u0111", "d"))
    return " ".join("".join(c for c in t if unicodedata.category(c) != "Mn").split())


def tidy_header(text):
    """'Watch time (hours)' -> 'watch time', 'avg_view_s' -> 'avg view'. Minutes stay visible, because we would read them as hours."""
    return re.sub(r"\s*\((%|hours|gio|sec|seconds|giay|days|ngay)\)$|\s(s|pct)$", "", plain((text or "").replace("_", " ")))


def number(text, count=False):
    """'1,865' -> 1865, '12.9K' and '12,9 N' -> 12900, '47.7%' and '47,7%' -> 47.7, '' or '-' -> None.

    One dot followed by three digits is a decimal ('1.865' -> 1.865) unless count=True:
    nobody has 1.865 views, so there it is 1865.
    """
    t = re.sub(r"[%\s\u00a0\u202f]", "", text or "")
    m = re.fullmatch(r"(-?)(\d[\d.,]*)([A-Za-z]{0,2})", t)
    if not m or m[3].upper() not in UNITS:
        return None
    digits, unit = m[2], m[3].upper()
    dot, comma = digits.rfind("."), digits.rfind(",")
    if dot >= 0 and comma >= 0:      # both: the last one is the decimal mark
        digits = digits.replace("," if dot > comma else ".", "").replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(,\d{3})+", digits):
        digits = digits.replace(",", "")
    elif re.fullmatch(r"\d{1,3}(\.\d{3})+", digits) and (digits.count(".") > 1 or (count and not unit)):
        digits = digits.replace(".", "")
    else:
        digits = digits.replace(",", ".")
    try:
        return round(float(m[1] + digits) * UNITS[unit], 6)
    except ValueError:
        return None


def seconds(text):
    """'0:29' -> 29, '0:01:49' -> 109, '34' or '34s' -> 34, '1m 5s' or '1 phút 5 giây' -> 65."""
    t = plain(text)
    if ":" in t:
        try:
            parts = [float(x.replace(",", ".")) for x in t.split(":")]
        except ValueError:
            return None
        return sum(v * 60 ** i for i, v in enumerate(reversed(parts)))
    m = re.fullmatch(r"(?:(\d+)\s*(?:h|gio)\s*)?(?:(\d+)\s*(?:m|min|phut)\s*)?(?:([\d.,]+)\s*(?:s|sec|giay))?", t)
    if m and any(m.groups()):
        return int(m[1] or 0) * 3600 + int(m[2] or 0) * 60 + (number(m[3]) or 0)
    return number(t)


def when(text, day_first=False, as_of=None):
    """A date in one of the common spellings, or None. Without a year ('28/11 19:30') it is the last such day before as_of."""
    t = " ".join((text or "").split())
    m = re.fullmatch(r"(\d{1,2})[/-](\d{1,2})( \d{1,2}:\d\d)?", t)
    if m and as_of:
        for year in (as_of.year, as_of.year - 1):
            found = when(f"{m[1]}/{m[2]}/{year}{m[3] or ''}", day_first)
            if found and found <= as_of + timedelta(days=1):
                return found
        return None
    if "T" in t:
        t = re.sub(r"(\.\d+)?(Z|[+-]\d\d:?\d\d)?$", "", t)
    t = re.sub(r"^(\d{1,2})[.-](\d{1,2})[.-](\d{4})", r"\1/\2/\3", t)
    m = re.match(r"(\d{1,2}) (?:thg|thang) (\d{1,2}),? (\d{4})(.*)", plain(t))   # 29 thg 12, 2026
    if m:
        t, day_first = f"{m[1]}/{m[2]}/{m[3]}{m[4].replace(',', '')}", True
    for f in DATES + (DAY_FIRST if day_first else MONTH_FIRST):
        try:
            return datetime.strptime(t, f)
        except ValueError:
            pass
    return None


def read_text(path):
    """Decode a CSV the way spreadsheets and dashboards write them. Returns (text, note or None)."""
    name = Path(path).name
    try:
        data = Path(path).read_bytes()
    except OSError as e:
        raise SystemExit(f"{name}: cannot open it ({e.strerror}). Check the path.") from None
    if data[:2] == b"PK":
        raise SystemExit(f"{name}: this is a zip or Excel file, not a CSV. Unzip it (YouTube: use 'Table data.csv') or save the sheet as 'CSV UTF-8'.")
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16", "replace"), None
    try:
        return data.decode("utf-8-sig"), None
    except UnicodeDecodeError:
        return data.decode("cp1252", "replace"), f"{name}: not saved as UTF-8, so accented letters may look wrong. In Excel choose 'CSV UTF-8'."


def table(text):
    """Split CSV text into (headers, rows as lists). Finds out whether it uses , ; or tab."""
    lines = text.lstrip("\r\n").splitlines(keepends=True)
    mark = None
    if lines and re.fullmatch(r"sep=.", lines[0].strip(), re.I):
        mark = lines.pop(0).strip()[-1]
    if not mark:
        first = re.sub(r'"[^"]*"', "", lines[0]) if lines else ""
        mark = max(",;\t", key=first.count)
    grid = [r for r in csv.reader(io.StringIO("".join(lines), newline=""), delimiter=mark) if any(c.strip() for c in r)]
    return ([h.strip() for h in grid[0]], grid[1:]) if grid else ([], [])


def match_columns(headers, mapping):
    """{column index: field}. A --map wins, then the order of names in FIELDS, not the order in the file."""
    known = [tidy_header(h) for h in headers]
    columns = {}
    for i, h in enumerate(known):
        if h in mapping and mapping[h] not in columns.values():
            columns[i] = mapping[h]
    for field, names in FIELDS.items():
        if field in columns.values():
            continue
        for name in [tidy_header(field), *names]:
            if name in known and known.index(name) not in columns:
                columns[known.index(name)] = field
                break
    return columns


def is_day_first(cells, headers):
    """Decide 05/12/2026 once per file. Returns (day_first, sure)."""
    pairs = [(int(m[1]), int(m[2])) for c in cells for m in [re.match(r"\s*(\d{1,2})[/.-](\d{1,2})(?:[/.-]\d{4}|\s|$)", c)] if m]
    if any(a > 12 for a, _ in pairs):
        return True, True
    if not pairs or any(b > 12 for _, b in pairs):
        return False, True
    if any(re.search("[\u0111\u01a1\u01b0\u1ea0-\u1ef9]", h.lower()) for h in headers):   # letters only Vietnamese uses
        return True, True
    return False, all(a == b for a, b in pairs)


def load(path, platform=None, mapping=None, day_first=None, as_of=None):
    """Read one CSV. as_of is needed only for dates without a year. Returns (rows, notes)."""
    mapping = {tidy_header(k): v for k, v in (mapping or {}).items()}
    name = Path(path).name
    text, note = read_text(path)
    notes = [note] if note else []
    headers, raw = table(text)
    if not headers:
        raise SystemExit(f"{name}: the file is empty.")
    columns = match_columns(headers, mapping)
    if "views" not in columns.values():
        raise SystemExit(f"{name}: no views column. Its columns are: {', '.join(headers)}. "
                         f'If one of them holds views, add --map "Your header=views".')
    unknown = [h for i, h in enumerate(headers) if i not in columns and h]
    if unknown:
        notes.append(f"{name}: ignored columns {', '.join(unknown)}")
    if day_first is None:
        at = next((i for i, f in columns.items() if f == "published"), None)
        day_first, sure = is_day_first([r[at] for r in raw if at is not None and at < len(r)], headers)
        if not sure:
            notes.append(f"{name}: dates such as 05/12/2026 can mean two days; read as month/day. If they are day/month, add --day-first")
    rows, bad_dates, total = [], 0, None
    for number_of_row, r in enumerate(raw, 1):
        v = {}
        for i, field in columns.items():
            cell = r[i].strip() if i < len(r) else ""
            v[field] = cell if field in TEXT else seconds(cell) if field in SECONDS else number(cell, field in COUNTS)
            if field == "views":
                shown = cell
        if plain(v.get("id") or v.get("title")) in TOTALS:
            notes.append(f"{name}: removed the Total row")
            total = v.get("views")
            continue
        label = v.get("title") or v.get("id") or f"row {number_of_row}"   # never one shared name: equal names are merged
        if v.get("views") is None:
            notes.append(f"{name}: skipped a row without views ({label})" if not shown else f"{name}: skipped {label}, cannot read '{shown}' as views")
            continue
        if v["views"] != int(v["views"]):
            notes.append(f"{name}: skipped {label}, '{shown}' is not a whole number of views. A spreadsheet may have changed it; export again")
            continue
        v["platform"] = (v.get("platform") or platform or "unknown").lower()
        v["title"] = label
        published = v.get("published")
        v["published"] = when(published, day_first, as_of)
        v["day_only"] = bool(v["published"]) and ":" not in published   # counted from midnight, so up to 24 h younger than it looks
        if published and v["published"] is None:
            bad_dates += 1
        if v.get("avg_viewed_pct") is None and v.get("avg_view_s") and v.get("duration_s"):
            v["avg_viewed_pct"] = round(100 * v["avg_view_s"] / v["duration_s"], 1)
        rows.append(v)
    listed = sum(v["views"] for v in rows)
    if total and rows and total > listed * 1.02:
        notes.append(f"{name}: the Total row says {total:,.0f} views and the videos listed add up to {listed:,.0f}. The other {total - listed:,.0f} came from videos that are not in this file, "
                     "so a rise or fall of the whole channel cannot be explained from it alone")
    if not {"title", "id"} & set(columns.values()):
        notes.append(f"{name}: no title or id column, so videos are named by row. Add --map \"Your header=title\"")
    if any(v["platform"] == "unknown" for v in rows):
        notes.append(f"{name}: no platform given; add --platform youtube, tiktok or facebook")
    if bad_dates:
        notes.append(f"{name}: could not read {bad_dates} date(s); those videos are treated as 'age unknown'")
    return rows, notes


def read_history(path):
    """Earlier readings, also after a spreadsheet saved the file with other separators."""
    headers, raw = table(read_text(path)[0])
    if headers and not {"read_at", "key", "views"} <= set(headers):
        raise SystemExit(f"{path.name}: not a history file (needs read_at, key, views). Nothing was changed.")
    return [dict(zip(headers, r)) for r in raw if len(r) >= len(headers)]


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


def separate_same_titles(rows):
    """Without ids, two videos can share a title. Their dates keep them apart."""
    dates = {}
    for v in rows:
        if not v.get("id"):
            dates.setdefault(key(v), set()).add(v["published"])
    for v in rows:
        if not v.get("id") and len(dates[key(v)]) > 1 and v["published"]:
            v["id"] = f"{v['title']} ({v['published']:%Y-%m-%d %H:%M})"


def compare(rows, history, as_of):
    """Add views gained and views per hour since the most recent earlier reading."""
    seen = {}
    for h in history:
        t = when(h.get("read_at"))
        if t and t < as_of and (h["key"] not in seen or t > seen[h["key"]][0]):
            seen[h["key"]] = (t, number(h["views"], count=True) or 0)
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
            readings.setdefault(t, {})[h["key"]] = number(h["views"], count=True) or 0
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


def recent_change(judged):
    """Newest videos against the ones just before them, or None with too few dated videos."""
    dated = sorted((v for v in judged if v["age_h"] is not None), key=lambda v: v["age_h"])
    n = min(CHANGE_SPAN, len(dated) // 2)
    if n < MIN_GROUP:
        return None
    new, old = dated[:n], dated[n:2 * n]
    before = statistics.median(v["views"] for v in old)
    if not before:
        return None
    out = {"n": n, "new": statistics.median(v["views"] for v in new), "old": before, "held": None, "topics": []}
    out["ratio"] = out["new"] / before
    held = [[v["avg_viewed_pct"] for v in part if v.get("avg_viewed_pct") is not None and v["views"] >= MIN_VIEWS] for part in (new, old)]
    if min(map(len, held)) >= MIN_GROUP:
        out["held"] = [statistics.median(h) for h in held]
    for t in sorted({v["topic"] for v in new + old if v.get("topic")}):
        a, b = (sum(v.get("topic") == t for v in part) for part in (new, old))
        if abs(a - b) >= 2:
            out["topics"].append((t, a, b))
    return out


def change_lines(p):
    c = p["change"]
    if not c:
        return []
    word = "down" if c["ratio"] <= 0.67 else "up" if c["ratio"] >= 1.5 else "within the usual swing"
    out = [f"Newest {c['n']} judged videos: median {c['new']:,.0f} views. The {c['n']} before them: {c['old']:,.0f} ({c['ratio']:.1f}x, {word}). "
           + ("Older videos have had longer to collect views, which explains a small drop but rarely one this large." if word == "down" else "Older videos have had longer to collect views, so a small drop is normal.")]
    if c["held"]:
        new, old = c["held"]
        out.append(f"Percentage viewed: {new:.0f}% now, {old:.0f}% before."
                   + (" People watch about as much as before, so holding them does not explain the drop." if word == "down" and new >= old - 5 else ""))
    out += [f"Topic mix changed: \"{t}\" is {a} of the newest {c['n']}, and was {b} of the {c['n']} before." for t, a, b in c["topics"]]
    return out


def analyse(rows, as_of):
    result = {}
    for platform in sorted({v["platform"] for v in rows}):
        items = [v for v in rows if v["platform"] == platform]
        for v in items:
            v["age_h"] = ((as_of - v["published"]).total_seconds() / 3600 if v["published"]
                          else v["age_days"] * 24 if v.get("age_days") is not None else None)
            v["sure_h"] = v["age_h"] - 24 if v.get("day_only") and v["age_h"] is not None else v["age_h"]
        young = [v for v in items if v["sure_h"] is not None and v["sure_h"] < MATURE_HOURS]
        judged = [v for v in items if v not in young]
        # a video nobody was shown says nothing about its topic, so it stays out of medians and groups
        shown = [v for v in judged if v["views"] >= MIN_VIEWS]
        basis = shown if len(shown) >= MIN_GROUP else judged
        median = statistics.median(v["views"] for v in basis) if basis else None
        for v in judged:
            v["times"] = v["views"] / median if median else None
        judged.sort(key=lambda v: -v["views"])
        thin = len(shown) < MIN_GROUP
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
            "thin": thin, "shown": len(shown), "change": recent_change(judged),
            "winners": [] if thin else [v for v in judged if v["times"] and v["times"] >= 2],
            "starved": [v for v in judged if v["views"] < MIN_VIEWS],
            "weak": [v for v in judged if v["views"] >= MIN_VIEWS and v["times"] is not None and v["times"] <= 0.5],
            "groups": groups, "signals": signals,
        }
    return result


def next_steps(p):
    out = []
    if p["thin"]:   # leave_alone() says why
        return out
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
    if p["thin"]:
        out.append(f"Only {p['shown']} video(s) are old enough and have {MIN_VIEWS} views or more. That is too few to recommend anything: treat the next videos as tests and read again at {MIN_GROUP} or more.")
    if p["starved"]:
        out.append(f"{len(p['starved'])} video(s) stayed under {MIN_VIEWS} views. Too few people saw them to judge the content. Check the gap between posts and whether the video is restricted.")
    if p["young"]:
        wait = MATURE_HOURS - max(v["sure_h"] for v in p["young"])
        out.append(f"{len(p['young'])} video(s) are under {MATURE_HOURS} hours old. The first can be judged in {max(1, round(wait))} hours.")
    if any(v.get("avg_viewed_pct") is not None and v.get("duration_s") is None for v in p["items"]):
        out.append("Some lengths are missing. Longer videos get a lower percentage viewed, so compare only similar lengths.")
    return out


def fmt(v, unit=""):
    return "-" if v is None else f"{v:,.0f}{unit}"


def clock(s):
    return "-" if s is None else f"{int(s // 60)}:{int(s % 60):02d}"


def video_table(rows):
    ctr = any(v.get("ctr_pct") is not None for v in rows)
    out = ["| Video | Age | Views | x median | Avg view | % viewed | Stayed |" + (" CTR |" if ctr else ""), "|---|---|---|---|---|---|---|" + ("---|" if ctr else "")]
    for v in rows:
        age = "?" if v["age_h"] is None else f"{v['age_h']:.0f} h" if v["age_h"] < 72 else f"{v['age_h'] / 24:.0f} d"
        times = f"{v['times']:.1f}" if v.get("times") is not None else "-"
        title = v["title"].replace("|", "/")
        out.append(f"| {title} | {age} | {fmt(v['views'])} | {times} | {clock(v.get('avg_view_s'))} | {fmt(v.get('avg_viewed_pct'), '%')} | {fmt(v.get('stayed_pct'), '%')} |" + (f" {'-' if v.get('ctr_pct') is None else format(v['ctr_pct'], '.1f') + '%'} |" if ctr else ""))
    return out


def to_markdown(result, as_of, notes):
    out = [f"# Channel report, read {as_of:%Y-%m-%d %H:%M}", "",
           f"Videos younger than {MATURE_HOURS} h are not judged. Groups under {MIN_GROUP} videos are anecdotes. "
           "Everything here is association, not cause.", ""]
    for name, p in result.items():
        line = f"{len(p['items'])} video{'s' if len(p['items']) != 1 else ''}, {len(p['judged'])} old enough to judge."
        if p["median"] is not None:
            line += f" Median {fmt(p['median'])} views over the {p['basis']} " + (f"with at least {MIN_VIEWS} views." if p["basis"] < len(p["judged"]) else "judged.")
        if p["undated"]:
            line += f" **{p['undated']} with no date, so new ones may be judged too early.** Add a Published or Age (days) column."
        out += [f"## {NAMES.get(name, name)}", "", line, ""]
        steps = next_steps(p)
        if steps:
            out += ["**Candidates for next** (choose one or two)", ""] + [f"{i}. {s}" for i, s in enumerate(steps, 1)] + [""]
        if leave_alone(p):
            out += ["**No verdict yet**", ""] + [f"- {s}" for s in leave_alone(p)] + [""]
        if change_lines(p):
            out += ["**Newest against the ones before**", ""] + [f"- {s}" for s in change_lines(p)] + [""]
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
        if change_lines(p):
            out.append("<div class=card><h3>Newest against the ones before</h3><ol>" + "".join(f"<li>{e(s)}</li>" for s in change_lines(p)) + "</ol></div>")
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
    p.add_argument("--day-first", action="store_true", default=None, help="read 05/12/2026 as 5 December")
    p.add_argument("--as-of", help="when you read the numbers, e.g. 2026-12-29T21:00 (default: now)")
    p.add_argument("--history", help="CSV of earlier readings; created if missing, this reading is added")
    p.add_argument("--out", help="write Markdown here instead of the screen (- is the screen)")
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
    if a.platform and a.platform.lower() not in NAMES:
        notes.append(f"platform '{a.platform}' is not one of {', '.join(NAMES)}; kept as you typed it")
    for path in a.csv:
        r, n = load(path, a.platform, mapping, a.day_first, as_of)
        rows += r
        notes += n
    separate_same_titles(rows)
    for v in rows:
        if key(v) in unique:
            notes.append(f"duplicate kept once: {v['title']}")
        unique[key(v)] = v
    rows = list(unique.values())
    if not rows:
        raise SystemExit("\n".join(["No videos found in the file(s).", *notes]))
    future = [v["title"] for v in rows if v["published"] and v["published"] > as_of + timedelta(minutes=5)]
    if future:
        notes.append(f"{len(future)} video(s) published after the reading time; check --as-of and the timezone")
    trends = {}
    if a.history:
        h = Path(a.history)
        past = read_history(h) if h.exists() else []
        compare(rows, past, as_of)
        trends = trend(rows, past, as_of)
        with h.open("a", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            if not past:
                w.writerow(["read_at", "key", "views"])
            w.writerows([f"{as_of:%Y-%m-%dT%H:%M}", key(v), int(v["views"])] for v in rows)
    result = analyse(rows, as_of)
    text = to_markdown(result, as_of, notes)
    if a.out and a.out != "-":
        Path(a.out).write_text(text, encoding="utf-8")
    else:
        print(text)
    if a.html:
        Path(a.html).write_text(to_html(result, as_of, trends), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
