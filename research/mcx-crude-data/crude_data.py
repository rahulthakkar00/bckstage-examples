"""MCX crude oil: what the data holds, 2 Jun 2025 to 18 Dec 2026. Prints the figures on
https://bckstage.dev/research/mcx-crude-oil-data (snapshot b1-20261221-otherday).
Part 1 reads 1-minute bars of the near-month future (needs that data). Part 2 reads only the free catalog."""
import pandas as pd
from bt import data

pd.set_option("display.width", 220)
SYM = "MCX:CRUDEOIL-I"                     # the near-month future, 100 barrels a lot
b = data.bars([SYM], "2025-06-02", "2026-12-18", timeframe="1min").df.reset_index()
print("days", b.ts.dt.date.nunique(), "first", b.ts.min(), "last", b.ts.max())
vol_total = b.volume.sum()
q = b[(b.bid > 0) & (b.ask > 0)].copy()
q["sp"] = q.ask - q.bid
q["pct"] = 100 * q.sp / ((q.ask + q.bid) / 2)
q["hour"] = q.ts.dt.hour
print("minutes with both quotes", len(q), "of", len(b))
print("spread (rupees a barrel): median", q.sp.median(), "p90", q.sp.quantile(.9), "p99", q.sp.quantile(.99), "| median % of price", round(q.pct.median(), 4))
g = q.groupby("hour")
print(pd.DataFrame({"minutes": g.size(), "median": g.sp.median(), "p90": g.sp.quantile(.9), "p99": g.sp.quantile(.99)}).to_string())
print("share of volume by hour (%):", (b.groupby(b.ts.dt.hour).volume.sum() / vol_total * 100).round(1).to_dict())
print("share of volume from 17:00:", round(b[b.ts.dt.hour >= 17].volume.sum() / vol_total * 100, 1))
first = b.groupby(b.ts.dt.date).ts.min().dt.strftime("%H:%M").value_counts()
last = b.groupby(b.ts.dt.date).ts.max().dt.strftime("%H:%M").value_counts()
print("first minute of the day:", first.to_dict()); print("last minute of the day (top):", last.head(6).to_dict())

root = data.snapshot().root / "catalog" / "MCX"
rows, unders = [], set()
for d in data.trading_days("2025-06-02", "2026-12-18"):
    d = str(d)[:10]
    try:
        c = pd.read_parquet(root / f"{d}.parquet")
    except FileNotFoundError:
        continue
    unders |= set(c.underlying)
    for u in ["MCX:CRUDEOIL", "MCX:CRUDEOILM"]:
        o = c[(c.underlying == u) & c.kind.isin(["CE", "PE"])]
        f = c[(c.underlying == u) & (c.kind == "FUT")]
        near = o[o.expiry == o.expiry.min()]
        rows.append((d, u, f.expiry.nunique(), o.expiry.nunique(), near.strike.nunique(), len(o)))
a = pd.DataFrame(rows, columns=["day", "u", "fut_expiries", "opt_expiries", "near_strikes", "opt_contracts"])
print("\nMCX days in the catalog:", a.day.nunique(), a.day.min(), a.day.max(), "| underlyings:", len(unders), sorted(unders))
print(a.groupby("u")[["fut_expiries", "opt_expiries", "near_strikes", "opt_contracts"]].median().to_string())
print("days with options traded:", a[a.opt_contracts > 0].groupby("u").day.nunique().to_dict())
last = pd.read_parquet(root / "2026-12-17.parquet")
for kind in ["FUT", "OPT"]:
    x = last[(last.underlying == "MCX:CRUDEOIL") & ((last.kind == "FUT") if kind == "FUT" else last.kind.isin(["CE", "PE"]))]
    print(kind, "expiries listed with trades on 17 Dec 2026:", sorted({str(e) for e in x.expiry}))
