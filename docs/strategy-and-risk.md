# Strategy and risk specification

**Active strategy:** `spy-directional` — deterministic daily S&P 500 directional research through SPY, SH or CASH, with **risk-v3 only** tiered sizing: 0% cash or 10%–40% of equity, 1x instruments only. Risk-v1 is retired; the pre-simplification risk-v2 (20% floor, 150% ceiling, 3x leverage, UPRO/SPXU selection) was replaced by **risk-v3 on 20 November 2026** and is **HISTORICAL** evidence only.

**Current mandate (20 November 2026):** risk-v2 was simplified to risk-v3 — SPY bullish / SH bearish / CASH when no valid trade, allocations 10%–40%, no leveraged ETFs, no margin/short/options, one directional ETF position at a time. UPRO/SPXU were removed from the candidate universe, instrument selection, supervised execution allowlist, automated paper-trading eligibility and decision-generation paths; their historical audit records and evidence are preserved unchanged. The stale 576-SH BUY approval (`spy-directional-2026-11-19-SH-BUY`, old 20% weak tier) was superseded in the append-only ledger (1:37Z, `APPROVAL_SUPERSEDED` event) and can no longer authorise an order. Explicit, durable owner approval for **EVERY supervised BUY and SELL**, bound to the exact proposal and client order key, remains required. Separately authorised scheduled `AUTO_PAPER` execution uses the risk-v3 activation recorded at `2026-11-20T02:25:30Z`, expiring at `2026-11-27T18:00Z`, bound to SPY/SH, 10%–40% exposure and the 2% drawdown limit, plus the full deterministic gate on every run. Local `.env` defaults remain `TRADING_MODE=SUPERVISED_PAPER` and `ORDER_WRITES_ENABLED=false`; `run_auto_paper_schedule.cmd` sets `AUTO_PAPER` with writes disabled, and the scheduler scopes writes to the in-process executor only. The first autonomous strategy BUY (288 SH, order `3120451`) was broker-confirmed filled on 20 November; see [evidence](evidence.md). Retired pins remain **HISTORICAL**, not current authority. This documentation records existing authorisation and evidence; it grants no new permission or activation.

## One-page strategy specification

**Hypothesis:** a persistent 10-session S&P 500 move, confirmed by price relative to its 50-session trend, can be followed with one directional ETF sized to the strength of the signal, subject to volatility and portfolio controls.

**Decision sequence (risk-v3):** (1) analyse SPY; (2) determine BULLISH/BEARISH/NEUTRAL; (3) determine strength/risk; (4) calculate a **target signed S&P 500 exposure fraction** (0% or ±10%–±40%); (5) choose SPY (bullish) / SH (bearish) / CASH; (6) compute cash allocation and whole shares; (7) apply RiskGate and mode-specific authority — exact-proposal/key owner approval for every supervised BUY/SELL, or a valid risk-v3 activation pin for scheduled `AUTO_PAPER` only; (8) execute through the paper-only adapter after fresh preflight; (9) evaluate strategy exits/resizes through the same gate and applicable authority. The separate read-only risk monitor never submits, reduces or liquidates.

| Question | Deterministic answer in `spy-directional` |
|---|---|
| What is measured? | SPY's 10-session `close/close` return, its 50-session simple moving average and its 20-session annualised realised volatility, all from completed daily bars. |
| Direction (risk-v3)? | The sign of the 10-session return: `>= +1.5%` BULLISH, `<= -1.5%` BEARISH, otherwise NEUTRAL/CASH. |
| Volatility gates? | 20-session annualised volatility above `40%` forces CASH. |
| Target exposure? | Tiered by the absolute 10-session return (risk-v3): below `1.5%` → `0%` (CASH); `1.5–3%` → `10%` (weak); `3–5%` → `25%`, trend-confirmed `40%` (moderate); `5–8%` → `40%` (strong); `>= 8%` → `40%` (exceptional, capped). All tiers are the fraction of **equity** in signed S&P 500 exposure; nothing can exceed `±40%`. |
| Which ETF? | SPY (bullish) / SH (bearish), 1x only. UPRO/SPXU are outside the risk-v3 universe. |
| Cash allocation? | `equity × |target|` — a 40% target spends 40% of equity on SPY or SH; a 10% target spends 10%. Whole shares, cash-only, never margin. |
| BUY / SELL / HOLD / CASH? | BUY when flat and a target is selected; HOLD when the target equals the held ETF; SELL when the held ETF is no longer the target or the target is CASH. One directional position at a time. |
| Reversal? | A SELL or CASH decision comes first. The opposite entry is considered only by a later run that observes a confirmed flat broker position. |
| Resize? | Deterministic rules only, never discretionary LLM instructions: a tier move on the same held symbol resizes when the share delta is `>= 1` share and `>= 5%` relative (SELL excess or BUY top-up); a direction flip SELLs first. |
| Who decides? | Deterministic code computes the signal, tier, selection, sizing and state transition. Three Qoder agents reason and challenge. The RiskGate is final. |

