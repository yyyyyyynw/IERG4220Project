"""Build the 8-minute AuthLab demo deck in Chinese or English.

    .\\.venv\\Scripts\\python.exe demo\\tools\\build_deck_8min.py
    .\\.venv\\Scripts\\python.exe demo\\tools\\build_deck_8min.py --lang en

The short deck keeps the 13 slides that carry the argument: three methods,
the testbed, the two enrolment steps, passkey/TOTP login, dashboard, protocol
inspector, verifier table, recovery, results, live P3/P4, and deployment.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from build_deck import (
    ACCENT, CARD, CARD2, FONT, HERE, LINE, MONO, MUTED, RED, SH, SW, TEXT,
    add_arrow, add_bullets, add_caption, add_footer, add_header, add_notes,
    add_picture, add_table, box, new_slide, textbox,
)

LANG = "en" if "--lang" in sys.argv and sys.argv[sys.argv.index("--lang") + 1] == "en" else "zh"
DEMO = HERE.parent
ROOT = DEMO.parent
SHOTS = DEMO / "screenshots" / ("en" if LANG == "en" else "zh")
CROPS = SHOTS / "crops_8min"
FIGURES = ROOT / "figures"
OUT = DEMO / "decks" / (
    "short-en.pptx" if LANG == "en" else "short-zh.pptx"
)
TERMINAL = DEMO / "assets" / "terminal_p3p4.png"


def crop(name: str, box: tuple[int, int, int, int]) -> Path:
    CROPS.mkdir(parents=True, exist_ok=True)
    src = SHOTS / name
    dst = CROPS / name
    Image.open(src).crop(box).save(dst)
    return dst


T = {
    "zh": {
        "title_sub": "8 分鐘短版：用 AuthLab 看釣魚、重放與復原",
        "title_tag": "三種登入方式 × 三個威脅模型",
        "methods_title": "三種方法，三個威脅模型",
        "methods_sub": "登入只是帳號的一部分；復原也是認證面",
        "methods_head": ["方法", "Origin binding", "Recovery", "Phishing"],
        "methods_rows": [
            ["Password + TOTP", "None", "Email / codes", "Real-time relay"],
            ["Synced passkey", "Signed origin", "Sync / 2nd device",
             "Strong if RP checks origin"],
            ["Hardware FIDO2", "Signed origin", "2nd key / codes",
             "Strong if RP checks origin"],
        ],
        "methods_note": "TOTP 沒有 origin 的位置；WebAuthn 有，但 verifier 必須真的比對。",
        "lab_title": "AuthLab 與 demo 路線圖",
        "lab_sub": "真實 WebAuthn ceremony，加上可重現的控制",
        "lab_boxes": [
            ("Browser", "Chrome + CDP\nvirtual authenticator"),
            ("AuthLab RP", "Flask + SQLite\nTOTP / WebAuthn / recovery"),
            ("Hostile proxy", "evil.app.lvh.me:5011\nrelay + lookalike"),
        ],
        "lab_bullets": [
            "每次 trial：新 DB / browser context / authenticator",
            "Lab endpoints 由 random token 保護，正常模式關閉",
        ],
        "roadmap": [
            ("01", "建立帳號", "scrypt + TOTP\n+ recovery codes"),
            ("02", "TOTP 登入", "±1 window\n+ replay state"),
            ("03", "Dashboard", "credentials\nsessions / audit"),
            ("04", "Passkey", "origin + UV\nBE/BS + counter"),
            ("05", "協定檢視", "decoded data\n+ checks"),
            ("06", "復原", "token single-use\nrevoke + rotate"),
        ],
        "enroll_title": "Step 1–2：建立帳號與復原材料",
        "enroll_sub": "scrypt 密碼 + TOTP secret + 10 組一次性復原碼",
        "enroll_bullets": [
            "密碼 ≥10 字元，scrypt N=2^14",
            "TOTP secret 20 bytes；復原碼 40 bits、只顯示一次",
        ],
        "login_title": "Step 3–4：Passkey 與 TOTP 登入",
        "login_sub": "Passkey 抗釣魚有條件；TOTP 防重放不防釣魚",
        "login_bullets": [
            "Passkey：resident key + UV；BE/BS 會被記錄",
            "TOTP：±1 step；last_step 防重放，但即時 relay 仍成功",
        ],
        "dash_title": "Step 5：Dashboard 是 ground truth",
        "dash_sub": "憑證、復原碼、session、稽核紀錄都直接讀 SQLite",
        "decoded_title": "Step 6：協定檢視—瀏覽器送了什麼",
        "decoded_sub": "clientDataJSON + authenticatorData，不是示意圖",
        "decoded_bullets": [
            "clientDataJSON：type / challenge / origin",
            "authenticatorData：rpIdHash / UP / UV / BE / BS / signCount",
            "rpIdHash 必須等於 SHA-256(RP ID)",
        ],
        "checks_title": "驗證器判定表：11 項檢查",
        "checks_sub": "challenge、origin、rpIdHash、UP/UV、簽章、帳號綁定",
        "recovery_title": "Step 8：復原的不變量",
        "recovery_sub": "token 一次性、session 撤銷、復原碼刪除、TOTP 輪替",
        "recovery_bullets": [
            "256-bit token；DB 只存 SHA-256；15 分鐘",
            "重設後：撤銷所有 session、刪除舊碼、輪替 TOTP",
        ],
        "results_title": "結果：同一把 credential，換 verifier 就失守",
        "results_sub": "P1–P7、R5/R6、S1/S6/S7 的重點",
        "results_bullets": [
            "P1 TOTP relay 5/5；P3 passkey 0/5；P4 permissive 5/5",
            "R5 落後 clone 3/3 被擋；R6 超前 clone 3/3 被接受",
            "S1 同步還原 5/5；S6/S7 一次性與撤銷成立",
        ],
        "live_title": "Live：strict vs permissive",
        "live_sub": "同一個 credential、同一個 relay，只差 origin 檢查",
        "live_bullets": [
            "P3 strict：0/5；P4 permissive：5/5",
            "rpIdHash 兩邊都通過；唯一差別是 origin",
        ],
        "deploy_title": "部署與結論",
        "deploy_sub": "Docker + Render + /healthz；抗釣魚是系統屬性",
        "deploy_bullets": [
            "Dockerfile + wsgi.py + gunicorn（1 writer）",
            "HTTPS + RP ID 必須對齊；ProxyFix 處理 secure cookie",
            "免費 instance 重啟後 DB 會消失；掛 /data",
        ],
        "conclusions": [
            "TOTP：防重放 ≠ 防釣魚",
            "Passkey：安全取決於 verifier",
            "復原：最弱環節",
        ],
        "final": "Phishing resistance is a system property.",
        "thanks": "謝謝，有問題嗎？",
        "thanks_items": [
            "Repo：github.com/yyyyyyynw/IERG4220Project",
            "Live demo：http://localhost:5010/protocol",
            "完整版：docs/DEMO_SCRIPT_zh.docx",
        ],
    },
    "en": {
        "title_sub": "8-minute version: phishing, replay, and recovery with AuthLab",
        "title_tag": "Three login methods × three threat models",
        "methods_title": "Three methods, three threat models",
        "methods_sub": "Login is only part of the account; recovery is an auth surface",
        "methods_head": ["Method", "Origin binding", "Recovery", "Phishing"],
        "methods_rows": [
            ["Password + TOTP", "None", "Email / codes", "Real-time relay"],
            ["Synced passkey", "Signed origin", "Sync / 2nd device",
             "Strong if RP checks origin"],
            ["Hardware FIDO2", "Signed origin", "2nd key / codes",
             "Strong if RP checks origin"],
        ],
        "methods_note": "TOTP has nowhere to put an origin; WebAuthn has one, but the verifier must compare it.",
        "lab_title": "AuthLab and the demo roadmap",
        "lab_sub": "Real WebAuthn ceremonies with reproducible controls",
        "lab_boxes": [
            ("Browser", "Chrome + CDP\nvirtual authenticator"),
            ("AuthLab RP", "Flask + SQLite\nTOTP / WebAuthn / recovery"),
            ("Hostile proxy", "evil.app.lvh.me:5011\nrelay + lookalike"),
        ],
        "lab_bullets": [
            "Fresh DB / browser context / authenticator per trial",
            "Lab endpoints guarded by a random token; off in normal mode",
        ],
        "roadmap": [
            ("01", "Create", "scrypt + TOTP\n+ recovery codes"),
            ("02", "TOTP login", "±1 window\n+ replay state"),
            ("03", "Dashboard", "credentials\nsessions / audit"),
            ("04", "Passkey", "origin + UV\nBE/BS + counter"),
            ("05", "Inspector", "decoded data\n+ checks"),
            ("06", "Recovery", "token single-use\nrevoke + rotate"),
        ],
        "enroll_title": "Step 1–2: account and recovery material",
        "enroll_sub": "scrypt password + TOTP secret + 10 one-time recovery codes",
        "enroll_bullets": [
            "Password ≥ 10 chars, scrypt N=2^14",
            "20-byte TOTP secret; 40-bit recovery codes, shown once",
        ],
        "login_title": "Step 3–4: passkey and TOTP login",
        "login_sub": "Passkey resistance is conditional; TOTP stops replay, not phishing",
        "login_bullets": [
            "Passkey: resident key + UV; BE/BS recorded",
            "TOTP: ±1 step; last_step stops replay, but a real-time relay still works",
        ],
        "dash_title": "Step 5: dashboard is ground truth",
        "dash_sub": "Credentials, recovery codes, sessions, and audit log from SQLite",
        "decoded_title": "Step 6: protocol inspector — what was sent",
        "decoded_sub": "clientDataJSON + authenticatorData, not a diagram",
        "decoded_bullets": [
            "clientDataJSON: type / challenge / origin",
            "authenticatorData: rpIdHash / UP / UV / BE / BS / signCount",
            "rpIdHash must equal SHA-256(RP ID)",
        ],
        "checks_title": "Verifier decision table: 11 checks",
        "checks_sub": "challenge, origin, rpIdHash, UP/UV, signature, account binding",
        "recovery_title": "Step 8: recovery invariants",
        "recovery_sub": "single-use token, revoke sessions, delete codes, rotate TOTP",
        "recovery_bullets": [
            "256-bit token; DB stores SHA-256 only; 15 minutes",
            "After reset: revoke sessions, delete old codes, rotate TOTP",
        ],
        "results_title": "Results: same credential, different verifier",
        "results_sub": "The key numbers from P1–P7, R5/R6, and S1/S6/S7",
        "results_bullets": [
            "P1 TOTP relay 5/5; P3 passkey 0/5; P4 permissive 5/5",
            "R5 lagging clone 3/3 blocked; R6 forged-high clone 3/3 accepted",
            "S1 restore 5/5; S6/S7 single-use and revocation hold",
        ],
        "live_title": "Live: strict vs permissive",
        "live_sub": "Same credential, same relay; only the origin check differs",
        "live_bullets": [
            "P3 strict: 0/5; P4 permissive: 5/5",
            "rpIdHash passes both; the only difference is origin",
        ],
        "deploy_title": "Deployment and conclusion",
        "deploy_sub": "Docker + Render + /healthz; phishing resistance is a system property",
        "deploy_bullets": [
            "Dockerfile + wsgi.py + gunicorn (1 writer)",
            "HTTPS + RP ID must line up; ProxyFix handles secure cookies",
            "Free instances are ephemeral; attach /data",
        ],
        "conclusions": [
            "TOTP: replay protection ≠ phishing protection",
            "Passkey: security depends on the verifier",
            "Recovery: the weakest link",
        ],
        "final": "Phishing resistance is a system property.",
        "thanks": "Thank you. Questions?",
        "thanks_items": [
            "Repo: github.com/yyyyyyynw/IERG4220Project",
            "Live demo: http://localhost:5010/protocol",
            "Full script: docs/DEMO_SCRIPT_en.docx",
        ],
    },
}

t = T[LANG]


def slide_title(prs):
    slide = new_slide(prs)
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(1.5), Inches(0.09),
        Inches(2.3),
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = ACCENT
    accent.line.fill.background()
    textbox(slide, 1.25, 1.4, 7.0, 0.35, "IERG 4220 · 8-MINUTE DEMO",
            size=12, color=ACCENT, bold=True)
    textbox(slide, 1.22, 1.8, 10.8, 1.0, "Beyond TOTP", size=54, bold=True)
    textbox(slide, 1.25, 2.95, 10.6, 0.9, t["title_sub"], size=21,
            color=TEXT, line_spacing=1.15)
    textbox(slide, 1.25, 4.0, 10.4, 0.4, t["title_tag"], size=15,
            color=MUTED)
    textbox(slide, 1.25, 6.5, 8.0, 0.3, "AuthLab · 2026", size=11,
            color=MUTED)
    add_notes(slide, (
        "Short version: 8 minutes. Focus on the verifier and the recovery "
        "invariants; the full deck has the step-by-step screenshots."
        if LANG == "en" else
        "短版 8 分鐘。重點放在 verifier 與復原不變量；完整操作截圖在長版。"
    ))


def slide_methods(prs):
    slide = new_slide(prs)
    add_header(slide, "Threat models", t["methods_title"], t["methods_sub"])
    data = [t["methods_head"]] + t["methods_rows"]
    add_table(slide, 0.7, 1.95, 11.9, 3.1, data,
              [2.4, 2.7, 2.9, 3.9], font_size=12.5)
    textbox(slide, 0.75, 5.45, 11.8, 0.7, t["methods_note"], size=16,
            color=ACCENT, bold=True)
    add_footer(slide, 2)
    add_notes(slide, (
        "Three methods, three threat models. TOTP has no origin; passkeys and "
        "hardware keys do, but the RP must check it. Recovery differs too."
        if LANG == "en" else
        "三種方法、三個威脅模型。TOTP 沒有 origin；passkey 與硬體金鑰有，但 RP "
        "必須檢查。復原方式也不同。"
    ))


def slide_lab(prs):
    slide = new_slide(prs)
    add_header(slide, "Testbed", t["lab_title"], t["lab_sub"])
    positions = [(0.7, ACCENT), (4.95, ACCENT), (9.2, RED)]
    for (title, body), (x, color) in zip(t["lab_boxes"], positions):
        box(slide, x, 1.75, 3.4, 1.1, title, body, color=color)
    add_arrow(slide, 4.12, 2.3, 4.88, 2.3, color=ACCENT)
    add_arrow(slide, 8.42, 2.3, 9.15, 2.3, color=RED)
    add_bullets(slide, 0.75, 3.1, 11.8, 0.7, t["lab_bullets"], size=12,
                space_after=3)
    for index, (num, title, body) in enumerate(t["roadmap"]):
        col = index % 3
        row = index // 3
        x = 0.75 + col * 4.05
        y = 3.8 + row * 1.55
        shape = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y),
            Inches(3.75), Inches(1.35),
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = CARD
        shape.line.color.rgb = LINE
        shape.adjustments[0] = 0.08
        textbox(slide, x + 0.2, y + 0.13, 0.7, 0.35, num, size=18,
                bold=True, color=ACCENT)
        textbox(slide, x + 0.85, y + 0.14, 2.7, 0.3, title, size=14,
                bold=True)
        textbox(slide, x + 0.85, y + 0.55, 2.7, 0.7, body, size=10.5,
                color=MUTED, line_spacing=1.1)
    add_footer(slide, 3)
    add_notes(slide, (
        "The testbed plus the demo path. We will move fast: account, TOTP, "
        "dashboard, passkey, protocol inspector, recovery."
        if LANG == "en" else
        "Testbed 與 demo 路線。會快速走過：帳號、TOTP、dashboard、passkey、"
        "協定檢視、復原。"
    ))


def slide_enroll(prs):
    slide = new_slide(prs)
    add_header(slide, "Step 1–2", t["enroll_title"], t["enroll_sub"])
    add_picture(slide, SHOTS / "03_enroll_totp.png", 0.7, 1.8, 4.2, 3.4)
    add_picture(slide, SHOTS / "04_recovery_codes.png", 5.2, 2.0, 7.45, 3.0)
    add_bullets(slide, 0.75, 5.55, 11.8, 1.2, t["enroll_bullets"], size=13,
                space_after=5)
    add_footer(slide, 4)
    add_notes(slide, (
        "Registration creates the scrypt password, the TOTP secret, and ten "
        "one-time recovery codes. The codes are shown once and stored as hashes."
        if LANG == "en" else
        "註冊同時建立 scrypt 密碼、TOTP secret 與 10 組一次性復原碼；復原碼只"
        "顯示一次，資料庫只存雜湊。"
    ))


def slide_login(prs):
    slide = new_slide(prs)
    add_header(slide, "Step 3–4", t["login_title"], t["login_sub"])
    add_picture(slide, SHOTS / "05_webauthn_card.png", 0.7, 1.8, 4.4, 3.7)
    totp = crop("10_totp_login.png", (0, 90, 1440, 560))
    add_picture(slide, totp, 5.3, 2.0, 7.3, 3.3)
    add_bullets(slide, 0.75, 5.65, 11.8, 1.0, t["login_bullets"], size=13,
                space_after=4)
    add_footer(slide, 5)
    add_notes(slide, (
        "The passkey is a platform credential with resident key and UV; BE/BS "
        "are recorded. TOTP has a ±1 window and a server-side last_step, so it "
        "stops replay but not a real-time relay."
        if LANG == "en" else
        "Passkey 是 platform credential，resident key + UV，BE/BS 會被記錄。"
        "TOTP 有 ±1 時間窗與 server-side last_step，防重放但不防即時 relay。"
    ))


def slide_dashboard(prs):
    image = crop("11_dashboard_passkey.png", (0, 0, 1440, 800))
    slide = new_slide(prs)
    add_header(slide, "Step 5", t["dash_title"], t["dash_sub"])
    add_picture(slide, image, 0.9, 1.7, 11.5, 5.1)
    add_footer(slide, 6)
    add_notes(slide, (
        "The dashboard reads SQLite: credential, recovery left, sessions, and "
        "audit log. This is the ground truth the harness uses."
        if LANG == "en" else
        "Dashboard 直接讀 SQLite：憑證、剩餘復原碼、session、稽核紀錄。這也"
        "是 harness 使用的 ground truth。"
    ))


def slide_decoded(prs):
    slide = new_slide(prs)
    add_header(slide, "Step 6", t["decoded_title"], t["decoded_sub"])
    add_picture(slide, SHOTS / "08_protocol_decoded_register.png",
                1.3, 1.7, 10.7, 3.3)
    add_bullets(slide, 1.0, 5.35, 11.3, 1.3, t["decoded_bullets"], size=12.5,
                space_after=3)
    add_footer(slide, 7)
    add_notes(slide, (
        "This page decodes the real clientDataJSON and authenticatorData. Point "
        "at rpIdHash, the flags, and the origin."
        if LANG == "en" else
        "這頁解碼真實的 clientDataJSON 與 authenticatorData。指 rpIdHash、"
        "flags、origin。"
    ))


def slide_checks(prs):
    slide = new_slide(prs)
    add_header(slide, "Step 6", t["checks_title"], t["checks_sub"])
    add_picture(slide, SHOTS / "09_protocol_checks_register.png",
                1.75, 1.65, 9.8, 5.25)
    add_footer(slide, 8)
    add_notes(slide, (
        "Eleven checks. The key observation for the live experiment: the only "
        "row that changes between P3 and P4 is origin."
        if LANG == "en" else
        "11 項檢查。現場實驗的重點：P3 與 P4 唯一改變的那一列就是 origin。"
    ))


def slide_recovery(prs):
    slide = new_slide(prs)
    add_header(slide, "Step 8", t["recovery_title"], t["recovery_sub"])
    request = crop("14_recovery_request.png", (0, 0, 1120, 498))
    done = crop("16_reset_done.png", (0, 80, 1440, 700))
    add_picture(slide, request, 0.7, 1.8, 5.9, 3.2)
    add_picture(slide, done, 6.75, 1.8, 5.9, 3.2)
    add_bullets(slide, 0.75, 5.45, 11.8, 1.1, t["recovery_bullets"], size=12.5,
                space_after=4)
    add_footer(slide, 9)
    add_notes(slide, (
        "The token is hashed at rest, expires in 15 minutes, and is consumed "
        "atomically. A reset revokes sessions, deletes old codes, and rotates "
        "TOTP."
        if LANG == "en" else
        "Token 只存雜湊、15 分鐘過期、原子性消費。重設會撤銷 session、刪除舊"
        "復原碼、輪替 TOTP。"
    ))


def slide_results(prs):
    slide = new_slide(prs)
    add_header(slide, "Results", t["results_title"], t["results_sub"])
    add_bullets(slide, 0.75, 1.95, 4.0, 4.6, t["results_bullets"], size=12.5,
                space_after=10)
    add_picture(slide, FIGURES / "phishing.png", 5.0, 1.7, 7.4, 5.0)
    add_footer(slide, 10)
    add_notes(slide, (
        "P4 and P7 are not cryptographic breaks; the verifier trusted the "
        "client origin. R6 shows a counter is only a rollback detector."
        if LANG == "en" else
        "P4/P7 不是密碼學被破解，是 verifier 相信 client origin。R6 顯示 counter "
        "只能抓 rollback。"
    ))


def slide_live(prs):
    slide = new_slide(prs)
    add_header(slide, "Live experiment", t["live_title"], t["live_sub"])
    add_picture(slide, TERMINAL, 0.95, 1.7, 11.4, 4.0)
    add_bullets(slide, 1.0, 5.85, 11.3, 0.9, t["live_bullets"], size=13,
                space_after=4)
    add_footer(slide, 11)
    add_notes(slide, (
        "Run demo_p3p4.py if there is time. Same credential, strict vs "
        "permissive; rpIdHash passes both, only origin changes."
        if LANG == "en" else
        "有時間就跑 demo_p3p4.py。同一個 credential，strict vs permissive；"
        "rpIdHash 兩邊都過，只有 origin 改變。"
    ))


def slide_deploy(prs):
    slide = new_slide(prs)
    add_header(slide, "Deployment", t["deploy_title"], t["deploy_sub"])
    for x, title, body in (
        (0.7, "GitHub", "repo: IERG4220Project"),
        (4.65, "Render", "Docker image\none writer"),
        (8.85, "HTTPS URL", "https://<service>.onrender.com"),
    ):
        box(slide, x, 1.75, 3.35, 0.95, title, body)
    add_arrow(slide, 4.02, 2.22, 4.6, 2.22, color=ACCENT)
    add_arrow(slide, 8.18, 2.22, 8.8, 2.22, color=ACCENT)
    add_bullets(slide, 0.75, 3.0, 7.3, 2.7, t["deploy_bullets"], size=12,
                space_after=8)
    add_bullets(slide, 8.45, 3.0, 4.0, 2.7, t["conclusions"], size=12,
                space_after=10)
    textbox(slide, 0.75, 5.95, 11.8, 0.6, t["final"], size=22, bold=True,
            color=ACCENT)
    add_footer(slide, 12)
    add_notes(slide, (
        "The repo has the Dockerfile, Render blueprint, and /healthz. The "
        "closing line: phishing resistance is a system property."
        if LANG == "en" else
        "Repo 有 Dockerfile、Render blueprint、/healthz。收尾：抗釣魚是系統"
        "屬性。"
    ))


def slide_thanks(prs):
    slide = new_slide(prs)
    add_header(slide, "Q & A", "Thank you", None)
    textbox(slide, 0.75, 1.9, 11.8, 0.8, t["thanks"], size=34, bold=True)
    add_bullets(slide, 0.8, 3.2, 11.5, 2.2, t["thanks_items"], size=15,
                space_after=10)
    add_footer(slide, 13)
    add_notes(slide, (
        "One or two questions, then hand back. The full script has the backup "
        "answers." if LANG == "en" else
        "留一兩個問題就好。完整講稿有備用答案。"
    ))


def build() -> None:
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)

    slide_title(prs)
    slide_methods(prs)
    slide_lab(prs)
    slide_enroll(prs)
    slide_login(prs)
    slide_dashboard(prs)
    slide_decoded(prs)
    slide_checks(prs)
    slide_recovery(prs)
    slide_results(prs)
    slide_live(prs)
    slide_deploy(prs)
    slide_thanks(prs)

    prs.save(OUT)
    print(f"wrote {OUT} ({len(prs.slides)} slides, {LANG})")


if __name__ == "__main__":
    build()
