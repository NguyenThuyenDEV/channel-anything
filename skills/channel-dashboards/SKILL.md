---
name: channel-dashboards
description: Finds the right analytics page for a YouTube, Facebook or TikTok channel and explains how to read it - channel overview, one video, last 48 hours, audience, traffic sources, retention, search terms, monetization page. Gives direct URLs for YouTube Studio, Meta Business Suite, the Facebook professional dashboard and TikTok Studio. Use when someone asks "where do I see my YouTube analytics", "how do I check stats for one TikTok", "which page shows hourly views", "why does Studio say I have no permission", "where is Reels retention", "xem thống kê kênh ở đâu", or needs the link to a metric. To interpret numbers they already have, use channel-report.
license: MIT
compatibility: Python 3.9+ for the optional link script. The person signs in to the platforms themselves.
metadata:
  version: "1.0.0"
---

# Channel dashboards

Send the person to the exact page that answers their question, then help them read it.

## Rules

- Read only. Never post, edit, delete, reply, change settings, accept terms or join a program from here.
- The person signs in themselves. Never ask for a password, cookie or code. If a page asks for a login, stop and say so.
- Check the channel or Page name on screen before copying a number. Reading the wrong channel is the most common mistake when one person runs several.
- Write down when you read each number and how old the video was. A number without an age cannot be compared.
- If a number is missing, write "not shown". Do not estimate it.

## Pick the page

| The question | YouTube | Facebook | TikTok |
|---|---|---|---|
| How is the channel doing? | `overview` | `dashboard`, `insights` | `overview` |
| How did one video do? | `video-overview` | `video-overview` | `video-overview` |
| What happened in the last hours? | realtime card on `overview` | not hourly, see below | not hourly, see below |
| Where do people leave? | `video-engagement` | `video-overview` | `video-overview` |
| Where do viewers come from? | `video-reach` | `video-overview` | `overview`, `video-overview` |
| Who watches? | `audience` | `audience` | `audience` |
| What do people search for? | `research` | not available | search terms on `overview` |
| How far from getting paid? | `monetization` | `monetization` | `monetization` |

Where a platform has no hourly view, read the video's total twice and divide: (second total - first total) / hours between. Leave at least 6 hours, because the counters lag by several hours. The `channel-report` skill does this with `--history`.

Print the links with ids filled in:

```bash
python scripts/links.py --platform youtube --channel UCxxxxxxxxxxxxxxxxxxxxxx
python scripts/links.py --platform tiktok --video 7300000000000000000 --scope video
```

All patterns, with the date each was last opened, are in [assets/dashboards.json](assets/dashboards.json).

## Then read the platform guide

Load only the one you need:

- **YouTube dashboard**, [references/youtube.md](references/youtube.md): links, tabs, realtime, several Google accounts, "Oops" errors
- **Facebook dashboard**, [references/facebook.md](references/facebook.md): links, Business Suite against the professional dashboard, switching Pages
- **TikTok dashboard**, [references/tiktok.md](references/tiktok.md): links, per-video analytics, why small accounts see blanks
- [references/platform-assistants.md](references/platform-assistants.md): asking YouTube's and Meta's built-in assistants, and checking what they say

## Hand off

Write what you read as a table with these columns, so the `channel-report` skill can use it:

`platform, title, published, duration, views, average view duration, average percentage viewed, stayed to watch, search %, topic, format`