### Signal and eligibility

- Evaluate once after a session closes. The bar file must end on the latest completed US session, contain at least `51` sessions, and contain both SPY and SH bars.
- Tier criteria are transparent and reproducible from the existing return/trend/volatility measurements. An LLM confidence percentage is never equated with an empirically calibrated probability of success.
- No intraday signal, parameter search or unregistered strategy is used.
- An agent may describe or challenge the signal but cannot change the computed direction, target, quantity or controls.
- Missing, stale or incomplete data abstains; it never fabricates a bar, quote, fill or decision.
- The same daily signal never generates repeated intraday BUY orders. Position adjustments follow the explicit deterministic resize rules above.

### Instrument universe and verified mapping

Both positions are opened with **BUY** orders. SH has negative economic direction but is still bought, never shorted. Effective exposure is `direction × daily leverage`.

| Symbol | Benchmark | Direction | Daily leverage | Effective exposure | Status |
|---|---|---:|---:|---:|---|
| SPY | S&P 500 | +1 | 1x | +1x | risk-v3 universe; quote/history verified; read-only MARKET cash-buy capacity verified 19 Nov; no fill claimed |
| SH | S&P 500 (inverse) | -1 | 1x | -1x | risk-v3 universe; quote/history verified; read-only MARKET cash-buy capacity verified 19 Nov; broker refused all five sanctioned pre-simplification submissions with `ret_code=-5` (backend business error); cause verified 20 Nov via the official handbook: competition stock/ETF exposure is capped at **40% of total initial account assets**, so the 1,764-share (~60%) entry was rejected; risk-v3 tiers stay within ±40%, so `R019` is the binding ceiling; first autonomous risk-v3 BUY `3120451` filled 288 SH at average US$34.84 on 20 Nov, separately broker-confirmed after acknowledgement — see [evidence](evidence.md) |

UPRO and SPXU were part of the pre-simplification risk-v2 universe; risk-v3 removed them entirely and their proposals are rejected by default-deny symbol validation. Their read-only quote/book/session observations remain **HISTORICAL** evidence in [`docs/integrations.md`](integrations.md).

The earlier verified snapshot contains 370 read-only Moomoo daily bars per symbol through 17 November 2026; the latest completed decision below uses 19 November bars. Quote, order-book and market-state observations are recorded in [`docs/integrations.md`](integrations.md). Metadata lives in [`backend/app/research/instruments.py`](../backend/app/research/instruments.py). Quote support alone does not establish competition-account execution acceptance; the first SH fill is separate broker evidence, not proof of SPY acceptance. SPY/SH eligibility alone grants no order permission: every submission requires the full gate and either exact supervised approval or valid scheduled risk-v3 authority. QQQ is preserved for historical diagnostic reconciliation only. CASH is always permitted.

### State machine, sizing and costs

**Active risk-v3 tiered sizing:**

