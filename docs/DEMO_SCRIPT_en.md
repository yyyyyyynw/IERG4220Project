# AuthLab Demo Script (English)

**Length:** about 14 minutes (22 slides; compressible to 8 or 3 minutes)  
**Course:** IERG 4220 project demo  
**Topic:** Beyond TOTP — phishing resistance and account recovery in synced
passkeys and hardware security keys

> This script matches `demo/decks/full-en.pptx` page by page. Each slide has
> an action, a talk track, and a speaker note. Read section 0 before you go on
> stage; section 2 is the three-minute fallback.

---

## 0. Ten minutes before the demo

### 0.1 Start the app with a clean demo database

```powershell
cd D:\4220
.\start_demo.bat clean
```

- Keep the black terminal window open; closing it stops the server.
- Omit `clean` to keep existing accounts.

### 0.2 Open the tabs you need

1. `http://localhost:5010` (the app)
2. `experiments/results/summary.md`
3. `figures/phishing.png`
4. `docs/INTERIM_REPORT.pdf`
5. `demo/decks/full-en.pptx` (this deck)

### 0.3 Create two demo accounts (recommended)

Create `demo01` / `DemoPass!2026` and `demo02` / `DemoPass!2026`, then add a
passkey to `demo01`. If you skip this, follow Slides 6–8 live.

### 0.4 Test the TOTP helper

```powershell
cd D:\4220
.\.venv\Scripts\python.exe -c "from authlab.security import totp_at; print(totp_at('JBSWY3DPEHPK3PXP')[0])"
```

A six-digit number means it works. Replace the secret with the one on the page.

### 0.5 Virtual-authenticator fallback

If Windows Hello is not available: Chrome `F12` → `⋮` → **More tools** →
**WebAuthn** → enable **virtual authenticator environment** → **Add**:

- Protocol: `CTAP2`
- Transport: `internal`
- Resident keys: checked
- User verification: checked

Set this up before you click **Add synced passkey** in the app.

---

## 1. Slide-by-slide script

### Slide 1 — Title (0:00–0:20)

**Action:** stay on the title slide.

**Talk track:**

> Hi everyone. This is Beyond TOTP. We compare three login methods: password
> plus TOTP, synced passkeys, and hardware FIDO2 keys. We look at phishing,
> replay, and what happens after device loss. The demo makes the WebAuthn
> verifier checks visible on screen.

**Note:** Do not start clicking yet. Frame it as a protocol lab, not a product
launch.

---

### Slide 2 — Login is only part of the account (0:20–0:50)

**Action:** switch to the home page, point at the three method cards, then
return to the deck.

**Talk track:**

> TOTP is a bearer secret: a real-time relay can use it. Passkeys and hardware
> keys remove the bearer secret, but phishing resistance is not automatic — it
> depends on the RP checking the origin. Recovery codes, email reset, and
> backup keys are authentication surfaces too. The account is only as strong as
> its weakest recovery path.

---

### Slide 3 — Three methods, three threat models (0:50–1:25)

**Action:** point at the three rows.

**Talk track:**

> TOTP has nowhere to put an origin. A passkey signs clientDataJSON.origin;
> a hardware key does too. But the verifier has to compare it. Recovery also
> differs: email/codes, sync/second device, or a second hardware key. The
> experiments turn these differences into measurable outcomes.

---

### Slide 4 — AuthLab architecture (1:25–2:05)

**Action:** point at the three boxes and arrows.

**Talk track:**

> This is AuthLab. The browser uses Chrome's CDP virtual authenticator. The RP
> is Flask plus SQLite. The hostile proxy runs at evil.app.lvh.me:5011. The
> ceremonies are real: the browser really produces clientDataJSON and
> signatures. We only replace the authenticator so the experiment is
> reproducible. Every trial gets a fresh database, browser context, and
> authenticator.

---

### Slide 5 — Demo roadmap (2:05–2:30)

**Action:** point at the six steps.

**Talk track:**

> The flow is: create an account, TOTP login, dashboard, add a passkey, open
> the protocol inspector, and recovery. Each step maps to a security property.
> Then we look at results, strict vs permissive, and deployment.

---

