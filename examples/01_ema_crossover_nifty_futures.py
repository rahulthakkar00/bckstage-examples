"""EMA crossover (9/21) on Nifty near-month futures, 1-minute bars.
One lot, always in the market; conservative fill (cross the spread, next bar), statutory NSE costs.

Run it inside a bckstage session: ask your AI agent to run this file with bckstage, or paste
it into an `exec` cell. It reads only data your account owns: the agent quotes the price in
credits first (quote_data) and buys only after you agree. Guide: https://bckstage.dev/docs/first_backtest
"""
import json
from bt import costs, data, engine, fills, results


class EmaCross:
    """Long when the fast EMA is above the slow EMA, short when below. 1 lot."""

    def on_bar(self, ctx, bars):
        p = ctx.params
        h = ctx.history("NIFTY-I", p["slow"] * 3)
        if len(h) < p["slow"]:
            return
        fast = h["close"].ewm(span=p["fast"]).mean().iloc[-1]
        slow = h["close"].ewm(span=p["slow"]).mean().iloc[-1]
        target = 1 if fast > slow else -1
        lot = ctx.lot_size("NIFTY-I")
        diff = target * lot - ctx.position("NIFTY-I")
        if diff and not ctx.open_orders():
            ctx.order("NIFTY-I", qty=diff)


bars = data.bars(["NIFTY-I"], start="2026-10-26", end="2026-10-28", timeframe="1min")
run = engine.run(EmaCross(), bars,
                 fill=fills.Fill(price="touch", timing="next_bar"),   # cross the spread, next bar
                 costs=costs.NSECosts(),                              # statutory charges, no brokerage
                 capital=500_000, params={"fast": 9, "slow": 21})
run_id = results.save("ema_cross_nifty_v1", run, params={"fast": 9, "slow": 21}, tags=["example"])
s = run.summary()
print(json.dumps({k: s[k] for k in ("total_return", "sharpe", "max_drawdown", "trade_count")}, indent=2))