- Target exposure fraction `f` (signed) comes from the tier table: below `1.5%` → `0%`; `1.5–3%` → `10%`; `3–5%` → `25%` (trend-confirmed `40%`); `5–8%` → `40%`; `>= 8%` → `40%`. The selected ETF is SPY for `f > 0` and SH for `f < 0`, both 1x. Nothing can exceed `±40%` of equity.
- **Competition concentration cap (verified 20 Nov 2026):** single-security stock/ETF exposure may not exceed **40%** of account value, enforced on entry. Sizing (fresh BUY and resize targets) is clamped so `price × quantity` stays at or below 40% of equity, and the declared target is recomputed from the capped quantity so `R018` stays consistent. A held position that is above the cap (e.g. after price movement) is trimmed back to it on the next resize check. The gate independently enforces the cap on entry (`R019`), counting the existing position and same-symbol pending BUYs.
- **Cash allocation** is `equity × |f|`; quantity is floored to whole shares at the **bar close** of the selected ETF.
- **Flat + target:** BUY the selected ETF.
- **Held ETF equals target:** HOLD, with no order generated.
- **Held ETF differs from target, or target is CASH:** SELL the held ETF. The opposite entry is not submitted in the same run.
- **Reversal:** a later run may BUY the opposite ETF only after read-only reconciliation confirms the prior position is flat.
- **Same-symbol resize:** tier moved `>= 1` share and `>= 5%` relative → SELL the excess or BUY the top-up with the same signal. Top-up BUYs carry no declared target, so `R018` is not applicable; `R017` still checks the post-order signed total.
- **Multiple holdings, working orders or unreconciled state:** fail closed with no new order.
- Only one directional S&P 500 position may exist at a time; bullish and bearish ETFs are never held simultaneously.
- Evaluation charges 2 bps per side. Spread, slippage and inverse-ETF daily rebalancing costs are not modelled; this is a limitation, not an estimate of profitability.

**Concentration risk (explicit):** a `40%` exposure can lose approximately `0.8%` of portfolio equity on a `2%` adverse daily index move (and approximately `1.6%` on a `4%` move). The 2% daily-drawdown brake halts new buying — it does **not** guarantee losses stop at 2%, and stop-losses do not eliminate overnight gap risk.

### Deterministic authority and agent roles

- **Market Researcher:** reviews the runner-pinned SPY return, trend, volatility, two-candidate eligibility, current holding and action; produces a timestamped assessment.
- **Independent Risk Auditor:** challenges the thesis, contradictory evidence, stale data, concentration, leverage, drawdown, invalidation and downside; calls `evaluate_proposal` when a proposal exists.
- **Coordinator:** combines the research, counterarguments and deterministic output into `BUY`, `SELL`, `HOLD` or `NO_TRADE` with traceable reasoning. It has no tools.
- **Deterministic code:** signal arithmetic, tier calculation, ETF selection, sizing, HOLD/SELL/CASH/reversal state, resize/duration rules, RiskGate enforcement, scheduled autonomous and supervised execution, and mode-specific order authority. The RiskGate is final and cannot be overridden by an agent, UI text or research content.
- **Adaptation:** agents reason only. They cannot write bars, alter the computed signal or access broker order tools. All three agents are read-only with respect to order permissions.

### Active risk-v3 policy only

Research and execution use risk-v3, not a policy selected by a historical `TradingActivation`. The 18 November 16:03Z risk-v1 row and the 18 November 23:58Z pre-simplification risk-v2 row remain **HISTORICAL** and append-only; neither can govern new research or execution or be reactivated. Their old sizing and single/gross caps are not operative controls. `latest_trading_activation` returns the risk-v3 pin only when its policy version and limits match the current defaults exactly.

| Area | Active mandate |
|---|---|
| Research symbols | SPY, SH |
| Supervised and scheduled autonomous execution scope | SPY/SH only; UPRO/SPXU are outside the risk-v3 universe and rejected by default-deny symbol validation |
| Research targets | tiered `0%` / `10%` / `25–40%` / `40%` signed-exposure magnitude |
| Exposure controls | `R016` 10% floor (skipped only by supervised path), `R017` 40% signed-effective ceiling, `R018` declared-target tolerance ±5 percentage points, `R019` competition 40% single-security concentration cap |
| Position count | RiskGate maximum one; strategy maximum one directional position |
| Daily drawdown | `R006` 2% halts new buying |
| Cash / freshness | US$5 cash buffer; quote ≤300 seconds; account snapshot ≤60 seconds |
| Order authority | `R014`: durable exact-proposal/key approval for EVERY supervised BUY/SELL; scheduled `AUTO_PAPER` only may use the valid unexpired risk-v3 pin, never an old pin or agent assertion |

