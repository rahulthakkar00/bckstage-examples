"""BSE: list Sensex contracts with their lot sizes and load the whole option chain
(BFO) for a day as 5-minute bars.

Run it inside a bckstage session: ask your AI agent to run this file with bckstage, or paste
it into an `exec` cell. It reads only data your account owns: the agent quotes the price in
credits first (quote_data) and buys only after you agree. Guide: https://bckstage.dev/docs/bse_mcx
"""
from bt import chain, costs, data, engine, fills

data.contracts("2025-06-03")[["symbol", "kind", "expiry", "strike", "lot_size", "lot_source"]]
bars = chain.bars("BFO:SENSEX", "2025-06-03", "2025-06-03", strikes=chain.all_strikes(), timeframe="5min")
sorted(bars.df["symbol"].unique())       # the options, BFO:SENSEX-I and the spot index BSE:SENSEX
