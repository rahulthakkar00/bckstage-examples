"""MCX: crude oil near-month futures, buy and hold, 15-minute bars. Settles at the
exchange's due date rate at expiry.

Run it inside a bckstage session: ask your AI agent to run this file with bckstage, or paste
it into an `exec` cell. It reads only data your account owns: the agent quotes the price in
credits first (quote_data) and buys only after you agree. Guide: https://bckstage.dev/docs/bse_mcx
"""
from bt import costs, data, engine, fills


class BuyAndHold:
    def on_bar(self, ctx, bars):
        if "MCX:CRUDEOIL-I" in bars and not ctx.positions() and not ctx.open_orders():
            ctx.buy("MCX:CRUDEOIL-I", lots=1)


crude = data.bars(["MCX:CRUDEOIL-I"], "2025-06-16", "2025-06-18", timeframe="15min")
run = engine.run(BuyAndHold(), crude, fill=fills.Fill(price="touch", timing="next_bar"),
                 costs=costs.NSECosts())
run.trades[["symbol", "qty", "entry_price", "exit_price", "exit_reason", "pnl_net"]]
