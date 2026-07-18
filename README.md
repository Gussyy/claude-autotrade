# AutoTrade

A **Claude Code plugin** for multi-agent equity analysis across **Thai SET (incl. depositary receipts), US, Japan, Hong Kong, and China A-shares**. Monitor + recommend only — it never places orders.

**LLM-free by design.** The MCP server ships only deterministic tools (prices, forensic scores, regime, TradingView, portfolio math). **Claude Code is the brain**: it runs the 4-specialist debate itself by spawning subagents, following the bundled `autotrade`, `fundamental-analysis`, and `technical-analysis` skills. No DeepSeek/OpenAI key is needed.

**Differentiators:** forensic hard-gates that can veto the LLM (Piotroski / Beneish / Altman), Point-in-Time data with a leakage probe, selectable **short / medium / long** horizons tied to measured edge, first-class **Thai SET + DR** and **Japan** coverage, and an **own-analysis guarantee** — recommendations are derived from raw data, never copied from broker/analyst ratings.

## Install as a Claude Code plugin

Prerequisites: [`uv`](https://docs.astral.sh/uv/) and Python 3.12 (the MCP server auto-creates its venv on first launch).

```
/plugin marketplace add Gussyy/claude-autotrade
/plugin install autotrade@autotrade-marketplace
```

Then restart Claude Code. Commands appear as `/autotrade:analyse`, `/autotrade:portfolio`, `/autotrade:gems`, `/autotrade:world`, `/autotrade:record`.

**Environment variables** (optional — set as user env vars, not in the plugin):

| Var | Purpose | Without it |
|---|---|---|
| `AUTOTRADE_DATA_DIR` | where the portfolio DB + cache live | plugin uses `${CLAUDE_PLUGIN_DATA}/data` (set automatically) |
| `FINNHUB_API_KEY` | richer US news + insider | falls back to yfinance news |
| `DEEPSEEK_KEY` / `OPENAI_API_KEY` | **only** for the optional automated `analyse_ticker` engine + replay | not used by the plugin's Claude-native path |

The plugin makes **zero external model calls**. The `DEEPSEEK_KEY`/`OPENAI_API_KEY` path exists solely for the opt-in server-side debate engine and the historical replay/tuning tools.

### Commands

- `/autotrade:analyse TICKER [short|medium|long]` — full one-shot analysis (macro → evidence → subagent debate → verdict).
- `/autotrade:portfolio [horizon]` — SELL-first prioritized action plan across holdings.
- `/autotrade:gems [markets]` — hidden-gem screen (forensic + Magic Formula).
- `/autotrade:world` — macro/regime brief.
- `/autotrade:record TICKER SIDE QTY PRICE CCY [date]` — log an executed trade.

## Local development

```bash
uv sync                                  # install deps
uv run pytest -q                         # unit + adversarial tests
uv run python -m autotrade.doctor        # pre-flight (env, data, DB, configs)
uv run python -m autotrade.server        # run the MCP server directly
```

For in-repo dev, register the server with an absolute path in `.mcp.json` (gitignored) or your Claude Desktop config; the plugin install uses `${CLAUDE_PLUGIN_ROOT}` instead.

## Running the alert daemon (push-first)

```bash
uv run python -m autotrade.scheduler.jobs
```

This is the process that must stay running for auto-alerts to fire. On schedule:

- every 5 min — price watcher (stop/target breaches on held positions)
- every 15 min — news watcher (thesis-break keywords)
- daily 08:30 Asia/Bangkok — digest HTML + morning toast + heat + forensic sweep
- daily 21:00 — evening digest refresh
- weekly Sun 20:00 — hidden-gem screener → OPPORTUNITY alerts

To survive reboots, register as a Windows Task Scheduler "on startup" task.

## MCP tools exposed

Evidence (Claude-native path): `gather_evidence` (one-call deterministic bundle + regime + forensic gate)
Data: `price_query`, `fundamental_query`, `technical_indicators`, `news_search`, `insider_filings`, `tradingview_summary`, `tradingview_multi`, `world_brief`
Analysis: `piotroski_f`, `beneish_m`, `altman_z`, `forensic_gate`, `regime_detect`
Portfolio: `record_trade`, `portfolio_snapshot`, `portfolio_heat`, `position_size`, `portfolio_review`
Strategy: `hidden_gems_screener`, `analyse_ticker` (optional server-side engine — needs a model key)
Alerts: `whats_new`, `render_digest`, `alert_executed`, `alert_snoozed`, `alert_rejected`, `sweep_watchers`
Replay / tuning (optional, needs a model key): `replay_run`, `replay_leakage_probe`, `tune_weights`, `commit_weights`

## Running a historical replay

```bash
uv run python - <<'PY'
from autotrade.simulation.replay import ReplayConfig, run
res = run(ReplayConfig(start="2022-01-01", end="2023-12-31",
                        universe=["AAPL", "MSFT", "NVDA"], cadence="weekly"))
print(res.run_id, res.metrics)
PY
```

Output lands in `data/replays/<run_id>/report.html` — a self-contained summary with Sharpe/Sortino/Calmar/DSR, max drawdown, per-specialist hit rate, and the top/bottom 10 decisions.

## Tuning specialist weights from a replay

```python
from autotrade.simulation.tuner import tune, commit
proposal = tune([run_id], alpha=0.5)    # blend observed hit rate into current weights
commit(proposal["proposed"], source="q1_2024_replay")
```

Production weights live in `config/specialist_weights.yaml` and each commit is versioned in the `weights_history` SQLite table.

## Architecture

- **Data layer** (`autotrade/data/`) — provider adapters (yfinance, AkShare, Finnhub) behind a canonical `Snapshot` schema, PiT-filtered for lookahead protection.
- **Analysis** (`autotrade/analysis/`) — forensic scores (Piotroski / Beneish / Altman), pandas-ta indicators, regime classifier, screener.
- **Agents** (`autotrade/agents/`) — 4 DeepSeek specialists + PM coordinator; evidence-gate validator; performance-weighted vote.
- **Alerts** (`autotrade/alerts/`) — engine + watchers (price/news/forensic/heat) + channels (desktop toast + HTML digest + MCP inbox) + cooldown + ack handlers.
- **Simulation** (`autotrade/simulation/`) — replay engine, virtual portfolio, metrics, leakage probe, tuner, HTML report.
- **Portfolio** (`autotrade/portfolio/`) — SQLite store, FIFO lots, multi-currency P&L, heat, Kelly sizing.
- **Scheduler** (`autotrade/scheduler/`) — APScheduler daemon hosting all watchers + digest jobs.

## Bundled skills

This plugin bundles Anthropic's published `fundamental-analysis` and `technical-analysis` skills (under `skills/`) so the methodology travels with the install. The `autotrade` skill drives Claude to apply them per horizon.

## Known limitations

- No order execution — monitor + recommend only (by design).
- Thai insider (Form 59) + SET company news are **not** scraped by the server (no clean free API; the site is bot-protected). The `autotrade` skill instead has Claude browse `market.sec.or.th/r59` and SET news directly when analysing a `.BK` name.
- Thai/HK/JP fundamentals come from yfinance on the LLM-free path (US uses SEC EDGAR, PiT). Deeper TH/HK history via stockanalysis.com needs the optional model key.
- The historical replay/tuning engine drives the debate through an external model, so those tools need `DEEPSEEK_KEY`/`OPENAI_API_KEY`.
- No order execution, no Telegram channel; desktop toast + HTML digest only.
