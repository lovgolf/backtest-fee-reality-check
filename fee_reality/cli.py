"""fee-reality: show how fees and slippage change a backtest's result."""
import argparse
import math
import sys

from .core import analyse, analyse_summary, ladder, load_trades_csv


def render(res, title: str) -> str:
    lines = [title,
             f"  trades:                {res.trades}",
             f"  cost per side:         {res.fee_bps:g} bps fee + {res.slippage_bps:g} bps slippage "
             f"= {res.cost_per_trade_pct:.2f}% per round trip",
             f"  average gross trade:   {res.gross_avg_pct:+.3f}%",
             f"  gross total:           {res.gross_total_pct:+.2f}%",
             f"  net total:             {res.net_total_pct:+.2f}%"]
    if not math.isnan(res.gross_win_rate):
        lines.append(f"  win rate gross -> net: {res.gross_win_rate:.1f}% -> {res.net_win_rate:.1f}%")
    if res.breakeven_cost_bps_per_side is not None:
        lines.append(f"  break-even cost:       {res.breakeven_cost_bps_per_side:.1f} bps per side "
                     "(fee + slippage). Above this the strategy loses money.")
    else:
        lines.append("  break-even cost:       none: it already loses before costs")
    if res.flipped:
        lines.append("  >> FEES FLIP THIS WINNER INTO A LOSER <<")
    lines.append("\n  Net total at other per-side costs:")
    for c, net in ladder(res.gross_total_pct, res.trades):
        lines.append(f"    {c:>3} bps/side -> {net:+8.2f}%")
    lines.append("\nReturns are summed, not compounded. Not financial advice.")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="fee-reality", description="Gross vs net backtest check (fees + slippage).")
    ap.add_argument("csv", nargs="?", help="trades CSV (return_pct, or entry_price,exit_price[,side])")
    ap.add_argument("--gross", type=float, help="instead of a CSV: total gross return in %%")
    ap.add_argument("--trades", type=int, help="instead of a CSV: number of round-trip trades")
    ap.add_argument("--fee-bps", type=float, default=10.0, help="fee per side in basis points (default 10 = 0.10%%)")
    ap.add_argument("--slippage-bps", type=float, default=5.0, help="slippage per side in bps (default 5)")
    a = ap.parse_args(argv)
    if a.csv:
        res = analyse(load_trades_csv(a.csv), a.fee_bps, a.slippage_bps)
        title = f"Fee reality check: {a.csv}"
    elif a.gross is not None and a.trades:
        res = analyse_summary(a.gross, a.trades, a.fee_bps, a.slippage_bps)
        title = f"Fee reality check: {a.gross:+g}% gross over {a.trades} trades"
    else:
        ap.error("give a CSV, or --gross and --trades")
    print(render(res, title))
    return 0


if __name__ == "__main__":
    sys.exit(main())
