# CSV files

The script ignores case and treats `_` as a space in column names. The field names in the first column work too. It needs one column: views. Everything else is optional and adds sections to the report.

| Field | Accepted headers |
|---|---|
| `platform` | Platform (or pass `--platform youtube`) |
| `id` | Content, Video ID, Post ID, ID |
| `title` | Title, Video title, Description, Caption |
| `published` | Published, Video publish time, Publish time, Post time, Date |
| `age_days` | Age (days), age_days: use this when you read numbers off a screen and have no date |
| `duration_s` | Duration, Duration (sec), Length |
| `views` | Views, Video views, Total views, Plays |
| `watch_hours` | Watch time (hours), Watch time |
| `avg_view_s` | Average view duration, Average watch time, Average play time, Average seconds viewed |
| `avg_viewed_pct` | Average percentage viewed (%), Average percent viewed, Avg % viewed |
| `stayed_pct` | Stayed to watch (%) |
| `ctr_pct` | Impressions click-through rate (%), CTR |
| `likes`, `comments`, `shares`, `saves`, `followers` | the obvious names |
| `search_pct` | Search % |
| `topic`, `format` | Topic, Format: add these yourself, they make the report far more useful |

Any other header:

```bash
python scripts/report.py meta.csv --platform facebook --map "Reel plays=views" --map "Avg. play=avg_view_s"
```

## What has been checked

The YouTube names follow a published walkthrough of the `Table data.csv` export. We have not confirmed the exact headers of every Meta and TikTok export, and platforms translate headers into the account's language. If the script says "ignored columns" or "no views column", use `--map`.

## Accepted values

- Numbers: `1865`, `1,865`, `12.9K`, `1.2M`, `47.7%`. A comma is a thousands separator, so convert `47,7%` to `47.7%` first.
- Durations: `0:29`, `0:01:49`, `34`.
- Dates: `2026-12-29 19:30`, `2026-12-29`, `Dec 29, 2026`, `12/29/2026 19:30` (month first). A date without a time counts from midnight.
- Times are taken as written. Keep `--as-of` in the same timezone as the export.
