# Beyond TOTP

**Evaluating phishing resistance and account recovery in synced passkeys and
hardware security keys.**

This repository contains a self-contained research testbed (`AuthLab`), a
controlled experiment suite, and the written report for a 4220 project. It
compares three authentication methods end to end:

| Method | Credential | Phishing resistance | Recovery story |
| --- | --- | --- | --- |
| Password + TOTP | Shared secret + 6-digit code | None against real-time relay | Email reset / recovery codes |
| Synced passkey | WebAuthn platform credential, backup eligible | Strong **iff** the RP checks the origin | Sync fabric / second device |
| Hardware FIDO2 key | Non-exportable roaming credential | Strong **iff** the RP checks the origin | Second key / recovery code |

The project combines protocol analysis with a reproducible browser lab. It does
**not** contain fabricated human-subject data: the automated measurements are
real, and the human study is shipped as a ready-to-run protocol.

## Start here（從這裡開始）

| I want to… / 我想… | Go to / 看這裡 |
| --- | --- |
| Understand the project in 8 minutes | `demo/decks/short-zh.pptx` or `short-en.pptx` |
| See the current Group 24 process deck (no live demo) | `demo/decks/process-en.pptx` |
| See how the experiments produce data | `docs/EXPERIMENT_WALKTHROUGH.md` |
| Read the detailed 8-minute script (zero background) | `docs/DEMO_SCRIPT_bilingual_8min_detailed.pdf` |
| Use the one-page-per-slide cheat sheet | `docs/DEMO_SCRIPT_bilingual_8min.pdf` |
| See the full 22-slide demo | `demo/decks/full-zh.pptx` or `full-en.pptx` |
| Run the website | `start_demo.bat` → `http://localhost:5010` |
| Inspect the WebAuthn checks | `/protocol` and `docs/TECHNICAL_DEMO.md` |
| Read the report | `docs/REPORT.md`, `docs/SUMMARY_zh.md` |
| Run the experiments | `experiments/run_experiments.py` |
| Deploy the demo | `docs/DEPLOYMENT.md` |
| Browse all documents | `docs/README.md` |
| Read the application code | `authlab/` |

---

## Code style

The AuthLab website uses the compact style from `fyp-v2`:

- operators have no surrounding spaces: `x=1`, `a+b=c`, `if new>stored:`;
- no spaces after commas or colons: `def verify(origin,expected):`;
- blank lines separate functions and branches;
- strings, docstrings, comments, and HTML text keep normal spacing;
- CSS uses compact one-line rules; JS uses compact control flow.

This is a course-style choice, not a formatter default. The test suite and the
browser flow are unchanged.

---

## Quick start

Requirements: Python 3.11+ and Google Chrome. Node is not required.

**Windows (this machine):**

```powershell
cd D:\4220
.\start_demo.bat
# open http://localhost:5010
```

Use `.\start_demo.bat clean` for a fresh demo database.

**macOS / Linux:**

```bash
python3 -m pip install -r requirements.txt
python3 run.py
# open http://localhost:5010
```

Normal mode uses `RP_ID=localhost` and a local SQLite database. Register an
account, scan the TOTP QR code with any authenticator app, and enrol a passkey
or a hardware key. On a laptop the platform authenticator is the built-in
Touch ID / Windows Hello; a hardware key is a USB/NFC FIDO2 key.

> Use `http://localhost:5010`, not `http://127.0.0.1:5010`: the default RP ID is
> `localhost`, and a WebAuthn RP ID must be a suffix of the origin's host.

### Protocol inspector

Sign in, add a passkey, then open `/protocol`. The page decodes the last
ceremony into `clientDataJSON` and `authenticatorData` and shows the verifier's
decision table: challenge, origin allowlist, `rpIdHash`, UP/UV flags, signature,
account binding, counter policy, and credential freshness. It is the concrete
protocol view behind the login screen and is recorded for both successful and
failed ceremonies.

The implementation is in `authlab/protocol_inspector.py` (decoding and decision
rows) and `authlab/routes/pages.py` (`/protocol`). See
[`docs/TECHNICAL_DEMO.md`](docs/TECHNICAL_DEMO.md) for a five-minute walkthrough.

### Tests

```bash
python3 -m pip install -r requirements-dev.txt
python3 -m pytest -q
```

The suite covers the TOTP window/replay rules, the signature-counter policy
matrix, the protocol decision-table builder, and the `/healthz` and `/protocol`
routes.

### Deployment

The repository includes a `Dockerfile`, a `render.yaml` blueprint, a `wsgi.py`
entry point, and a `/healthz` probe. A public WebAuthn deployment needs HTTPS
and an RP ID that matches the origin host.

