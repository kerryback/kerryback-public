# eia

U.S. energy data from the Energy Information Administration (EIA): electricity,
petroleum, natural gas, coal, and EIA's short-term and annual outlooks.

Ask in your own words — "residential electricity prices in Texas since 2015",
"weekly crude oil inventories", "EIA's natural gas price forecast" — and Claude
finds the dataset, fetches it, and analyzes it.

## Install

In Claude Code:

```
/plugin marketplace add kerryback/kerryback-public
/plugin install eia@kerryback-public
```

In the Claude apps: Customize → Plugins → Add → Add marketplace →
`kerryback/kerryback-public`. Then open the plugin's page and connect **eia**
under **Connectors**.

Start a new session after installing.

## Requirements

An internet connection. There is nothing to install and no key to get. The plugin
connects to a server at `https://eia.kerryback.com/mcp`, which receives the
queries Claude sends.

If your organization manages your Claude account, it may not allow the
connection. In that case an administrator has to add the server for you.
