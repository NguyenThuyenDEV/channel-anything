# YouTube trends

YouTube closed its public Trending page in July 2025. What is left is better for creators, and sits in Studio.

| Where | Link | Shows |
|---|---|---|
| Research | `https://studio.youtube.com/channel/{CHANNEL_ID}/analytics/hub_research` | videos in your niche with an outlier score; filters for Shorts, date, channel size, "watched by my viewers" ([YouTube Help](https://support.google.com/youtube/answer/17232321)) |
| Trends | Studio > Analytics > Trends | top searches of the last 28 days and content gaps ([YouTube Help](https://support.google.com/youtube/answer/11962757)). Layout is changing, and some cards appear only in the phone app or in some countries |
| Your own search terms | Analytics > Content > Shorts or Videos > how viewers find you > YouTube search | the words that already bring people to you |

**Outlier score** is YouTube's own measure: 5x means five times the views that channel usually gets.

**Content gap** means people search and do not find enough good results. For a small channel this is the best label on the page.

## How to read it

1. Filter to Shorts or Videos, uploaded this month, small channels.
2. Note topic, format, length and first frame of what scores 5x or more. We looked for repeated formats across several channels, not for one giant video.
3. Open two or three. Ask what question each one answers.

Autocomplete in the YouTube search box shows real phrasing. It has no numbers, so it proves wording, not size.

## When Studio is not available

`python scripts/trends.py outliers --channel <id>` works from YouTube's public channel feeds. It sees up to 15 recent uploads per channel and cannot tell Shorts from long videos, so compare like with like.
