---
name: channel-next-video
description: Plans the next videos for a small YouTube, TikTok or Facebook channel by repeating what already worked for it, and helps with the first three seconds, length, pacing, titles, covers, captions, posting gap and small experiments. Marks each tip as supported by data, weak or untested. For diagnosing past videos use channel-report, for outside trends use channel-trends. Use when someone asks "what video should I make next", "how do I grow my channel", "how to get more views", "how do Shorts go viral", "write a better hook", "best time to post", "why is my channel stuck", "làm sao để viral", "nên làm video gì tiếp", or wants a content plan.
license: MIT
metadata:
  version: "1.0.0"
---

# Next video

Nobody can promise a viral video. What works is repeating what already beat the channel's own median, fixing what loses viewers, and testing one thing at a time.

## Steps

1. **Start from numbers.** Use a `channel-report` result, or ask for the last 10-30 videos with views, age and topic. With fewer than about 10 videos, say so and call every idea below a test, including the ones that repeat a good result.
2. **Sort the past.** Find topics at 2x the median or more, topics that were shown and did not hold viewers, and videos that were never shown (under 100 views). Leave the last group out.
3. **Find demand.** Use the `channel-trends` skill if it is installed. Otherwise read the search terms on TikTok's overview and YouTube's Research tab, and ask the platform assistants. Prefer words viewers typed over words creators use.
   With fewer than three videos, or when the file does not say what they were about, ask one question: what was the best one about, and what did it open with? Until the answer comes, offer three small tests and leave the subject open. Do not guess the niche.
4. **Propose three videos.** Two repeat something that worked with a new subject. One is a test. For each give: working title, first frame, first spoken line, length, why (which of their videos supports it), and how you will know it failed.
5. **Check facts.** Every number and every "from date X you must" needs a primary source before it goes in a script. If there is none, drop the line.
6. **Package per platform** with [references/hooks-and-packaging.md](references/hooks-and-packaging.md).
7. **Record the bet** with [references/experiments.md](references/experiments.md), and read it back after 48 hours.

## What to say, and how strongly

| Evidence | Say |
|---|---|
| Same direction in 3 or more of their videos | "On your channel, ..." |
| One or two of their videos | "One video suggests ..." |
| Only our three channels | "It worked on another small channel; test it" |
| General advice from articles or assistants | "Common advice, not tested here" |

The full list of what our data supports, and what it does not, is in [references/what-our-data-supports.md](references/what-our-data-supports.md). Read it before giving growth advice.

## Do not

- Promise views, followers, income or virality.
- Invent statistics for a hook ("90% of people get this wrong").
- Suggest engagement bait, follow-for-follow, bought views, duplicate accounts, reposting other people's videos, or ways around a platform's limits.
- Suggest deleting or reposting the person's own videos because they are slow. Some wake up on day two. Use the better opening on the next video.
- Post anything. The person uploads through the platform's own tools or an official API.
