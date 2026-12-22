# NIFTY option bid-ask spreads, 2020 to 2026

These scripts produce the figures on https://bckstage.dev/research/nifty-option-bid-ask-spread.
Each one runs as written as a bckstage job (`submit_job`), with the `bt` library next to the data.

| Script | What it prints |
|---|---|
| `spreads.py` | The spread of NIFTY nearest-expiry options, in points and in % of the mid quote. It is grouped by year, distance from the index, time of day, days to expiry and option price. Sample: one trading day in four, 3 Feb 2020 to 17 Dec 2026, end-of-minute best bid and ask, strikes within ten of each day's high-low range. Runs in about 6 minutes. |
| `size_at_best.py` | The quantity shown at the best bid and ask near the money, in lots, using each contract's own lot size. |
| `straddle_mid_vs_touch.py` | A 9:20 NIFTY straddle sold and bought back at 15:15 in 2026, filled at the mid quote and at the bid and ask. The difference is what paying the spread cost. No charges, so the spread's effect stands alone. |

These are measurements and a backtest, not advice. The quotes are the best bid and ask that our data vendor recorded. Depth beyond the best level is not recorded.

Note (22 Dec 2026): `data.trading_days` currently also returns NSE holidays on which only MCX traded. On those days `chain.bars` finds no NIFTY options; `spreads.py` and `size_at_best.py` skip them (the `DataError` branch), so 5 of the 431 sampled dates are left out. A fix is under way. Once it is live, those dates won't appear at all and the figures won't change.
