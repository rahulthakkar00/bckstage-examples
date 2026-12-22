# MCX crude oil: what the data holds

Prints the figures on https://bckstage.dev/research/mcx-crude-oil-data: the near-month CRUDEOIL future's
bid-ask spread and share of volume by hour, first and last minutes of each day, and (from the free catalog)
how many futures and option expiries and near-expiry strikes trade each day, 2 June 2025 to 18 December 2026.

Run `crude_data.py` as a job on bckstage (Claude, Codex, Cursor). Part 1 needs 1-minute data for `MCX:CRUDEOIL-I`;
part 2 reads only the catalog. Note: `data.trading_days` also lists NSE holidays with an MCX evening session,
which is right for MCX.