- `R015` rejects any leverage above the 1x daily maximum; the risk-v3 model's ceiling is 1x and leveraged funds are outside the universe.
- `R016`/`R017` measure **signed effective exposure** (`price × quantity × leverage × direction / equity`); the ceiling applies to the magnitude of the post-order signed total. `R018` compares an initial BUY's signed exposure against its declared target within `±0.05`; resize top-ups and SELLs carry no declared target. `R019` measures **per-security notional exposure** (`price × quantity` on the entry symbol, plus the existing position value and same-symbol pending BUYs) against 40% of equity and applies to BUYs only. Only the supervised path skips the floor, not the ceiling, target consistency or concentration cap.
- `R008` requires unlevered cash (`min(cash, buying_power) − US$5 buffer`) for actual notional; no margin is used.
- Per-symbol leverage metadata is validated; invalid or non-positive metadata rejects with `R007`.

### Daily risk monitoring (read-only)

A dedicated read-only monitor (no order-write capability) runs in three ET windows via Windows Task Scheduler (dual-DST triggers):

| Window | Checks |
|---|---|
| Reconcile `09:45–10:30` | Reconciles `SUBMITTING`/`ACKNOWLEDGED`/`PARTIALLY_FILLED`/`UNKNOWN` submissions against broker state; reports unresolved ambiguous submissions. |
| Midday `12:00–13:00` | Active risk-v3 2% daily drawdown and signed-effective exposure breaches; 1x-universe holding-duration check (inert: SPY/SH only, no leveraged funds); open-order leftovers. |
| Pre-close `15:45–16:00` | Same as midday **plus** unresolved ambiguous submissions and leftover open orders. |

Breach policy: exposure, duration and open-order breaches are **reported only** (`RISK_BREACH` events); the monitor never automatically submits, reduces or liquidates. A manual supervised reduction/exit requires exact-proposal/key owner approval. Permitted scheduled strategy exits are a separate execution path requiring the valid risk-v3 pin and full gate, not actions authorised by the monitor. The **persistent kill switch engages** when daily drawdown reaches the limit or ambiguous submissions remain unresolved at pre-close. It blocks all new writes, including exits, and never liquidates implicitly. The monitor is read-only and refuses order-write scope or `ORDER_WRITES_ENABLED=true`. The monitor skips symbols outside the risk-v3 universe (e.g. historical UPRO/SPXU holdings) instead of crashing.

### Research evidence and limitations