### Slide 6 — Step 1: Create an account (2:30–3:10)

**Action:**

1. Click **Create a test account**.
2. Enter `demo01` / `DemoPass!2026` twice.
3. Click **Create account**.

**Talk track:**

> Registration creates three things: a scrypt password hash, a 20-byte TOTP
> secret, and ten one-time recovery codes. The database stores only hashes, not
> plaintext. This gives the recovery experiments something real to test.

**Note:** If `demo01` already exists, use `demo01b` or restart with
`.\start_demo.bat clean`.

---

### Slide 7 — Step 2: TOTP secret and recovery codes (3:10–3:55)

**Action:** point at the QR code, the secret, and the ten codes.

**Talk track:**

> The QR encodes the TOTP secret: 20 bytes, base32. You can scan it with an
> authenticator app or use the helper command. The ten recovery codes are shown
> once and stored as scrypt hashes. They are single-use; that is the S6
> experiment later.

---

### Slide 8 — Step 3: Add a passkey (3:55–4:35)

**Action:**

1. Click **Add synced passkey**.
2. Complete Windows Hello or the virtual authenticator.
3. Wait for the page to reload and point at the credential row.

**Talk track:**

> This is a platform credential with a resident key and user verification. The
> table records BE/BS: backup eligibility and backup state. Chrome's virtual
> authenticator reports BE=0 here, so the label is device-bound. A synced
> passkey would show BE=1/BS=1.

**Note:** If the passkey does not respond, skip it and use the screenshots. Do
not debug on stage.

---

### Slide 9 — Step 4: TOTP login (4:35–5:15)

**Action:**

1. **Sign out** → **Sign in**.
2. Enter `demo01` / `DemoPass!2026` → **Continue to TOTP**.
3. Produce the code with a phone or:
   ```powershell
   .\.venv\Scripts\python.exe -c "from authlab.security import totp_at; print(totp_at('PASTE_SECRET')[0])"
   ```
4. Paste the code → **Verify and sign in**.

**Talk track:**

> TOTP accepts plus or minus one 30-second step. The server remembers
> last_step, so the same code cannot be used twice. But this only stops replay;
> a real-time relay still works. P1 is 5/5 takeover; P1b is the replay that gets
> blocked.

**Note:** If the code expires, generate a new one and paste it immediately.

---

### Slide 10 — Step 5: Dashboard (5:15–5:50)

**Action:** point at the four sections.

**Talk track:**

> The dashboard reads SQLite directly: WebAuthn credentials, remaining recovery
> codes, recent sessions, and the audit log. The experiment harness reads the
> same state. You can see the passkey, its counter, and every login event.

---

### Slide 11 — Step 6: Protocol inspector (5:50–6:30)

**Action:** click **Protocol**, point at clientDataJSON and
authenticatorData.

**Talk track:**

> This page is the core of the new version. It is not a diagram: it decodes the
> bytes the browser just sent. clientDataJSON has the type, challenge, and
> origin. authenticatorData has rpIdHash, UP/UV flags, signCount, and AAGUID.
> rpIdHash must equal SHA-256 of the RP ID.

---

### Slide 12 — Step 6: Verifier decision table (6:30–7:20)

**Action:** point at each row.

**Talk track:**

> This turns “did the RP verify correctly?” into PASS/FAIL rows: flow
> single-use, clientData type, challenge, origin allowlist, rpIdHash, UP, UV,
> signature, account binding, counter (N/A for registration), and credential
> freshness. Every login runs these checks.

---

### Slide 13 — Step 7: Passkey login and counter (7:20–8:05)

**Action:**

1. Sign out → **Sign in** → **Synced passkey**.
2. Return to **Protocol**.
3. Point at **Signature counter**.

**Talk track:**

> This is an authentication ceremony. Counter goes from stored=1 to new=2,
> monotonic, so it passes. UP and UV pass; account binding matches. A counter
> catches a lagging clone, not a clone that forges a higher value. That is R6,
> a protocol limitation.

---

### Slide 14 — Step 8: Email reset token (8:05–8:45)

**Action:**

1. Click **Open recovery**.
2. Enter `demo02` → **Send reset link**.
3. Point at **Demo email** and the link.

