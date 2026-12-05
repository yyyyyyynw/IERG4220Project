"""Build the full English AuthLab demo deck.

    .\\.venv\\Scripts\\python.exe demo\\tools\\build_deck_en.py

Uses the English-UI screenshots in demo/screenshots/en/ and the shared layout
helpers from build_deck.py.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches

from build_deck import (
    ACCENT, CARD, CARD2, FONT, HERE, LINE, MONO, MUTED, RED, SH, SW, TEXT,
    add_arrow, add_bullets, add_caption, add_footer, add_header, add_notes,
    add_picture, add_table, box, full_image_slide, new_slide, standard_slide,
    textbox,
)

DEMO = HERE.parent
ROOT = DEMO.parent
SHOTS = DEMO / "screenshots" / "en"
CROPS = SHOTS / "crops"
FIGURES = ROOT / "figures"
OUT = DEMO / "decks" / "full-en.pptx"
TERMINAL = DEMO / "assets" / "terminal_p3p4.png"


def crop(name: str, box: tuple[int, int, int, int]) -> Path:
    CROPS.mkdir(parents=True, exist_ok=True)
    src = SHOTS / name
    dst = CROPS / name
    Image.open(src).crop(box).save(dst)
    return dst


def slide_title(prs):
    slide = new_slide(prs)
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(1.45), Inches(0.09),
        Inches(2.4),
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = ACCENT
    accent.line.fill.background()
    textbox(slide, 1.25, 1.35, 7.0, 0.35, "IERG 4220 · PROJECT DEMO",
            size=12, color=ACCENT, bold=True)
    textbox(slide, 1.22, 1.75, 10.8, 1.0, "Beyond TOTP", size=54, bold=True)
    textbox(
        slide, 1.25, 2.85, 10.6, 1.0,
        "Evaluating phishing resistance and account recovery in\n"
        "synced passkeys and hardware security keys",
        size=20, color=TEXT, line_spacing=1.15,
    )
    textbox(
        slide, 1.25, 4.05, 10.4, 0.5,
        "A hands-on protocol demo with AuthLab",
        size=15, color=MUTED,
    )
    textbox(slide, 1.25, 6.5, 8.0, 0.3, "AuthLab · 2026", size=11,
            color=MUTED)
    add_notes(slide, (
        "Opening, 20 seconds: this is not a product launch; it is a protocol "
        "lab. I will compare password+TOTP, synced passkeys, and hardware "
        "FIDO2, and make every WebAuthn verifier check visible on screen."
    ))


def slide_problem(prs):
    image = crop("01_index.png", (0, 100, 1440, 830))
    standard_slide(
        prs, 2, "The problem", "Login is only part of the account",
        "Three questions: real-time phishing, replay, and recovery after device loss",
        image,
        [
            "TOTP is a bearer secret: a real-time relay can use it",
            "Passkeys and hardware keys remove the bearer secret",
            "But phishing resistance depends on the RP checking the origin",
            "Recovery codes, email reset, and backup keys are auth surfaces too",
        ],
        "30 seconds. The account is only as strong as its weakest recovery path. "
        "The three questions map to the P/R/S experiment groups.",
        size=13.5,
    )


def slide_methods(prs):
    slide = new_slide(prs)
    add_header(slide, "Threat models", "Three methods, three threat models",
               "Different credentials, different origin binding, different recovery")
    data = [
        ["Method", "Credential", "Origin binding", "Recovery", "Phishing"],
        ["Password + TOTP", "Shared secret + 6-digit code", "None",
         "Email / recovery codes", "Real-time relay works"],
        ["Synced passkey", "WebAuthn, backup eligible",
         "Signed clientDataJSON.origin", "Sync / second device",
         "Strong only if RP checks origin"],
        ["Hardware FIDO2", "Non-exportable roaming key",
         "Signed clientDataJSON.origin", "Second key / codes",
         "Strong only if RP checks origin"],
    ]
    add_table(slide, 0.65, 1.95, 12.0, 3.4, data,
              [2.1, 3.2, 2.8, 2.3, 2.4], font_size=12)
    textbox(
        slide, 0.7, 5.7, 11.9, 0.8,
        "TOTP has nowhere to put an origin; WebAuthn has one, but the verifier must compare it.",
        size=16, color=ACCENT, bold=True,
    )
    add_footer(slide, 3)
    add_notes(slide, (
        "40 seconds. TOTP is a bearer token. The passkey origin is signed, but "
        "the RP has to check it. Every method has a recovery path, and recovery "
        "is usually weaker than login."
    ))


def slide_architecture(prs):
    slide = new_slide(prs)
    add_header(slide, "Testbed", "AuthLab: a controllable, observable RP",
               "Real WebAuthn ceremonies with reproducible experiment controls")
    box(slide, 0.7, 2.0, 3.4, 1.55, "Browser",
        "Chrome + CDP virtual authenticator\nplatform / roaming credential")
    box(slide, 4.95, 2.0, 3.45, 1.55, "AuthLab RP",
        "Flask + SQLite\nTOTP, WebAuthn, recovery, sessions", color=ACCENT)
    box(slide, 9.2, 2.0, 3.4, 1.55, "Hostile proxy",
        "evil.app.lvh.me:5011\nrelay + lookalike origin", color=RED)
    add_arrow(slide, 4.12, 2.75, 4.88, 2.75, color=ACCENT)
    add_arrow(slide, 8.42, 2.75, 9.15, 2.75, color=RED)
    textbox(slide, 3.8, 2.35, 1.5, 0.3, "WebAuthn", size=10, color=ACCENT,
            align=PP_ALIGN.CENTER)
    textbox(slide, 8.35, 2.35, 1.0, 0.3, "relay", size=10, color=RED,
            align=PP_ALIGN.CENTER)
    textbox(slide, 0.7, 3.75, 3.4, 0.3, "app.lvh.me:5010", size=10,
            color=MUTED, align=PP_ALIGN.CENTER)
    textbox(slide, 9.2, 3.75, 3.4, 0.3, "evil.app.lvh.me:5011", size=10,
            color=MUTED, align=PP_ALIGN.CENTER)
    add_bullets(slide, 0.75, 4.45, 11.8, 2.0, [
        "Two loopback servers: the real RP and a hostile reverse proxy",
        "CDP virtual authenticators: no physical key, but real ceremonies",
        "Fresh database / browser context / authenticator per trial",
        "Lab endpoints guarded by a random token; off in normal mode",
    ], size=13, space_after=8)
    add_footer(slide, 4)
    add_notes(slide, (
        "45 seconds. The browser really produces clientDataJSON and signatures. "
        "We only replace the authenticator with a controllable one so the "
        "experiment is reproducible."
    ))


def slide_roadmap(prs):
    slide = new_slide(prs)
    add_header(slide, "Demo flow", "Today's demo roadmap",
               "Each step maps to a security property, not just a UI screen")
    cards = [
        ("01", "Create account", "scrypt + TOTP secret\n+ 10 recovery codes"),
        ("02", "TOTP login", "±1 window + server-side\nreplay state"),
        ("03", "Dashboard", "credentials / recovery\nsessions / audit"),
        ("04", "Passkey", "origin + UV + BE/BS\ncounter policy"),
        ("05", "Protocol inspector", "decoded clientData\n+ verifier checks"),
        ("06", "Recovery", "token single-use\nrevoke + rotate"),
    ]
    for index, (num, title, body) in enumerate(cards):
        col = index % 3
        row = index // 3
        x = 0.75 + col * 4.05
        y = 1.85 + row * 2.35
        shape = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y),
            Inches(3.75), Inches(1.95),
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = CARD
        shape.line.color.rgb = LINE
        shape.adjustments[0] = 0.08
        textbox(slide, x + 0.22, y + 0.18, 0.8, 0.4, num, size=22,
                bold=True, color=ACCENT)
        textbox(slide, x + 0.95, y + 0.2, 2.6, 0.4, title, size=15,
                bold=True)
        textbox(slide, x + 0.95, y + 0.72, 2.6, 1.0, body, size=11,
                color=MUTED, line_spacing=1.15)
    textbox(slide, 0.75, 6.6, 11.8, 0.3,
            "Then: results, strict vs permissive, and deployment.",
            size=13, color=MUTED)
    add_footer(slide, 5)
    add_notes(slide, (
        "25 seconds. First five minutes: operate the app. Then the protocol "
        "inspector. The last half: results and deployment."
    ))


def slide_register(prs):
    image = crop("02_register.png", (0, 70, 1440, 780))
    standard_slide(
        prs, 6, "Step 1", "Create an account: password + TOTP + recovery",
        "Registration creates three kinds of recovery material at once",
        image,
        [
            "Password ≥ 10 characters, scrypt N=2^14",
            "20-byte TOTP secret (base32)",
            "10 one-time recovery codes",
            "The DB stores scrypt hashes only, never plaintext",
        ],
        "60 seconds. Click Create a test account, use demo01 / DemoPass!2026. "
        "Point out that registration creates the password, the TOTP secret, and "
        "the recovery codes.",
        size=13.5,
    )


def slide_enroll(prs):
    slide = new_slide(prs)
    add_header(slide, "Step 2", "TOTP secret and one-time recovery codes",
               "The secret appears on the enroll page; codes are shown once")
    qr = SHOTS / "03_enroll_totp.png"
    codes = SHOTS / "04_recovery_codes.png"
    add_picture(slide, qr, 0.7, 1.85, 4.2, 3.55)
    add_picture(slide, codes, 5.2, 2.05, 7.45, 3.2)
    add_caption(slide, 0.7, 5.45, 4.2, "TOTP secret + QR")
    add_caption(slide, 5.2, 5.45, 7.45, "10 one-time recovery codes")
    add_bullets(slide, 0.75, 5.85, 11.8, 1.0, [
        "TOTP secret: 20 bytes; the app or totp_at() produces the 6-digit code",
        "Recovery codes: 40 bits each, scrypt hashed; single use",
    ], size=12.5, space_after=5)
    add_footer(slide, 7)
    add_notes(slide, (
        "50 seconds. The QR encodes the TOTP secret. The recovery codes are "
        "shown once and stored as scrypt hashes. This is what the recovery "
        "demo will delete and rotate."
    ))


def slide_passkey_enroll(prs):
    image = SHOTS / "05_webauthn_card.png"
    standard_slide(
        prs, 8, "Step 3", "Add a passkey: platform credential",
        "Resident key + user verification; BE/BS are recorded",
        image,
        [
            "Windows Hello or a CDP virtual authenticator",
            "Resident key + UV required",
            "Registration checks challenge / origin / rpIdHash",
            "BE=0 means this run is a device-bound platform key",
        ],
        "40 seconds. This run uses Chrome's virtual authenticator, so it reports "
        "BE=0; the label is device-bound. A synced passkey would show BE=1/BS=1.",
        image_w=6.6, image_h=4.9, size=13.5,
    )


def slide_totp_login(prs):
    image = crop("10_totp_login.png", (0, 90, 1440, 560))
    standard_slide(
        prs, 9, "Step 4", "TOTP login: replay protection, not phishing protection",
        "A 6-digit code has a time window and a server-side last_step",
        image,
        [
            "Password step → pending session",
            "TOTP accepts ±1 30-second step",
            "The same code cannot be reused (last_step)",
            "But a real-time relay still works: P1 5/5",
        ],
        "50 seconds. Show the code filled in. The server remembers last_step, so "
        "a second use is blocked. But the first real-time relay already took "
        "over the account; that is P1.",
        size=13.5,
    )


def slide_dashboard(prs):
    image = crop("11_dashboard_passkey.png", (0, 0, 1440, 800))
    slide = new_slide(prs)
    add_header(slide, "Step 5", "Dashboard: ground truth from SQLite",
               "Credentials, recovery codes, sessions, and audit log on one page")
    add_picture(slide, image, 0.85, 1.65, 11.6, 5.2)
    add_footer(slide, 10)
    add_notes(slide, (
        "35 seconds. Point at the credential row (BE/BS, counter), the remaining "
        "recovery codes, the session list, and the audit log. This is read from "
        "the database, not mocked in the browser."
    ))


def slide_protocol_decoded(prs):
    image = SHOTS / "08_protocol_decoded_register.png"
    full_image_slide(
        prs, 11, "Step 6", "Protocol inspector: what the browser actually sent",
        "clientDataJSON + authenticatorData, decoded from real bytes",
        image,
        "45 seconds. Open Protocol. Left: clientDataJSON (type, challenge, "
        "origin). Right: authenticatorData (rpIdHash, UP/UV flags, signCount, "
        "AAGUID). rpIdHash must equal SHA-256(RP ID).",
        max_w=10.8, max_h=3.35,
        below=[
            "clientDataJSON: type / challenge / origin",
            "authenticatorData: rpIdHash / UP / UV / BE / BS / signCount",
            "rpIdHash must equal SHA-256(RP ID)",
        ],
    )


def slide_protocol_checks(prs):
    image = SHOTS / "09_protocol_checks_register.png"
    full_image_slide(
        prs, 12, "Step 6", "Verifier decision table: 11 checks",
        "Registration: challenge, origin, rpIdHash, UP/UV, signature, account binding",
        image,
        "60 seconds. Walk the rows: flow single-use, clientData type, challenge, "
        "origin allowlist, rpIdHash, UP, UV, signature, account binding, counter "
        "(n/a for registration), credential freshness.",
        max_w=9.25, max_h=5.3,
    )


def slide_protocol_auth(prs):
    image = SHOTS / "13_protocol_checks_auth.png"
    full_image_slide(
        prs, 13, "Step 7", "Passkey login: counter and session",
        "Same credential; counter 1 → 2, UP/UV both pass",
        image,
        "50 seconds. Log out, sign in with the passkey, return to Protocol. "
        "Counter is stored=1 → new=2 (monotonic). Account binding also passes.",
        max_w=9.25, max_h=5.3,
    )


def slide_recovery_request(prs):
    image = SHOTS / "14_recovery_request.png"
    standard_slide(
        prs, 14, "Step 8", "Recovery: email reset token",
        "The response does not reveal whether the account exists; only a hash is stored",
        image,
        [
            "demo02 requests a reset",
            "256-bit token; the DB stores SHA-256 only",
            "Expires in 15 minutes, single use",
            "Uniform response: If that account exists…",
        ],
        "45 seconds. The demo link is local-only. The token is 32 random bytes, "
        "stored as a hash, expires in 15 minutes, and is consumed atomically.",
        size=13,
    )


def slide_recovery_done(prs):
    slide = new_slide(prs)
    add_header(slide, "Step 8", "After reset: revoke, delete, rotate",
               "Recovery is not one action; it is a set of invariants")
    form = crop("15_reset_form.png", (0, 80, 1440, 600))
    done = crop("16_reset_done.png", (0, 80, 1440, 700))
    add_picture(slide, form, 0.7, 1.75, 5.9, 3.3)
    add_picture(slide, done, 6.75, 1.75, 5.9, 3.3)
    add_caption(slide, 0.7, 5.15, 5.9, "Reset form")
    add_caption(slide, 6.75, 5.15, 5.9, "New TOTP secret")
    add_bullets(slide, 0.75, 5.55, 11.8, 1.3, [
        "Atomic token consumption: UPDATE … WHERE used_at IS NULL",
        "Revoke all old sessions, delete old recovery codes, rotate TOTP",
    ], size=13, space_after=5)
    add_footer(slide, 15)
    add_notes(slide, (
        "45 seconds. A successful reset revokes old sessions, deletes old "
        "recovery codes, rotates the TOTP secret, and shows a new QR. Recovery "
        "is an authentication surface."
    ))


def slide_phishing(prs):
    image = FIGURES / "phishing.png"
    standard_slide(
        prs, 16, "Results", "Phishing: same credential, different verifier",
        "P1–P7: three methods × three verifier policies",
        image,
        [
            "P1 TOTP relay: 5/5 takeover",
            "P2/P3 passkey: 0/3, 0/5",
            "P4 permissive: 5/5",
            "P5/P6 hardware: 0/3, 0/5; P7: 5/5",
        ],
        "40 seconds. P4/P7 are not cryptographic breaks: the RP trusted the "
        "client-supplied origin. P1 is the TOTP real-time relay.",
        size=13.5,
    )


def slide_replay(prs):
    image = FIGURES / "replay_recovery.png"
    standard_slide(
        prs, 17, "Results", "Replay, counters, and recovery",
        "Counters catch lagging clones; recovery codes and tokens must be single-use",
        image,
        [
            "R5 lagging clone: 3/3 blocked",
            "R6 forged-high clone: 3/3 accepted",
            "R7 synced non-monotonic: accepted",
            "S1 restore 5/5; S2/S3 lockout 3/3",
            "S6/S7 3/3 invariants hold",
        ],
        "45 seconds. R5/R6 show that a counter is a rollback detector, not a "
        "clone detector. S1 is the synced-passkey benefit; S2/S3 show the "
        "lockout cost without a backup.",
        size=13,
    )


def slide_live(prs):
    image = TERMINAL
    slide = new_slide(prs)
    add_header(slide, "Live experiment", "Same credential, strict vs permissive",
               "P3 and P4 differ only in whether the RP trusts clientDataJSON.origin")
    add_picture(slide, image, 0.95, 1.7, 11.4, 4.0)
    add_bullets(slide, 1.0, 5.85, 11.3, 1.0, [
        "P3 strict: 0/5; P4 permissive: 5/5",
        "rpIdHash passes both; only the origin row changes",
    ], size=13, space_after=5)
    add_footer(slide, 18)
    add_notes(slide, (
        "60 seconds. Stop run.py, run demo_p3p4.py. The output prints the last "
        "origin decision. rpIdHash passes in both runs; the only difference is "
        "the origin allowlist. If it fails live, point at this screenshot."
    ))


def slide_usability(prs):
    image = FIGURES / "latency.png"
    standard_slide(
        prs, 19, "Usability", "Login is fast, recovery is the cost",
        "Measured ceremony latency vs KLM analytic model",
        image,
        [
            "Measured: 158 / 103 / 100 ms",
            "KLM: 13.5 / 3.5 / 4.0 s",
            "Recovery code: 94 ms / 9.2 s KLM",
            "Email reset: 18.2 s + delivery (KLM)",
            "Hardware loss = support incident, not 10 seconds",
        ],
        "35 seconds. Measured latency is the ceremony only. KLM is an analytic "
        "model, not human-subject data. Hardware loss is a support incident, "
        "not a 10-second delay.",
        size=13,
    )


def slide_deployment(prs):
    slide = new_slide(prs)
    add_header(slide, "Deployment", "Turn the lab into a URL",
               "Docker + Render blueprint + /healthz; HTTPS and RP ID must line up")
    box(slide, 0.7, 1.95, 3.3, 1.15, "GitHub", "repo: IERG4220Project")
    box(slide, 4.65, 1.95, 3.5, 1.15, "Render", "Docker image\none SQLite writer")
    box(slide, 8.85, 1.95, 3.65, 1.15, "HTTPS URL", "https://<service>.onrender.com")
    add_arrow(slide, 4.02, 2.52, 4.6, 2.52, color=ACCENT)
    add_arrow(slide, 8.18, 2.52, 8.8, 2.52, color=ACCENT)
    add_bullets(slide, 0.75, 3.55, 7.5, 2.7, [
        "Dockerfile + wsgi.py + gunicorn (1 worker / 8 threads)",
        "ProxyFix: X-Forwarded-Proto / Host → secure cookie + https URL",
        "Env: AUTHLAB_RP_ID, AUTHLAB_ORIGINS, AUTHLAB_SECRET_KEY",
        "Free instances are ephemeral; attach a /data volume to persist",
    ], size=12.5, space_after=8)
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.45), Inches(3.7),
        Inches(4.15), Inches(1.75),
    )
    card.fill.solid()
    card.fill.fore_color.rgb = CARD2
    card.line.color.rgb = LINE
    card.adjustments[0] = 0.08
    textbox(
        slide, 8.65, 3.88, 3.8, 1.4,
        "GET /healthz\n\n{\"ok\": true, \"service\": \"authlab\",\n"
        " \"rp_id\": \"<service>.onrender.com\"}",
        size=10.5, color=ACCENT, font=MONO, line_spacing=1.05,
    )
    add_footer(slide, 20)
    add_notes(slide, (
        "60 seconds. The repo already has render.yaml; New → Blueprint → Apply "
        "creates the Docker service. RP ID and origin derive from the public "
        "hostname. HTTPS is mandatory except on localhost. A free instance is "
        "ephemeral; attach a volume for persistence."
    ))


def slide_limits(prs):
    slide = new_slide(prs)
    add_header(slide, "Conclusion", "Limitations and conclusion",
               "A controlled experiment, not a large field study")
    add_bullets(slide, 0.75, 1.9, 5.7, 3.9, [
        "CDP virtual authenticators, not physical keys",
        "Loopback, not WAN; no real email delivery",
        "3–5 trials per scenario; wide Wilson intervals",
        "No human-subject data; KLM is a model",
        "The permissive verifier is a lab-only bug",
    ], size=13, space_after=10)
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(6.55), Inches(1.95), Inches(0.02),
        Inches(3.7),
    )
    line.fill.solid()
    line.fill.fore_color.rgb = LINE
    line.line.fill.background()
    add_bullets(slide, 6.9, 1.9, 5.7, 3.9, [
        "TOTP: replay protection ≠ phishing protection",
        "Passkey: security depends on the verifier",
        "Hardware key: backup and recovery are the weak link",
        "Recovery is another authentication system",
    ], size=13, space_after=10)
    textbox(slide, 0.75, 5.95, 11.8, 0.6,
            "Phishing resistance is a system property.",
            size=24, bold=True, color=ACCENT)
    add_footer(slide, 21)
    add_notes(slide, (
        "50 seconds. State the limitations first. Then the three conclusions: "
        "TOTP replay protection is not phishing protection; passkey security is "
        "a verifier property; recovery is the weakest link."
    ))


def slide_thanks(prs):
    slide = new_slide(prs)
    add_header(slide, "Q & A", "Thank you", None)
    textbox(slide, 0.75, 1.9, 11.8, 0.8, "Questions?", size=40, bold=True)
    add_bullets(slide, 0.8, 3.1, 11.5, 2.4, [
        "Repo: github.com/yyyyyyynw/IERG4220Project",
        "Live demo: http://localhost:5010/protocol",
        "Deployment guide: docs/DEPLOYMENT.md",
        "Technical demo: docs/TECHNICAL_DEMO.md",
    ], size=16, space_after=12)
    textbox(slide, 0.75, 5.75, 11.8, 0.4,
            "English deck · Chinese deck · screenshots · demo script",
            size=12, color=MUTED)
    add_footer(slide, 22)
    add_notes(slide, (
        "Leave 2–3 minutes for questions. Backup answers: no human data because "
        "there was no ethics approval or recruitment; 3–5 trials because these "
        "are deterministic protocol scenarios, not population sampling; virtual "
        "authenticators because we need reproducible loss, backup, and counter "
        "rollback scenarios."
    ))


def build() -> None:
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)

    slide_title(prs)
    slide_problem(prs)
    slide_methods(prs)
    slide_architecture(prs)
    slide_roadmap(prs)
    slide_register(prs)
    slide_enroll(prs)
    slide_passkey_enroll(prs)
    slide_totp_login(prs)
    slide_dashboard(prs)
    slide_protocol_decoded(prs)
    slide_protocol_checks(prs)
    slide_protocol_auth(prs)
    slide_recovery_request(prs)
    slide_recovery_done(prs)
    slide_phishing(prs)
    slide_replay(prs)
    slide_live(prs)
    slide_usability(prs)
    slide_deployment(prs)
    slide_limits(prs)
    slide_thanks(prs)

    prs.save(OUT)
    print(f"wrote {OUT} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build()
