# TikTok dashboard

## Links

| I want to know | Open |
|---|---|
| Views, profile views, likes, traffic source, search terms | `https://www.tiktok.com/tiktokstudio/analytics/overview` |
| Which videos did best in the period? | `https://www.tiktok.com/tiktokstudio/analytics/content` |
| Who watches: age, gender, country? | `https://www.tiktok.com/tiktokstudio/analytics/viewers` |
| Who follows, and when are they active? Hidden on small accounts | `https://www.tiktok.com/tiktokstudio/analytics/followers` |
| All posts and scheduled posts | `https://www.tiktok.com/tiktokstudio/content` |
| Which posts and creators are trending by region and category? | `https://www.tiktok.com/tiktokstudio/inspiration` |
| One video: average watch time, watched full video, where people drop, traffic source | `https://www.tiktok.com/tiktokstudio/analytics/{VIDEO_ID}/overview` |
| Who watched this one? Needs roughly 100 views before it shows anything | `https://www.tiktok.com/tiktokstudio/analytics/{VIDEO_ID}/viewers` |

If one fails, use the click path in `../assets/dashboards.json`.

## Account

**Analytics > Overview** gives views, profile views, likes, comments, shares, the split between For You, Search, Following and Profile, and the top search terms that led to you. Search terms are the most useful line here: they are words real viewers typed.

## One video

**Posts > the video > Analytics**, or the direct link. The video id is the long number at the end of the video's own link.

| Take | Why |
|---|---|
| Average watch time | Compare with your own other videos of similar length |
| Watched full video | Low on almost every small account; compare, do not panic |
| The second where most viewers drop | Tells you which frame to fix |
| Traffic source | A high Search share means the title words matter |
| New followers | Rarer than views; look at it per 1,000 views |

## Things to know

- Under roughly 100 views, most cards stay empty. That is missing data, not bad data.
- Wait 24-48 hours. One of our videos had 450 views on day one and 2,318 a day later, most of it arriving 23-26 hours after posting.
- Follower activity by hour is hidden on small accounts.
- The web version had no question-and-answer assistant when we looked (December 2026). It has an Inspiration page with trending posts.
