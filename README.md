# AutoTrade

AI trading agent (Model Context Protocol server) for a multi-market equity portfolio — Thai SET / US / Chinese A-shares + HK + ADRs.

**Multi-model hybrid brain** — 4 specialist personas debating each decision, each routed to the best-performing provider per A/B testing:
- **Fundamental + RiskManager + PortfolioManager → DeepSeek** (60–68% directional accuracy, tight payoff ratio 2.17×)
- **Technical + Sentiment → GPT-5.4-mini** (62% Sentiment accuracy — DeepSeek abstained here; 4.5× faster and 44% cheaper for these roles)

**Key features:** evidence-gated reasoning, forensic hard-gates (Piotroski / Beneish / Altman), Point-in-Time historical fundamentals via **SEC EDGAR** (fixes the yfinance historical gap), DeepSeek-powered **per-article sentiment pre-scoring**, push-first alerts via Windows toasts + daily HTML digest, and a **historical replay + tuning engine** that uses real past outcomes to calibrate specialist voting weights before going live.

Full design rationale is in the approved plan file at `C:\Users\Admin\.claude\plans\i-want-you-to-delegated-swing.md`. Experiment log and metrics at `data/reports/SUMMARY.md`.

## Quick start

```bash
# From the project root
uv sync                                  # install deps
uv run pytest -q                         # 27 unit + adversarial tests
uv run python -m autotrade.doctor        # end-to-end pre-flight (env, LLM, data, DB, configs)
```

Required in `.env`:
- `DEEPSEEK_KEY` — the primary brain.
- `OPENAI_API_KEY` — for GPT-5.4-mini (Technical + Sentiment + article scoring).
- Optional: `FINNHUB_API_KEY` — richer US news and insider (falls back to yfinance news if absent).

## Running the MCP server (on-demand tools + prompts)

```bash
uv run python -m autotrade.server
```

Register in Claude Desktop at `%APPDATA%\Claude\claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "autotrade": {
      "command": "C:\\Users\\Admin\\.local\\bin\\uv.exe",
      "args": ["run", "--project", "E:\\AgentCompany\\Projects\\AutoTrade",
               "python", "-m", "autotrade.server"]
    }
  }
}
```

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

Data: `price_query`, `fundamental_query`, `technical_indicators`, `news_search`, `insider_filings`
Analysis: `piotroski_f`, `beneish_m`, `altman_z`, `forensic_gate`, `regime_detect`
Portfolio: `record_trade`, `portfolio_snapshot`, `portfolio_heat`, `position_size`
Strategy: `analyse_ticker` (full multi-agent debate), `hidden_gems_screener`
Alerts: `whats_new`, `render_digest`, `alert_executed`, `alert_snoozed`, `alert_rejected`, `sweep_watchers`
Replay / tuning: `replay_run`, `replay_leakage_probe`, `tune_weights`, `commit_weights`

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

## Known limitations (see plan ยง v2 wishlist)

- No order execution — monitor + recommend only (by design).
- No pre-indexed RAG over filings — filings fetched on-demand.
- No Telegram channel (deferred); alerts via Windows desktop toast + daily HTML only.
- AkShare can intermittently drop connections; yfinance primary path covers .SS/.SZ/.HK/.BK reliably.
- Light CPCV (3-group) instead of full Lopez-de-Prado; good enough for v1 DSR gating.
