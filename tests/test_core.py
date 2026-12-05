import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fee_reality import Trade, analyse, analyse_summary, ladder, load_trades_csv, trade_from_prices  # noqa: E402

EXAMPLE = os.path.join(os.path.dirname(__file__), "..", "examples", "synthetic_scalper_trades.csv")


class Core(unittest.TestCase):
    def test_prices(self):
        self.assertAlmostEqual(trade_from_prices(100, 101).gross_pct, 1.0)
        self.assertAlmostEqual(trade_from_prices(100, 101, "short").gross_pct, -1.0)
        with self.assertRaises(ValueError):
            trade_from_prices(100, 101, "sideways")

    def test_cost_maths(self):
        r = analyse([Trade(0.5), Trade(0.5)], fee_bps=10, slippage_bps=5)  # 0.30% per round trip
        self.assertAlmostEqual(r.net_total_pct, 0.4)
        self.assertAlmostEqual(r.breakeven_cost_bps_per_side, 25.0)
        self.assertFalse(r.flipped)

    def test_flip(self):
        r = analyse([Trade(0.1)] * 10, fee_bps=10)
        self.assertTrue(r.flipped)
        self.assertEqual(r.net_win_rate, 0.0)

    def test_summary_matches_trade_mode(self):
        a = analyse([Trade(0.2)] * 50, 7, 3)
        b = analyse_summary(10.0, 50, 7, 3)
        self.assertAlmostEqual(a.net_total_pct, b.net_total_pct)
        self.assertAlmostEqual(a.breakeven_cost_bps_per_side, b.breakeven_cost_bps_per_side)

    def test_ladder(self):
        self.assertEqual(ladder(10, 100, (0, 5)), [(0, 10), (5, 0)])

    def test_loser_has_no_breakeven(self):
        self.assertIsNone(analyse([Trade(-1)], 0).breakeven_cost_bps_per_side)

    def test_csv_formats(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as fh:
            fh.write("# comment\nreturn_pct\n1.5\n-0.5\n")
        self.assertEqual([t.gross_pct for t in load_trades_csv(fh.name)], [1.5, -0.5])
        os.unlink(fh.name)
        self.assertEqual(len(load_trades_csv(EXAMPLE)), 300)

    def test_bad_csv_line_reported(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as fh:
            fh.write("entry_price,exit_price\n100,abc\n")
        with self.assertRaisesRegex(ValueError, "line 2"):
            load_trades_csv(fh.name)
        os.unlink(fh.name)


if __name__ == "__main__":
    unittest.main()
