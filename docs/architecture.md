# Architecture — MooTrade

**Status (27 November 2026):** the account lock, deterministic gate, mock broker, ledger, read-only REST adapter, deterministic research pipeline, three-agent read-only Qoder workflow and six-page dashboard exist. The current mandate is **risk-v3 only (SPY/SH, 10%–40% allocations, CASH when no valid trade)**. EVERY supervised BUY/SELL still requires exact-proposal/key owner approval. Separately, the owner-recorded activation at `2026-11-20T02:25:30Z` authorised scheduled `AUTO_PAPER` until `2026-11-27T18:00:00Z` (the close of the final shortened session) for the pinned competition PAPER account and risk-v3 limits. `.env` remains `TRADING_MODE=SUPERVISED_PAPER`, `ORDER_WRITES_ENABLED=false`; the scheduler wrapper selects `AUTO_PAPER`, with writes enabled only inside its executor. The first autonomous strategy BUY, 288 SH (order `3120451`), was acknowledged on 20 November and separately confirmed FILLED by a later read-only broker check. A 23 November ambiguous submission recorded `UNKNOWN` and blocked all autonomous submissions for three sessions until the owner-gated resolution re-verified the broker live and marked it `REJECTED` on 27 November — the fail-closed protocol observed end-to-end; see [evidence](evidence.md). The 18 November QQQ BUY/SELL remain diagnostic only. No strategy SELL, SPY fill, strategy round trip or profitability is demonstrated. UPRO/SPXU remain excluded by default-deny validation; historical risk-v1/v2 pins remain inert audit records. Execution OAuth has `quote:read trade:read trade:write`, but account-exclusive write scope remains unverified. These documentation updates grant no new authority.

## One-sentence system design

Qoder Cloud Agents review a deterministic SPY signal and its proposal; a Python policy engine validates it; supervised and time-limited autonomous executors share the same deterministic service and paper-only broker adapter, the only order path; an append-only event store and reconciler supply a read-only dashboard.

## Logical flow

```mermaid
flowchart TD
    S[Local Task Scheduler / approved manual run] --> A[Coordinator agent]
    A --> R[Researcher agent]
    R --> V[Risk auditor agent]
    V --> G{Deterministic signal + risk gate}
    G -->|Reject| L[Audit event ledger]
    G -->|Approve| H{Mode-specific owner authority}
    H -->|Exact proposal/key approval| E[Operator-only supervised CLI]
    H -->|Valid time-limited risk-v3 activation| X[Scheduled AUTO_PAPER executor]
    E --> B[Shared deterministic service + paper-only broker adapter]
    X --> B
    B --> M[Moomoo competition paper account]
    M --> C[Order status and account reconciliation]
    C --> L
    L --> API[Read-only FastAPI models]
    API --> UI[Next.js dashboard]
    K[Persistent kill switch] --> G
    K --> B
```

**Non-negotiable boundary:** agents may propose and explain, never authorise. EVERY supervised BUY/SELL needs explicit owner approval for its exact proposal/key; only `AUTO_PAPER` may use the valid unexpired risk-v3 activation instead (R014). Both paths require fresh deterministic gate eligibility and the same paper-only adapter. A passing gate is not owner approval, and an activation never approves a supervised order. The diagram shows logical flow across separate research and execution runs, not agent access to an executor.

**Implemented research path (read-only):** `backend/app/research/` computes the SPY signal from completed daily bars, determines a tiered signed target (`0%` CASH or `10%`/`25%`/`40%` magnitude), selects SPY, SH or CASH, and builds a typed `TradeProposal`. Signal arithmetic, selection, sizing and HOLD/exit/reversal/resize/duration state are deterministic. Research has no broker-write path; a separate supervised or activated autonomous executor revalidates proposals before submission. Risk-v3 is the only active policy, not selected by an old activation row. UPRO/SPXU are outside the universe and rejected by default-deny validation. The 40% signed-effective ceiling, declared-target tolerance of ±5 percentage points, 2% drawdown brake, US$5 cash buffer and freshness checks (quote 300s, account 60s) remain. RiskGate permits at most one position, matching the strategy's one directional position. QQQ is historical diagnostic reconciliation only.