**Talk track:**

> Recovery has two paths: email token and recovery code. The token is 256-bit;
> the database stores only SHA-256. It expires in 15 minutes and is single-use.
> The response is uniform: “If that account exists…” It does not reveal whether
> the account exists. The demo link is local-only; a public deployment turns it
> off.

**Note:** If `demo02` does not exist, create it in another tab or skip this
step and use the screenshot.

---

### Slide 15 — Step 8: After reset (8:45–9:25)

**Action:** open the demo link → set a new password → point at the new TOTP QR.

**Talk track:**

> A successful reset does more than change the password: it consumes the token
> atomically, revokes every old session, deletes old recovery codes, and rotates
> the TOTP secret. Recovery is itself an authentication surface.

---

### Slide 16 — Results: phishing (9:25–10:05)

**Action:** point at the phishing figure.

**Talk track:**

> This is the most important figure. P1 password+TOTP relay is 5/5 takeover.
> P2/P3 passkey is 0/3 and 0/5. P4, the same passkey under a permissive
> verifier, is 5/5. P5/P6 hardware is 0/3 and 0/5; P7 is 5/5. P4/P7 are not
> cryptographic breaks: the RP trusted the client-supplied origin.

---

### Slide 17 — Results: replay, counters, recovery (10:05–10:50)

**Action:** point at the replay/recovery figure.

**Talk track:**

> TOTP replay is blocked by last_step, but the first takeover already happened.
> WebAuthn assertion replay is blocked 3/3 by flow plus challenge. Counter: R5
> lagging clone is blocked 3/3; R6 forged-high clone is accepted 3/3. A counter
> is a rollback detector, not a clone detector. S1 sync restore is 5/5; S2/S3
> lockout is 3/3; S6/S7 invariants hold.

---

### Slide 18 — Live: strict vs permissive (10:50–11:40)

**Action:**

1. Stop `run.py` with Ctrl+C.
2. Run:
   ```powershell
   .\.venv\Scripts\python.exe experiments\demo_p3p4.py
   ```
3. Point at the P3/P4 output and `origin=FAIL/PASS`.

**Talk track:**

> Same passkey, same challenge type, same relay. The only difference is whether
> the RP trusts the origin in clientDataJSON. Strict is 0/5; permissive is 5/5.
> rpIdHash passes in both runs: the browser allowed the subdomain and the
> signature is valid. The only failing check is the origin allowlist. This is
> verifier correctness dominating.

**Note:** This starts servers on 5010/5011 and takes 1–2 minutes. If it fails,
use this slide's screenshot. Restart the app afterwards with
`.\start_demo.bat`.

---

### Slide 19 — Usability (11:40–12:15)

**Action:** point at the latency figure.

**Talk track:**

> Measured ceremony latency is 158, 103, and 100 milliseconds; passkeys and
> hardware keys are about 1.5× faster. But the KLM human estimate is 13.5, 3.5,
> and 4.0 seconds. The recovery-code ceremony is 94 milliseconds, but the KLM
> task is 9.2 seconds; email reset is 18.2 seconds plus delivery. Hardware key
> loss is a support incident, not a ten-second delay.

**Note:** Measured latency is the ceremony only; KLM is analytic, not human
data.

---

### Slide 20 — Deployment (12:15–12:55)

**Action:** point at GitHub → Render → HTTPS URL and the `/healthz` card.

**Talk track:**

> The feedback asked for concrete demo code or deployment, so the lab can be
> opened as a URL. The repo has a Dockerfile, wsgi.py, and render.yaml. Render
> creates the Docker service; RP ID and origin derive from the public hostname.
> HTTPS is required except on localhost. ProxyFix makes secure cookies and reset
> links use https. Free instances are ephemeral; attach a `/data` volume for
> persistence.

---

### Slide 21 — Limitations and conclusion (12:55–13:40)

**Action:** point at the two columns, then the final sentence.

**Talk track:**

> Limitations: virtual authenticators, loopback, 3–5 trials, no human data, and
> a lab-only permissive verifier. Conclusions: TOTP replay protection is not
> phishing protection; passkey security depends on the verifier; hardware-key
> recovery is the weak link. Phishing resistance is a system property.

