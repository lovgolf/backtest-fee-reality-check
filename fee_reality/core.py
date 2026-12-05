"""Gross vs net maths for a list of trades. Pure functions, standard library only.

Cost model (simple and stated on purpose):
  every trade pays `fee_bps + slippage_bps` on entry AND on exit, so the round trip costs 2 * (fee + slippage) bps.
  Net trade return = gross trade return - round-trip cost. Returns are added up (not compounded) so the numbers are
  easy to check by hand.
"""
import csv
from dataclasses import dataclass
from typing import Iterable, List, Optional

COST_LADDER_BPS = (0, 2, 5, 10, 25, 50)  # per side, fee + slippage together


@dataclass
class Trade:
    gross_pct: float  # gross return of this trade, in percent


@dataclass
class Result:
    trades: int
    fee_bps: float
    slippage_bps: float
    gross_total_pct: float
    net_total_pct: float
    gross_win_rate: float
    net_win_rate: float
    gross_avg_pct: float
    breakeven_cost_bps_per_side: Optional[float]

    @property
    def cost_per_trade_pct(self) -> float:
        return 2 * (self.fee_bps + self.slippage_bps) / 100

    @property
    def flipped(self) -> bool:
        return self.gross_total_pct > 0 >= self.net_total_pct


def trade_from_prices(entry: float, exit_: float, side: str = "long") -> Trade:
    if entry <= 0:
        raise ValueError("entry price must be positive")
    r = (exit_ - entry) / entry * 100
    s = side.strip().lower()
    if s in ("short", "sell", "s", "-1"):
        r = -r
    elif s not in ("long", "buy", "l", "1", ""):
        raise ValueError(f"unknown side: {side!r}")
    return Trade(r)


def load_trades_csv(path: str) -> List[Trade]:
    """CSV with either a `return_pct` column, or `entry_price` and `exit_price` (+ optional `side`)."""
    out = []
    with open(path, newline="") as fh:
        rows = csv.DictReader(line for line in fh if not line.lstrip().startswith("#"))
        for i, row in enumerate(rows, start=2):
            row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
            try:
                if row.get("return_pct"):
                    out.append(Trade(float(row["return_pct"])))
                else:
                    out.append(trade_from_prices(float(row["entry_price"]), float(row["exit_price"]),
                                                 row.get("side", "long")))
            except (KeyError, ValueError) as exc:
                raise ValueError(f"{path} line {i}: {exc}") from None
    if not out:
        raise ValueError(f"{path}: no trades found")
    return out


def analyse(trades: Iterable[Trade], fee_bps: float, slippage_bps: float = 0.0) -> Result:
    g = [t.gross_pct for t in trades]
    if not g:
        raise ValueError("no trades")
    cost = 2 * (fee_bps + slippage_bps) / 100
    n = [x - cost for x in g]
    gross_total = sum(g)
    # break-even: gross_total - len * 2 * c / 100 = 0  ->  c = gross_total * 100 / (2 * len)
    be = gross_total * 100 / (2 * len(g)) if gross_total > 0 else None
    return Result(len(g), fee_bps, slippage_bps, gross_total, sum(n),
                  100 * sum(x > 0 for x in g) / len(g), 100 * sum(x > 0 for x in n) / len(n),
                  gross_total / len(g), be)


def analyse_summary(gross_return_pct: float, trades: int, fee_bps: float, slippage_bps: float = 0.0) -> Result:
    """When you only know the headline numbers: total gross return % and number of round-trip trades."""
    if trades <= 0:
        raise ValueError("trades must be positive")
    cost_total = trades * 2 * (fee_bps + slippage_bps) / 100
    be = gross_return_pct * 100 / (2 * trades) if gross_return_pct > 0 else None
    return Result(trades, fee_bps, slippage_bps, gross_return_pct, gross_return_pct - cost_total,
                  float("nan"), float("nan"), gross_return_pct / trades, be)


def ladder(gross_total_pct: float, trades: int, steps=COST_LADDER_BPS):
    """Net total % at several per-side cost levels."""
    return [(c, gross_total_pct - trades * 2 * c / 100) for c in steps]
