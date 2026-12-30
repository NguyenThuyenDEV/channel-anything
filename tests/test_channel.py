import json
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
sys.path[:0] = [str(SKILLS / s / "scripts") for s in ("channel-report", "channel-dashboards", "channel-trends")] + [str(ROOT / "tools")]
import check_links  # noqa: E402
import links  # noqa: E402
import package  # noqa: E402
import report  # noqa: E402
import trends  # noqa: E402
import version  # noqa: E402

AS_OF = datetime(2026, 12, 29, 21, 0)


def write(text):
    f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
    f.write(text)
    f.close()
    return f.name


class Parsing(unittest.TestCase):
    def test_numbers(self):
        for text, want in {"1,865": 1865, "12.9K": 12900, "1.2M": 1.2e6, "47.7%": 47.7, "0": 0, "": None, "-": None, "n/a": None}.items():
            self.assertEqual(report.number(text), want, text)

    def test_durations(self):
        for text, want in {"0:29": 29, "0:01:49": 109, "34": 34, "34s": 34, "": None, "a:b": None}.items():
            self.assertEqual(report.seconds(text), want, text)

    def test_dates(self):
        for text in ("2026-12-29 19:30", "2026-12-29T19:30:00Z", "2026-12-29T19:30:00+07:00", "12/29/2026 19:30"):
            self.assertEqual(report.when(text), datetime(2026, 12, 29, 19, 30), text)
        self.assertIsNone(report.when("yesterday"))

    def test_total_row_is_removed(self):
        rows, notes = report.load(write("Content,Video title,Views\nTotal,,900\nabc,One,900\n"), "youtube")
        self.assertEqual([r["title"] for r in rows], ["One"])
        self.assertTrue(any("Total" in n for n in notes))

    def test_unknown_header_can_be_mapped(self):
        path = write("Name,Reel plays\nOne,5\n")
        with self.assertRaises(SystemExit):
            report.load(path)
        rows, _ = report.load(path, "facebook", {"Reel plays": "views"})
        self.assertEqual(rows[0]["views"], 5)


class Judging(unittest.TestCase):
    def rows(self, items):
        return [{"platform": "x", "title": t, "views": v, "published": p, **extra} for t, v, p, extra in items]

    def test_new_videos_are_not_judged(self):
        old, new = datetime(2026, 12, 20), datetime(2026, 12, 29)
        r = report.analyse(self.rows([("old", 500, old, {}), ("new", 3, new, {})]), AS_OF)["x"]
        self.assertEqual([v["title"] for v in r["judged"]], ["old"])
        self.assertEqual([v["title"] for v in r["young"]], ["new"])

    def test_hardly_shown_videos_do_not_move_medians_or_complete_a_group(self):
        old = datetime(2026, 12, 1)
        items = [("a1", 1015, old, {"topic": "a"}), ("a2", 1000, old, {"topic": "a"}), ("a3", 12, old, {"topic": "a"}), ("b1", 240, old, {"topic": "b"}), ("b2", 310, old, {"topic": "b"})]
        r = report.analyse(self.rows(items), AS_OF)["x"]
        self.assertEqual(r["median"], 655)
        self.assertEqual({g[0]: g[1] for g in r["groups"]["topic"]}, {"a": 2, "b": 2})

    def test_age_column_replaces_a_date_and_missing_age_is_said(self):
        rows, _ = report.load(write("title,age_days,views,avg_percent_viewed\nnew,0.5,140,66\nold,12,1330,68\n"), "youtube")
        r = report.analyse(rows, AS_OF)
        self.assertEqual([v["title"] for v in r["youtube"]["young"]], ["new"])
        self.assertEqual(rows[1]["avg_viewed_pct"], 68)
        rows, _ = report.load(write("title,views\nold,1330\n"), "youtube")
        self.assertIn("no date", report.to_markdown(report.analyse(rows, AS_OF), AS_OF, []))

    def test_small_groups_are_not_recommended(self):
        old = datetime(2026, 12, 1)
        items = [("hit", 9000, old, {"topic": "a"})] + [(f"v{i}", 300, old, {"topic": "b"}) for i in range(6)]
        steps = report.next_steps(report.analyse(self.rows(items), AS_OF)["x"])
        self.assertFalse(any(s.startswith("Make another") for s in steps))
        self.assertTrue(any("Repeat the idea" in s for s in steps))

    def test_barely_shown_video_is_not_blamed_on_opening(self):
        old = datetime(2026, 12, 1)
        items = [(f"v{i}", 1000, old, {"avg_viewed_pct": 50}) for i in range(6)] + [("unseen", 30, old, {"avg_viewed_pct": 10})]
        p = report.analyse(self.rows(items), AS_OF)["x"]
        text = " ".join(report.next_steps(p))
        self.assertIn("Too few people", " ".join(report.leave_alone(p)))
        self.assertNotIn("was shown but", text)

    def test_small_channel_is_told_what_leads(self):
        old = datetime(2026, 12, 1)
        items = [("best", 1330, old, {}), ("b", 1015, old, {}), ("c", 1000, old, {}), ("d", 310, old, {}), ("e", 240, old, {})]
        self.assertIn('"best" leads', report.next_steps(report.analyse(self.rows(items), AS_OF)["x"])[0])

    def test_correlation_needs_ten_videos(self):
        old = datetime(2026, 12, 1)
        make = lambda n: report.analyse(self.rows([(str(i), 100 + i, old, {"stayed_pct": 20 + i}) for i in range(n)]), AS_OF)["x"]["signals"]
        self.assertEqual(make(9), [])
        self.assertAlmostEqual(make(10)[0][1], 1.0)

    def test_constant_column_has_no_correlation(self):
        self.assertIsNone(report.spearman([1, 1, 1], [1, 2, 3]))


