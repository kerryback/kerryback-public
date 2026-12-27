---
name: eia
description: >-
  Get U.S. energy data from the Energy Information Administration (EIA) through
  the eia_* tools. Use whenever the user wants energy prices, production,
  consumption, inventories, generation, imports, exports, or forecasts:
  electricity, crude oil, gasoline, natural gas, coal, renewables, STEO or AEO
  outlooks (e.g. "Texas residential electricity prices", "weekly crude stocks",
  "EIA's gas price forecast"), even if they do not mention EIA.
---

# EIA energy data

Use the `eia_*` tools. If they are not available, tell the user that the eia
server is not connected: in Claude Code, check `/mcp`; in the Claude apps, open
the plugin's page and connect it under Connectors. A managed account may need an
administrator to allow it. Do not fill in energy figures from memory.

## Steps

1. **Find the route.** Call `eia_search_routes` with the commodity, the measure,
   and the sector or place, or call `eia_browse_routes` to walk the categories.
   Data comes only from routes with `isLeaf` true. The first search after the
   server starts can take up to 45 seconds. If `indexComplete` is false, a short
   or empty result does not mean the data is missing.
2. **Describe it.** Call `eia_describe_route` before every new route. It gives
   the facet IDs and values, the column IDs and units, the frequencies, and the
   date format. Do not guess any of these.
3. **Query it.** Call `eia_query_route` with `filters` keyed by facet ID, plus
   `columns`, `frequency`, `start`, and `end`. Filter narrowly.
4. **Analyze it.** The inline rows are only a preview. When the result names a
   `dataset`, use `eia_dataframe_query` on that table for totals, averages, and
   joins, so that they cover all the rows. Values are text, so write
   `CAST(value AS DOUBLE)`. These tables expire; query again if one is gone.

## Reporting

- Give the units, frequency, and date range, and name the EIA route.
- Say which figures are forecasts. STEO and AEO routes contain projections.
- If more than one series fits the request (for example, spot or retail price),
  say which one you used.

## Errors

"EIA API returned HTML — likely rate-limited or unavailable" means that the
server is connected but could not get data from EIA. The server has already
retried. Wait a minute, try once more, then tell the user. Many people may share
this server, so do not repeat calls in a loop.
