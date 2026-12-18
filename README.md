# NSE Candle Check

Check an intraday CSV for data problems before running a backtest. Works offline with Python 3.11+ and the standard library. The included sample is synthetic.

## Quick start

Run these commands in the extracted directory.

    python3 candle_check.py sample.csv --minutes 60
    python3 -m unittest -v

The first command should print OK. To try a failure, remove the last row from a copy of sample.csv and check that copy. The report should flag a missing 15:15 IST bar.

## Input

Use one equity per file and one or more complete, regular trading days. Keep the exact header shown below. Use bar opening times. Timestamps without an offset are interpreted as IST. Explicit offsets are converted to IST.

    timestamp,open,high,low,close,volume
    2026-12-14 09:15,100,102,99,101,200

Use --minutes 5, 15 (default), 30 or 60. The grid starts at 09:15 IST and ends at 15:30 IST. The final 30- and 60-minute bars each span just 15 minutes. See [NSE market timings](https://www.nseindia.com/static/market-data/market-timings).

## Reading the report

Exit status 0 means the checks passed, 1 indicates findings and 2 indicates an input or command error. A timestamp can be present even when the corresponding prices are invalid. Check every finding before using the data.

The tool checks ordering, duplicates, gaps, price consistency, finite values and whole nonnegative volume. It cannot detect entirely absent dates, confirm exchange holidays, handle special schedules or verify prices against an exchange feed. Missing bars can reflect periods without trades. No data is downloaded and no orders are sent.

## Contributing

Include a minimal synthetic CSV and expected result with any bug report. Keep account details, API keys and licensed market data out of issues and pull requests. Add a regression test for each fix.

## Closing timestamps and JSON reports

Some CSV exports label candles with the time they finish. For those files add `--close-times`. An hourly session then runs from the first label at 10:15 to the final label at 15:30. The last candle covers 15:15 through 15:30. The default remains opening times.

    python3 candle_check.py sample.csv --minutes 60 --json

Expected output for the included open-labelled sample

    {"ok": true, "minutes": 60, "timestamp": "open", "issues": []}

Try adding `--close-times` to this command. It should exit with status 1 because the sample has a 09:15 label and lacks a 15:30 close. JSON reports cover exit codes 0 and 1. Command and file errors go to stderr with exit code 2.

See [release notes](CHANGELOG.md) for version history. This independent project is released under the [MIT licence](LICENSE).
