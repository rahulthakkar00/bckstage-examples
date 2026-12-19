# bckstage for Claude Code

Test a futures or options strategy on Indian market data by describing it.

1. Install: `/plugin install bckstage --marketplace rahulthakkar00/bckstage-examples`
2. Sign in: type `/mcp`, choose bckstage and sign in. An account is free and starts with 5,000 credits.
3. Describe your strategy:

```
/bckstage:backtest sell a NIFTY straddle at 9:20, exit at 15:15, 30% stop on each leg, October 2026
```

Claude shows the rules and the price of the data, and asks before spending credits. Then it runs the test on
bckstage and shows the result after charges.

**What it adds:** one skill, and a connection to the bckstage server. It only connects to `mcp.bckstage.dev`, and
it runs nothing on your computer.

**Credits:** data costs credits, and so does the time your test runs (1 credit a minute). Claude shows the price
of the data first and buys only after you say yes. If the price changes, it asks again. Nobody pays money during
early access, and you can ask for more credits on the site. [Prices](https://bckstage.dev/pricing)

**Data:** NSE futures and options from February 2020, with recorded bid and ask. MCX from June 2025. BSE from
June 2025 to May 2026. Ticks are not cleaned. [What else to know](https://bckstage.dev/docs/limits)

**What is sent:** the code Claude writes for your test, which runs in a private sandbox.
[Privacy](https://bckstage.dev/privacy). It can't place orders or reach your broker account.

Help: connect@artham.co