```bash
docker build -t authlab .
docker run --rm -p 8000:8000 \
  -e AUTHLAB_RP_ID=localhost \
  -e AUTHLAB_ORIGINS=http://localhost:8000 \
  -v authlab-data:/data authlab
```

See [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) for Render, Docker/VM, Fly.io,
environment variables, and the production checklist.

### Demo deck and script

The supervisor demo package is in [`demo/`](demo/), in English and Traditional
Chinese:

- `demo/decks/full-en.pptx` / `.pdf` — English 22-slide 16:9 deck with
  speaker notes.
- `demo/decks/full-zh.pptx` / `.pdf` — Traditional Chinese version.
- `demo/decks/short-en.pptx` / `.pdf` and
  `demo/decks/short-zh.pptx` / `.pdf` — 13-slide, 8-minute short versions.
- `demo/screenshots/zh/`, `demo/screenshots/en/` — screenshots of every demo
  step in both UI languages, captured with a real browser and a CDP virtual
  authenticator.
- `docs/DEMO_SCRIPT_en.md` / `.docx` / `.pdf` — English page-by-page script.
- `docs/DEMO_SCRIPT_zh.md` / `.docx` / `.pdf` — Traditional Chinese script.
- `docs/DEMO_SCRIPT_bilingual_8min.md` / `.docx` / `.pdf` — side-by-side
  Chinese/English script for the 8-minute deck.
- `demo/tools/capture_screenshots.py`, `demo/tools/build_deck.py`,
  `demo/tools/build_deck_en.py`, `demo/tools/build_deck_8min.py`,
  `demo/tools/build_bilingual_script.py`, `demo/tools/build_script_docx.py` — regenerate
  the assets.

### Interface language

The UI supports English and Traditional Chinese (繁體中文). Use the
`EN | 繁體中文` switch in the top bar; the choice is stored in the
`authlab_lang` cookie for one year. English remains the default so the
automated experiment harness is unaffected. All form IDs, field names,
endpoints, and WebAuthn behaviour are identical in both languages; only
presentation text changes. Translations live in `authlab/i18n.py`.

### Lab mode (what the experiments use)

The experiment harness starts its own servers on loopback and does not need the
normal app to be running:

```bash
python3 experiments/run_experiments.py   # ~6-10 min, real browser ceremonies
python3 experiments/analyze.py            # tables, Wilson CIs, figures
```

Outputs:

```
experiments/results/results.json    raw machine-readable measurements
experiments/results/summary.md      scenario table with 95% Wilson intervals
experiments/results/latency.csv     per-task timing
experiments/results/klm.md          analytic usability model
figures/*.png                       phishing, replay/recovery, latency, KLM
```

The suite uses Chrome DevTools Protocol (CDP) virtual authenticators, so it
needs no physical security key. It launches real Chrome, performs real
WebAuthn ceremonies, and drives a hostile reverse proxy at
`evil.app.lvh.me:5011`.

If `*.lvh.me` does not resolve on your network (it normally resolves to
`127.0.0.1` through public wildcard DNS), add:

```
127.0.0.1 app.lvh.me evil.app.lvh.me
```

Free ports `5010` and `5011` before running the suite:

```bash
pkill -f "run.py" || true
```

---

## Research questions

1. **Phishing.** Can a real-time adversary take over an account protected by
   password + TOTP, a synced passkey, or a hardware key?
2. **Replay.** What stops a captured TOTP code or a captured WebAuthn assertion
   from being used twice?
3. **Recovery.** What happens after device loss, key loss, or a lost phone —
   and does the recovery path reopen the phishing/replay hole?
4. **Usability.** How much time and cognitive work does each method add, and
   where does recovery dominate the burden?

## What was measured

- **P1–P7:** real-time phishing relay with three methods and three verifier
  policies (naive lookalike, strict origin check, deliberately permissive
  origin check).
- **R1–R7:** TOTP policy and window, assertion replay, hardware counter
  regression and forged-high-counter clones, synced-passkey counter policy.
- **S1–S8:** synced restore, platform/hardware loss, backup key, recovery code
  use and reuse, email reset single-use/expiry/session revocation.
- **U1–U2:** instrumented ceremony latency and error paths.
- **Protocol checks:** cookie flags, challenge entropy, reset-token hashing.

Headline result: WebAuthn is not automatically phishing-resistant. In this
lab, passkeys and hardware keys both resisted naive lookalikes and strict
origin-checking relays (0/3 and 0/5), but both were fully compromised when the
RP trusted the origin supplied in `clientDataJSON` (5/5 each). The credential
is not the whole security property; **verifier correctness is**.

See [`docs/REPORT.md`](docs/REPORT.md) for the full argument, results, threats,
limitations, and references. A Traditional Chinese executive summary is in
[`docs/SUMMARY_zh.md`](docs/SUMMARY_zh.md).

