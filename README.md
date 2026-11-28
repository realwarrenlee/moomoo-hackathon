# MooTrade

**Three Qoder Cloud Agents. One deterministic risk gate. An auditable PAPER-trading workflow.**

Built for the **Moomoo × Qoder AI Trading Agent Challenge**, MooTrade turns daily SPY data into a reviewed SPY / SH / CASH decision. Python computes the signal, sizes the proposal and enforces execution rules. Qoder agents research and challenge the decision. A single guarded adapter handles authorised competition-paper orders, while six read-only dashboard pages expose the evidence.

![MooTrade performance analytics in a 16:10 laptop viewport](submission/screenshots/analytics.png)

[Performance](#performance) · [Run locally](#run-locally-with-the-paper-account) · [Architecture](docs/architecture.md) · [Presentation](submission/deck/mootrade.pdf) · [Evidence](docs/evidence.md)

## What it does

- **Research:** genuine coordinator, researcher and independent risk-auditor Cloud Agent sessions review pinned inputs and deterministic proposals.
- **Strategy:** completed daily SPY bars select SPY, inverse ETF SH, or CASH, with 10%, 25% or 40% target allocations and one directional position.
- **Risk:** typed contracts, exact account identity, fresh data, buying power, concentration, drawdown, owner authority and persistent kill-switch checks must pass.
- **Execution:** one paper-only adapter persists the submission key before writing. Ambiguous outcomes become `UNKNOWN`, stop further submissions and require reconciliation.
- **Observation:** Next.js / TypeScript and Python / FastAPI expose account, order, agent, risk, analytics and audit evidence. Credentials stay on the backend.

## Performance

The account series contains **eight broker-observed day-start equity values**, separate from historical backtests and mock tests. It does not establish a final closing valuation or strategy profitability.

| Measure | Observed result |
|---|---:|
| Starting competition equity | USD 100,000.00 |
| Latest saved account snapshot, 27 November | USD 99,909.39 |
| Account return across saved day-start observations, 17–27 November | −0.0906% |
| Maximum drawdown across those observations | 0.2315% |
| SPY completed-close return, 17–27 November | −0.5625% |
| Broker-confirmed strategy entry | BUY 288 SH at average USD 34.84 |

Sources: [saved account observations](submission/dashboard.json), [separate broker fill confirmation](evidence/auto/2026-11-19/broker-fill-verification-20261120T144338Z.json), and the [28 November connection check](docs/evidence.md#28-november-2026--connected-dashboard-and-readme). The connected analytics request retrieved the completed 27 November SPY close; the older submission capture ends its SPY series on 25 November.

Account day-start equity and SPY closes use different observation schedules. Their return difference does not establish outperformance. The sample is too short for a reliable Sharpe ratio or forward-edge claim; no completed strategy round trip is evidenced. QQQ diagnostic fills remain connectivity evidence.

## Dashboard

These screenshots use **1440 × 900 (16:10 laptop format)** and the connected read-only backend, rather than the recorded-demo server. Agent and audit pages show saved run and ledger evidence. The account connection status at capture time is documented below; unavailable values remain visibly unavailable.

<details>
<summary><strong>Overview — account, latest decision and execution eligibility</strong></summary>

![Overview from the connected read-only API](submission/screenshots/dashboard.png)

</details>

<details>
<summary><strong>Agent Activity — Qoder review and deterministic decision evidence</strong></summary>

![Agent Activity and decision timeline](submission/screenshots/agents.png)

</details>

<details>
<summary><strong>Portfolio & Orders — broker holdings and order history</strong></summary>

![Portfolio and Orders with explicit account availability](submission/screenshots/portfolio.png)

</details>

<details>
<summary><strong>Risk Centre — policy limits and execution controls</strong></summary>

![Risk Centre with risk-v3 limits and activation status](submission/screenshots/risk.png)

</details>

<details>
<summary><strong>Audit Log — append-only order and control events</strong></summary>

![Audit Log with recorded lifecycle events](submission/screenshots/audit.png)

</details>

**Connection check, 28 November 2026:** the authenticated Moomoo read-only API responds and quotes are accessible, but its simulated-account list currently omits the pinned competition account. The account lock therefore rejects account/position reads. The owner reports the account is still visible in Moomoo. Read-only reauthorisation completed, but the broker still omits it; the existing execution client’s separate read-only account check also fails. Historical account observations above are not a substitute for a successful current account read. See [connection evidence](docs/evidence.md#28-november-2026--connected-dashboard-and-readme).

## Demonstrated trading loop

| Outcome | Primary evidence |
|---|---|
| Three agents reviewed the deterministic 288 SH proposal | [Completed Qoder run](evidence/qoder/qoder-e941874f-cf97-4cce-a479-f238d767ba14.json) |
| Scheduled executor submitted the 20 November entry | [Original acknowledgement](evidence/auto/2026-11-19/auto-paper-20261120T143504Z.json) |
| A later broker read confirmed FILLED, 288 SH at USD 34.84 | [Fill verification](evidence/auto/2026-11-19/broker-fill-verification-20261120T144338Z.json) |
| A later ambiguous submission blocked subsequent trading | [24 November abstention](evidence/auto/2026-11-23/auto-paper-20261124T143503Z.json), [25 November abstention](evidence/auto/2026-11-24/auto-paper-20261125T143504Z.json) |
| Owner-gated resolution followed broker re-verification | [Incident and reconciliation record](docs/evidence.md) |

An acknowledgement is never treated as a fill. Abstention and failure handling are part of the demonstrated workflow.

## How it works

```mermaid
flowchart LR
    M[Completed daily bars] --> S[Python signal and sizing]
    S --> Q[Qoder coordinator / researcher / auditor]
    Q --> G{Deterministic risk gate}
    G -->|Reject or abstain| L[Append-only SQLite ledger]
    G -->|Eligible| A{Owner authority}
    A --> B[Paper-only broker adapter]
    B --> P[Moomoo competition PAPER account]
    P --> R[Broker reconciliation]
    R --> L
    L --> API[Read-only FastAPI]
    API --> UI[Next.js dashboard]
```

Agent outputs are untrusted proposals. Every supervised BUY or SELL requires owner approval for its exact proposal and submission key. Autonomous execution requires a separately authorised activation and the same deterministic checks. The documented activation **expired on 27 November 2026 at 18:00 UTC / 28 November at 02:00 SGT**; this release grants no extension.

The risk-v3 entry cap is the lower of 40% of current equity and USD 40,000. Controls include a 2% daily-drawdown brake, USD 5 cash buffer, quote/account freshness limits, durable idempotency and reconciliation. The persistent kill switch blocks new orders without automatically liquidating positions. There is no live-money routing or implicit account switching. See [strategy and risk](docs/strategy-and-risk.md) and [trust boundaries](docs/architecture.md).

## Install and verify

Python 3.11+, Node.js 22.18+ and pnpm 10.20.0. Real broker OAuth storage uses Windows DPAPI.

From the repository root in PowerShell:

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.lock
.venv/Scripts/python -m pip install --no-deps -e .
powershell -ExecutionPolicy Bypass -File scripts/verify.ps1
```

Verification runs backend tests, frozen frontend installation, frontend tests, typecheck, lint, production build and dependency audit. Current local results: **580 backend tests and 19 frontend tests passed**. Dated checks and limitations are in [the evidence record](docs/evidence.md). On macOS/Linux, use `.venv/bin/python` for local tests; see [frontend checks](frontend/README.md#checks).

## Run locally with the paper account

Set up the pinned competition-account identity and owner-completed read-only OAuth as described in [operations](docs/operations.md#environment-configuration). Keep `ORDER_WRITES_ENABLED=false`. Tokens stay in the encrypted local store, outside the repository.

Terminal 1, repository root:

```powershell
.venv/Scripts/python -m uvicorn app.dashboard.api:app --host 127.0.0.1 --port 8000
```

Terminal 2:

```powershell
cd frontend
npx --yes pnpm@10.20.0 install --frozen-lockfile
npx --yes pnpm@10.20.0 run dev --hostname 127.0.0.1
```

Open [the local dashboard](http://localhost:3000/dashboard). The Next.js server proxies reads to FastAPI; the browser receives no broker credentials. Use free ports and preserve any existing services. Authentication, account mismatches and stale data are shown explicitly; they never enable fallback account routing.

Read-only verification commands:

```powershell
.venv/Scripts/python -m app.cli moomoo-auth-status
.venv/Scripts/python -m app.cli moomoo-read
```

For OAuth renewal, supervised commands, scheduling and recovery, follow [operations](docs/operations.md).

## Project map

| Path | Contents |
|---|---|
| `backend/app/` | Contracts, strategy, risk gate, ledger, broker adapter and dashboard API |
| `backend/scripts/` | Research, scheduling, monitoring and evidence tools |
| `backend/tests/` | Contract, safety, reconciliation and integration fixtures |
| `frontend/` | Six-page Next.js / TypeScript dashboard |
| `qoder/` | Sanitized Cloud Agent role exports and tool schemas |
| `evidence/` | Original PAPER, Qoder, scheduler and HISTORICAL research artifacts |
| `submission/screenshots/` | Connected-dashboard laptop screenshots |
| `submission/` | PDF deck, saved evidence, recorded captures and manifest |

## Documentation and submission

- [Submission checklist and packaging](submission/README.md) · [Qoder-generated presentation and provenance](submission/deck/mootrade.pdf)
- [Three-minute walkthrough](docs/judge-demo.md) · [Verified integrations](docs/integrations.md)
- [Qoder setup](qoder/README.md) · [Dashboard contracts](docs/dashboard.md) · [Reusable components](docs/reusability.md)
- [Historical research archive](docs/archive/strategy-research.md) · [Engineering contract](AGENTS.md)

Validate links and evidence assertions from `backend/` with `python -m scripts.check_submission`. Build the public archive from the root with `python scripts/package_submission.py`; it writes `data/mootrade-submission.zip` and a SHA-256 manifest, excluding credentials, local configuration, databases and build artifacts. Upload status remains tracked in the [submission checklist](submission/README.md#submission-checklist).

## License

MooTrade application code is [MIT licensed](LICENSE).
