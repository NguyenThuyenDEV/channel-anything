# channel-anything

**Agent skills that read your YouTube, TikTok and Facebook analytics, find topics people are searching for, and plan your next videos.**

Four skills for Claude Code and other agents that use the Agent Skills format. They open the right dashboard page with you, turn an export into a report, look for trends that fit your niche, and tell you when there is too little data to say anything.

![Dashboard generated from the made-up sample data](assets/dashboard.png)

*Made by `report.py` from the invented numbers in `examples/sample.csv`.*

## Quick start

**1. Install in Claude Code**

```text
/plugin marketplace add NguyenThuyenDEV/channel-anything
/plugin install channel-anything@channel-anything
```

**2. Ask**

```text
Where do I see how long people watch my Shorts?
Here is my YouTube export. Why did views drop?
What is trending on TikTok that fits a cooking channel in Spain?
What should I make next? Use my numbers, not general advice.
```

**3. Or run the report yourself** (Python 3.9+, nothing else to install)

```bash
git clone https://github.com/NguyenThuyenDEV/channel-anything
cd channel-anything
python skills/channel-report/scripts/report.py examples/sample.csv --as-of 2026-12-29T21:00 --html dashboard.html
```

Other ways to install are [below](#install).

## The skills

| Skill | Answers | Contains |
|---|---|---|
| [`channel-dashboards`](skills/channel-dashboards/SKILL.md) | "Which page shows this?" | 28 dashboard links with the date each last opened, and a click path when a link breaks |
| [`channel-report`](skills/channel-report/SKILL.md) | "What happened, and why?" | CSV or pasted numbers to report and HTML dashboard, views gained per hour and per day, metric guide, 13 traps |
| [`channel-trends`](skills/channel-trends/SKILL.md) | "What are people looking for?" | where each platform lists searches and topics, Google Trends reader, finder for videos that beat their own channel's median |
| [`channel-next-video`](skills/channel-next-video/SKILL.md) | "What do I make now?" | topic choice, openings, packaging per platform, small experiments |

## Dashboards, platform by platform

### YouTube dashboard

| I want to see | Where |
|---|---|
| The channel, and the last 48 hours | Studio > Analytics > Overview, Realtime card |
| One video | Studio > Content > the video > Analytics |
| Where people leave, stayed to watch | that video's Engagement tab |
| Searches and outliers in my niche | Studio > Analytics > Research |

All links: [YouTube guide](skills/channel-dashboards/references/youtube.md)

### Facebook dashboard

| I want to see | Where |
|---|---|
| The Page this month | `facebook.com/professional_dashboard`, after switching to the Page |
| Every post with views, 3-second views, play time | Meta Business Suite > Content > Published |
| One reel's retention, source, age | click its title in that list |

All links: [Facebook guide](skills/channel-dashboards/references/facebook.md)

### TikTok dashboard

| I want to see | Where |
|---|---|
| The account, traffic source, search terms | TikTok Studio > Analytics > Overview |
| One video's watch time and drop-off | TikTok Studio > Posts > the video > Analytics |
| What people search for | the app: search "Creator Search Insights" |

All links: [TikTok guide](skills/channel-dashboards/references/tiktok.md)

Print them with your own ids filled in:

```bash
python skills/channel-dashboards/scripts/links.py --platform youtube --channel UCxxxxxxxxxxxxxxxxxxxxxx
```

## How the report decides

- Videos under **48 hours** old are listed, never judged. One of our reels had 73 views after two hours and about 5,700 the next day.
- Videos under **100 views** are "hardly shown". They stay out of medians and topic comparisons.
- Topics with fewer than **3 videos** are called anecdotes.
- Correlations appear only from **10 videos** up, and are never called causes.
- You are compared with **your own median**, not with someone else's average.

Run it at the same time each day with `--history history.csv` and it shows how many views each video gained since the last reading.

## Where the advice comes from

Three small channels run from Vietnam in November and December 2026, all under 600 followers per platform. Findings are labelled supported, weak or untested, with the number of videos behind them: [what our data supports](skills/channel-next-video/references/what-our-data-supports.md) and [reference numbers](skills/channel-report/references/benchmarks.md).

That is a narrow base. Use it to choose your first tests, not as rules.

## Install

There is no npm or pip package. Everything runs from this repository.

**Claude Code plugin, from GitHub:** the two `/plugin` commands above. In a normal terminal the same is `claude plugin marketplace add NguyenThuyenDEV/channel-anything` and `claude plugin install channel-anything@channel-anything`.

**Claude Code plugin, from a folder you cloned:**

```bash
claude plugin marketplace add ./channel-anything
claude plugin install channel-anything@channel-anything
```

**By hand, for one project** (bash, then PowerShell):

```bash
mkdir -p .claude/skills && cp -r channel-anything/skills/* .claude/skills/
```

```powershell
New-Item -ItemType Directory -Force .claude\skills; Copy-Item -Recurse channel-anything\skills\* .claude\skills
```

Use `~/.claude/skills` instead to have them in every project. Start a new session afterwards.

**Other agents:** the folders follow the open [Agent Skills](https://agentskills.io/specification) format, so copy them into that agent's skills folder. We have tried them only with Claude.

## Tests

```bash
python -m unittest discover -s tests
```

[`evals/`](evals) has eight questions people ask, with the expected answer. [What happened when fresh agents tried them](evals/RESULTS.md), including what failed first.

## Limits

- It does not promise views, followers or income.
- It does not post, reply, log in, scrape or drive your browser session. `trends.py` reads two public feeds; everything else is offline.
- Dashboard links were opened by hand in December 2026. Platforms move them.
- TikTok's search list was only in the phone app when we looked, so an agent needs your screenshots.
- YouTube export headers follow a published example. Exact Meta and TikTok headers are unconfirmed and may be translated. If a column is not recognised, use `--map "Your header=views"`.
- Instagram is not covered yet.

## Support

If this saved you an evening of clicking through dashboards, a star helps other people find it.

## Contributing and license

Broken link, renamed tab, new export header? See [CONTRIBUTING.md](CONTRIBUTING.md). MIT licensed.

YouTube, TikTok, Facebook and Meta are trademarks of their owners. This project is not affiliated with them.
