import numpy as np, pandas as pd
from datetime import time
from bt import data, chain, errors, engine, fills, costs

# 1) size shown at the best bid and ask, near the money, in lots (same sample of days as the spread study)
days = [str(d)[:10] for d in data.trading_days("2020-02-03", "2026-12-18")][::4]
rows = []
for d in days:
    try:
        b = chain.bars("NIFTY", start=d, end=d, expiry=chain.nearest(), strikes=chain.atm(0), timeframe="1min")
    except errors.DataError:
        continue
    df = b.df.reset_index()
    spot = df[df.symbol == "NIFTY 50"].set_index("ts").close
    o = df[df.symbol.str.endswith(("CE", "PE"))].copy()
    c = data.contracts(d).set_index("symbol")
    o = o.join(c[["strike", "lot_size"]], on="symbol")
    o["spot"] = o.ts.map(spot)
    o = o[(o.strike - o.spot).abs() / o.spot < 0.0025]
    o = o[(o.bid > 0) & (o.ask > 0) & (o.ts.dt.hour * 60 + o.ts.dt.minute < 930)]
    o["bid_lots"], o["ask_lots"] = o.bid_qty / o.lot_size, o.ask_qty / o.lot_size
    o["year"] = o.ts.dt.year
    rows.append(o[["year", "bid_lots", "ask_lots", "lot_size"]])
s = pd.concat(rows)
g = s.groupby("year")
print(pd.DataFrame({"rows": g.size(), "lot_size": g.lot_size.median(), "bid_lots_med": g.bid_lots.median(), "ask_lots_med": g.ask_lots.median(),
                    "bid_lots_p10": g.bid_lots.quantile(.1), "ask_lots_p10": g.ask_lots.quantile(.1),
                    "share_under_1_lot": g.apply(lambda x: ((x.bid_lots < 1) | (x.ask_lots < 1)).mean() * 100)}).round(2).to_string())
