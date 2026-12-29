# Contributing

The most useful reports are small:

- **A dashboard link stopped working.** Say which `key` in `skills/channel-dashboards/assets/dashboards.json`, the click path that works now, and the date.
- **An export header is not recognised.** Paste the header row only, never your numbers, with the platform and language.
- **A finding held, or failed, on your channel.** Give the number of videos, the metric and the country. Leave out channel names if you prefer.

Pull requests: run `python -m unittest discover -s tests`. If the report's output changes, regenerate `examples/` (commands in `AGENTS.md`). Keep scripts on the standard library. A new claim needs a number and a sample size, or an official link.

Not accepted: code that logs in, scrapes, posts through a browser session, or avoids platform limits.