**Implemented supervised boundary (operator-only):** `backend/app/supervised.py` composes execution OAuth, read-only REST broker, quote feed, `MoomooPaperBroker`, RiskGate, ledger and `TradingService`, shared with the autonomous executor. The supervised workflow uses `SUPERVISED_PAPER`, both `--enable-order-writes` and exact `--confirm-client-order-key`, durable approval for EVERY BUY/SELL proposal/key, a fresh regular-session quote, reconciled competition account, clean kill switch and every applicable rule. The existing `moomoo-supervised-preview` and `moomoo-supervised-execute` arguments gain `--proposal-file`: load the exact research proposal, preserving timestamps, evidence and target, and reject mismatches with any required CLI field. Preview reports per-rule states and current/post-order signed-effective exposure without submitting. Submission happens once; ambiguous outcomes become `UNKNOWN` with no retry; fills require read-only reconciliation. Qoder/MCP agents have no path to these commands. Current verification results and the genuine submission-disabled preview are recorded in `docs/evidence.md`.

**HISTORICAL activation records, not current authority:** two append-only pins remain: `SPY`/`SH` under `risk-v1` (5% position fraction, 10% single / 30% gross, no leverage; 18 November 2026 16:03Z), and `risk-v2` (SPY/UPRO/SH/SPXU, 20% floor, 150% signed-effective ceiling, 3x leverage, 2% drawdown; 18 November 2026 23:58Z). Both were superseded by the 20 November 2026 risk-v3 cutover (SPY/SH only, 10%–40% or CASH, one position, 1x). Do not reinterpret, delete or reactivate the retired pins. `backend/app/trading_mode.py` validates the separately owner-authorised, time-limited risk-v3 activation for autonomous runs. Retired pins never authorise execution, and no activation substitutes for exact-order approval on the supervised path.

**AUTO_PAPER schedule (Mode B active, time-limited):** `backend/scripts/auto_paper_run.py` and `schedule_auto_paper.py` run from `MooTrade Auto Paper Scheduler` (09:35–10:30 ET, 13:35Z/14:35Z triggers, pinned completed decision artifact, fresh broker checks, no missed-window backfill or ambiguous retry). `run_auto_paper_schedule.cmd` selects `TRADING_MODE=AUTO_PAPER` with `ORDER_WRITES_ENABLED=false`; the scheduler enables writes only for its in-process executor. Every run revalidates the owner-recorded risk-v3 pin (`2026-11-20T02:25:30Z` to `2026-11-27T18:00:00Z`), bound to the exact competition PAPER account, `spy-directional`, SPY/SH, 10%/40% exposure and 2% drawdown, plus all applicable gates, freshness, idempotency and reconciliation checks. R014 accepts this pin only in autonomous mode; expiry fails closed. Mode A remains a supervised decision-only alternative (`AUTO_PAPER_DECISION`, never submits), not the current wrapper mode. The first autonomous run submitted BUY 288 SH on 20 November; acknowledgement and later broker-confirmed fill are separate observations in [evidence](evidence.md).

**Implemented daily risk monitor (read-only):** `backend/scripts/risk_monitor.py` runs in three ET windows (reconcile `09:45-10:30`, midday `12:00-13:00`, pre-close `15:45-16:00`) from one Task Scheduler task with eight dual-DST triggers (including shortened-session pre-close). It builds its stack with `order_writes_enabled=False` and refuses an enabled environment flag or a trade-write token. It reconciles ambiguous submissions, checks the 2% daily-drawdown brake and signed-effective risk-v3 exposure, flags open orders and appends `RISK_BREACH` events; it skips symbols outside the risk-v3 universe (e.g. historical UPRO/SPXU holdings) instead of crashing. The persistent kill switch engages on daily drawdown or unresolved ambiguous submissions at pre-close; exposure/duration/open-order breaches are reported only. The monitor never submits or triggers liquidation. Manually supervised reductions/exits require exact-proposal/key approval; scheduled strategy exits are separate decisions requiring the valid risk-v3 activation and all applicable gates. An engaged kill switch blocks both, including exits. `moomoo-kill-switch` also permits confirmed, audited operator engagement/release.

**Implemented read-only Qoder workflow:** `backend/scripts/qoder_readonly_run.py` coordinates three Cloud Agents: a coordinator that validates the run boundary and closes the report, a researcher that calls `research_market`, and an independent auditor that reviews the result and calls `evaluate_proposal` when a proposal exists. The researcher reviews runner-pinned SPY/SH bars and, in current mode, sanitized read-only account and quote inputs; agents cannot alter the deterministic signal or write market data. Custom tools are executed in local Python by `backend/app/qoder_tools.py`, whose handler allowlist, strict input schemas, pinned run state and proposal-to-research binding prevent arbitrary commands or modified proposals. Agents receive no Moomoo MCP tools, Vault bindings, repository resources or order authority.

## Services and responsibilities

