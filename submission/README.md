# MooTrade submission package

**PAPER ONLY. Recorded observations and mock tests are explicitly separate.**

Start with the [PDF presentation](deck/mootrade.pdf), then the [three-minute walkthrough](../docs/judge-demo.md). The 10-slide deck uses concise text, a results chart and a dashboard screenshot. Detailed evidence links remain in this index. Genuine Qoder session content supplied the draft; Codex reviewed the claims, shortened the copy and designed the final PDF. [Generation record](deck/qoder-generation.json) · [original draft](deck/qoder-slides.json) · [sanitized input](deck/qoder-input.txt).

## Run and inspect

Follow the [root quick start](../README.md#install-and-verify). The credential-free recorded demo uses the same frontend with a separate loopback-only GET server:

```powershell
.venv/Scripts/python -m uvicorn app.dashboard.recorded:app --factory --host 127.0.0.1 --port 8000
```

In another terminal, run the frontend as documented in the root README. No `.env`, broker OAuth, Qoder PAT or production database is needed for replay. Do not replace an occupied API port. The global RECORDED PAPER DEMO banner identifies the saved 27 November 2026 observation; refreshing does not fetch new broker data.

Verify the code and dependency installation with `powershell -ExecutionPolicy Bypass -File scripts/verify.ps1`. Check the presentation's evidence assertions and local Markdown links with `python -m scripts.check_submission` from `backend/`. These commands cannot place a broker order. CI is configured but a hosted CI result is not claimed.

## Evidence index

| Claim | Verification level | Primary source |
|---|---|---|
| Three-agent SPY research review, 288 SH proposal and post-close rejection | Genuine Qoder sessions + read-only provider inputs | [Qoder run](../evidence/qoder/qoder-e941874f-cf97-4cce-a479-f238d767ba14.json) |
| Next-session risk-v3 approval and order submission | Actual competition PAPER executor; acknowledgement only | [Original executor report](../evidence/auto/2026-11-19/auto-paper-20261120T143504Z.json) |
| BUY 288 SH, order 3120451, FILLED at average USD 34.84 | Separate actual broker read at 20 Nov 14:43:38 UTC | [Saved fill verification](../evidence/auto/2026-11-19/broker-fill-verification-20261120T144338Z.json) |
| Local reconciliation recovered after initial ledger lag | Genuine read-only scheduled risk monitor | [Reconciliation report](../evidence/risk-monitor/2026-11-20/reconcile-20261120T144502Z.json) |
| UNKNOWN submission blocked later trading | Genuine scheduled abstentions | [24 Nov](../evidence/auto/2026-11-23/auto-paper-20261124T143503Z.json), [25 Nov](../evidence/auto/2026-11-24/auto-paper-20261125T143504Z.json) |
| Owner-gated resolution after broker re-verification | Recorded sanitized audit and incident account | [Capture](dashboard.json), [incident record](../docs/evidence.md) |
| Wrong-account, stale-data, oversized, duplicate and ambiguous orders fail safely | Local mock/fixture tests, not broker experiments | [Trading flow tests](../backend/tests/test_trading_flow.py), [risk tests](../backend/tests/test_risk.py) |
| Initial-assets concentration cap and shortened-session monitoring | Local regression tests; verified rules/calendar | [Risk tests](../backend/tests/test_risk.py), [monitor tests](../backend/tests/test_risk_monitor.py), [integration notes](../docs/integrations.md) |
| Six read-only pages render through the connected API | Actual local backend/proxy; market reads succeeded, competition-account reads failed identity verification | [Captures below](#dashboard-captures), [verification details](../docs/evidence.md#28-november-2026--connected-dashboard-and-readme) |
| Qoder role definitions and tool schemas can be recreated | Read-only deployed configuration exports | [Qoder setup](../qoder/README.md) |
| Research alternatives were rejected or retired | HISTORICAL research only | [Research archive](../docs/archive/strategy-research.md) |

`dashboard.json` captures public API responses through read-only calls beginning at 27 Nov 01:29:03 UTC. Individual account, quote and page generation timestamps remain in the file. It is a presentation derivative; original fill and run artifacts remain unchanged. Account equity metrics use sparse broker-observed day-start values; SPY uses completed closes through 25 November. These are different observation schedules, so their displayed return difference cannot establish outperformance.

## Dashboard captures

These six captures were taken on 28 November at 1440 × 900 (16:10) through the actual connected read-only API. They are the same images used by the root README and PDF build source. The broker API omitted the pinned competition account after reauthorisation, so account/portfolio pages visibly show unavailable balances. Market reads succeeded; agent and audit pages display saved run/ledger evidence. The older recorded-replay screenshots were archived locally and are excluded from the upload ZIP. No current fill or closing balance is implied.

| Page | Screenshot |
|---|---|
| Overview | [dashboard.png](screenshots/dashboard.png) |
| Agent Activity | [agents.png](screenshots/agents.png) |
| Portfolio & Orders | [portfolio.png](screenshots/portfolio.png) |
| Risk Centre | [risk.png](screenshots/risk.png) |
| Performance Analytics | [analytics.png](screenshots/analytics.png) |
| Audit Log | [audit.png](screenshots/audit.png) |

## Submission checklist

- [x] Runnable backend/frontend and documented credential-free replay.
- [x] Genuine Qoder-authored deck draft, final PDF and session provenance.
- [x] Strategy explanation, risk limits, decisions, fill, incident and limitations linked to evidence.
- [x] Six current connected-dashboard captures; account-access failure and data provenance identified honestly.
- [x] Dependency locks, reusable role exports, tool schemas and third-party notices.
- [x] Original evidence and the existing owner-authority expiry preserved; no new broker order during release preparation.
- [ ] Review any organiser-required upload fields and provide the owner/team details in the Luma submission form.
- [ ] Confirm provider-branding/reuse permission for public distribution; the imported template source revision was not recorded.
- [ ] Upload through the submission link on the Luma event page by **30 November 2026, 23:59 SGT**. No upload has been performed.

The official public handbook was independently read over HTTPS on 27 November: it requests a Qoder-generated presentation deck plus a runnable package and a demonstration of successes/failures. It does not specify a mandatory slide file extension in the retrieved submission section; the owner subsequently requested a clean PDF. Source: [official handbook](https://moomoo-qoder-challenge-rgkelnyuzbm.qoder.website/).

## Known limits

One strategy entry does not establish forward edge; no strategy exit or completed strategy round trip is demonstrated. QQQ fills are diagnostics. No partial-fill, SPY-fill or modify/cancel lifecycle is claimed from real competition evidence. Execution-token account-exclusive write scope remains unverified. Windows scheduling depends on host availability. The initial-assets cap and the date-specific 27 November close are verified competition assumptions, not generic multi-account configuration. The original time-limited activation expires **27 November 18:00 UTC / 28 November 02:00 SGT** and this package grants no extension.

## Build the upload archive

The PDF's build source is `scripts/build_deck.py`. To revise or regenerate it on Windows, use a Python environment with ReportLab installed and run `python scripts/build_deck.py` from the repository root. It writes the final `submission/deck/mootrade.pdf` directly. Reading the PDF and running the trading application do not require ReportLab.

After verification, run `python scripts/package_submission.py` from the repository root. It writes `data/mootrade-submission.zip` and `submission/manifest.json`. The archive includes the public source, tests, docs, Qoder exports, PDF deck, captures and original evidence. It excludes `.env`, private/local configs, tokens, production databases, dependencies and temporary build artifacts. The manifest hashes each included source file. It packages the current working tree, including pre-existing uncommitted work; no commit, push or upload is implied.
