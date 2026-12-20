"""Regression checks for the published analysis and controls on future exports."""
import unittest
from decimal import Decimal as D

from analysis import bridge, check_template, rates, read_model
from validate_sources import integer, key, rate, unique


class SavedViewReview(unittest.TestCase):
    def test_rate_decomposition(self):
        start, traffic, conversion, end, _ = bridge(rates())
        self.assertEqual((start, traffic, conversion, end),
                         (D('612.696'), D('5.210'), D('-46.254'), D('571.652')))
        self.assertEqual(start + traffic + conversion, end)

    def test_cost_parity_and_rounding(self):
        start, _, _, end, (low, base, high) = bridge(rates())
        self.assertAlmostEqual((1 - base) / end, 1 / start)
        self.assertEqual([round(x * 100, 2) for x in [low, base, high]],
                         [D('6.43'), D('6.70'), D('6.96')])

    def test_import_sources(self):
        columns = check_template(*read_model())
        self.assertEqual([len(v) for v in columns.values()], [7, 7, 6, 7])
        self.assertIn('total_budget', columns['campaigns'])
        self.assertNotIn('spend', columns['campaigns'])

    def test_changed_filter_direction_is_detected(self):
        model, pages = read_model()
        rel = next(r for r in model['relationships'] if r['toTable'] == 'campaigns')
        rel['crossFilteringBehavior'] = 'bothDirections'
        with self.assertRaisesRegex(ValueError, 'filter direction'):
            check_template(model, pages)

    def test_denominators(self):
        self.assertEqual(rate(0, 0), 'undefined')
        self.assertEqual(rate(0, 1), '0.00%')

    def test_key_validation(self):
        with self.assertRaises(ValueError):
            unique({key('ID')}, key('id'), 'users', 3)
        with self.assertRaises(ValueError):
            integer(str(2**63))


if __name__ == '__main__':
    unittest.main()