- **Latest completed decision (19 November 2026 bars):** SPY close `715.87`, 10-session return approximately `-2.3369%`, SMA50 approximately `761.48`, annualised volatility approximately `23.45%` → WEAK BEARISH, risk-v3 **−10%** SH target, BUY **288** shares. Genuine read-only Qoder run `qoder-e941874f-cf97-4cce-a479-f238d767ba14` completed `2026-11-20T01:52:27Z` with `POLICY_REJECTED` for stale quote, closed session, disabled writes and missing approval. No agent submitted an order.
- **First autonomous strategy entry (20 November 2026):** the [executor report](../evidence/auto/2026-11-19/auto-paper-20261120T143504Z.json), executed at `14:35:04Z`, records fresh risk-v3 `APPROVE` for proposal `spy-directional-risk-v3-2026-11-19-SH-BUY`, BUY 288 SH, broker order `3120451`. Its outcome is **`ACKNOWLEDGED` with `fills: []`**, not `FILLED`. A separate `moomoo-read` at `14:41:17Z` confirmed **`FILLED` 288 at average US$34.84**, broker update `14:35:21Z` (`22:35:21` SGT), 288 SH held, no open/UNKNOWN orders and reconciled state. See the central [evidence record](evidence.md). This is one entry, not a strategy SELL, SPY fill, completed strategy round trip or proof of forward edge.
- **HISTORICAL completed bars (18 November 2026):** SPY close `730.2`, 10-session return `-4.7743248%`, SMA50 `762.2828597323`, annualised volatility `22.8820254%`. Under the **pre-simplification risk-v2 tiers** (20%/40–60%/80–100%/100–150%) this was BEARISH with an SH target of **−60% signed exposure**; the genuine three-agent run `qoder-4e73fe0c-6d70-4722-84ac-aaf0f9dc1b3e` proposed BUY 1,764 SH. The 15:02Z broker-backed supervised preview estimated $59,561.46 at SH 33.765 (−59.5668% exposure) and rejected missing exact-order approval; actual preview writes remained disabled. This preview is not a fill or guaranteed acceptance. **Under risk-v3 the same historical measurements map to the `3–5%` MODERATE band: −25% base, −40% trend-confirmed (close is below the SMA50, so the bearish trend confirms).** They are not the latest decision inputs.
- **HISTORICAL inputs:** 370 completed bars each for SPY/UPRO/SH/SPXU through 17 November, in `evidence/current-market/2026-11-17/daily-bars.json` and [`backend/tests/fixtures/moomoo_directional_etf_bars_2026-11-17.json`](../backend/tests/fixtures/moomoo_directional_etf_bars_2026-11-17.json). The prior IWM/QQQ/SPY snapshot remains as `daily-bars-iwm-qqq-spy-prior.json`.
- **HISTORICAL rejected decision:** 17 November close `732.44`, return `-2.90%`, SMA50 `762.89`, volatility `23.06%` → SH, 147 shares at retired 5% sizing. The real gate rejected it (`R002`, stale post-close quote, non-regular session, `R010`, `R014`). Do not treat it as an executable risk-v3 proposal.
- **HISTORICAL sanity check, not risk-v3 performance:** 12 August 2025 to 17 November 2026 at the frozen old rules and 5% sizing produced `-0.40%` total return, `0.42%` annualised volatility, `-0.75` Sharpe, `0.59%` maximum drawdown, `41.07%` of sessions exposed, 35 trades and a `41.18%` win rate. SPY buy-and-hold returned `+15.47%` with `8.88%` maximum drawdown. These unchanged results underperformed; they are neither alpha nor paper-account evidence and were not optimised.
- **HISTORICAL genuine read-only demo:** `qoder-328aefff-7dde-4a98-ac76-99b3e0e33728` (18 November 2026) recorded that SH proposal and rejection, not the later historical −60% risk-v2 target or the current risk-v3 decision. It placed no order. See [`evidence/qoder/`](../evidence/qoder/).
- **Forward strategy performance validation** remains pending despite the first broker-confirmed SH entry. No completed strategy round trip or forward edge is demonstrated. QQQ diagnostic BUY `3115842` and SELL `3115920` both filled and reconciled on 18 November, but remain diagnostics, not strategy performance. Competition analytics uses broker-observed equity days, not an intraday fill-derived strategy curve.
- **Acceptance requirements:** only explicitly eligible instruments may reach `APPROVE`; every decision is traceable; EVERY supervised BUY/SELL has its own exact-proposal/key owner approval, and every scheduled autonomous order requires a valid unexpired risk-v3 pin plus the full gate. Current test results, prior capacity/previews and the first autonomous entry's acknowledgement and separate fill evidence are recorded in [evidence](evidence.md).
- **Rejection:** negative net return over a 20-trade forward sample, drawdown beyond policy, repeated inability to produce traceable decisions, or failure to beat cash/exposure-matched benchmarks. Thresholds must not be tuned on backtest outcomes.

### Retired strategies and simplification audit

