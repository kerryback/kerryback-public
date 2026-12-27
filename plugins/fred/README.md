# fred

U.S. economic and financial data from FRED, the database of the Federal Reserve
Bank of St. Louis: interest rates, inflation, GDP, jobs, exchange rates,
commodity prices, and regional series.

Ask in your own words — "unemployment and core inflation since 2015", "the
10-year Treasury yield by quarter", "Houston's unemployment rate", "what GDP
looked like before it was revised" — and Claude finds the series, fetches it, and
analyzes it.

## Install

In Claude Code:

```
/plugin marketplace add kerryback/kerryback-public
/plugin install fred@kerryback-public
```

In the Claude apps: Customize → Plugins → Add → Add marketplace →
`kerryback/kerryback-public`. Then open the plugin's page and connect **fred**
under **Connectors**.

Start a new session after installing.

## Requirements

An internet connection. There is nothing to install and no key to get. The plugin
connects to a server at `https://fred.kerryback.com/mcp`, which receives the
queries Claude sends.

If your organization manages your Claude account, it may not allow the
connection. In that case an administrator has to add the server for you.
