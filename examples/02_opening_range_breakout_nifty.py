"""Opening-range breakout on Nifty futures: buy above the first 15 minutes' high,
30-point stop-loss as a resting stop order, square off 10 minutes before the close.

Run it inside a bckstage session: ask your AI agent to run this file with bckstage, or paste
it into an `exec` cell. It reads only data your account owns: the agent quotes the price in
credits first (quote_data) and buys only after you agree. Guide: https://bckstage.dev/docs/strategies
"""
import pandas as pd
from bt import costs, data, engine, fills


class OpeningRangeBreakout:
    """Buy one lot when price closes above the first 15 minutes' high. Stop 30 points below the
    entry. Flat 10 minutes before the close."""
    SYMBOL = "NIFTY-I"

    def on_start(self, ctx):
        self.day, self.range_high, self.traded, self.stop_id = None, None, False, None

    def on_bar(self, ctx, bars):
        if self.SYMBOL not in bars:
            return
        bar = bars[self.SYMBOL]
        opens, closes = ctx.session(self.SYMBOL)             # today's hours; they differ by date
        if ctx.ts.date() != self.day:                        # first bar of a new day
            self.day, self.range_high, self.traded, self.stop_id = ctx.ts.date(), None, False, None
        if ctx.ts < opens + pd.Timedelta("15min"):
            self.range_high = max(self.range_high or bar.high, bar.high)
            return
        if ctx.ts >= closes - pd.Timedelta("10min"):         # square-off is the strategy's job
            if self.stop_id is not None:
                ctx.cancel(self.stop_id)
                self.stop_id = None
            if ctx.position(self.SYMBOL):
                ctx.order(self.SYMBOL, qty=-ctx.position(self.SYMBOL), tag="square_off")
            return
        if not self.traded and not ctx.open_orders() and bar.close > self.range_high:
            ctx.buy(self.SYMBOL, lots=1, tag="breakout")
            self.traded = True

    def on_fill(self, ctx, fill):
        if fill.side == "buy":                               # protect the new position
            self.stop_id = ctx.sell(self.SYMBOL, lots=1, type="stop",
                                    stop=fill.price - ctx.params["stop_points"], tag="stop_loss")
        else:
            self.stop_id = None


bars = data.bars(["NIFTY-I"], "2026-10-26", "2026-10-28", timeframe="1min")
run = engine.run(OpeningRangeBreakout(), bars,
                 fill=fills.Fill(price="touch", timing="next_bar"), costs=costs.NSECosts(),
                 capital=500_000, params={"stop_points": 30})
run.trades[["symbol", "side", "qty", "entry_time", "entry_price", "exit_time", "exit_price", "pnl_net"]]