- **Retired from the active product:** `momentum-v1`, `news-catalyst-v1`, `directional-event-v2`, `volume-confirmed-relative-strength-v1`, `moomoo-oversold-reversal-v1`, and the research-only `etf-trend-baseline-v1` comparator.
- **Removed:** the event archive, event module, synthetic event fixture, old demo/report generators, momentum deployable-limit study, catalyst study, Moomoo-signal observation script, obsolete archive types and their strategy-specific tests.
- **Retained as historical evidence:** prior research artifacts and Qoder runs under `evidence/`, the ETF baseline study/comparator, buy-and-hold and cash baselines, risk/execution history and supervised diagnostic records.
- **Reused:** `MarketHistory`, read-only Moomoo feeds, the dry-run harness, Qoder tool boundary, deterministic `RiskGate`, paper executor, ledger, reconciliation and the existing dashboard.
- **HISTORICAL cleanup scope:** that strategy cleanup did not change OAuth scopes, broker adapter, order transport, supervised workflow, kill switch, dashboard structure or agent count. The current mandate separately requires exact approval for every supervised order and the exact proposal-file handoff; scheduled autonomous authority is separately pinned to risk-v3 as described above.

## Active hard constraints

| Rule ID | Limit | On breach |
|---|---|---|
| R001 | Exact verified competition paper account (masked id + fingerprint, simulated source) | Reject and disable order writes |
| R002 | Execution allowlist is SPY/SH only; the risk-v3 universe contains no other symbols | Reject |
| R003 | Long-only, cash-only; no options, short selling, margin or leveraged funds | Reject |
| R006 | Daily equity drawdown >= 2% from the trading day's starting equity | Pause new buying; no implicit liquidation |
| R007 | Missing/invalid/contradictory inputs, quote >300s or account snapshot >60s | Reject/abstain |
| R008 | Insufficient unlevered cash after US$5 buffer | Reject |
| R009 | Reconciliation mismatch, unknown order or unreadable broker state | Halt new submissions |
| R010 | Persistent kill switch on, circuit breaker open or writes disabled | Reject all submissions |
| R011 | Duplicate run/approved proposal/order key | No duplicate submit |
| R012 | Exchange/session constraints or ineligible order type | Reject |
| R013 | Post-order positions >1 distinct instrument; strategy separately allows only one directional position | Reject new buying |
| R014 | Any BUY or SELL without a durable exact-proposal/key owner approval (supervised) or a valid, unexpired risk-v3 activation pin bound to the account fingerprint, strategy version, symbol allowlist and limits (autonomous; never on the supervised gate) | Reject before broker call |
| R015 | Leverage above the approved 1x daily maximum | Reject before broker call |
| R016 | Research exposure floor 10%; skipped only in the supervised path | Reject when applicable |
| R017 | Magnitude of post-order signed-effective exposure >40% of equity | Reject |
| R018 | Initial BUY differs from declared signed target by >5 percentage points | Reject |
| R019 | Post-order single-security exposure >40% of equity — competition stock/ETF concentration cap, entry-enforced and verified from the official handbook 20 Nov 2026; counts the existing position and same-symbol pending BUYs, exempt for SELLs | Reject |

Retired risk-v1 rule IDs and limits may appear in **HISTORICAL** artifacts; they are not selectable executable policy. No LLM, agent administrator or dashboard button may bypass current controls. Limit or permission changes require explicit owner approval and audit evidence.

**Cash-only note:** the competition account may be margin-type. R008 uses `min(cash, buying_power) − US$5 buffer`, so broker margin is never used.

### How quantity is computed

1. Resolve the exact competition paper account by trusted metadata, masked id and SHA-256 fingerprint.
2. Get fresh broker-confirmed equity, day-start equity, holdings, pending orders and buying power.
3. Compute the risk-v3 tiered signed target (0% or ±10%–±40%); select SPY or SH and floor `equity × |target| / price` to whole shares, then clamp the quantity to min(40% of current equity, USD 40,000), using the verified USD 100,000 initial competition assets (recomputing the declared target from the capped quantity). Research uses the completed bar close; execution rechecks using a fresh quote.
4. Independently validate post-order signed-effective exposure, target consistency, position count and cash headroom including pending exposure; do not substitute retired single/gross caps.
5. Abstain if fewer than one valid share or any applicable rule fails. Only the supervised path skips the floor; other safeguards remain.
6. Bind the risk decision to the current proposal/account snapshot and re-evaluate after its 30-second TTL or a state change.