---

### Slide 22 — Q&A (13:40–14:00)

**Action:** stay on the Q&A slide; keep the Q&A section of this script open.

**Talk track:**

> Here are the repo, the live demo, the deployment guide, and the technical
> demo document. Questions?

---

## 2. Three-minute version

If time is short:

1. **Slide 3:** three methods and origin binding.
2. **Slide 12:** verifier decision table; point at origin, rpIdHash, UP/UV.
3. **Slide 18:** P3 0/5, P4 5/5; say “the only difference is origin”.
4. **Slide 21:** the three conclusions.

One-sentence summary:

> The same passkey is 0/5 under a strict verifier and 5/5 under a permissive
> one. Phishing resistance is a property of the system, not the credential; and
> recovery is the weakest link.

---

## 3. Likely questions

### Q1: Why no human-subject data?

> I prepared the full human-subject protocol, questionnaire, and analysis
> pipeline in `survey/`. Without ethics approval and recruitment, I will not
> present synthetic data as human data. KLM is an analytic model, not a
> measurement of people.

### Q2: Why only 3–5 trials?

> These are deterministic protocol scenarios, not a random sample of users.
> Three to five trials expose flakiness; the Wilson intervals are wide and
> describe binomial uncertainty, not a population attack rate.

### Q3: Why virtual authenticators?

> To make device loss, backup, counter rollback, and hostile-origin scenarios
> reproducible. The protocol messages are real WebAuthn, produced by Chrome's
> CTAP2 implementation; only the transport and firmware are simulated.

### Q4: TOTP expires too — why is it phishable?

> Expiry stops a late replay, not a real-time relay. P1 is the attacker
> forwarding the password and code inside the same time window; P1b is the
> replay, which is blocked.

### Q5: Aren't passkeys phishing-resistant by design?

> Only when the RP checks clientDataJSON.origin. P3 and P4 use the same
> credential and the same signature; the verifier changes. That is the central
> result.

### Q6: Why can't a counter catch a clone?

> A counter detects a clone that is behind. A clone that forges a higher value
> is accepted (R6). Synced passkeys may not maintain a monotonic counter at all;
> that is the availability-versus-clone-detection trade-off.

### Q7: Is this production-ready?

> No. AuthLab is a teaching/research RP: one SQLite writer, no email provider,
> and a lab-only permissive verifier. The demo shows the production invariant:
> RP ID, origin, challenge, UV, counter, and recovery state must be checked
> server-side and must be testable.

---

## 4. Troubleshooting

| Problem | What to do |
|---|---|
| `Address already in use` | Close the old terminal, or stop the listener on 5010 |
| TOTP always expired | Generate a new code and paste it immediately |
| Passkey does nothing | Skip it; say Windows Hello is not configured; use the slide |
| Username already taken | Use `demo01b`, or restart with `.\start_demo.bat clean` |
| Live P3/P4 fails | Point at the Slide 18 screenshot; do not debug live |
| Running out of time | Use the three-minute version in section 2 |

---

## 5. Commands

```powershell
# Start with a clean database
cd D:\4220
.\start_demo.bat clean

# Start and keep the existing database
.\start_demo.bat

# TOTP
.\.venv\Scripts\python.exe -c "from authlab.security import totp_at; print(totp_at('PASTE_SECRET')[0])"

# Live P3/P4
.\.venv\Scripts\python.exe experiments\demo_p3p4.py

# Tests
.\.venv\Scripts\python.exe -m pytest -q

# Regenerate the English deck and script
.\.venv\Scripts\python.exe demo\tools\capture_screenshots.py --lang en --skip-demo
.\.venv\Scripts\python.exe demo\tools\build_deck_en.py
.\.venv\Scripts\python.exe demo\tools\build_script_docx.py docs\DEMO_SCRIPT_en.md docs\DEMO_SCRIPT_en.docx
```

---

## 6. Closing line

> This project is not claiming that passkeys are automatically safe. Security
> is a property of the whole system: the credential, the verifier, and the
> recovery path. That is why the verifier checks and the recovery invariants
> are the center of this work. Thank you.