| Component | Owns | May perform broker writes? |
|---|---|---|
| Account lock | Exact simulated-account resolution by masked id + SHA-256 fingerprint; rejects live, other-paper and market-only matches | No |
| Coordinator agent | Validates the run boundary and closes the report from sanitized deterministic artifacts | No |
| Researcher agent | Reviews the SPY trend, 10-session return, volatility, target ETF or CASH and data-quality flags | No |
| Risk auditor agent | Independent challenge of thesis, stale data, concentration, leverage and downside | No |
| Policy gate (Python) | Risk-v3 only: SPY/SH allowlist, 10%–40% sizes or CASH, cash, signed exposure, drawdown, one-position limit, mode-aware R014 authority, circuit breaker and kill switch | Eligibility only; exact-order approval (supervised) or valid activation (autonomous) required; no direct writes |
| Supervised / autonomous executor + shared broker adapter | Exact paper account route, mode-specific authority, idempotency, order submission and status checks | Yes, only with scoped writes and all applicable checks passed |
| Reconciler | Broker/ledger comparison, uncertain states, sync health | Read-only; cancellation only if separately authorised |
| Risk monitor (scheduled) | Read-only windowed checks, breach events, kill-switch engagement on drawdown/unresolved-ambiguous only | No |
| Event ledger | Immutable decision/order/fill/risk event history | No |
| FastAPI | Read-only dashboard models; no trading control route | No |
| Next.js | Read-only human observation; PAPER and provenance labels | No direct MCP or credential access |

## Trust boundaries

1. **Market and agent text:** untrusted. Research, news and model output cannot modify permissions, instruments, limits, event direction or code.
2. **Cloud agent environment:** uses least-privilege connector scopes. No live accounts. Store secrets in Qoder-supported secure storage, not agent prompts.
3. **Policy engine:** deterministic Python with versioned rules; accepts validated typed proposals only.
4. **Broker adapter:** owns the only order-write path. Must match the competition account identifier/fingerprint, not merely a flag passed by an LLM.
5. **Dashboard:** displays server-trusted state; no exposed OAuth tokens. Control endpoints require authentication if reachable beyond localhost.
6. **MCP tool surface:** the Qoder Cloud Agent `moomoo-mcp-readonly-test` v4 uses the documented `mcp_toolset` policy to set `always_deny` on all ten order-writing tools and exposes only the built-in `Read` tool; `Bash`, `WebFetch`, `WebSearch`, `Write` and `Edit` are absent. A fresh v4 session with vault `vault_00vqvi7wl0xs2mgffyo8` attached registered the Moomoo read tools and returned the competition account state; without the vault, MCP initialization returned HTTP 401. No order tool registered, so no order could be executed or contact an order endpoint. Raw Moomoo tool results contain full account ids, so cloud session event logs must not be exported. The local interactive Qoder session still exposes the full Moomoo tool set, including order tools; it must not be used as the execution boundary. The read-only adapter uses only four simulated-account read tools and has no write method. `.env` and read-only processes retain `ORDER_WRITES_ENABLED=false`; the scheduler's scoped executor writes do not expand agent permissions. See `docs/integrations.md`.

## Minimum contract examples

HISTORICAL proposal shape (retired-size example, not an executable v2 proposal or a Moomoo API contract):

```json
{
  "schema_version": "1",
  "run_id": "example-run-001",
  "strategy_version": "spy-directional",
  "decision_time_utc": "2026-11-18T21:00:00Z",
  "data_as_of_utc": "2026-11-17T21:00:00Z",
  "symbol": "SH",
  "action": "BUY",
  "requested_quantity": 147,
  "thesis": "SPY 10-session return and trend are bearish; target inverse exposure through SH",
  "invalidation": "Exit at the next open after a neutral, opposite or volatility-ceiling signal",
  "evidence_ids": ["bar:SPY:2026-11-17", "bar:SH:20261117"]
}
```

Policy outcome fields: `proposal_id`, `policy_version`, `decision` (`APPROVE`/`REJECT`), `reasons[]`, `approved_quantity`, `account_snapshot_id`, `expires_at_utc`, `audit_event_id`. The risk decision has a 30-second TTL and is bound to the exact proposal/account snapshot; a changed snapshot requires rechecking. This expiry does not expire or replace the separate durable owner approval.

Order fields: `client_order_key`, `proposal_id`, `paper_account_id` (stored securely/redacted in exports), `broker_order_id`, `status`, `submitted_at`, `last_broker_sync`, `fills[]`. Never use a model-generated order ID as authoritative.

## Order lifecycle and idempotency

