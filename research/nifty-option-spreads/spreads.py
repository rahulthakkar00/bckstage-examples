import numpy as np, pandas as pd, time as _t
from bt import data, chain, errors

days = data.trading_days("2020-02-03", "2026-12-18")
days = [str(d)[:10] for d in days][::4]
print("days sampled", len(days), days[0], days[-1], flush=True)
parts, skipped, t0 = [], [], _t.time()
for i, d in enumerate(days):
    try:
        b = chain.bars("NIFTY", start=d, end=d, expiry=chain.nearest(), strikes=chain.atm(10), timeframe="1min")
    except errors.DataError as e:
        skipped.append(d); continue
    df = b.df.reset_index()
    spot = df[df.symbol == "NIFTY 50"].set_index("ts").close
    o = df[df.symbol.str.endswith(("CE", "PE"))].copy()
    c = data.contracts(d).set_index("symbol")
    o = o.join(c[["expiry", "strike"]], on="symbol")
    o["spot"] = o.ts.map(spot)
    o["right"] = o.symbol.str[-2:]
    o["dte"] = (pd.to_datetime(o.expiry) - pd.Timestamp(d)).dt.days
    o["n"] = 1
    parts.append(o[["ts", "right", "strike", "spot", "dte", "bid", "ask", "bid_qty", "ask_qty", "close", "volume"]])
    if i % 40 == 0: print(i, d, round(_t.time() - t0), flush=True)
a = pd.concat(parts, ignore_index=True)
print("rows", len(a), "skipped days", skipped, flush=True)
n0 = len(a)
a = a[a.spot.notna()]
noq = a.bid.isna() | a.ask.isna() | (a.bid <= 0) | (a.ask <= 0)
crossed = ~noq & (a.ask < a.bid)
print("no two-sided quote", int(noq.sum()), "crossed", int(crossed.sum()), "of", len(a))
a = a[~noq & ~crossed].copy()
a["mid"] = (a.bid + a.ask) / 2
a["sp"] = a.ask - a.bid
a["pct"] = 100 * a.sp / a.mid
a["half"] = a.sp / 2
a["year"] = a.ts.dt.year
a["dist"] = (100 * (a.strike - a.spot).abs() / a.spot)
otm = ((a.right == "CE") & (a.strike > a.spot)) | ((a.right == "PE") & (a.strike < a.spot))
a["side"] = np.where(a.dist < 0.25, "ATM", np.where(otm, "OTM", "ITM"))
a["distb"] = pd.cut(a.dist, [0, 0.25, 0.5, 1, 2, 100], labels=["<0.25%", "0.25-0.5%", "0.5-1%", "1-2%", ">2%"], right=False)
m = a.ts.dt.hour * 60 + a.ts.dt.minute
a["tod"] = pd.cut(m, [555, 570, 600, 690, 810, 870, 900, 931, 2000], right=False,
                  labels=["09:15-09:30", "09:30-10:00", "10:00-11:30", "11:30-13:30", "13:30-14:30", "14:30-15:00", "15:00-15:30", "after 15:30"])
a["dteb"] = pd.cut(a.dte, [-1, 0, 1, 2, 4, 100], labels=["expiry day", "1", "2", "3-4", "5+"])
a["prem"] = pd.cut(a.mid, [0, 5, 20, 50, 150, 400, 1e9], labels=["<5", "5-20", "20-50", "50-150", "150-400", "400+"], right=False)
q = lambda s, p: s.quantile(p)
def tab(by):
    g = a.groupby(by, observed=True)
    t = pd.DataFrame({"rows": g.sp.size(), "days": g.ts.apply(lambda x: x.dt.date.nunique()),
                      "med_pts": g.sp.median(), "p90_pts": g.sp.quantile(.9), "p99_pts": g.sp.quantile(.99),
                      "med_pct": g.pct.median(), "p90_pct": g.pct.quantile(.9), "p99_pct": g.pct.quantile(.99),
                      "share_over_5pct": g.pct.apply(lambda x: (x > 5).mean() * 100)})
    return t.round(2)
pd.set_option("display.width", 250)
print("\n== ATM only, year x time of day"); a0=a; a=a0[a0.side=="ATM"]; print(tab(["year","tod"]).to_string()); a=a0
for by in ["year", "distb", "side", "tod", "dteb", "prem", ["prem", "tod"], ["year", "distb"], ["dteb", "distb"]]:
    print("\n== by", by); print(tab(by).to_string(), flush=True)
print("\nALL", a.sp.median(), a.pct.median(), a.sp.quantile(.9), a.pct.quantile(.9), "days", a.ts.dt.date.nunique())
# the widest moments near the money
w = a[(a.side == "ATM") & (a.tod != "after 15:30")].nlargest(15, "pct")[["ts", "right", "strike", "spot", "bid", "ask", "pct"]]
print(w.to_string())
# tick size check: share of ATM spreads at one tick
atm = a[a.side == "ATM"]
print("ATM one-tick share by year", atm.groupby("year").sp.apply(lambda x: ((x - 0.05).abs() < 1e-6).mean().round(3)).to_dict())