class EndToEnd(unittest.TestCase):
    def test_history_gives_views_per_hour_and_html_escapes_titles(self):
        d = Path(tempfile.mkdtemp())
        a, h, out = d / "a.csv", d / "h.csv", d / "o.html"
        for stamp, views in (("2026-12-28T21:00", 100), ("2026-12-29T21:00", 340)):
            a.write_text(f"Title,Published,Views\n<script>x</script>,2026-12-20,{views}\n", encoding="utf-8")
            report.main([str(a), "--platform", "tiktok", "--as-of", stamp, "--history", str(h), "--html", str(out), "--out", str(d / "o.md")])
        self.assertIn("+240 views since 12-28 21:00 (10.0/hour)", (d / "o.md").read_text(encoding="utf-8"))
        self.assertNotIn("<script>", out.read_text(encoding="utf-8"))
        self.assertEqual(len(h.read_text(encoding="utf-8").splitlines()), 3)

    def test_sample_report_is_current(self):
        d = Path(tempfile.mkdtemp())
        history = d / "h.csv"
        history.write_bytes((ROOT / "examples/sample-history.csv").read_bytes())
        report.main([str(ROOT / "examples/sample.csv"), "--as-of", "2026-12-29T21:00", "--history", str(history), "--out", str(d / "r.md")])
        self.assertEqual((d / "r.md").read_text(encoding="utf-8"), (ROOT / "examples/sample-report.md").read_text(encoding="utf-8"))


class Links(unittest.TestCase):
    def test_fills_and_reports_missing(self):
        got = links.build("youtube", "channel", {"CHANNEL_ID": "UC" + "x" * 22}, authuser=1)
        self.assertTrue(all("{" not in l["url"] and l["url"].endswith("authuser=1") for l in got))
        self.assertIn("CONTENT_ID", links.build("facebook", "video", {"PAGE_ID": "12345"})[0]["missing"])

    def test_rejects_wrong_ids(self):
        with self.assertRaises(ValueError):
            links.build("youtube", ids={"CHANNEL_ID": "@handle"})

    def test_every_link_is_https_on_an_official_host(self):
        hosts = {"youtube": "studio.youtube.com", "facebook": r"(business|www)\.facebook\.com", "tiktok": r"www\.tiktok\.com"}
        for l in json.loads(links.MAP.read_text(encoding="utf-8"))["links"]:
            self.assertRegex(l["url"], rf"^https://{hosts[l['platform']]}/")
            self.assertTrue(l["fallback"] and l["question"])

    def test_platform_guides_show_only_known_links(self):
        known = {l["url"] for l in json.loads(links.MAP.read_text(encoding="utf-8"))["links"]}
        for guide in (SKILLS / "channel-dashboards/references").glob("*.md"):
            for url in re.findall(r"`(https://[^`]+)`", guide.read_text(encoding="utf-8")):
                self.assertIn(url, known, guide.name)

    def test_links_never_point_at_a_composer(self):
        self.assertNotRegex(links.MAP.read_text(encoding="utf-8"), r"composer|/upload\?|/create")


