#!/usr/bin/env python3
"""Write the made-up sample files in this folder. No real channel is in here.

Usage: python make_sample.py
"""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).parent
NOW = datetime(2026, 12, 29, 21, 0)
TOPICS = {  # topic: (typical views, typical % viewed)
    "sound-alike words": (1300, 68), "silent letters": (1100, 70), "travel phrases": (420, 41), "grammar rules": (260, 33)}
random.seed(7)
rows, early = [], []
for i in range(22):
    topic = list(TOPICS)[i % 4]
    base, held = TOPICS[topic]
    views = int(base * random.uniform(0.6, 1.5))
    length = random.choice([28, 32, 34, 35, 41])
    pct = held + random.uniform(-9, 9)
    published = NOW - timedelta(hours=9 + 23 * i)
    if i in (5, 14):
        views = random.randint(12, 60)
    if i == 0:
        views = 140
    rows.append(["youtube", f"sample{i:02d}", f"{topic.capitalize()} #{i // 4 + 1}", f"{published:%Y-%m-%d %H:%M}",
                 f"0:{length:02d}", views, f"0:{int(length * pct / 100):02d}", f"{pct * 0.7:.1f}%", topic, "3 words" if i % 4 < 2 else "talk"])
    for days in range(6, 0, -1):  # six earlier daily readings; one video wakes up late
        read = NOW - timedelta(days=days)
        if published < read - timedelta(hours=1):
            share = 0.45 if i == 2 and days < 2 else min(0.98, 0.55 + 0.2 * (read - published).total_seconds() / 86400)
            early.append([f"{read:%Y-%m-%dT%H:%M}", f"youtube|sample{i:02d}", int(views * share)])
with open(HERE / "sample.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Platform", "Content", "Video title", "Video publish time", "Duration", "Views", "Average view duration", "Stayed to watch (%)", "Topic", "Format"])
    w.writerows(rows)
with open(HERE / "sample-history.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["read_at", "key", "views"])
    w.writerows(sorted(early))
