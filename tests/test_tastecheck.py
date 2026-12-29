import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tastecheck.cli import extract_tokens, main, scan_paths
from tastecheck.moves import MOVES, move_names, render_move
from tastecheck.rules import RULES, contrast_ratio, grade, scan_text, score

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rules_in(text, path="page.html"):
    findings, _ = scan_text(text, path)
    return {item.rule for item in findings}


class MoveTests(unittest.TestCase):
    def test_eighteen_moves(self):
        self.assertEqual(len(MOVES), 18)

    def test_every_move_complete(self):
        for name, move in MOVES.items():
            self.assertTrue(move["intent"], name)
            self.assertGreaterEqual(len(move["steps"]), 4, name)
            self.assertTrue(move["avoid"], name)
            self.assertTrue(move["check"], name)

    def test_render_move_names_target(self):
        text = render_move("amplify", "the pricing section")
        self.assertIn("amplify: the pricing section", text)
        self.assertIn("## Steps", text)

    def test_move_names_sorted(self):
        self.assertEqual(move_names(), sorted(MOVES))


class ContrastTests(unittest.TestCase):
    def test_black_on_white_is_max(self):
        self.assertAlmostEqual(contrast_ratio("#000000", "#ffffff"), 21.0, places=1)

    def test_same_color_is_one(self):
        self.assertAlmostEqual(contrast_ratio("#336699", "#336699"), 1.0, places=5)

    def test_short_hex(self):
        self.assertIsNotNone(contrast_ratio("#000", "#fff"))

    def test_bad_hex_returns_none(self):
        self.assertIsNone(contrast_ratio("red", "#fff"))


class RuleTests(unittest.TestCase):
    def test_thirty_two_rules(self):
        self.assertEqual(len(RULES), 32)

    def test_sloppy_example_flags_many(self):
        with open(os.path.join(ROOT, "examples", "sloppy.html")) as handle:
            found = rules_in(handle.read())
        for expected in ("missing-lang", "missing-viewport", "missing-title",
                         "purple-blue-gradient", "skipped-heading", "nested-card",
                         "missing-alt", "dead-link", "vague-link-text", "lorem-ipsum",
                         "slop-phrase", "tiny-text", "low-contrast", "outline-removed",
                         "small-tap-target", "default-font-only"):
            self.assertIn(expected, found)

    def test_clean_example_is_clean(self):
        with open(os.path.join(ROOT, "examples", "clean.html")) as handle:
            findings, _ = scan_text(handle.read(), "clean.html")
        self.assertEqual(findings, [])
        self.assertEqual(score(findings), 100)

    def test_multiple_h1(self):
        text = '<html lang="en"><head><meta name="viewport" content="x"><title>t</title></head><body><h1>a</h1><h1>b</h1></body></html>'
        self.assertIn("multiple-h1", rules_in(text))

    def test_waiver_suppresses_and_marks_used(self):
        text = ("<!-- tastecheck-disable lorem-ipsum: sample data on purpose -->\n"
                "<p>Lorem ipsum</p>\n")
        findings, ignores = scan_text(text, "page.html")
        self.assertNotIn("lorem-ipsum", {item.rule for item in findings})
        self.assertTrue(ignores[0]["used"])

    def test_unused_waiver_reported(self):
        text = "<!-- tastecheck-disable lorem-ipsum: nothing here -->\n<p>Real copy</p>\n"
        _, ignores = scan_text(text, "page.html")
        self.assertFalse(ignores[0]["used"])

    def test_score_deducts_by_severity(self):
        findings, _ = scan_text("<p style='x'>Lorem ipsum</p>", "page.html")
        self.assertLess(score(findings), 100)
        self.assertGreaterEqual(score(findings), 0)

    def test_grade_bands(self):
        self.assertEqual(grade(95), "Ship ready")
        self.assertEqual(grade(80), "Close, polish the list")
        self.assertEqual(grade(60), "Needs a focused pass")
        self.assertEqual(grade(20), "Rework before shipping")

    def test_fixed_wide_width(self):
        self.assertIn("fixed-wide-width", rules_in(".wrap { width: 1600px; }", "a.css"))

    def test_reduced_motion_respected(self):
        text = ".a { transition: all 200ms; }\n@media (prefers-reduced-motion: reduce) { .a { transition: none; } }"
        self.assertNotIn("no-reduced-motion", rules_in(text, "a.css"))


class CliTests(unittest.TestCase):
    def test_detect_clean_exit_zero(self):
        self.assertEqual(main(["detect", os.path.join(ROOT, "examples", "clean.html")]), 0)

    def test_detect_sloppy_exit_two(self):
        self.assertEqual(main(["detect", os.path.join(ROOT, "examples", "sloppy.html")]), 2)

    def test_detect_missing_exit_one(self):
        self.assertEqual(main(["detect", os.path.join(ROOT, "nope.html")]), 1)

    def test_moves_command(self):
        self.assertEqual(main(["moves"]), 0)

    def test_rules_command(self):
        self.assertEqual(main(["rules"]), 0)

    def test_demo_command(self):
        self.assertEqual(main(["demo"]), 0)

    def test_init_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "BRIEF.md")
            self.assertEqual(main(["init", "--out", out]), 0)
            with open(out) as handle:
                first = handle.read()
            self.assertEqual(main(["init", "--out", out]), 0)
            with open(out) as handle:
                self.assertEqual(handle.read(), first)

    def test_extract_tokens(self):
        tokens, errors = extract_tokens([os.path.join(ROOT, "examples", "clean.html")])
        self.assertEqual(errors, [])
        self.assertIn("#1c1917", tokens["colors"])

    def test_scan_paths_directory(self):
        files, findings, ignores, errors = scan_paths([os.path.join(ROOT, "examples")])
        self.assertEqual(len(files), 2)
        self.assertEqual(errors, [])
        self.assertTrue(findings)

    def test_json_report_shape(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "report.json")
            code = main(["detect", os.path.join(ROOT, "examples", "sloppy.html"),
                         "--json", "--out", out])
            self.assertEqual(code, 2)
            with open(out) as handle:
                payload = json.load(handle)
            self.assertIn("score", payload)
            self.assertTrue(payload["findings"])
            self.assertIn("fix", payload["findings"][0])


if __name__ == "__main__":
    unittest.main()
