---
name: fred
description: >-
  Get U.S. economic and financial time series from FRED (Federal Reserve Bank of
  St. Louis) through the fred_* tools. Use whenever the user wants
  macroeconomic data: interest rates, Treasury yields, credit spreads, mortgage
  rates, inflation, CPI, PPI, GDP, unemployment, payrolls, housing, retail
  sales, exchange rates, oil or gas prices, state or metro series, or data as
  first published before revisions, even if they do not mention FRED.
---

# FRED economic data

Use the `fred_*` tools. If they are not available, tell the user that the fred
server is not connected: in Claude Code, check `/mcp`; in the Claude apps, open
the plugin's page and connect it under Connectors. A managed account may need an
administrator to allow it. Do not fill in figures from memory.

## Steps

1. **Find the series.** Call `fred_list_catalog` first. It lists the common
   series, such as `DGS10`, `CPIAUCSL`, `GDPC1`, and `UNRATE`. If the series is
   not there, call `fred_search_series`.
2. **Confirm it.** Call `fred_series_info` for any series you are not sure of.
   Check the units, the frequency, the seasonal adjustment, and the coverage.
3. **Fetch it.** Call `fred_get_observations` with up to 8 IDs separated by
   commas, and dates as YYYY-MM-DD.
   - `units`: `lin` levels, `pc1` percent change from a year ago, `pch` percent
     change from the previous period, `chg` change.
   - `frequency`: `m`, `q`, or `a` converts to a lower frequency. Omit it for the
     series' own frequency.
4. **Past versions.** FRED data are revised. For what was known on a past date,
   call `fred_get_vintage` with `vintage_date`. Use it for backtests and for
   questions about what policymakers or investors saw at the time.

## Choices that matter

- Inflation is a percent change, not the CPI level. Use `pc1` for the
  year-over-year rate.
- For series already in percent, such as `UNRATE` or `DGS10`, use `chg` for the
  change in percentage points. `pc1` would give a percent change of a percent.
- To combine series, bring them to one frequency first.
- Do not mix seasonally adjusted and unadjusted series without saying so.

## Reporting

Give the series ID, the units, the frequency, and the date range. Say whether the
data are seasonally adjusted. If more than one series fits the request, say which
one you used.
