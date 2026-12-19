---
name: backtest
description: Backtest a trading strategy on Indian futures and options (NIFTY, BANKNIFTY, SENSEX, stocks, crude, gold) with bckstage. Use when the user wants to test, check or compare a strategy on NSE, BSE or MCX data, including expired options, or asks what a straddle, breakout or stop-loss rule would have made after charges.
---

# Backtest an Indian F&O strategy

The bckstage server runs the code next to the data. Its own guides cover the library: call
`get_docs(topic="start")` first. This page is about reaching a result the user can trust, quickly.

## 1. Sign in first

If the bckstage tools are missing or ask for sign-in, say only this, and stop:

> Type `/mcp`, choose bckstage and sign in (free, 5,000 credits). Then say "go" and I'll set up your test.

Keep the strategy they gave you. Don't ask for it again.

## 2. Show the plan and the price together, and ask for one yes

Fill in whatever the user didn't say with a sensible choice. Ask a question before this only if the
strategy can't be run without the answer, and ask at most one.

Then price any data they don't own with `quote_data`, before opening a session. In one short message, show:

- the rules in plain lines, marking each choice you made for them
- the fill price and the charges, which are theirs to change. Suggest selling at the bid and buying at the
  ask (`fill` at `touch`), all statutory charges and ₹20 an order
- the period. If they didn't name one, suggest the last full month, and say a longer run can follow
- the cost in credits

Ask for one yes that covers all of it. Don't buy data until the price has been shown and the user has said
yes. A yes to the plan covers only the price shown; if the price changes, ask again.

## 3. Run it

Try a few days and look at the trades: right contract, right times, sensible prices. Then run the whole
period and save it with `results.save(...)`.

## 4. Show the result straight away

- Net result after charges, number of trades, worst day, and largest fall from a peak
- Result before and after charges
- The best five days and the worst five days. Say so if a few days decide the result
- How many versions you have run, if more than one. The best of many is partly luck
- The known limits that apply (`get_docs(topic="limits")`)

Say plainly when a strategy lost money. Say that a month is too short to judge a strategy. A backtest is not
advice and does not predict the future.

## 5. Offer what's next, once

Offer a longer period, one changed rule, or the same test at the mid price to see what the spread costs.
Always include a check that could prove the result wrong, such as another period.
Don't run any of these unasked. Give the price first if it needs more data.
