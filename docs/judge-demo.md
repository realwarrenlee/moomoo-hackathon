# Judging evidence and demo script

## Official stated rubric (subject to organiser changes)

| Category | Weight | Demonstrable evidence |
|---|---:|---|
| Qoder + Cloud Agents | 30% | Genuine cloud runs, multi-agent roles, scheduled automation, reusable skills and MCP tool usage |
| Strategy & risk | 30% | Falsifiable thesis, explicit invalidation, pre-trade policy gate, limits, kill switch and test results |
| Risk-adjusted return | 25% | Paper-account fills, equity, exposure, drawdown, matched benchmark and frank sample limitations |
| Reusability & documentation | 15% | Runnable repo, setup, scripts, redacted logs, tests, Qoder-generated deck |

## Three-minute presentation

**Product.** Open MooTrade Overview; verify paper-account identity, equity, exposure and time of last broker sync. State that the goal is inspectable autonomous trading, not a promise of guaranteed alpha.

**Read-only agent reasoning.** Open saved genuine Qoder run `qoder-e941874f-cf97-4cce-a479-f238d767ba14`, completed `2026-11-20T01:52:27Z`. Show the completed 19 November bars, WEAK BEARISH signal, −10% SH target and 288-share BUY proposal. Its read-only gate returned `POLICY_REJECTED` for stale quote, closed session, disabled writes and missing approval; the agents placed no order. Distinguish that decision from the later executor's fresh preflight.

**Risk protection.** Replay a clearly labelled *mock-only* oversized proposal. Show exact policy ID, exposure calculation and proof that the broker adapter was never called.

**Execution boundary.** Show saved [executor evidence](../evidence/auto/2026-11-19/auto-paper-20261120T143504Z.json): the 20 November `14:35:04Z` run passed risk-v3 (`APPROVE`) and submitted BUY 288 SH, order `3120451`, under the time-limited autonomous pin. The report records `ACKNOWLEDGED` with `fills: []`, not a fill. Then show the separate broker read at `14:41:17Z`, documented in [evidence](evidence.md): `FILLED` 288 at average US$34.84, broker update `14:35:21Z` (`22:35:21` SGT), 288 SH held, no open/UNKNOWN orders and reconciled state. State that agents remain read-only, autonomous execution needs a valid risk-v3 pin plus the full gate, and every supervised BUY/SELL still needs exact-proposal/key approval. Rehearse from saved evidence; do not place another trade for the demo.

**Fail-closed incident (23–27 November).** If time allows, show the safety story: an ambiguous transport failure on 23 November recorded `UNKNOWN`, which blocked all autonomous submissions for three sessions (`ABSTAINED` 24/25 November, Thanksgiving skip 26 November) until the owner-gated resolution re-verified the broker live and marked the record `REJECTED` on 27 November. No blind retry, no inferred fill — the block was operational, not a strategy choice. See [evidence](evidence.md).

**Results and reuse.** Compare available competition equity-day observations to the matched SPY/cash baselines, not an intraday fill curve. One strategy entry is execution evidence, not validated strategy P&L or forward edge; no strategy SELL, SPY fill or completed strategy round trip is evidenced. Show reusable Python modules, scripts and recorded tests; MooTrade has no custom Qoder skill. Keep the historical QQQ diagnostic round trip and mock rejection separate from strategy results.

## Evidence that exists today

- `evidence/qoder/` — sanitised Qoder run artifacts, session IDs, tool calls and deterministic outcomes, including read-only `qoder-e941874f-cf97-4cce-a479-f238d767ba14` and its `POLICY_REJECTED` decision from completed 19 November bars.
- `evidence/preflight/` — real read-only preflight snapshots that contacted no order endpoint.
- `evidence/execution/` — supervised preview and execution diagnostics; the separately approved QQQ BUY `3115842` / SELL `3115920` filled and reconciled on 18 November, but are not strategy performance.
- `evidence/auto/2026-11-19/auto-paper-20261120T143504Z.json` — first autonomous strategy BUY acknowledgement; the separate broker-confirmed SH fill and reconciliation are indexed in [evidence](evidence.md).
- `evidence/current-market/` — timestamped completed daily-bar snapshots.
- `evidence/research/` — retired-strategy studies, the Moomoo capability audit and the Vibe-Trading POC, explicitly historical.
- `evidence/scheduler/` — Task Scheduler registration and run evidence.
- The current `submission/screenshots/` set contains 28 November connected-dashboard captures at 1440 × 900, including the unresolved competition-account identity failure. The older recorded-replay screenshots were archived locally. The saved JSON capture remains available for a clearly labelled replay.

Use the existing artifacts and the central [evidence index](evidence.md); no new evidence folder or trade is needed for this rehearsal. Saved acknowledgements must not be relabelled as fills, and saved broker observations must retain their timestamps. The release rehearsal uses saved real PAPER responses and explicitly labels the observation time. It is not a new live-broker UI verification. Never manufacture logs or favourable results.

## Release rehearsal (27 November 2026)

Use the [PDF deck](../submission/deck/mootrade.pdf) and [submission evidence index](../submission/README.md). The 10-slide PDF replaces the original Markdown presentation and removes speaker notes and per-slide source footers. The evidence index retains the underlying artifacts. The genuine Qoder-authored draft remains preserved separately. No slide grants execution authority.

Replay the exact oversized-order protection without broker access:

```powershell
.venv/Scripts/python -m pytest backend/tests/test_trading_flow.py -k "oversized_order_never_reaches_broker or acknowledgement_is_not_reported_as_a_fill or unknown_submission_is_not_blindly_retried" -q
```

Browser checks cover all six recorded pages, the recorded banner, page errors and desktop horizontal overflow. Saved captures accompany the submission. The replay keeps historical quotes and control timestamps; it does not refresh fills or current authority.
