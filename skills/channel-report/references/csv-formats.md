# CSV files

The script ignores case, accents and units such as `(%)` in column names, and treats `_` as a space. The field names in the first column work too. It needs one column: views. Everything else is optional and adds sections to the report.

| Field | Accepted headers |
|---|---|
| `platform` | Platform (or pass `--platform youtube`) |
| `id` | Content, Video ID, Post ID, ID |
| `title` | Title, Video title, Caption, Description (the first of these that exists) |
| `published` | Published, Video publish time, Publish time, Post time, Date |
| `age_days` | Age (days), age_days: use this when you read numbers off a screen and have no date |
| `duration_s` | Duration, Duration (sec), Length |
| `views` | Views, Video views, Total views, Plays |
| `watch_hours` | Watch time (hours), Watch time |
| `avg_view_s` | Average view duration, Average watch time, Average play time, Average seconds viewed |
| `avg_viewed_pct` | Average percentage viewed (%), Average percent viewed, Avg % viewed |
| `stayed_pct` | Stayed to watch (%) |
| `impressions`, `ctr_pct` | Impressions; Impressions click-through rate (%), CTR |
| `views_3s` | 3-second views, 3-second video views |
| `likes`, `comments`, `shares`, `saves`, `followers` | the obvious names |
| `search_pct` | Search % |
| `topic`, `format` | Topic, Format: add these yourself, they make the report far more useful |

Any other header:

```bash
python scripts/report.py meta.csv --platform facebook --map "Reel plays=views" --map "Avg. play=avg_view_s"
```

## What has been checked

The YouTube names follow a published walkthrough of the `Table data.csv` export and the wording of YouTube's Vietnamese help pages. We have not confirmed the exact headers of every Meta and TikTok export. If the script says "ignored columns" or "no views column", use `--map`.

Vietnamese names work with or without accents, also the short ones people type themselves: `Số lượt xem`, `luot_xem`, `Tiêu đề video`, `ngay_dang`, `Thời lượng xem trung bình`, `tb_xem_s`, `pct_tb`, `Chủ đề`.

## Accepted values

- Files: comma, semicolon or tab, in UTF-8 or UTF-16. Not `.xlsx`: save it as CSV first.
- Numbers: `1865`, `1,865`, `1.865`, `1 865`, `12.9K`, `12,9 N`, `1.2M`, `1,2 Tr`, `47.7%`, `47,7%`. A dot before three digits is a thousands mark in counts such as views, and a decimal in percentages and hours.
- Durations: `0:29`, `0:01:49`, `34`, `34s`, `1m 5s`, `1 phút 5 giây`.
- Dates: `2026-12-29 19:30`, `2026-12-29`, `Dec 29, 2026`, `29 thg 12, 2026`, `12/29/2026 19:30`, `29/12/2026`, `29/12 19:30`. A date without a time counts from midnight, and that video is judged a day later than others to be safe. A date without a year is the last such day before the reading.
- `05/12/2026` can mean two days. The script decides once per file: from any date with a day over 12, or from Vietnamese headers. Otherwise it reads month first and says so; add `--day-first` to change it.
- Times are taken as written. Keep `--as-of` in the same timezone as the export.