```text
PROPOSED
  -> POLICY_REJECTED
  -> POLICY_APPROVED -> SUBMITTING -> ACKNOWLEDGED
                                          -> PARTIALLY_FILLED -> FILLED
                                          -> CANCELLED / REJECTED
                                          -> UNKNOWN (timeout/ambiguous result)
```

- Persist unique `client_order_key` **before** write. If provider supports client order IDs, use them; otherwise use a persistent local de-duplication guard and reconcile by broker order history.
- EVERY supervised BUY and SELL requires durable owner approval for the exact proposal/key (`R014`), even after prior fills. `approve-first-order` is the retained historical CLI name, used for each order; it never submits. The owner approval is durable; the separate risk decision expires after 30 seconds and must be refreshed on expiry or changed account state. `R014` is mode-aware: in `AUTO_PAPER` only, a valid unexpired risk-v3 activation pin (account fingerprint, strategy version, symbol allowlist and pinned limits bound; recorded durably with an expiry) replaces per-order approval. The pin is re-validated deterministically on every autonomous run and never applies on the supervised gate.
- Enforce explicit status transitions in the ledger (`SUBMITTING -> ACKNOWLEDGED/PARTIALLY_FILLED/FILLED/CANCELLED/REJECTED/UNKNOWN`); terminal states cannot move backwards.
- For `UNKNOWN`, stop fresh submissions, query status and account state; never blindly replay a write.
- Broker status wins over local assumption; ledger preserves all intermediate states.
- Kill switch blocks all new orders, including supervised and autonomous exits, and persists across restarts. It never triggers liquidation. Cancelling open paper orders is a separate, explicitly authorised and logged action.

## Event store

Append-only `events`: `event_id`, `occurred_at_utc`, `run_id`, `event_type`, `source`, `payload_redacted_json`, `correlation_id`, `schema_version`.

Suggested event types: `RESEARCH_COMPLETED`, `PROPOSAL_CREATED`, `NO_TRADE`, `POLICY_APPROVED`, `POLICY_REJECTED`, `ORDER_SUBMISSION_STARTED`, `ORDER_ACKNOWLEDGED`, `ORDER_UNKNOWN`, `FILL_CONFIRMED`, `RECONCILIATION_OK`, `RECONCILIATION_MISMATCH`, `KILL_SWITCH_ACTIVATED`, `AGENT_ERROR`.

Materialised dashboard views may be rebuilt from events and verified broker snapshots. Do not mutate event records when correcting an earlier belief; append a correction/observation.

## Implemented dashboard read API

`backend/app/dashboard/api.py` exposes only `GET /api/v1/{health,overview,portfolio,risk,agents,analytics,audit}`. It refuses `ORDER_WRITES_ENABLED=true`; non-GET methods return `405`; non-loopback access requires a bearer token. There is no order, cancellation or control route. Health/safety views must distinguish the API/default process (`SUPERVISED_PAPER`, writes disabled) from the time-limited authorised `AUTO_PAPER` scheduler and its scoped executor writes; a read-only API flag does not mean the scheduler is disabled. Show the recorded activation and expiry without treating historical pins as authority. Risk-v3 is the sole active policy; show its limits, SPY/SH execution allowlist and broker-derived gross/signed-effective exposure, not selectable retired caps. Historical artifacts keep their original policy/provenance. See `docs/dashboard.md`.

## Runtime / deployment

- Development: local FastAPI and Next.js; mocked broker available for tests; real cloud agent runs use Qoder managed runtime.
- Production demo: hosted dashboard/backend **only if needed**; database must have a durable volume and recover after restart. Do not place a local SQLite DB on ephemeral hosting.
- Only the backend/restricted Qoder connector has secrets. Browser receives sanitised, least-privilege data.
- Set all event timestamps in UTC; show Singapore time in UI. US market-day handling must be timezone aware.

## Failure modes to test before enabling order writes

Stale quote; incorrect account; account desync; invalid instrument; insufficient funds; duplicated run; ambiguous broker response; partial fill; API rate limit; MCP OAuth expiry; malformed provider JSON; secret expiry; process restart; drawdown threshold; kill-switch persistence; frontend showing stale state; direct MCP order-tool bypass.

## Portable release

`qoder/agents/` preserves sanitized deployed role definitions and `qoder/tools/` contains the implemented input schemas. Machine-specific IDs live in ignored `backend/config/current_market.local.json`; copy the example for a new installation. These exports grant no execution authority.

The separate `app.dashboard.recorded` factory serves the sanitized capture in `submission/dashboard.json` on loopback. It imports no broker adapter, loads no credentials or ledger, exposes GET only and supplies an unmistakable recorded PAPER banner. The capture is a timestamped replay; the ordinary API continues to use current read-only broker observations.
