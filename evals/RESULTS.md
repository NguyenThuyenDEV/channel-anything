# Eval results

Eight cases. Each folder holds the question (`prompt.md`) and how to judge the answer (`graders/`), in the format of [`claude plugin eval`](https://code.claude.com/docs/en/plugin-evals). To run them yourself, signed in to Claude Code in a terminal:

```bash
claude plugin eval . --no-publish
```

`--no-publish` keeps the report on your computer.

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