---

## Repository layout

```
authlab/                  Flask testbed (RP, TOTP, recovery, lab controls)
  routes/auth.py          registration, password + TOTP, sessions
  routes/passkeys.py      WebAuthn registration/authentication, origin policy
  routes/recovery.py      recovery codes, email reset, session revocation
  routes/lab.py           token-guarded test instrumentation
  i18n.py                 English / Traditional Chinese UI catalog
  security.py             scrypt, RFC 6238 TOTP, sessions, flows
  webauthn_service.py     explicit py_webauthn wrappers and counter policy
  protocol_inspector.py   decoded clientData/authData + verifier decision table
  static/app.js           browser WebAuthn serialization + timing capture
  templates/protocol.html /protocol inspector page
experiments/
  harness.py              Playwright/CDP lab, virtual authenticators, helpers
  phishing_server.py      hostile lookalike reverse proxy (research only)
  run_experiments.py      P/R/S/U scenarios, writes results.json
  analyze.py              Wilson CIs, latency stats, KLM, figures
  results/                generated results (checked in for this submission)
docs/
  README.md               documentation map
  REPORT.md               main report (English, with Chinese summary)
  SUMMARY_zh.md           Traditional Chinese executive summary
  INTERIM_REPORT.md       interim report for course submission
  INTERIM_REPORT.pdf      rendered A4 PDF of the interim report
  DEMO_GUIDE_zh.md        step-by-step Traditional Chinese demo guide
  EXPERIMENTS_zh.md       illustrated experiment workflow (Traditional Chinese)
  PROJECT_GUIDE_zh.pdf    15-page illustrated Chinese guide for collaborators
  threat_model.md         assets, adversaries, trust boundaries, attack trees
  protocol_analysis.md    message-level analysis and sequence diagrams
  experiment_design.md    variables, controls, procedure, validity
  ethics.md               research ethics and safe-use boundaries
  slides.md               12–15 minute presentation deck
  DEPLOYMENT.md           Docker / Render / Fly.io deployment guide
  TECHNICAL_DEMO.md       concrete protocol walkthrough for the supervisor demo
  DEMO_RUNBOOK_windows_zh.md  Windows demo runbook
  DEMO_SCRIPT_zh.md/.docx/.pdf  page-by-page Chinese demo script
  DEMO_SCRIPT_en.md/.docx/.pdf  page-by-page English demo script
  DEMO_SCRIPT_bilingual_8min.md/.docx/.pdf  Chinese/English 8-minute script
  DEMO_SCRIPT_bilingual_8min_detailed.md/.docx/.pdf  zero-background detailed script
survey/
  study_protocol.md       human-subject protocol (not executed)
  questionnaire.md        SUS, NASA-TLX, trust, preference items
  analyze_survey.py       analysis pipeline with --selftest
tests/
  test_security.py        TOTP window/replay, counter policy, password policy
  test_protocol_inspector.py  decoded messages and verifier decision table
  test_app.py             /healthz and /protocol routes
demo/
  decks/
    full-zh.pptx/.pdf     22-slide Chinese demo deck
    full-en.pptx/.pdf     22-slide English demo deck
    short-zh.pptx/.pdf    13-slide Chinese 8-minute deck
    short-en.pptx/.pdf    13-slide English 8-minute deck
  screenshots/
    zh/                   captured demo steps (Chinese UI)
    en/                   captured demo steps (English UI)
  assets/
    terminal_p3p4.png
  tools/
    capture_screenshots.py  Playwright capture with a disposable database
    build_deck.py           full Chinese deck generator
    build_deck_en.py        full English deck generator
    build_deck_8min.py      8-minute deck generator (both languages)
    build_script_docx.py    script DOCX generator
    build_bilingual_script.py  bilingual script generator
  README.md
Dockerfile                production image (gunicorn, non-root, one writer)
render.yaml               Render blueprint with the /healthz probe
wsgi.py                   WSGI entry point for container deployments
README.md
```

## Safety

`experiments/phishing_server.py` is a deliberately hostile proxy. It is bound to
loopback, uses disposable accounts in a temporary database, and must never be
exposed to a network or pointed at a real service. See
[`docs/ethics.md`](docs/ethics.md).

## Environment used for the checked-in results

```
macOS 15.7.7 (arm64)
Python 3.11.1
Google Chrome 156.0.8078.80
Playwright 1.63.0 (Python)
py_webauthn 3.0.1
Flask 3.x, SQLite (WAL)
```

The full environment and timestamp are recorded in
`experiments/results/results.json` under `meta.environment`. The suite is
deterministic in its protocol outcomes; latency varies by machine.
