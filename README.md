# channel-anything

[![test](https://github.com/NguyenThuyenDEV/channel-anything/actions/workflows/test.yml/badge.svg)](https://github.com/NguyenThuyenDEV/channel-anything/actions/workflows/test.yml)
[![daily](https://github.com/NguyenThuyenDEV/channel-anything/actions/workflows/daily.yml/badge.svg)](https://github.com/NguyenThuyenDEV/channel-anything/actions/workflows/daily.yml)
[![release](https://img.shields.io/github/v/release/NguyenThuyenDEV/channel-anything)](https://github.com/NguyenThuyenDEV/channel-anything/releases/latest)
[![license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

**English** | [Tiếng Việt](README.vi.md)

**Give your AI agent your YouTube, TikTok or Facebook numbers. Get back what worked, what to make next, and what is too early to judge.**

Four agent skills for people who run a small channel. They work in Claude Code and are written in the open [Agent Skills](https://agentskills.io/specification) format. Python standard library only, nothing is uploaded, no API key.

![Dashboard generated from the made-up sample data](assets/dashboard.png)

*Made by `report.py` from the invented numbers in [`examples/sample.csv`](examples/sample.csv).*

## Install

```bash
npx skills add NguyenThuyenDEV/channel-anything
```

or, inside Claude Code:

```text
/plugin marketplace add NguyenThuyenDEV/channel-anything
/plugin install channel-anything@channel-anything
```

[Other ways](#other-ways-to-install), including a zip without Node or git.

## Then ask

```text
Here is my YouTube export. Why did views drop?
Where do I see how long people watch my Shorts?
What is trending on TikTok that fits a cooking channel in Spain?
What should I make next? Use my numbers, not general advice.
```

## What you get back

This is the start of the [sample report](examples/sample-report.md), unedited:

> 22 videos, 20 old enough to judge. Median 748 views over the 18 with at least 100 views.
>
> **Candidates for next** (choose one or two)
>
> 1. Make another "sound-alike words": median 1,597 views over 5 videos, against 748 for the channel.
> 2. "Grammar rules #2" was shown but people watched 22% of it, against your usual 50%. Look at the second where they leave before changing the topic.
>
> **No verdict yet**
>
> - 2 video(s) stayed under 100 views. Too few people saw them to judge the content.
> - 2 video(s) are under 48 hours old. The first can be judged in 16 hours.

With two videos it says "too few to recommend anything" and stops there.

## The skills

| Skill | Answers | Contains |
|---|---|---|
| [`channel-dashboards`](skills/channel-dashboards/SKILL.md) | "Which page shows this?" | 28 dashboard links with the date each last opened, and a click path when a link breaks |
| [`channel-report`](skills/channel-report/SKILL.md) | "What happened, and why?" | CSV or pasted numbers to report and HTML dashboard, views gained per hour and per day, metric guide, 13 traps |
| [`channel-trends`](skills/channel-trends/SKILL.md) | "What are people looking for?" | where each platform lists searches and topics, Google Trends reader, finder for videos that beat their own channel's median |
| [`channel-next-video`](skills/channel-next-video/SKILL.md) | "What do I make now?" | topic choice, openings, packaging per platform, small experiments |

Dashboard links by platform: [YouTube](skills/channel-dashboards/references/youtube.md), [Facebook](skills/channel-dashboards/references/facebook.md), [TikTok](skills/channel-dashboards/references/tiktok.md).

## Files it can read

Export from the platform, or type a table yourself. Only a views column is required.

- English and Vietnamese column names, with or without accents
- comma, semicolon or tab; UTF-8 or UTF-16
- `1,865`, `1.865`, `1 865`, `12.9K`, `12,9 N`, `1,2 Tr`, `47,7%`
- `2026-12-29`, `Dec 29, 2026`, `29 thg 12, 2026`, `29/12/2026`, `29/12`

Anything else: `--map "Your header=views"`. All columns: [csv-formats.md](skills/channel-report/references/csv-formats.md). When a value cannot be read, the report says which one and does not guess.

## How it decides

- Videos under **48 hours** old are listed, never judged. One of our reels had 73 views after two hours and about 5,700 the next day.
- Videos under **100 views** are "hardly shown". They stay out of medians and topic comparisons.
- Topics with fewer than **3 videos** are called anecdotes.
- Correlations appear only from **10 videos** up, and are never called causes.
- You are compared with **your own median**, not with someone else's average.

The advice comes from three small channels run from Vietnam in November and December 2026, all under 600 followers per platform. Findings are labelled supported, weak or untested, with the number of videos behind them: [what our data supports](skills/channel-next-video/references/what-our-data-supports.md). That is a narrow base. Use it to choose your first tests, not as rules.

## Without an agent

Python 3.9+, nothing else to install.

```bash
git clone https://github.com/NguyenThuyenDEV/channel-anything
cd channel-anything
python skills/channel-report/scripts/report.py examples/sample.csv --as-of 2026-12-29T21:00 --html dashboard.html
```

Leave out `--as-of` for your own fresh numbers. Add `--history history.csv` and run it at the same time each day to see what each video gained since the last reading.

```bash
python skills/channel-dashboards/scripts/links.py --platform youtube --channel UCxxxxxxxxxxxxxxxxxxxxxx
python skills/channel-trends/scripts/trends.py searches --geo US --match "recipe,cooking"
```

On macOS and Linux the command may be `python3`.

## Other ways to install

**Zip.** Download `channel-anything-X.Y.Z.zip` from the [latest release](https://github.com/NguyenThuyenDEV/channel-anything/releases/latest) and unzip it into `~/.claude/skills` (every project) or `.claude/skills` (one project). Start a new session afterwards.

**From a clone:** `claude plugin marketplace add ./channel-anything`, then `claude plugin install channel-anything@channel-anything`.

**Another agent:** `npx skills add` asks which agents to install for. We have tried the answers only with Claude.

There is no npm or pip package of this project.

## What is where

```text
channel-anything/
├── skills/
│   ├── channel-dashboards/   links, click paths, scripts/links.py
│   ├── channel-report/       scripts/report.py, metrics, traps, benchmarks
│   ├── channel-trends/       scripts/trends.py, where each platform lists trends
│   └── channel-next-video/   topics, hooks, packaging, experiments
├── examples/                 invented data and the report made from it
├── evals/                    questions people ask, and how fresh agents did
├── tests/                    unit tests, and awkward exports in tests/exports
└── tools/                    version check, link check, release zip
```

Each skill folder works when copied on its own.

## Limits

- It does not promise views, followers or income.
- It does not post, reply, log in, scrape or drive your browser session. `trends.py` reads two public feeds; everything else is offline.
- Dashboard links were opened by hand in December 2026. A daily job checks that the addresses still answer, but it cannot sign in, so a moved tab can go unnoticed.
- TikTok's search list was only in the phone app when we looked, so an agent needs your screenshots.
- Column names follow YouTube's published examples and its Vietnamese help pages, plus tables we keep by hand. We have not confirmed the headers of every Meta and TikTok export.
- The report itself is written in English. Your agent explains it in your language.
- Instagram is not covered yet.

## Questions

**Does my data leave my computer?** The scripts send nothing. If you use an AI agent, it reads the file and sends what it reads to its provider, as with any file you show it.

**Do I need a YouTube or TikTok API key?** No. You export or copy the numbers.

**Why does it refuse to judge my new video?** The first hours say little. See the 73 to 5,700 example above.

**It ignored a column.** The last lines of the report name it. Use `--map`, and please [send us the header row](https://github.com/NguyenThuyenDEV/channel-anything/issues/new/choose), never the numbers.

**Can it tell me why a video failed?** It can say where the numbers differ from your other videos. That is a lead to test, not proof.

## How it is checked

`python -m unittest discover -s tests` runs on Linux, macOS and Windows for every change and once a day. [`evals/`](evals) holds questions people ask, with [what happened when fresh agents tried them](evals/RESULTS.md), including what failed.

Next steps: [ROADMAP.md](ROADMAP.md). Changes: [CHANGELOG.md](CHANGELOG.md).

## Support and contributing

If this saved you an evening of clicking through dashboards, a star helps other people find it. A broken link, a renamed tab or a new export header is the most useful report: [CONTRIBUTING.md](CONTRIBUTING.md).

MIT licensed. YouTube, TikTok, Facebook and Meta are trademarks of their owners. This project is not affiliated with them.
