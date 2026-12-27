# kerryback-public

A Claude plugin marketplace.

| Plugin | What it does |
|---|---|
| `critique` | Reviews work Claude produced — a draft, a deck, or code — with parallel reviewer agents, argues against every finding, and publishes an HTML guide with the verdict and the options. |
| `voiceover` | Turns a slide deck (a PDF, or a reveal.js deck such as Quarto's revealjs .html) into a narrated MP4 plus a transcript. A PDF becomes still slides; a reveal.js deck is recorded with its animations. Claude writes the narration; a local app is where you edit it, pick a voice, and generate. Speaks with Kokoro (free, runs on your computer) or ElevenLabs (needs an API key), chosen at first use. |
| `litdb` | A personal literature and notes knowledge base: hybrid keyword and semantic search over your papers and notes, with Zotero and PDF-folder import. |
| `finance-data` | Fetches free financial, market and economic data — Yahoo Finance, FRED, SEC EDGAR, Ken French, FinnHub, Financial Modeling Prep — and saves it as CSV. |
| `fred` | U.S. economic and financial data from FRED — interest rates, inflation, GDP, jobs, regional series, and past versions before revisions — through a hosted server. No key needed. |
| `wrds` | Empirical asset-pricing data from WRDS (CRSP, Compustat) and Open Source Asset Pricing, as extractable Python builds. Needs a WRDS account. |
| `risk-parity` | The risk parity (equal risk contribution) portfolio, and the covariance matrix it needs, from historical returns. |
| `research` | Sets up a research repository that several people and their agents can share: per-author folders, portable paths, one canonical dataset, provenance, and a writing guide that learns. |
| `research-lite` | The `research` plugin without the debate panel and the required second build: data in a shared folder outside the repo, a current-state file, a plain-language progress page that Claude rewrites and commits with each commit, and a reminder of builds no second build has confirmed. |
| `smithers` | An email and calendar desk. A local app holds Gmail, Calendar, tasks, and drafts. Claude writes the briefing and drafts replies; you review and send. |
| `valuation` | A two-stage DCF valuation of a public company from its SEC filings and earnings calls. Runs unattended and builds a tabbed HTML page, with every judgment call flagged, and an Excel workbook with live formulas. Needs `SEC_USER_AGENT` set to your name and email. |

## Install

In Claude Code:

```
/plugin marketplace add kerryback/kerryback-public
/plugin install <plugin>@kerryback-public
```

In the Claude apps (Desktop, Cowork): Customize → Plugins → Add → Add marketplace → `kerryback/kerryback-public`.

Start a new session after installing; a plugin's skills do not load until then.
