# Dashboard — implemented read-only surface

**Status:** implemented 17 November 2026 as six read-only pages.

**Safety boundary:** the dashboard has no order-capable route. It cannot enable writes, approve an order, cancel an order, liquidate a position, change a risk limit or edit Qoder evidence. `ORDER_WRITES_ENABLED=true` causes the API to refuse startup. On 18 November 2026 the owner removed the header `PAPER` badge and “Competition account · read-only” caption; the persistent sidebar account card remains the in-shell paper-mode indicator. It reports the actual mode; an active risk-v3 AUTO_PAPER pin (expires 2026-11-27T18:00Z) authorises only the scheduled autonomous executor, and supervised BUY/SELL still require explicit durable owner approval for the exact proposal/key. Expired or historical AUTO_PAPER pins are evidence, not current write authority. Risk-v3 is the only active policy (20 November 2026 cutover); risk-v2.1 was an interim historical identifier, not the current policy. Risk-v1 and pre-simplification risk-v2 are retired and cannot be selected or reactivated. Execution scope is SPY/SH only; UPRO/SPXU were removed from the universe and are rejected by default-deny symbol validation, with their historical records preserved. Local `.env` defaults remain `SUPERVISED_PAPER` with writes disabled; the schedule wrapper selects `AUTO_PAPER`, with writes enabled only around its in-process executor. The first autonomous SH fill and current verification results are recorded in [evidence](evidence.md). These are recorded execution facts, not dashboard order authority or guaranteed future broker acceptance.

## Pages

| Route | Purpose | Sources |
|---|---|---|
| `/dashboard` | Overview: account, market tape, latest Qoder run, controls, recent ledger events | Broker read, Qoder artifact, local controls, ledger |
| `/agents` | Qoder sessions, role summaries, SPY signal, thesis, target/current position, SPY/SH candidates, risk verdict and evidence timestamps | Sanitised Qoder evidence only |
| `/portfolio` | Positions, open orders, today's orders, history and reconciliation | Broker read only |
| `/risk` | Locked state, limits, current inputs, rule catalogue, recorded real preflight | Local controls, broker read, recorded preflight |
| `/analytics` | Competition-period curves (paper-account day-start equity vs SPY benchmark and cash baseline), metrics and limitations | Ledger equity observations + completed Moomoo daily bars |
| `/audit` | Append-only ledger timeline with filters | SQLite ledger |

## Backend API

FastAPI application: `backend/app/dashboard/api.py`.

| Endpoint | Read model |
|---|---|
| `GET /api/v1/health` | Auth presence, masked-scope state, trading mode, effective order-write state, ledger availability |
| `GET /api/v1/overview` | Account, quote observations, safety, latest Qoder run, warnings |
| `GET /api/v1/portfolio` | Account snapshot, positions, open orders, today/history orders |
| `GET /api/v1/risk` | Active risk-v3 limits, execution allowlist, broker-derived gross/signed-effective exposure, lock reasons, current inputs and recorded preflight; historical pins are not selectable policy or write authority |
| `GET /api/v1/agents` | Latest sanitised Qoder dry-run artifact |
| `GET /api/v1/analytics` | Competition-period dataset (17 Nov to 27 Nov 2026): paper-account day-start equity, SPY benchmark and cash baseline as base-100 curves with descriptive metrics; axis fixed to the eight competition trading days |
| `GET /api/v1/audit` | Reverse-chronological ledger summaries |

Only `GET`, `HEAD` and `OPTIONS` reach the API. Other methods return `405` before a route is resolved. Non-loopback binding requires `MOOTRADE_DASHBOARD_TOKEN`; otherwise the middleware only accepts loopback clients. The Next.js server route (`frontend/src/app/api/mootrade/[...path]/route.ts`) has its own six-path allowlist and attaches the optional token server-side, so no token reaches browser code.

## Provenance labels

Every displayed section carries one of:

- `LIVE_BROKER_READ` — a current read-only Moomoo REST response, displayed as “Broker-verified PAPER”.
- `HISTORICAL_BACKTEST` — frozen research evidence, never paper-account performance or a return attributed to the active risk-v3 policy merely because the dashboard displays it.
- `HISTORICAL_QODER_RUN` — a completed Qoder dry run, not current market data.
- `CURRENT_MARKET_READ_ONLY` — a completed Qoder run over independently validated current read-only broker/session evidence. Still not an order, fill or owner approval.
- `RECORDED_REAL_PREFLIGHT` — a real execution-time preflight that submitted nothing.
- `LOCAL_LEDGER` — append-only SQLite events.
- `LOCAL_CONTROLS` — local knobs and persistent safety state.

There is no `MOCK` data in the dashboard. Missing data is an explicit empty state, never invented values. The first autonomous strategy BUY was 288 SH, order `3120451`, on 20 November. The [executor report](../evidence/auto/2026-11-19/auto-paper-20261120T143504Z.json) (executed `14:35:04Z`, run completed `14:35:09Z`) records `APPROVE` and `ACKNOWLEDGED` with `fills: []`; it is not fill evidence. The separate broker read at `14:41:17Z` confirmed `FILLED` 288 at average US$34.84 (broker update `14:35:21Z` / `22:35:21` SGT), 288 SH held, no open/UNKNOWN orders and broker snapshot reconciled. See [evidence](evidence.md). This documentation update does not claim the UI was re-rendered or re-tested with that fill.

