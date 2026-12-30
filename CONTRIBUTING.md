# Contributing

The most useful reports are small:

- **A dashboard link stopped working.** Say which `key` in `skills/channel-dashboards/assets/dashboards.json`, the click path that works now, and the date.
- **An export header is not recognised.** Paste the header row only, never your numbers, with the platform and language.
- **A finding held, or failed, on your channel.** Give the number of videos, the metric and the country. Leave out channel names if you prefer.

English and Vietnamese are both fine.

## Pull requests

1. Run `python -m unittest discover -s tests`. If the report's output changes, regenerate `examples/` (commands in `AGENTS.md`).
2. For a new kind of file, add a small invented CSV to `tests/exports` and its expected result to `tests/test_exports.py`.
3. Add a line under "Unreleased" in `CHANGELOG.md`.

Keep scripts on the standard library. A new claim needs a number and a sample size, or an official link. Ideas that are ready to pick up are in [ROADMAP.md](ROADMAP.md).

Not accepted: code that logs in, scrapes, posts through a browser session, or avoids platform limits.

## Releasing (maintainers)

1. Move the "Unreleased" entries in `CHANGELOG.md` under the new version with today's date, and update the links at the bottom.
2. `python tools/version.py set X.Y.Z`, then `python tools/version.py check vX.Y.Z`.
3. Commit, push, wait for a green `test` run.
4. `git tag vX.Y.Z` and `git push origin vX.Y.Z`. The release workflow runs the tests again, builds the zip and publishes the changelog entry.

A published tag never moves. A mistake gets a new patch version.
