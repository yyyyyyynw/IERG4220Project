# Concrete protocol walkthrough (for the supervisor demo)

The feedback was: *“expects more concrete protocol/technical parts; could use a
demo code/deployment.”* This document maps each protocol claim to running code,
a visible screen, and an experiment ID.

The short version:

> AuthLab does not just say “passkeys resist phishing”. It decodes the actual
> `clientDataJSON` and `authenticatorData`, shows the verifier's decision table
> at `/protocol`, and lets the same credential be replayed through a strict and
> a permissive verifier. The difference is one check: the origin comparison.

---

## 1. What to open

| Artifact | What it proves |
| --- | --- |
| `authlab/protocol_inspector.py` | Decodes WebAuthn messages and records every verifier check |
| `/protocol` page | Shows the last ceremony as a pass/fail table |
| `authlab/routes/passkeys.py` | Registration/authentication verification and account binding |
| `authlab/webauthn_service.py` | Explicit origin, UV, and counter policy |
| `experiments/demo_p3p4.py` | Same credential, strict vs permissive verifier |
| `tests/` | 14 deterministic tests for TOTP, counters, and the decision table |
| `Dockerfile`, `render.yaml` | One-command deployment with a `/healthz` probe |

---

## 2. Five-minute live script

### 0:00 — Show the empty inspector

Open `http://localhost:5010/protocol` while logged in.

> The page is not a static diagram. It reads the last WebAuthn ceremony from the
> database and decodes the two binary blobs the browser sent:
> `clientDataJSON` and `authenticatorData`.

### 0:40 — Create a passkey

Go to **Dashboard → Add passkey** (or `/enroll`), complete Windows Hello or the
DevTools virtual authenticator, then return to `/protocol`.

Point at the rows:

- **RP ID hash**: `SHA-256("localhost")`, 32 bytes. This is what binds the
  credential to this relying party.
- **Flags**: `UP=1` (a human was present), `UV=1` (biometric/PIN), `BE/BS`
  (backup eligibility/state).
- **Origin allowlist**: `http://localhost:5010`, compared against the signed
  `clientDataJSON.origin`.
- **Challenge**: the 64-byte value stored server-side in the flow, matched
  against the signed challenge.
- **Credential is new**: the credential ID is not already registered.
- All checks: **PASS**.

### 1:40 — Log out and sign in with the passkey

The second ceremony shows the counter transition, e.g. `stored=1 → new=2
(monotonic)`. That is the clone signal used by R5/R6.

> A counter detects a clone that is *behind*. It cannot detect a clone that
> forges a higher value; that is R6 and it is a protocol limitation, not a bug.

### 2:20 — Run the strict vs permissive experiment

Stop the app, then:

```powershell
.\.venv\Scripts\python.exe experiments\demo_p3p4.py
```

Expected output:

```text
P3 strict origin check — attack successes: 0 / 5
  latest verdict=reject origin=FAIL expected=http://app.lvh.me:5010 observed=http://evil.app.lvh.me:5011
P4 permissive origin check — attack successes: 5 / 5
  latest verdict=accept origin=PASS expected=http://app.lvh.me:5010 observed=http://evil.app.lvh.me:5011 note=permissive_origin
```

> The `rpIdHash` check passes in both runs. The browser allowed the subdomain to
> use the RP ID, and the signature is valid. The only failing check is the
> origin allowlist. That is why “the browser enforces RP ID” is not enough.

### 3:40 — Show the code and tests

Open `authlab/webauthn_service.py` and point at:

- `check_registration` / `check_authentication`: explicit `expected_rp_id`,
  `expected_origin`, `require_user_verification`, counter floor.
- `counter_allows`: the synced-passkey exception and the hardware strict policy.

Open `authlab/security.py` and point at `consume_flow`: the atomic
`UPDATE ... WHERE used = 0` that makes a challenge single-use.

Run:

```bash
.\.venv\Scripts\python.exe -m pytest -q
# 15 passed
```

### 4:20 — Show the deployment

If the public instance is up, open `https://<service>.onrender.com` and show:

- `/healthz` returns `{"ok": true, ...}`.
- The same passkey flow works over HTTPS.
- `/protocol` shows `RP ID = <service>.onrender.com` and the HTTPS origin.

Deployment details: `docs/DEPLOYMENT.md`.

---

## 3. Check map

| Check in `/protocol` | Code | Experiment | What fails if missing |
| --- | --- | --- | --- |
| Flow / challenge single use | `authlab/security.py:consume_flow` | R3, R4 | Captured assertion replays |
| clientData type | `py_webauthn` via `webauthn_service.py` | — | Wrong ceremony type accepted |
| Challenge | `py_webauthn` + flow row | R3, R4 | Cross-flow replay |
| Origin allowlist | `webauthn_service.py:expected_origin` | P3/P4, P6/P7 | Subdomain relay takeover |
| RP ID hash | `webauthn_service.py:expected_rp_id` | P2, P5 | Credential from another RP accepted |
| User presence (UP) | `require_user_presence=True` | — | Silent/automated assertion |
| User verification (UV) | `require_user_verification=True` | — | Possession-only login |
| Signature | `py_webauthn` | P3/P4 | Forged assertion |
| Credential/account binding | `_finish_authentication`, `userHandle` compare | — | Cross-account login |
| Signature counter | `counter_allows` | R5, R6, R7 | Clone rollback undetected |
| Credential is new | `register_verify` duplicate check | — | Credential replacement/confusion |

Recovery is inspected separately in `authlab/routes/recovery.py` and tested by
S6–S8: atomic single-use code, hashed reset token, expiry, session revocation,
TOTP rotation.

---

## 4. Why this is “concrete”

1. **Real messages, not prose.** The inspector decodes the same
   `clientDataJSON`/`authenticatorData` that Chrome sends to the RP.
2. **One check, one row.** The strict/permissive difference is visible as a
   single `origin` row, not a paragraph.
3. **Reproducible.** `pytest` covers the counter matrix, TOTP window/replay,
   and the decision-table builder without a browser.
4. **Deployable.** The Docker image, `/healthz`, ProxyFix, and Render blueprint
   turn the lab into a URL a supervisor can open.
5. **Honest about limits.** Virtual authenticators, loopback timing, and the
   lab-only permissive verifier remain labelled as such.

---

## 5. If the supervisor asks “is this production-ready?”

No. AuthLab is a teaching/research RP. The deployment is a demo with one SQLite
writer, no email provider, no multi-tenant isolation, and a lab-only permissive
verifier. The report's limitations section lists these explicitly. What the
deployment *does* demonstrate is the exact production invariant: **RP ID,
origin, challenge, UV, counter policy, and recovery state must be checked
server-side, and each check must be testable.**
