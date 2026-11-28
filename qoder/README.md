# Qoder setup and provenance

The three JSON files in `agents/` are sanitized read-only exports of the deployed roles, retrieved on 27 November 2026 with qca-sdk 0.15.0. They contain no workspace identifiers, credentials, vault bindings or account fingerprints. They are descriptive exports, not invented provider provisioning payloads.

| Role | Permitted tool | Responsibility |
|---|---|---|
| Coordinator | None | Confirm run boundary and summarize the supplied result |
| Researcher | `research_market` | Review deterministic runner-pinned research |
| Independent risk auditor | `evaluate_proposal` | Challenge research and report the gate's actual decision |

## Recreate in your workspace

1. Create an environment and three Cloud Agents in the Qoder console. Copy each exported `system`, description and model setting. Do not attach repository resources, vaults, built-in shell/web/file tools or broker MCP tools.
2. Give the researcher only the custom `research_market` tool and the auditor only `evaluate_proposal`. Use the exact schemas in `tools/`, which are exported from `app.qoder_tools`. The local runner executes these tools; the cloud agents do not connect to Moomoo.
3. The deployed researcher export still mentions retired UPRO/SPXU in its tool description. Preserve the export as evidence; for a new agent change that description to **SPY, SH or CASH only**. The Python handler already enforces the current universe. Do not interpret old descriptive text as permission to expand it.
4. Copy `backend/config/current_market.example.json` to `backend/config/current_market.local.json` and enter your workspace, environment and three agent IDs. The local file is ignored by Git. Keep the PAT in local secure configuration; never put it in these JSON files.
5. Follow the read-only run commands in [operations](../docs/operations.md). A historical fixture run is not a fresh broker check; a current run requires the separately configured read-only OAuth adapter and exact competition-account lock.

The existing runner's `sessions.create` calls explicitly pass `resources=[]` and `vault_ids=[]`; it validates each tool call against pinned run state. Signal calculation, selection, sizing and order eligibility remain deterministic Python.

## Platform adaptation

Windows Task Scheduler starts the local runner. Qoder Cloud Agents supply genuine reasoning sessions, while Moomoo credentials remain local DPAPI-protected files. Cloud cron cannot decrypt those files or reach the local ledger. No cloud scheduler or Python-to-cloud-MCP broker bridge is claimed.

## Deck provenance

[The submission deck](../submission/deck/mootrade.pdf) starts from genuine Qoder coordinator session content, with final source/provenance corrections, concise slide copy and PDF layout by Codex. `submission/deck/qoder-generation.json` records the actual session; `qoder-slides.json` preserves the draft and `qoder-input.txt` preserves its sanitized input. The writing session had no tools, resources, vaults or broker calls.
