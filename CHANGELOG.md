# Release notes

## 0.1.0

First packaged version of the offline CSV checker for regular NSE equity sessions.

- Validate 5, 15, 30 and 60 minute bars for gaps, duplicates, ordering, invalid prices and volume.
- Choose opening timestamps or use `--close-times` for closing timestamps, including the shortened last candle.
- Use `--json` for a machine-readable report with the interval, timestamp convention, status and findings.
- Run the included synthetic example and regression tests without external dependencies.

Requires Python 3.11 or later. Use one symbol per CSV. Special sessions and entirely missing dates are outside the scope of this version.
