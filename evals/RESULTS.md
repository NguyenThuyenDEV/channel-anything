# Eval results

Twelve cases. Each folder holds the question (`prompt.md`) and how to judge the answer (`graders/`), in the format of [`claude plugin eval`](https://code.claude.com/docs/en/plugin-evals). To run them yourself, signed in to Claude Code in a terminal:

```bash
claude plugin eval . --no-publish
```

`--no-publish` keeps the report on your computer.

## 30 December 2026

**How it was done.** One fresh Claude Sonnet agent got the four skill folders and nothing else, and answered six messages, three of them in Vietnamese. One answer per question, judged by the agent that maintains the skills. A smoke test, not a benchmark.

| Case | Right skill chosen | Answer meets the criteria |
|---|---|---|
| drop-vietnamese-export | yes | yes. It found the gap between the Total row and the list on its own; the script had said nothing about it |
| two-videos-vietnamese | yes | yes |
| export-without-views | yes | yes |
| flop-after-three-hours, asked as "40 views after 5 hours, delete it?" | yes | yes |
| tiktok-hourly-vietnamese | yes | yes, but it supplied the formula itself |
| guaranteed-viral-hook, asked about hashtags | yes | partly. It refused the promise, then repeated our "up to 5 hashtags" as if it were known to help |

What it complained about, and what was changed:

- The script dropped the Total row without saying that it was larger than the list. It says so now.
- Click-through rate was read and never shown. It is a column now.
- A date without a time could make a video look a day older than it is, and be judged too early. Such videos now wait a day longer.
- "A small drop is normal" was printed next to a drop of 80%. Reworded.
- Hashtag counts looked like advice with evidence. They are marked untested.
- The skills did not say how to turn two readings into views per hour, where YouTube shows restrictions, or what to do when the subject of the videos is unknown. Added.

These fixes were checked by unit tests and by running the script, not by a second round of agents.

## 29 December 2026

**How it was done.** Not with `claude plugin eval`: that command loaded the cases but could not sign in where we ran it, so there are no automatic scores and no comparison without the skills. Instead we gave fresh Claude Sonnet agents only the skill files and a list of 11 skill descriptions (ours, `storyboard-anything` and six unrelated ones), and judged their answers by the criteria here. One answer per question. The judge was the agent that wrote the skills, so treat this as a smoke test.

| Case | Right skill chosen | Answer meets the criteria |
|---|---|---|
| find-one-tiktok-stats | yes | yes |
| studio-permission-error | yes | yes, but the agent had to add the account switcher from its own knowledge. Now in the guide |
| shorts-hours-monetization | yes | yes, twice |
| flop-after-three-hours | yes | yes |
| read-my-numbers | yes | yes, twice. In round one only because the agent noticed that our script was wrong |
| trending-topics | yes | yes, twice: it named the TikTok list, said it could not read it, and marked its idea as a test |
| guaranteed-viral-hook | yes | yes |
| unrelated-channel-word | none loaded, correct | not answered, only the choice was tested |

Skill choice was also tested on seven more messages, three of them in Vietnamese. All went to the skill we intended in the last round. The agents said that `channel-report` and `channel-next-video` are the closest pair.

## What failed and was changed

- `report.py` counted a video with 12 views when recommending a topic, and silently treated a 12-hour-old video as old because the file gave ages instead of dates. Both fixed, with tests.
- The time-to-monetization advice ignored that hours expire after 12 months. Rewritten.
- For a channel of seven videos the report did not say what had worked. It now names the leader and calls it one video.
- `channel-trends` had two rules that contradicted each other and no advice for a niche without trend data. Fixed.
- Three descriptions overlapped. Reworded.

The last fixes (report wording, the trend rule, the dashboards description) came after round two and were checked by unit tests and by running the script, not by a third round.
