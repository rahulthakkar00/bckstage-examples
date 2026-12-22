import numpy as np, pandas as pd
from datetime import time
from bt import data, chain, errors, engine, fills, costs

# 2) the same strategy filled at the mid and at the touch: what paying the spread costs
class Straddle:
    def on_start(self, ctx):
        self.day = None
    def on_bar(self, ctx, bars):
        now, today = ctx.ts.time(), ctx.ts.date()
        held = {s: q for s, q in ctx.positions().items() if q}
        if self.day != today and time(9, 20) <= now < time(9, 30) and "NIFTY-I" in bars and not held:
            try:
                ce, pe = ctx.chain("NIFTY").straddle(bars["NIFTY-I"].close)
            except errors.DataError:
                return
            ctx.order_legs([(ce, "sell", 1), (pe, "sell", 1)], tag="entry")
            self.day = today
        elif held and not ctx.open_orders() and now >= time(15, 15):
            ctx.order_legs([(s, "buy", abs(q) // ctx.lot_size(s)) for s, q in held.items()], tag="exit")

out = {}
for name, f in [("mid", fills.Fill(price="mid", timing="next_bar")), ("touch", fills.Fill(price="touch", timing="next_bar"))]:
    tr = []
    for month in pd.period_range("2026-01", "2026-12", freq="M"):
        start, end = str(month.start_time.date()), str(min(month.end_time, pd.Timestamp("2026-12-17")).date())
        bars = chain.bars("NIFTY", start=start, end=end, expiry=chain.nearest(), strikes=chain.atm(2), timeframe="1min")
        tr.append(engine.run(Straddle(), bars, fill=f, costs=costs.ZeroCosts(), capital=500_000).trades)
    t = pd.concat(tr)
    t["day"] = pd.to_datetime(t.entry_time).dt.date
    t["prem_pts"] = t.entry_price
    out[name] = t
for name, t in out.items():
    d = t.groupby("day").agg(gross=("pnl_net", "sum"), slip=("slippage", "sum"), prem=("prem_pts", "sum"), qty=("qty", "first"))
    print(name, "days", len(d), "gross", round(d.gross.sum()), "slippage col", round(d.slip.sum()), "median premium pts", round(d.prem.median(), 2), "qty", d.qty.median())
m, k = out["mid"].groupby("day").pnl_net.sum(), out["touch"].groupby("day").pnl_net.sum()
j = pd.concat([m, k], axis=1, keys=["mid", "touch"]).dropna()
diff = j.mid - j.touch
qty = out["touch"].groupby("day").qty.first().reindex(j.index)
print("days both", len(j), "spread paid total", round(diff.sum()), "per day median", round(diff.median(), 1), "per unit median pts", round((diff / qty).median(), 2), "p90 pts", round((diff / qty).quantile(.9), 2))
print(out["touch"].columns.tolist())