EVERY supervised BUY and SELL also requires durable owner approval for the exact proposal and `client_order_key` (`R014`). The historical CLI name `approve-first-order` remains, but is used for each order. **Owner approval does not expire with the 30-second risk TTL**; it never authorises another proposal/key or submits an order. In `AUTO_PAPER` only, a valid unexpired risk-v3 activation pin (time-limited, bound to the account fingerprint, strategy version, SPY/SH allowlist and the pinned 10%/40%/2% limits) replaces per-order approval; it is re-validated deterministically on every run and never satisfies `R014` on the supervised gate.

## Fail-closed order flow

`proposal → schema validation → snapshot refresh → risk policy + mode-specific durable authority → persist proposal, decision and idempotency key → paper write → broker status refresh → reconciliation → event + report`

If the broker call times out, status is **UNKNOWN**. Do not send a replacement order until a status query and account reconciliation rule out the original. Acknowledgement does not equal fill.

### Execution-time preflight

Before any order can be submitted, the executor must obtain a fresh quote for the exact symbol (no older than 300 seconds, not future-dated, positive price, normal trading status, not suspended) and confirm the regular US session from the provider's market-state response. Only `AFTERNOON` is accepted as regular hours; the provider defines it as 09:30–16:00 ET. A closed session, stale quote, malformed market state or unreadable account snapshot blocks execution before the broker adapter is reached.

### UNKNOWN submission handling

A timeout or malformed broker response is persisted as `UNKNOWN` before any further action. While any `UNKNOWN` submission exists, all new submissions are rejected (`R009`). Reconciliation queries three broker sources — today's orders, order history and the account snapshot/positions — and requires the snapshot's paper environment and account fingerprint to match the submission. It then matches exactly one broker order by the correlation tag carried in the documented `text` remark and validates symbol, side and quantity against the local request. Zero matches stays `UNKNOWN` (no match); more than one match is ambiguous and also stays `UNKNOWN`; an account mismatch stops reconciliation. Neither case retries the order. A unique match is written to the ledger only if the provider status transition is legal. The remark is a correlation aid, not a broker-enforced idempotency key.

Local `.env` defaults remain `SUPERVISED_PAPER` with `ORDER_WRITES_ENABLED=false`; the separately authorised schedule wrapper selects `AUTO_PAPER`, and writes are enabled only around the in-process executor. Both paths use the guarded paper transport and shared execution service. The first autonomous SH BUY is broker-confirmed; the earlier supervised QQQ fills remain diagnostic only. The preview/execute `--proposal-file` handoff preserves the exact research timestamps, evidence and target, and rejects any required CLI-field mismatch. Preview reports per-rule states and current/post signed-effective exposure with `submission_performed: false`; it grants no approval and submits nothing. This update records existing evidence, not a new order or activation.

## Pausing vs killing

- `PAUSED`: no new order submissions; continue read-only sync, audit and reporting.
- `HALTED`: persistent safety interlock; manual review and preflight required to resume. Display prominent warning.
- `KILL`: operator-triggered persistent stop of new writes. If cancellation is supported, separately offer documented authorised cancellation of pending orders.
- None of these states implicitly means existing holdings have been liquidated.

## Historical research

Retired hypotheses, comparisons and old verification records are preserved in [the research archive](archive/strategy-research.md). Original evidence artifacts remain unchanged.

## Release safeguards (27 November 2026)

R019 keeps both the strategy ceiling and the fixed initial-assets cap: gains cannot raise the USD 40,000 single-security limit; losses retain the stricter 40% current-equity ceiling. SELLs remain exempt from R019. Research clamps whole-share sizing with the same initial-assets baseline; the risk engine independently recomputes the post-order cap including holdings and same-symbol pending BUYs. This tightens eligibility and changes no owner authority or activation expiry.

The read-only risk monitor uses the configured 13:00 ET close for 27 November and moves pre-close to 12:45–13:00, trimming midday to 12:00–12:45. Other sessions retain 15:45–16:00. This explicit competition-date override is not a general exchange-hours calendar; extend it only from verified exchange schedules. Source: [NYSE holiday calendar](https://www.nyse.com/trade/hours-calendars).
