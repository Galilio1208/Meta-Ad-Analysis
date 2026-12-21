"""Regression tests of rounding boundaries and screenshot transcription."""
import unittest

from refresh_dashboard import PAGE, format_rates, payload, read, rendered


class FormatAnalysis(unittest.TestCase):
    def test_whole_report_and_format_sign(self):
        all_ads, carousel, image, stories, video = payload()
        self.assertEqual([round(100 * r["discount"][1], 2) for r in payload()],
                         [6.7, -3.39, 7.02, 9.23, 14.52])
        self.assertLess(carousel["discount"][2], 0)
        self.assertGreater(video["discount"][0], 0)
        self.assertEqual(all_ads["events"], [612.696, 571.652])

    def test_parity_and_rounding(self):
        for r in payload():
            f, i = r["events"]
            low, center, high = r["discount"]
            self.assertAlmostEqual((1 - center) / i, 1 / f)
            self.assertLess(low, center)
            self.assertGreater(high, center)

    def test_invalid_screenshot_rows(self):
        rows = read("saved_formats.csv")
        with self.assertRaises(ValueError):
            format_rates(rows + [rows[0]])
        with self.assertRaises(ValueError):
            format_rates(rows[1:])
        rows[0]["purchases_per_impression_pct"] = "0.01"
        with self.assertRaises(ValueError):
            format_rates(rows)

    def test_dashboard_matches_current_inputs(self):
        self.assertEqual(rendered(payload()), PAGE.read_text(encoding="utf-8"))
