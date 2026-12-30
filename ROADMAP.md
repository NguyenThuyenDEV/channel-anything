# Roadmap

Small steps, most useful first. Each one should fit in a day and end with a test. Done items move to [CHANGELOG.md](CHANGELOG.md).

## Next

1. **Confirm real headers.** Export one file each from TikTok Studio and Meta Business Suite, in English and Vietnamese, add the header rows to `tests/exports` with invented numbers.
2. **`--lang vi` for the report.** The Markdown and HTML are in English only.
3. **Read YouTube's `Chart data.csv`.** It has one row per video per day, so views per day could be shown without a history file.
4. **Shorts and long videos apart.** They are found by different systems. Split them by duration when both are in one file.
5. **Length in the topic table.** A topic can look better only because its videos are shorter.

## Later

6. **Say how sure the "newest against before" comparison is**, for example by comparing views per day of age instead of total views.
7. **`report.py --check`**: list how each column was understood, without a report.
8. **Merge several history files**, for people who read numbers on two computers.
9. **Instagram Reels** dashboard links, opened by hand and dated like the others.
10. **Outliers by views per day** in `trends.py`, so older videos do not win by age alone.
11. **Retention from typed points** (3 s, 10 s, end) with the biggest drop named.
12. **Try the skills in Codex and Cursor** and write down what differs.
13. **Spanish and Portuguese column names**, once someone sends real header rows.
14. **A second country's data** in `benchmarks.md`. All of it comes from Vietnam now.

## Not planned

Logging in, scraping, posting, buying or trading views, and promises about reach.
