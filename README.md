# bckstage examples: backtest Indian F&O from your AI agent

[bckstage](https://bckstage.dev) is a hosted backtesting service for Indian futures and options,
used from AI agents (Claude, ChatGPT, Cursor, Claude Code) over MCP. You describe a strategy, the
agent writes Python, and it runs in a private sandbox next to the market data:

- **NSE F&O** tick data and 1-minute bars from February 2020, updated every night (no NSE trading day
  missing up to 18 December 2026)
- **BSE F&O** (Sensex, Bankex) from June 2025 to May 2026
- **MCX** commodity futures and options from June 2025
- **Index and stock spot** 1-minute prices for the F&O underlyings
- Bars of any size built from ticks, option chains by expiry and strike, real lot sizes per
  contract and date, exchange settlement prices at expiry, trading hours by date, and Indian
  statutory costs (STT, exchange fees, stamp duty, GST, SEBI fees)

This repository holds runnable examples. Each one is copied from the
[bckstage guides](https://bckstage.dev/docs), where every example is executed by the test suite.

## Connect your agent

The server address is `https://mcp.bckstage.dev/mcp` (Streamable HTTP, OAuth sign-in).

| Agent | How |
|---|---|
| Claude | Settings, Connectors, Add custom connector, paste the address, sign in |
| Claude Code | `claude mcp add --transport http bckstage https://mcp.bckstage.dev/mcp`, then `/mcp` to sign in |
| ChatGPT | Settings, Connectors, add a connector with the address (needs a plan that allows custom connectors) |
| Cursor | add `{"mcpServers": {"bckstage": {"url": "https://mcp.bckstage.dev/mcp"}}}` to `~/.cursor/mcp.json` |
| Any MCP client | give it the address; it opens a browser window to sign in |

**Claude Code plugin:** `/plugin install bckstage --marketplace rahulthakkar00/bckstage-examples` adds the
connection and a `/bckstage:backtest` skill. What it does is in [plugins/bckstage](plugins/bckstage).

Sign-up is free and comes with 5,000 credits. Data is bought per instrument per day with credits;
your agent quotes the price first and buys only after you agree. Details:
[bckstage.dev/pricing](https://bckstage.dev/pricing).

## Examples

| File | Strategy | Market |
|---|---|---|
| [01_ema_crossover_nifty_futures.py](examples/01_ema_crossover_nifty_futures.py) | 9/21 EMA crossover, 1-minute bars | NSE Nifty futures |
| [02_opening_range_breakout_nifty.py](examples/02_opening_range_breakout_nifty.py) | 15-minute opening-range breakout, stop-loss order, square-off | NSE Nifty futures |
| [03_nifty_short_straddle.py](examples/03_nifty_short_straddle.py) | short ATM straddle 09:20 to 15:00, two legs filled together | NSE Nifty weekly options |
| [04_sensex_options_bse.py](examples/04_sensex_options_bse.py) | load a full Sensex option chain with lot sizes | BSE Sensex options |
| [05_mcx_crude_oil_futures.py](examples/05_mcx_crude_oil_futures.py) | buy and hold, settled at the due date rate | MCX crude oil futures |

They are written as notebook cells: the last line of a cell is shown as its result. To run one,
ask your agent, for example:

> Use bckstage to run examples/03_nifty_short_straddle.py from github.com/rahulthakkar00/bckstage-examples and show me the trades.

Or just describe what you want:

> Use bckstage to backtest a 9/21 EMA crossover on Nifty near-month futures with 1-minute bars for
> the last month of data. Cross the spread and fill on the next bar. Show me the trades and the
> equity curve.

> Backtest selling a Nifty 1-strike-OTM strangle on the nearest weekly expiry at 09:30 each day,
> exit at 15:15 or when the premium doubles. Fill at the touch on the next bar, Rs 20 brokerage per
> order. Compare 2023, 2024 and 2025.

> Load MCX crude oil futures for the last three months as 5-minute bars and plot the overnight
> session (17:00 onwards) returns.

## Things the engine never assumes for you

`engine.run` requires `fill=` (what price and when an order fills) and `costs=` (which charges
apply): there are no hidden defaults. Lot sizes come from the contract, positions open at expiry are
settled at the exchange's price, and nothing is rolled automatically. What the data and engine do not
cover is listed in [known limits](https://bckstage.dev/docs/limits).

## Guides

[Start](https://bckstage.dev/docs/start) ·
[First backtest](https://bckstage.dev/docs/first_backtest) ·
[Strategies](https://bckstage.dev/docs/strategies) ·
[Options](https://bckstage.dev/docs/options) ·
[Fills and costs](https://bckstage.dev/docs/fills_costs) ·
[Trading hours](https://bckstage.dev/docs/hours) ·
[BSE and MCX](https://bckstage.dev/docs/bse_mcx) ·
[Walk-forward and research](https://bckstage.dev/docs/research) ·
[Charts](https://bckstage.dev/docs/charts) ·
[FAQ](https://bckstage.dev/faq)

The examples are MIT licensed. Market data is not included in this repository. Backtests are not
investment advice.
