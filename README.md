# Solar Brief

A missing forecast interval can look like a cloudy afternoon. This standalone example from my solar reporting work shows how to distinguish an incomplete day from a genuine forecast of zero generation.

Run with Python 3.11 or later and a system time zone database. On systems without one, install `tzdata` with `python -m pip install tzdata`.

```sh
python brief.py
python -m unittest -v
```

The script prints a complete forecast and then repeats it with a single interval removed.

```text
Solar forecast for 2025-06-01: 12.0 kWh. Strongest half-hour starts at 13:00 BST (1.00 kWh).
Forecast incomplete for 2025-06-01. Received 47 of 48 intervals.
```

Each estimate gives the start of a half-hour and the energy in kWh during it. A UK day can have 46, 48 or 50 such intervals. Comparing UTC instants keeps both occurrences of 01:00 when clocks go back. Identical repeats count once. Conflicting values, invalid readings and unexpected times raise an error. Tied peaks use the earliest interval.

This is an offline reconstruction using synthetic data. It illustrates interval coverage only. A complete set of intervals could still come from an old forecast. A production service also needs to check issue time and delivery state. No email, credentials, household data or external services are involved.

[Portfolio](https://portfolio-924924.web.app/#solar-brief)
