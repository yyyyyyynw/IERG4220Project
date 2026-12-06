# Documentation index

The `docs/` folder is flat on purpose; this page is the map. Start with the row
that matches what you need.

## If you only read one thing

| Goal | File |
| --- | --- |
| 2-minute overview (中文) | [`SUMMARY_zh.md`](SUMMARY_zh.md) |
| Full argument and results | [`REPORT.md`](REPORT.md) |
| Course submission | [`INTERIM_REPORT.pdf`](INTERIM_REPORT.pdf) |
| Presentation outline | [`slides.md`](slides.md) |

## Reports

| File | What it is |
| --- | --- |
| [`REPORT.md`](REPORT.md) | Main report: protocol analysis, testbed, 25 scenarios, results, threats, limitations |
| [`SUMMARY_zh.md`](SUMMARY_zh.md) | Traditional Chinese executive summary |
| [`INTERIM_REPORT.md`](INTERIM_REPORT.md) | Interim report source (Markdown) |
| [`INTERIM_REPORT.pdf`](INTERIM_REPORT.pdf) | Rendered interim report |
| [`slides.md`](slides.md) | 12–15 minute presentation outline |
| [`PROJECT_GUIDE_zh.pdf`](PROJECT_GUIDE_zh.pdf) | 15-page illustrated Chinese project guide |

## Protocol and design

| File | What it is |
| --- | --- |
| [`protocol_analysis.md`](protocol_analysis.md) | Message-level WebAuthn/TOTP analysis and invariants |
| [`threat_model.md`](threat_model.md) | Assets, adversaries, trust boundaries, attack trees |
| [`experiment_design.md`](experiment_design.md) | Variables, controls, procedure, validity |
| [`ethics.md`](ethics.md) | Research ethics and safe-use boundaries |

## Demo and operations

| File | What it is |
| --- | --- |
| [`TECHNICAL_DEMO.md`](TECHNICAL_DEMO.md) | Concrete protocol walkthrough for the supervisor demo |
| [`DEPLOYMENT.md`](DEPLOYMENT.md) | Docker, Render, Fly.io, environment variables, checklist |
| [`EXPERIMENTS_zh.md`](EXPERIMENTS_zh.md) | Illustrated experiment workflow (Traditional Chinese) |
| [`DEMO_RUNBOOK_windows_zh.md`](DEMO_RUNBOOK_windows_zh.md) | Windows demo runbook (current) |
| [`DEMO_GUIDE_zh.md`](DEMO_GUIDE_zh.md) | Older macOS-oriented demo guide |

The decks live outside this folder: see [`../demo/README.md`](../demo/README.md).

## Demo scripts

| File | Language |
| --- | --- |
| [`DEMO_SCRIPT_zh.md`](DEMO_SCRIPT_zh.md), `.docx`, `.pdf` | Traditional Chinese, full 22-slide script |
| [`DEMO_SCRIPT_en.md`](DEMO_SCRIPT_en.md), `.docx`, `.pdf` | English, full 22-slide script |
| [`DEMO_SCRIPT_bilingual_8min_detailed.md`](DEMO_SCRIPT_bilingual_8min_detailed.md), `.docx`, `.pdf` | **Zero-background detailed version**: explains TOTP, passkey, hardware key, P/R/S IDs, and what to say on every slide |
| [`DEMO_SCRIPT_bilingual_8min.md`](DEMO_SCRIPT_bilingual_8min.md), `.docx`, `.pdf` | One-page-per-slide on-stage cheat sheet |

## Figures

- `../figures/` — result figures used by the report and slides
  (`phishing.png`, `replay_recovery.png`, `latency.png`, `klm.png`,
  `totp_window.png`).
- `figures/experiment_workflow.png` / `.svg` — illustrated experiment workflow.
