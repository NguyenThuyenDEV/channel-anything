# For agents

Using the skills: pick one `skills/*/SKILL.md` by its description and load its references only when it points to them.

| Request | Skill |
|---|---|
| Find an analytics page, fix "no permission" | `skills/channel-dashboards` |
| Explain numbers, analyse an export, daily review | `skills/channel-report` |
| Trending searches, topics, outlier videos in a niche | `skills/channel-trends` |
| Ideas, hooks, titles, posting plan | `skills/channel-next-video` |

Working on the repository:

- `python -m unittest discover -s tests` must pass. No third-party packages.
- After changing `report.py`, regenerate the examples from `examples/`:
  `python make_sample.py`, copy `sample-history.csv` to a temporary file, then
  `python ../skills/channel-report/scripts/report.py sample.csv --as-of 2026-12-29T21:00 --history <copy> --out sample-report.md --html sample-dashboard.html`
- Each skill folder must work when copied on its own: no links between folders.
- Sample data stays invented. Never commit a real export, channel id or Page id.
- After changing a `description`, try the prompts in `evals/` with an agent that has not seen the repository, and update `evals/RESULTS.md`.
- Read only. Do not add code that signs in, posts or drives a browser session.
- A new kind of export gets an invented file in `tests/exports` and an expected result in `tests/test_exports.py`.
- `python tools/version.py check` must pass: one version number in every file, with a `CHANGELOG.md` entry. Release steps are in `CONTRIBUTING.md`; a published tag never moves.
- `python tools/check_links.py` asks every link whether it still answers. A sign-in page counts as alive.
- Pick work from `ROADMAP.md`.
