"""Nifty short straddle: sell the at-the-money call and put at 09:20 on the nearest
weekly expiry, buy back at 15:00. Both legs fill together or not at all.

Run it inside a bckstage session: ask your AI agent to run this file with bckstage, or paste
it into an `exec` cell. It reads only data your account owns: the agent quotes the price in
credits first (quote_data) and buys only after you agree. Guide: https://bckstage.dev/docs/options
"""
from datetime import time
from bt import chain, costs, data, engine, fills, results

bars = chain.bars("NIFTY", start="2026-10-26", end="2026-10-27",
                  expiry=chain.nearest(),          # the nearest expiry on each day
                  strikes=chain.atm(1),            # at-the-money and 1 strike each side
                  timeframe="1min")


class ShortStraddle:
    """Each day at 09:20 sell one lot of the at-the-money call and put. Buy back at 15:00."""

    def on_start(self, ctx):
        self.entered_on = None

    def on_bar(self, ctx, bars):
        now, today = ctx.ts.time(), ctx.ts.date()
        if self.entered_on != today and now >= time(9, 20) and now < time(15, 0) and "NIFTY-I" in bars:
            ce, pe = ctx.chain("NIFTY").straddle(bars["NIFTY-I"].close)
            ctx.order_legs([(ce, "sell", 1), (pe, "sell", 1)], tag="entry")
            self.entered_on = today
        elif now >= time(15, 0) and ctx.positions() and not ctx.open_orders():
            legs = [(symbol, "buy" if qty < 0 else "sell", abs(qty) // ctx.lot_size(symbol))
                    for symbol, qty in ctx.positions().items()]
            ctx.order_legs(legs, tag="exit")


run = engine.run(ShortStraddle(), bars, fill=fills.Fill(price="touch", timing="next_bar"),
                 costs=costs.NSECosts(), capital=500_000)
run_id = results.save("nifty_short_straddle_0920", run, tags=["options"])
run.trades[["symbol", "side", "qty", "entry_time", "entry_price", "exit_time", "exit_price", "pnl_net"]]