The recorded Qoder decision `qoder-e941874f-cf97-4cce-a479-f238d767ba14` used completed 19 November bars: WEAK BEARISH, −10% SH target, BUY 288. It completed at `2026-11-20T01:52:27Z` as read-only `POLICY_REJECTED` (stale quote, closed session, disabled writes and missing approval), not an agent-submitted order. The later executor's passing preflight and broker fill are distinct observations.

The QQQ diagnostic BUY `3115842` and SELL `3115920` filled and reconciled on 18 November; they remain diagnostics, not strategy returns. Historical fixed-size strategy curves, the frozen 10% ETF comparator and the 18 November pre-simplification −60% SH target remain **HISTORICAL**, not risk-v3 performance. Competition analytics uses broker-observed day-start equity days, not an intraday curve derived from this fill. One strategy entry does not validate strategy P&L or forward edge; no strategy SELL, SPY fill or completed strategy round trip is evidenced.

The active risk view enforces the risk-v3 one-position RiskGate limit (matching the strategy's one-position rule), the 40% signed-effective ceiling, ±5pp target tolerance, 2% daily drawdown, US$5 cash buffer, quote 300s and account 60s limits, and the 40% competition single-security concentration cap (`R019`). Only the supervised path skips the 10% research floor; a prepared preview's per-rule states and current/post-order signed exposure are not approval or fills.

## Time and number formatting

- Event reaction returns and volume ratios arrive as fractions (`0.0288`, `1.49`) and render as percentage points (`+2.88%`) or a multiplier (`1.49x`). Values already scaled by the backend use a separate formatter so they are not multiplied twice.
- API timestamps are UTC and render with an explicit `UTC` suffix. US market times render in `America/New_York`; provider session states such as `AFTERNOON` display as “Regular session”.
- “Page fetched” shows when the browser last called the API and is explicitly not the broker data time. Quote rows show the broker observation time and its age.
- Quote age is computed from the broker timestamp; sub-5-second provider clock skew displays as `0s`, and stale quotes show their age separately from future-date errors.

## Required states

| State | Behaviour |
|---|---|
| Loading | Route skeletons / in-page skeleton blocks |
| Broker unavailable | `UNAVAILABLE` state and safe reason; no substituted account values |
| Quote stale | Amber tile, explicit age and “outside 300s execution window” |
| Session closed | Shown as a gate input; never treated as executable |
| Empty positions/orders | Explicit observed-empty panel sourced from broker response |
| API disconnected | Error panel with retry; last successful data retained on background failure |
| Reconciliation attention | Amber status; backend still reports execution locked |
| Competition analytics | `EMPTY` until the first broker-observed equity day; x-axis stays fixed to the eight competition trading days (17 Nov – 27 Nov) and lines end at the last real observation |
| No Qoder evidence | Empty state; no synthetic agent summary |

## Display quote separation

`MoomooQuoteFeed.observe_quote()` returns a `QuoteObservation` for display. It allows stale observations so the UI can show age honestly, but it never returns an executable `Quote`. The RiskGate still receives only strict `get_quote()` results: ≤300 seconds, positive price, `NORMAL`, not suspended and regular session only.

For `CURRENT_MARKET_READ_ONLY` runs, `/agents` shows the sanitized collection time, account snapshot time and each quote's broker timestamp and market state. The dashboard refresh time (`UI refreshed`) is separate from these broker timestamps. The backend exposes only the sanitized collection summary; raw account identifiers and the account fingerprint are excluded.

## Account and secret handling

- Browser receives only the masked account id (`****0101` style), never the full id or fingerprint.
- OAuth tokens remain in DPAPI storage outside the repository and are never passed to Next.js.
- Agent text is truncated to 2,500 characters per role and clearly marked untrusted.
- Raw Qoder logs, prompts and raw broker payloads are not exposed.

## Visual system reused from the template

Sidebar shell, inset content surface, breadcrumb, command palette, theme toggle, cards, badges, table styling, typography and Tailwind/shadcn configuration. MooTrade added its own provenance primitives, six pages, typed API client, polling hook and read-only proxy. Historical curves use Recharts.

## Run

See `frontend/README.md`. The backend API is started with:

```bash
cd backend
../.venv/Scripts/python.exe -m uvicorn app.dashboard.api:app --host 127.0.0.1 --port 8000
```

No order endpoint is started, and `ORDER_WRITES_ENABLED` must remain `false`.

## Recorded submission replay

`app.dashboard.recorded:app --factory` serves seven saved public responses on loopback with GET-only access. It imports no broker adapter and loads no credentials or ledger. `submission/dashboard.json` captures genuine read-only observations on 27 November 2026; replay provenance is RECORDED_REAL_BROKER_READ / RECORDED_CONTROLS / RECORDED_LEDGER. A global banner identifies recorded mode and observation time. Saved LIVE state markers become HISTORICAL. Quotes, holdings and controls remain time-bound observations, never current authority.
