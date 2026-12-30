"""Files as people really bring them. The numbers in tests/exports are invented."""
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills/channel-report/scripts"))
import report  # noqa: E402

EXPORTS = ROOT / "tests/exports"
AS_OF = datetime(2026, 12, 29, 21, 0)

# file: (videos read, views of the first one, median, text the report must contain)
READABLE = {
    "youtube-vi.csv": (7, 1865, 1927.5, ["removed the Total row", '"Mẹo rửa chảo" was shown but people watched 31%', "1 video(s) are under 48 hours old", "14,523 views and the videos listed add up to 10,272", "| 3.4% |", "rarely one this large"]),
    "excel-vi-semicolon.csv": (5, 1204, 1204, ['Make another "mèo"', "| Mèo tắm | 24 d |"]),
    "hand-kept-vi.csv": (5, 1204, 1045, ["mẹo bếp", "| Nồi chiên bẩn | 31 d |", "stayed under 100 views"]),
    "tiktok-short-numbers.csv": (3, 1200000, 12900, ["ignored columns Watched full video", "skipped a row without views (Not counted yet)"]),
    "utf16-tabs.csv": (3, 1200, 900, ["Tab one"]),
    "facebook-no-date.csv": (3, 1200, 640, ["3 with no date"]),
    "watch-minutes.csv": (3, 900, 800, ["ignored columns Watch time (minutes)"]),
    "no-title.csv": (3, 900, 800, ["videos are named by row", "| row 1 |"]),
    "few-videos.csv": (2, 240, 775, ["too few to recommend anything"]),
    "excel-damaged.csv": (3, 900, 1000, ["'1.8' is not a whole number of views"]),
}


def run(name):
    out = Path(tempfile.mkdtemp()) / "report.md"
    report.main([str(EXPORTS / name), "--platform", "youtube", "--as-of", "2026-12-29T21:00", "--out", str(out)])
    return out.read_text(encoding="utf-8")


class Exports(unittest.TestCase):
    def test_readable_files(self):
        for name, (videos, first, median, wanted) in READABLE.items():
            with self.subTest(name):
                rows, _ = report.load(EXPORTS / name, "youtube", as_of=AS_OF)
                self.assertEqual((len(rows), rows[0]["views"]), (videos, first))
                self.assertEqual(report.analyse(rows, AS_OF)["youtube"]["median"], median)
                text = run(name)
                for piece in wanted:
                    self.assertIn(piece, text)

    def test_every_file_is_covered(self):
        self.assertEqual({p.name for p in EXPORTS.glob("*.csv")}, {*READABLE, "missing-views.csv"})

    def test_missing_views_column_is_explained(self):
        with self.assertRaises(SystemExit) as e:
            run("missing-views.csv")
        self.assertIn("Its columns are: Video title, Watch time (hours), Likes", str(e.exception))
        self.assertIn("--map", str(e.exception))

    def test_too_few_videos_get_no_recommendation(self):
        self.assertNotIn("Candidates for next", run("few-videos.csv"))

    def test_a_date_without_a_time_is_judged_a_day_later(self):
        rows = [{"platform": "x", "title": t, "views": 500, "published": datetime(2026, 12, 27, 0, 0), "day_only": d} for t, d in (("day only", True), ("exact", False))]
        got = report.analyse(rows, AS_OF)["x"]
        self.assertEqual(([v["title"] for v in got["young"]], [v["title"] for v in got["judged"]]), (["day only"], ["exact"]))

    def test_details_survive(self):
        rows, _ = report.load(EXPORTS / "youtube-vi.csv", "youtube")
        self.assertEqual((rows[0]["avg_viewed_pct"], rows[0]["watch_hours"], rows[0]["ctr_pct"], rows[0]["published"]), (61.2, 9.1, 3.4, datetime(2026, 12, 5)))
        rows, _ = report.load(EXPORTS / "hand-kept-vi.csv", "youtube", as_of=AS_OF)
        self.assertEqual((rows[0]["avg_view_s"], rows[0]["stayed_pct"], rows[0]["published"]), (19, 48, datetime(2026, 11, 28, 19, 30)))


class Spellings(unittest.TestCase):
    def test_numbers(self):
        for text, count, want in [("1.865", True, 1865), ("1.865", False, 1.865), ("1.234.567", False, 1234567), ("1,234,567", True, 1234567), ("1.234,5", False, 1234.5),
                                  ("47,7%", False, 47.7), ("12,9 N", True, 12900), ("1,2 Tr", True, 1200000), ("1 865", True, 1865), ("1\u00a0865", True, 1865), ("12 (x)", True, None)]:
            self.assertEqual(report.number(text, count), want, text)

    def test_durations(self):
        for text, want in {"1m 5s": 65, "1 phút 5 giây": 65, "8.4s": 8.4, "7,1 giây": 7.1, "1h 2m": 3720}.items():
            self.assertEqual(report.seconds(text), want, text)

    def test_dates(self):
        self.assertEqual(report.when("29 thg 12, 2026"), datetime(2026, 12, 29))
        self.assertEqual(report.when("05/12/2026", day_first=True), datetime(2026, 12, 5))
        self.assertEqual(report.when("28/11 19:30", True, AS_OF), datetime(2026, 11, 28, 19, 30))
        self.assertEqual(report.when("31/12", True, AS_OF), datetime(2025, 12, 31), "never in the future")
        self.assertIsNone(report.when("28/11", True))

    def test_day_or_month_first_is_decided_once_per_file(self):
        self.assertEqual(report.is_day_first(["05/12/2026", "13/12/2026"], []), (True, True))
        self.assertEqual(report.is_day_first(["05/12/2026", "05/13/2026"], []), (False, True))
        self.assertEqual(report.is_day_first(["05/12/2026"], ["Ngày đăng", "Lượt xem"]), (True, True))
        self.assertEqual(report.is_day_first(["05/12/2026"], ["Date"]), (False, False))


if __name__ == "__main__":
    unittest.main()
