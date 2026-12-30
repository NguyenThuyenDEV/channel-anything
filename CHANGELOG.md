# Changelog

Versions follow [Semantic Versioning](https://semver.org). Until 2.0.0 these stay compatible: the skill names, the command line options, the field names for `--map`, and the history file. The wording and layout of the report can change in any version.

## [Unreleased]

## [1.0.0] - 2026-12-30

First tagged release. The first commit, on 29 December 2026, was marked 0.1.0 and never released.

### Added

- `report.py` reads Vietnamese column names with or without accents, semicolon and tab files, UTF-16, `1.865` and `12,9 N` style numbers, `29 thg 12, 2026`, day-first dates, and dates without a year.
- A comparison of the newest videos with the ones just before them, for "why did my views drop?".
- A note when the Total row is larger than the videos listed, and a click-through rate column.
- `--day-first`, and a note when `05/12/2026` could mean two days.
- Eleven awkward exports in `tests/exports`, each with an expected result.
- A daily job that runs the tests and checks that every link still answers.
- A Vietnamese README, a changelog, a roadmap and a security note.

### Changed

- With fewer than three videos that can be judged, the report recommends nothing and says so.
- A video with a date and no time is judged a day later, because it may be up to 24 hours younger than it looks.
- Error messages name the columns that were found and the option that fixes the problem.

### Fixed

- A table without a recognised title column lost rows: every video was called "untitled" and merged into one. Videos are now named by row, with a note.
- `Description` could win over `Title` depending on the column order.
- Two videos with the same title and no id were counted once.
- `1.865` views from a European or Vietnamese file was read as 1.865.
- An Excel file or an empty file gave a Python error.
- `claude plugin validate` rejected the marketplace file.

[Unreleased]: https://github.com/NguyenThuyenDEV/channel-anything/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/NguyenThuyenDEV/channel-anything/releases/tag/v1.0.0
