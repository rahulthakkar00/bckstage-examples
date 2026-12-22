"""What exists for BANKNIFTY, FINNIFTY and MIDCPNIFTY options, 3 Feb 2020 to 18 Dec 2026, from the snapshot's free catalog
(every contract that traded on a day, whether you own it or not). Prints the figures on
https://bckstage.dev/research/expired-banknifty-finnifty-midcpnifty-option-data."""
import pandas as pd
from bt import data

root = data.snapshot().root / "catalog" / "NFO"
U = ["BANKNIFTY", "FINNIFTY", "MIDCPNIFTY"]
rows = []
for d in data.trading_days("2020-02-03", "2026-12-18"):
    d = str(d)[:10]
    try:
        c = pd.read_parquet(root / f"{d}.parquet")
    except FileNotFoundError:          # an NSE holiday on which only MCX traded
        continue
    c = c[c.underlying.isin(U) & c.kind.isin(["CE", "PE"])]
    for u, g in c.groupby("underlying"):
        ex = sorted(g.expiry.unique())
        monthly = {e for e in ex if pd.Timestamp(e).month != (pd.Timestamp(e) + pd.Timedelta(days=7)).month}
        near = g[g.expiry == ex[0]]
        rows.append((d, u, str(ex[0]), len(monthly), near.strike.nunique()))
a = pd.DataFrame(rows, columns=["day", "u", "near", "n_monthly", "near_strikes"])
a["year"] = a.day.str[:4]
pd.set_option("display.width", 200)
print("first day with traded options:", a.groupby("u").day.min().to_dict())
print("\ndays with traded options, by year:\n", a.pivot_table(index="year", columns="u", values="day", aggfunc="count").to_string())
print("\nmedian strikes traded in the nearest expiry:\n", a.pivot_table(index="year", columns="u", values="near_strikes", aggfunc="median").to_string())
ex = a[["u", "near"]].drop_duplicates().sort_values(["u", "near"])
ex["weekday"] = pd.to_datetime(ex.near).dt.day_name()
for u in U:
    e = ex[ex.u == u]
    print(f"\n{u} expiries, October to December 2024 (weekly until the last one before the monthly-only rule of 20 Nov 2024):",
          [f"{n} {w[:3]}" for n, w in zip(e.near, e.weekday) if "2024-10-01" <= n <= "2024-12-31"])
    print(u, "usual expiry weekday by year:", e.assign(year=e.near.str[:4]).groupby("year").weekday.agg(lambda s: s.value_counts().index[0]).to_dict())
    print(u, "expiries since 2025:", [f"{n} {w[:3]}" for n, w in zip(e.near, e.weekday) if n >= "2025-01-01"])
# Expiry weekdays, weekly and monthly expiries separately. An expiry is "monthly" if it is the last of its calendar month.
# A run is a stretch of expiries on one weekday; a run of one is usually a holiday moving that expiry a day earlier.
allex = a[["u", "near"]].drop_duplicates().sort_values(["u", "near"]).copy()
allex["ts"] = pd.to_datetime(allex.near)
allex["monthly"] = allex.ts.dt.month != (allex.ts + pd.Timedelta(days=7)).dt.month
allex["weekday"] = allex.ts.dt.day_name()
for u in U:
    for kind, part in [("weekly", allex[(allex.u == u) & ~allex.monthly]), ("monthly", allex[(allex.u == u) & allex.monthly])]:
        part = part.reset_index(drop=True)
        run = (part.weekday != part.weekday.shift()).cumsum()
        runs = part.groupby(run).agg(weekday=("weekday", "first"), first=("near", "first"), last=("near", "last"), n=("near", "size"))
        print(f"\n{u} {kind} expiries: runs of 2 or more on one weekday (first, last, count):")
        print("  " + "; ".join(f"{r.weekday} {r.first} to {r.last} ({r.n})" for r in runs.itertuples() if r.n >= 2))
        print("  single exceptions:", ", ".join(f"{r.first} {r.weekday[:3]}" for r in runs.itertuples() if r.n == 1))
b = a[a.day >= "2024-11-21"]
print("\nsnapshot", data.snapshot().id if hasattr(data.snapshot(), "id") else "", "| from 21 Nov 2024: share of days on which this month's, next month's and the month after's expiry had trades")
print(b.groupby("u").agg(days=("day", "size"), this=("n_monthly", lambda s: round((s >= 1).mean(), 3)),
                         next=("n_monthly", lambda s: round((s >= 2).mean(), 3)), after=("n_monthly", lambda s: round((s >= 3).mean(), 3))).to_string())
m = a[a.u == "MIDCPNIFTY"].groupby(a.day.str[:7]).size()
print("\nMIDCPNIFTY days with traded options per month, 2022-2023:", m[m.index < "2024-01"].to_dict())
