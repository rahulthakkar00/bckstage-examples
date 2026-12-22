# BANKNIFTY, FINNIFTY and MIDCPNIFTY options: what traded, 2020 to 2026

`coverage.py` prints the figures on https://bckstage.dev/research/expired-banknifty-finnifty-midcpnifty-option-data:
- the first day each index's options traded;
- the days with traded options, by year;
- the median number of strikes traded in the nearest expiry;
- the expiries around the end of weekly expiries (November 2024) and since 2025;
- how often next month's and the month after's expiries traded since 21 November 2024;
- MIDCPNIFTY's trading days per month in 2022 and 2023.

It reads only the snapshot's free catalog (the contracts that traded each day), so it costs no data credits. It runs as a bckstage job (`submit_job`) in under a minute.
