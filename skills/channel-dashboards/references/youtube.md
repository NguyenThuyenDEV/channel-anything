# YouTube dashboard

## Links

| I want to know | Open |
|---|---|
| How is the whole channel doing: views, watch time, subscribers, last 48 hours? | `https://studio.youtube.com/channel/{CHANNEL_ID}/analytics/tab-overview/period-default` |
| Which formats and videos bring the views, and do people stay or swipe? | `https://studio.youtube.com/channel/{CHANNEL_ID}/analytics/tab-interest_viewers/period-default` |
| Who watches: age, gender, country, new or returning, device? | `https://studio.youtube.com/channel/{CHANNEL_ID}/analytics/tab-build_audience/period-default` |
| What are viewers searching for and which videos are outliers near my topic? | `https://studio.youtube.com/channel/{CHANNEL_ID}/analytics/hub_research` |
| All Shorts with status, date and lifetime views | `https://studio.youtube.com/channel/{CHANNEL_ID}/videos/short` |
| All long videos with status, date and lifetime views | `https://studio.youtube.com/channel/{CHANNEL_ID}/videos/upload` |
| How did this one video do, including its first hours? | `https://studio.youtube.com/video/{VIDEO_ID}/analytics/tab-overview/period-default` |
| Where did viewers come from: Shorts feed, search, suggested? Impressions and CTR | `https://studio.youtube.com/video/{VIDEO_ID}/analytics/tab-reach_viewers/period-default` |
| Where do people leave? Retention, stayed to watch | `https://studio.youtube.com/video/{VIDEO_ID}/analytics/tab-interest_viewers/period-default` |
| Who watched this one? | `https://studio.youtube.com/video/{VIDEO_ID}/analytics/tab-build_audience/period-default` |

If one fails, use the click path in `../assets/dashboards.json`.

Paths seen working on the dates in `../assets/dashboards.json`. Studio is being renamed in places: "Analytics" may appear as "Insights", and old links may redirect to `/analytics/hub_overview`, `/hub_content` or `/hub_audience`. Both forms showed the same numbers for us.

## Channel level

1. **Overview**: views, watch time, subscribers for the period. The **Realtime** card shows the last 48 hours and the last 60 minutes; it is the only near-hourly view we found on the three platforms.
2. **Content**: pick the **Shorts** or **Videos** chip first. Mixing them hides both: Shorts live on the feed, long videos on impressions and click-through rate.
3. **Audience**: new against returning, age, gender, country, device. Needs enough views before it fills in.
4. **Research**: search terms and videos that beat their own channel's average.

## One video

Read four tabs in this order.

| Tab | What to take | What it tells you |
|---|---|---|
| Overview | views, average view duration, first 24-48 h curve | Is it still being shown? |
| Reach | share from Shorts feed, search, suggested, browse; impressions and CTR for long videos | Who gave it a chance |
| Engagement | stayed to watch (Shorts), retention curve | Where people leave |
| Audience | age, country, device | Whether the right people saw it |

Retention can take up to two days to appear.

## Export to CSV

Analytics > **Advanced mode** (or **See more**) > set the period and columns > **Export current view**. YouTube limits a downloaded report to 500 rows ([YouTube Help](https://support.google.com/youtube/answer/9717005)). The zip contains `Table data.csv`; its first row is a total, which `channel-report` removes.

## When it breaks

- **"Oops, you don't have permission"**: the browser is on an identity that does not own this channel. Try in this order:
  1. Open `studio.youtube.com`, click the profile picture, choose **Switch account**, and pick the channel by name. One Google login can hold several channels.
  2. If the channels are on different Google logins, add `?authuser=1` (or 0, 2) to the link.
  3. Check that the id in the link belongs to this channel.
  4. If the channel is not in the list at all, sign in with the login that owns it, or ask its owner for access.
- **A `period-lifetime` link fails**: use `period-default` and pick the period on the page.
- **The list and the analytics page disagree**: they refresh at different times. Note which one you used and stay with it.
- **Impressions show 0 on a video that has views**: read impressions from Advanced mode instead.