class Trends(unittest.TestCase):
    RSS = """<rss xmlns:ht="https://trends.google.com/trending/rss"><channel>
      <item><title>new phone</title><ht:approx_traffic>500+</ht:approx_traffic><ht:news_item><ht:news_item_title>An AI phone</ht:news_item_title></ht:news_item></item>
      <item><title>final score</title><ht:approx_traffic>2000+</ht:approx_traffic></item></channel></rss>"""

    def videos(self, views, days=10):
        return [{"title": str(i), "views": v, "days": days} for i, v in enumerate(views)]

    def test_searches_filter_whole_words(self):
        self.assertEqual(len(trends.read_searches(self.RSS)), 2)
        self.assertEqual([r["search"] for r in trends.read_searches(self.RSS, ["ai"])], ["new phone"])
        self.assertEqual(trends.read_searches(self.RSS, ["fin"]), [])

    def test_outlier_is_compared_with_the_others(self):
        got = trends.outliers(self.videos([100, 110, 90, 100, 105, 900]))
        self.assertEqual([(v["title"], v["usual"], v["times"]) for v in got], [("5", 100, 9.0)])

    def test_too_few_or_too_new_videos_give_nothing(self):
        self.assertEqual(trends.outliers(self.videos([100, 100, 100, 900])), [])
        self.assertEqual(trends.outliers(self.videos([100] * 6 + [900], days=1)), [])

    def test_titles_are_cleaned(self):
        self.assertEqual(trends.tidy("a\n\x1b[31m b\u202e"), "a [31m b")


class Repository(unittest.TestCase):
    def test_version_is_the_same_everywhere_and_in_the_changelog(self):
        number, problems = version.problems()
        self.assertEqual(problems, [])
        self.assertTrue(version.problems("v0.0.1")[1])
        self.assertNotIn("## [", version.notes(number))

    def test_release_zip_has_every_skill_with_its_licence(self):
        with zipfile.ZipFile(package.build(Path(tempfile.mkdtemp()))) as z:
            names = z.namelist()
        for skill in SKILLS.glob("*/SKILL.md"):
            self.assertIn(f"{skill.parent.name}/SKILL.md", names)
            self.assertIn(f"{skill.parent.name}/LICENSE", names)
        self.assertFalse([n for n in names if "__pycache__" in n])

    def test_link_check_tells_dead_from_signed_out(self):
        got = {s: check_links.verdict(s) for s in (200, 302, 403, 404, 410, 429, 503)}
        self.assertEqual(got, {200: "ok", 302: "ok", 403: "unsure", 404: "dead", 410: "dead", 429: "unsure", 503: "unsure"})
        self.assertFalse([u for u in check_links.collect() if "{" in u])

    def test_links_between_documents_exist(self):
        for doc in ROOT.glob("*.md"):
            for target in re.findall(r"\]\((?!https?:|#)([^)#]+)", doc.read_text(encoding="utf-8")):
                self.assertTrue((ROOT / target).exists(), f"{doc.name}: {target}")


class SkillFormat(unittest.TestCase):
    def test_frontmatter_and_file_links(self):
        folders = [p.parent for p in SKILLS.glob("*/SKILL.md")]
        self.assertEqual(len(folders), 4)
        for folder in folders:
            text = (folder / "SKILL.md").read_text(encoding="utf-8")
            head = text.split("---")[1]
            name = re.search(r"^name: (.+)$", head, re.M)[1]
            description = re.search(r"^description: (.+)$", head, re.M)[1]
            self.assertEqual(name, folder.name)
            self.assertRegex(name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
            self.assertLessEqual(len(description), 1024, name)
            self.assertNotIn(": ", description, "an unquoted colon breaks YAML")
            self.assertLess(len(text.splitlines()), 500)
            for doc in [folder / "SKILL.md", *folder.glob("references/*.md")]:
                for target in re.findall(r"\]\((?!https?:|#)([^)]+)\)", doc.read_text(encoding="utf-8")):
                    self.assertTrue((doc.parent / target).exists(), f"{doc}: {target}")

    def test_command_line_help(self):
        for script in SKILLS.glob("*/scripts/*.py"):
            self.assertEqual(subprocess.run([sys.executable, str(script), "--help"], capture_output=True).returncode, 0, script)


if __name__ == "__main__":
    unittest.main()
