![banner](assets/banner.png)

# backtest-fee-reality-check

[![tests](https://github.com/lovgolf/backtest-fee-reality-check/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/lovgolf/backtest-fee-reality-check/actions/workflows/tests.yml) ![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

Many "winning" strategies only win before costs. This tool puts fees and slippage back in and shows:

- gross vs net total return
- win rate before and after costs
- the **break-even cost**: how many basis points per side (fee + slippage) the strategy can survive
- a table of net results at 0, 2, 5, 10, 25 and 50 bps per side
- a loud warning when costs flip a winner into a loser

Python standard library only. Nothing connects to an exchange.

## Quickstart

```bash
git clone https://github.com/lovgolf/backtest-fee-reality-check && cd backtest-fee-reality-check && python -m fee_reality examples/synthetic_scalper_trades.csv
```

Your own trades:

```bash
# CSV with a return_pct column, or entry_price,exit_price[,side] columns (side = long/short)
python -m fee_reality my_trades.csv --fee-bps 10 --slippage-bps 5

# only have the headline numbers? total gross % and number of round trips
python -m fee_reality --gross 40 --trades 250 --fee-bps 10 --slippage-bps 5

python -m unittest discover -s tests -v
```

1 basis point (bps) = 0.01%. A 0.10% taker fee is 10 bps per side, so 20 bps for a round trip before slippage.

## Real output

The CSV in `examples/` is **synthetic example data**, made with a random number generator (300 made-up trades with a
small +0.08% average edge). It is not a real strategy and not real trades.

```text
Fee reality check: examples/synthetic_scalper_trades.csv
  trades:                300
  cost per side:         10 bps fee + 5 bps slippage = 0.30% per round trip
  average gross trade:   +0.084%
  gross total:           +25.31%
  net total:             -64.69%
  win rate gross -> net: 58.7% -> 34.3%
  break-even cost:       4.2 bps per side (fee + slippage). Above this the strategy loses money.
  >> FEES FLIP THIS WINNER INTO A LOSER <<

  Net total at other per-side costs:
      0 bps/side ->   +25.31%
      2 bps/side ->   +13.31%
      5 bps/side ->    -4.69%
     10 bps/side ->   -34.69%
     25 bps/side ->  -124.69%
     50 bps/side ->  -274.69%

Returns are summed, not compounded. Not financial advice.
```

Headline-numbers mode:

```text
Fee reality check: +40% gross over 250 trades
  trades:                250
  cost per side:         10 bps fee + 5 bps slippage = 0.30% per round trip
  average gross trade:   +0.160%
  gross total:           +40.00%
  net total:             -35.00%
  break-even cost:       8.0 bps per side (fee + slippage). Above this the strategy loses money.
  >> FEES FLIP THIS WINNER INTO A LOSER <<

  Net total at other per-side costs:
      0 bps/side ->   +40.00%
      2 bps/side ->   +30.00%
      5 bps/side ->   +15.00%
     10 bps/side ->   -10.00%
     25 bps/side ->   -85.00%
     50 bps/side ->  -210.00%

Returns are summed, not compounded. Not financial advice.
```

## Limits

- Simple cost model: the same fee and slippage on every entry and exit. Real slippage grows with size and falls with
  liquidity, and funding rates, borrow costs and network fees are not included.
- Returns are summed, not compounded, so you can check them by hand. Compounding makes losses worse, not better.
- It can't tell you if the gross edge itself is real. Check for lookahead bias and overfitting too.

## Disclaimer

For education and research only. **Not financial advice.** No profit is promised or implied.

## More free tools

Read-only research tools from the same author. None of them trade, sign or need a wallet.

- [solana-token-safety-check](https://github.com/lovgolf/solana-token-safety-check): mint/freeze authority, transfer fee, LP locked %, top holders for any Solana token
- [liquidity-volume-check](https://github.com/lovgolf/liquidity-volume-check): 24h volume vs pool liquidity, with a wash-volume warning
- [trading-repo-safety-scanner](https://github.com/lovgolf/trading-repo-safety-scanner): scan a "free trading bot" repo for key-stealing code before you run it
- [lookahead-bias-checker](https://github.com/lovgolf/lookahead-bias-checker): find backtests that secretly use tomorrow's price
- [awesome-solana-token-safety](https://github.com/lovgolf/awesome-solana-token-safety): free checks to run before buying a Solana token, and their limits
- [solana-copytrade-wallet-grader](https://github.com/lovgolf/solana-copytrade-wallet-grader): grade whether copying a Solana wallet would still pay when you arrive late
- [solana-rugcheck-toolkit](https://github.com/lovgolf/solana-rugcheck-toolkit) · [honest-crypto-backtester](https://github.com/lovgolf/honest-crypto-backtester) · [paper-trading-bot-template](https://github.com/lovgolf/paper-trading-bot-template) · [crypto-trading-research-notes](https://github.com/lovgolf/crypto-trading-research-notes)

## License

MIT, see [LICENSE](LICENSE).
