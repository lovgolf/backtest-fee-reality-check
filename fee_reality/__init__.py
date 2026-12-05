"""How fees and slippage turn a 'winning' backtest into a loser."""
from .core import Result, Trade, analyse, analyse_summary, ladder, load_trades_csv, trade_from_prices

__all__ = ["Result", "Trade", "analyse", "analyse_summary", "ladder", "load_trades_csv", "trade_from_prices"]
__version__ = "0.1.0"
