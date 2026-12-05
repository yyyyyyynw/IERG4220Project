"""Build the full Chinese AuthLab demo deck (PPTX).

    .\\.venv\\Scripts\\python.exe demo\\tools\\build_deck.py

Assets are read from demo/screenshots/zh/, demo/assets/terminal_p3p4.png and
figures/. The deck is written to demo/decks/full-zh.pptx.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
DEMO = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
SHOTS = DEMO / "screenshots" / "zh"
CROPS = SHOTS / "crops"
FIGURES = ROOT / "figures"
OUT = DEMO / "decks" / "full-zh.pptx"
TERMINAL = DEMO / "assets" / "terminal_p3p4.png"

FONT = "Microsoft JhengHei"
MONO = "Consolas"

BG = RGBColor(0x0B, 0x12, 0x20)
CARD = RGBColor(0x11, 0x1C, 0x33)
CARD2 = RGBColor(0x0E, 0x16, 0x29)
LINE = RGBColor(0x2A, 0x3A, 0x57)
TEXT = RGBColor(0xE8, 0xEE, 0xF9)
MUTED = RGBColor(0x9F, 0xB0, 0xC9)
ACCENT = RGBColor(0x6E, 0xE7, 0xB7)
RED = RGBColor(0xF8, 0x71, 0x71)
YELLOW = RGBColor(0xFC, 0xD3, 0x4B)

SW, SH = 13.333, 7.5


def set_run(run, size=14, bold=False, color=TEXT, font=FONT) -> None:
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font
    rpr = run._r.get_or_add_rPr()
    ea = rpr.find(qn("a:ea"))
    if ea is None:
        ea = rpr.makeelement(qn("a:ea"), {})
        rpr.append(ea)
    ea.set("typeface", font)


def new_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG
    return slide


def textbox(slide, x, y, w, h, text="", size=14, color=TEXT, bold=False,
            font=FONT, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
            line_spacing=1.1):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    tf.clear()
    paragraphs = text.split("\n")
    for i, line in enumerate(paragraphs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        run = p.add_run()
        run.text = line
        set_run(run, size=size, bold=bold, color=color, font=font)
    return box


def add_header(slide, eyebrow, title, subtitle=None):
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(0.42), Inches(0.08),
        Inches(0.28),
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()

    textbox(slide, 0.78, 0.38, 10.5, 0.3, eyebrow.upper(), size=10.5,
            color=ACCENT, bold=True)
    textbox(slide, 0.72, 0.68, 11.9, 0.75, title, size=29, bold=True)
    if subtitle:
        textbox(slide, 0.74, 1.36, 11.9, 0.45, subtitle, size=14.5,
                color=MUTED)


def add_footer(slide, number: int):
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.62), Inches(7.08), Inches(12.1),
        Inches(0.012),
    )
    line.fill.solid()
    line.fill.fore_color.rgb = LINE
    line.line.fill.background()
    textbox(slide, 0.62, 7.15, 6.0, 0.24,
            "AuthLab · Beyond TOTP", size=9, color=MUTED)
    textbox(slide, 11.9, 7.15, 0.8, 0.24, f"{number:02d}", size=9,
            color=MUTED, align=PP_ALIGN.RIGHT)


def add_notes(slide, text: str):
    slide.notes_slide.notes_text_frame.text = text


def add_bullets(slide, x, y, w, h, items, size=15, color=TEXT,
                line_spacing=1.12, space_after=10):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.clear()
    for i, item in enumerate(items):
        level = 0
        if isinstance(item, tuple):
            level, item = item
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.level = level
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        marker = "▸  " if level == 0 else "–  "
        r1 = p.add_run()
        r1.text = marker
        set_run(r1, size=size, bold=level == 0,
                color=ACCENT if level == 0 else MUTED)
        r2 = p.add_run()
        r2.text = item
        set_run(r2, size=size, color=color if level == 0 else MUTED)
    return box


def crop(name: str, box: tuple[int, int, int, int]) -> Path:
    CROPS.mkdir(parents=True, exist_ok=True)
    src = SHOTS / name
    dst = CROPS / name
    image = Image.open(src)
    image.crop(box).save(dst)
    return dst


def fit_size(path: Path, max_w: float, max_h: float) -> tuple[float, float]:
    with Image.open(path) as image:
        iw, ih = image.size
    scale = min(max_w / iw, max_h / ih)
    return iw * scale, ih * scale


def add_picture(slide, path: Path, x, y, w, h, border=True):
    pw, ph = fit_size(path, w, h)
    px = x + (w - pw) / 2
    py = y + (h - ph) / 2
    if border:
        frame = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(px - 0.06), Inches(py - 0.06),
            Inches(pw + 0.12), Inches(ph + 0.12),
        )
        frame.fill.solid()
        frame.fill.fore_color.rgb = CARD
        frame.line.color.rgb = LINE
        frame.line.width = Pt(0.75)
    picture = slide.shapes.add_picture(
        str(path), Inches(px), Inches(py), Inches(pw), Inches(ph)
    )
    return picture, (px, py, pw, ph)


def add_caption(slide, x, y, w, text, color=MUTED, size=11):
    textbox(slide, x, y, w, 0.3, text, size=size, color=color,
            align=PP_ALIGN.CENTER)


def add_table(slide, x, y, w, h, data, widths, font_size=12,
              header_bg=RGBColor(0x18, 0x2A, 0x45)):
    rows, cols = len(data), len(data[0])
    shape = slide.shapes.add_table(
        rows, cols, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    table = shape.table
    for i, width in enumerate(widths):
        table.columns[i].width = Inches(width)
    for r, row in enumerate(data):
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = header_bg
            else:
                cell.fill.fore_color.rgb = CARD if r % 2 else CARD2
            cell.margin_left = Inches(0.1)
            cell.margin_right = Inches(0.1)
            cell.margin_top = Inches(0.06)
            cell.margin_bottom = Inches(0.06)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            tf.clear()
            p = tf.paragraphs[0]
            run = p.add_run()
            run.text = value
            set_run(run, size=font_size, bold=(r == 0),
                    color=ACCENT if r == 0 else TEXT)
    return table


def add_arrow(slide, x1, y1, x2, y2, color=MUTED, width=1.5):
    connector = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2)
    )
    connector.line.color.rgb = color
    connector.line.width = Pt(width)
    ln = connector.line._get_or_add_ln()
    tail = ln.makeelement(qn("a:tailEnd"), {"type": "triangle"})
    ln.append(tail)


def box(slide, x, y, w, h, title, subtitle="", color=ACCENT):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = CARD
    shape.line.color.rgb = LINE
    shape.line.width = Pt(1)
    shape.adjustments[0] = 0.08
    textbox(slide, x + 0.18, y + 0.16, w - 0.36, 0.35, title, size=15,
            bold=True, color=color)
    if subtitle:
        textbox(slide, x + 0.18, y + 0.58, w - 0.36, h - 0.7, subtitle,
                size=11.5, color=MUTED)
    return shape


def standard_slide(prs, n, eyebrow, title, subtitle, image, bullets, notes,
                   image_w=7.5, image_h=5.05, size=14.5):
    slide = new_slide(prs)
    add_header(slide, eyebrow, title, subtitle)
    add_bullets(slide, 0.72, 1.95, 3.95, 4.9, bullets, size=size,
                space_after=12)
    add_picture(slide, image, 5.0, 1.7, image_w, image_h)
    add_footer(slide, n)
    add_notes(slide, notes)
    return slide


def full_image_slide(prs, n, eyebrow, title, subtitle, image, notes,
                     max_w=9.2, max_h=5.15, below=None):
    slide = new_slide(prs)
    add_header(slide, eyebrow, title, subtitle)
    _, (px, py, pw, ph) = add_picture(
        slide, image, (SW - max_w) / 2, 1.68, max_w, max_h
    )
    if below:
        add_bullets(slide, 1.0, py + ph + 0.2, 11.3, 0.85, below, size=12,
                    space_after=4)
    add_footer(slide, n)
    add_notes(slide, notes)
    return slide


# ---------------------------------------------------------------------------
# Individual slides
# ---------------------------------------------------------------------------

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
        "用 AuthLab 把協定檢查變成可操作的 demo",
        size=15, color=MUTED,
    )
    textbox(slide, 1.25, 6.5, 8.0, 0.3, "AuthLab · 2026", size=11,
            color=MUTED)
    add_notes(slide, (
        "開場 30 秒：\n"
        "「今天不是產品發表，而是一個可操作的協定實驗室。我會比較密碼+TOTP、"
        "同步 passkey、硬體 FIDO2，並把每一次 WebAuthn 驗證的檢查結果直接顯示"
        "在畫面上。最後會 demo 一個 strict 與 permissive verifier 的差別，以及"
        "部署方式。」"
    ))


def slide_problem(prs):
    image = crop("01_index.png", (0, 100, 1440, 830))
    standard_slide(
        prs, 2, "The problem", "登入只是帳號的一部分",
        "三個問題：即時釣魚、重放、裝置遺失後的復原",
        image,
        [
            "TOTP 是 bearer secret：即時 relay 就能用",
            "Passkey / 硬體金鑰把 bearer secret 拿掉",
            "但抗釣魚取決於 RP 有沒有檢查 origin",
            "復原碼、Email reset、備份金鑰也是認證面",
        ],
        "30 秒。強調「為什麼看復原」：帳號被接管常見的路徑不是密碼被破解，"
        "而是復原流程。三個研究問題對應後面的 P/R/S 實驗。",
    )


def slide_methods(prs):
    slide = new_slide(prs)
    add_header(slide, "Threat models", "三種方法，三個威脅模型",
               "Credential 不同，origin binding 不同，復原方式也不同")
    data = [
        ["方法", "Credential", "Origin binding", "Recovery", "Phishing"],
        ["Password + TOTP", "Shared secret + 6-digit code", "None",
         "Email / recovery codes", "Real-time relay works"],
        ["Synced passkey", "WebAuthn, backup eligible",
         "Signed clientDataJSON.origin", "Sync / second device",
         "Strong iff RP checks origin"],
        ["Hardware FIDO2", "Non-exportable roaming key",
         "Signed clientDataJSON.origin", "Second key / codes",
         "Strong iff RP checks origin"],
    ]
    add_table(slide, 0.65, 1.95, 12.0, 3.4, data,
              [2.1, 3.2, 2.8, 2.3, 2.4], font_size=12.5)
    textbox(
        slide, 0.7, 5.7, 11.9, 0.8,
        "核心：TOTP 根本沒有 origin 的位置；WebAuthn 有，但 verifier 必須真的比對。",
        size=16, color=ACCENT, bold=True,
    )
    add_footer(slide, 3)
    add_notes(slide, (
        "40 秒。逐列講：TOTP 的 code 是 bearer token；passkey 的 origin 在簽章裡，"
        "但 RP 要檢查；硬體金鑰也一樣。復原欄位先埋伏筆：每一種方法都有復原路徑，"
        "而復原路徑通常比登入弱。"
    ))


def slide_architecture(prs):
    slide = new_slide(prs)
    add_header(slide, "Testbed", "AuthLab：可控制、可觀察的 RP",
               "真實 WebAuthn ceremony，加上可重現的實驗控制")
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
        "兩個 loopback server：真 RP 與惡意 reverse proxy",
        "CDP 虛擬認證器：不需要實體金鑰，但 ceremony 是真的",
        "每次 trial 用新的 DB / browser context / authenticator",
        "Lab endpoints 由 random token 保護，正常模式關閉",
    ], size=13.5, space_after=8)
    add_footer(slide, 4)
    add_notes(slide, (
        "45 秒。左邊是瀏覽器與虛擬認證器，中間是我們寫的 RP，右邊是故意做壞的"
        "反向代理。重點：不是 mock，瀏覽器真的產生 clientDataJSON 與簽章；"
        "我們只是把認證器換成 CDP 控制的版本，讓實驗可重現。"
    ))


def slide_roadmap(prs):
    slide = new_slide(prs)
    add_header(slide, "Demo flow", "今天的 demo 路線圖",
               "每一步都對應一個安全性質，而不是只展示 UI")
    cards = [
        ("01", "建立帳號", "scrypt + TOTP secret\n+ 10 recovery codes"),
        ("02", "TOTP 登入", "±1 window + server-side\nreplay state"),
        ("03", "Dashboard", "credentials / recovery\nsessions / audit"),
        ("04", "Passkey", "origin + UV + BE/BS\ncounter policy"),
        ("05", "協定檢視", "decoded clientData\n+ verifier checks"),
        ("06", "復原", "token single-use\nrevoke + rotate"),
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
        textbox(slide, x + 0.95, y + 0.2, 2.6, 0.4, title, size=16,
                bold=True)
        textbox(slide, x + 0.95, y + 0.72, 2.6, 1.0, body, size=11.5,
                color=MUTED, line_spacing=1.15)
    textbox(slide, 0.75, 6.6, 11.8, 0.3,
            "最後：實驗結果、strict vs permissive、部署。",
            size=13, color=MUTED)
    add_footer(slide, 5)
    add_notes(slide, (
        "30 秒。先給聽眾地圖：前 5 分鐘操作網站，中間看協定檢視，"
        "後半段讲實驗與部署。如果時間不夠，可以跳過 recovery 的實作細節，"
        "但 passkey 與 protocol inspector 一定要看。"
    ))


def slide_register(prs):
    image = crop("02_register.png", (0, 70, 1440, 780))
    standard_slide(
        prs, 6, "Step 1", "建立帳號：密碼 + TOTP + 復原碼",
        "註冊就同時建立三種復原材料",
        image,
        [
            "密碼 ≥ 10 字元，scrypt N=2^14",
            "20-byte TOTP secret（base32）",
            "10 組一次性復原碼",
            "DB 只存 scrypt 雜湊，不存明文",
        ],
        "60 秒。操作：首頁「建立測試帳號」→ demo01 / DemoPass!2026 → 建立帳號。"
        "講密碼政策與 scrypt；強調註冊不是只建立 password，而是同時建立 TOTP 與"
        "復原碼。若 username 已存在，改用 demo01b。",
    )


def slide_enroll(prs):
    slide = new_slide(prs)
    add_header(slide, "Step 2", "TOTP 密鑰與一次性復原碼",
               "Secret 只顯示在 enroll 頁；復原碼只顯示一次")
    qr = SHOTS / "03_enroll_totp.png"
    codes = SHOTS / "04_recovery_codes.png"
    add_picture(slide, qr, 0.7, 1.85, 4.2, 3.55)
    add_picture(slide, codes, 5.2, 2.05, 7.45, 3.2)
    add_caption(slide, 0.7, 5.45, 4.2, "TOTP secret + QR")
    add_caption(slide, 5.2, 5.45, 7.45, "10 組一次性復原碼")
    add_bullets(slide, 0.75, 5.85, 11.8, 1.0, [
        "TOTP secret：20 bytes；驗證器 app 或 totp_at() 產生 6 位碼",
        "復原碼：40 bits each，scrypt 雜湊；用一次就失效",
    ], size=12.5, space_after=5)
    add_footer(slide, 7)
    add_notes(slide, (
        "50 秒。指著 QR：這是 TOTP secret，手機掃進去或稍用指令產生碼。"
        "指著復原碼：只顯示一次，資料庫只存雜湊。這裡可以先埋伏筆："
        "「等一下的 recovery demo 會看到這些碼被刪除、TOTP 被輪替。」"
    ))


def slide_passkey_enroll(prs):
    image = SHOTS / "05_webauthn_card.png"
    standard_slide(
        prs, 8, "Step 3", "新增 passkey：platform credential",
        "Resident key + user verification，BE/BS 會被記錄",
        image,
        [
            "Windows Hello 或 CDP 虛擬認證器",
            "resident key + UV required",
            "registration 驗證 challenge / origin / rpIdHash",
            "BE=0 表示這顆是 device-bound platform key",
        ],
        "45 秒。操作：按「新增同步通行金鑰」→ Windows Hello，或先用 DevTools "
        "WebAuthn 面板加一個 internal authenticator。等頁面自動重整，表格出現"
        "一列。指著 BE/BS：這一顆是 BE=0、BS=0，所以標籤是 device-bound；"
        "如果是同步 passkey，BE/BS 會是 1。",
        image_w=6.6, image_h=4.9,
    )


def slide_totp_login(prs):
    image = crop("10_totp_login.png", (0, 90, 1440, 560))
    standard_slide(
        prs, 9, "Step 4", "用 TOTP 登入：防重放，不防釣魚",
        "6 位碼有時間窗，也有伺服器端 last_step",
        image,
        [
            "Password step → pending session",
            "TOTP 接受 ±1 個 30 秒 step",
            "同一組碼不能重複使用（last_step）",
            "但即時 relay 仍然成功：P1 5/5",
        ],
        "50 秒。操作：登出 → 登入 → 密碼 → 繼續輸入 TOTP → 貼上碼。"
        "指著畫面：這裡是 6 位碼。講 replay 與 phishing 的差別：伺服器記住"
        "last_step，所以第二次用同一組碼會被擋；但 attacker 第一次即時轉送"
        "還是會成功。P1 與 P1b 就是這個差別。",
    )


def slide_dashboard(prs):
    image = crop("11_dashboard_passkey.png", (0, 0, 1440, 800))
    slide = new_slide(prs)
    add_header(slide, "Step 5", "Dashboard：直接讀 SQLite 的 ground truth",
               "憑證、復原碼、session、稽核紀錄都在同一頁")
    add_picture(slide, image, 0.85, 1.65, 11.6, 5.2)
    add_footer(slide, 10)
    add_notes(slide, (
        "40 秒。指四個區塊：WebAuthn 憑證（剛才的 passkey、BE/BS、counter）、"
        "帳號復原（剩 10 組）、最近的 session（註冊 / TOTP / passkey 的狀態）、"
        "稽核紀錄（每個事件與 detail）。強調：這不是前端假資料，實驗 harness"
        "也是讀同一份狀態。"
    ))


def slide_protocol_decoded(prs):
    image = SHOTS / "08_protocol_decoded_register.png"
    full_image_slide(
        prs, 11, "Step 6", "協定檢視：瀏覽器到底送了什麼",
        "clientDataJSON + authenticatorData，不是示意圖",
        image,
        "45 秒。操作：點上方「協定檢視」。左邊是 clientDataJSON：type = "
        "webauthn.create、challenge、origin。右邊是 authenticatorData："
        "rpIdHash = SHA-256(\"localhost\")、UP/UV flags、signCount、AAGUID。"
        "這些都是瀏覽器剛剛送出的真實 bytes 解出來的。",
        max_w=10.8, max_h=3.35,
        below=[
            "clientDataJSON：type / challenge / origin",
            "authenticatorData：rpIdHash / UP / UV / BE / BS / signCount",
            "rpIdHash 必須等於 SHA-256(RP ID)",
        ],
    )


def slide_protocol_checks(prs):
    image = SHOTS / "09_protocol_checks_register.png"
    full_image_slide(
        prs, 12, "Step 6", "驗證器判定表：11 項檢查",
        "註冊 ceremony：challenge、origin、rpIdHash、UP/UV、簽章、帳號綁定",
        image,
        "60 秒。逐列指：Flow/challenge 一次性、clientData type、challenge、"
        "origin allowlist、rpIdHash、UP、UV、signature、account binding、"
        "counter（registration 不適用）、credential 是新的。這一頁把「RP 有"
        "沒有正確驗證」變成可指著的 PASS/FAIL，而不是一句口號。",
        max_w=9.25, max_h=5.3,
    )


def slide_protocol_auth(prs):
    image = SHOTS / "13_protocol_checks_auth.png"
    full_image_slide(
        prs, 13, "Step 7", "Passkey 登入：counter 與 session",
        "同一個 credential；counter 1 → 2，UP/UV 都通過",
        image,
        "50 秒。操作：登出 → 登入 → 同步通行金鑰 → 用 passkey 登入 → 回到"
        "協定檢視。這次 purpose=authenticate，counter 那一列顯示 stored=1 → "
        "new=2 (monotonic)。再指帳號綁定：userHandle 必須對應同一個帳號。",
        max_w=9.25, max_h=5.3,
    )


def slide_recovery_request(prs):
    image = SHOTS / "14_recovery_request.png"
    standard_slide(
        prs, 14, "Step 8", "復原：Email reset token",
        "回應不洩漏帳號是否存在；token 只存雜湊",
        image,
        [
            "demo02 請求重設",
            "token 256-bit；DB 只存 SHA-256",
            "15 分鐘過期、一次性",
            "回應統一：If that account exists…",
        ],
        "45 秒。操作：控制台「開啟復原」→ 輸入 demo02 → 寄送重設連結。"
        "畫面會顯示 demo email link（只在 local demo 開啟）。指著 token："
        "32 random bytes，DB 只存 SHA-256，15 分鐘過期，原子性消費。",
    )


def slide_recovery_done(prs):
    slide = new_slide(prs)
    add_header(slide, "Step 8", "復原完成後：撤銷、刪除、輪替",
               "復原不是單一動作，是一組不變量")
    form = crop("15_reset_form.png", (0, 80, 1440, 600))
    done = crop("16_reset_done.png", (0, 80, 1440, 700))
    add_picture(slide, form, 0.7, 1.75, 5.9, 3.3)
    add_picture(slide, done, 6.75, 1.75, 5.9, 3.3)
    add_caption(slide, 0.7, 5.15, 5.9, "重設表單")
    add_caption(slide, 6.75, 5.15, 5.9, "新的 TOTP secret")
    add_bullets(slide, 0.75, 5.55, 11.8, 1.3, [
        "原子性消費 token：UPDATE … WHERE used_at IS NULL",
        "撤銷所有舊 session、刪除舊復原碼、輪替 TOTP secret",
    ], size=13, space_after=5)
    add_footer(slide, 15)
    add_notes(slide, (
        "45 秒。左邊是重設表單，右邊是完成頁。重設成功後：所有舊 session "
        "revoked、舊 recovery codes 刪除、TOTP secret 輪替、新的 QR 顯示。"
        "這就是「復原流程本身也是認證面」的具体實作。"
    ))


def slide_phishing(prs):
    image = FIGURES / "phishing.png"
    standard_slide(
        prs, 16, "Results", "釣魚：同一把 credential，換 verifier 就失守",
        "P1–P7：三種方法 × 三種 verifier policy",
        image,
        [
            "P1 TOTP relay：5/5 takeover",
            "P2/P3 passkey：0/3、0/5",
            "P4 permissive：5/5",
            "P5/P6 hardware：0/3、0/5；P7：5/5",
        ],
        "50 秒。這是整份報告最重要的一張圖。注意 P4/P7 不是密碼學被破解，"
        "是 RP 沒有檢查 origin。P1 是 TOTP 的即時 relay，跟重放要分開講。",
    )


def slide_replay(prs):
    image = FIGURES / "replay_recovery.png"
    standard_slide(
        prs, 17, "Results", "重放、counter、復原",
        "Counter 只抓落後的 clone；復原碼與 token 必須一次性",
        image,
        [
            "R5 lagging clone：3/3 blocked",
            "R6 forged-high clone：3/3 accepted",
            "R7 synced non-monotonic：accepted",
            "S1 restore 5/5；S2/S3 lockout 3/3",
            "S6/S7 3/3 不變量成立",
        ],
        "55 秒。R5/R6 要一起講：counter 是 rollback detector，不是 clone "
        "detector。S1 是同步 passkey 的優點；S2/S3 是沒有備份的硬體金鑰會鎖死。"
        "S6/S7 顯示一次性與撤銷有做出來。",
    )


def slide_live(prs):
    image = TERMINAL
    slide = new_slide(prs)
    add_header(slide, "Live experiment", "同一個 credential，strict vs permissive",
               "P3 與 P4 只差 RP 是否相信 clientDataJSON.origin")
    add_picture(slide, image, 0.95, 1.7, 11.4, 4.0)
    add_bullets(slide, 1.0, 5.85, 11.3, 1.0, [
        "P3 strict：0/5；P4 permissive：5/5",
        "rpIdHash 兩邊都通過；唯一差別是 origin 那一列",
    ], size=13, space_after=5)
    add_footer(slide, 18)
    add_notes(slide, (
        "60 秒。先停掉 run.py，執行 demo_p3p4.py。輸出會直接印出 P3/P4 的"
        "attack success 與最後一次 origin 判定。強調 rpIdHash 兩邊都 PASS："
        "瀏覽器允許子網域使用 RP ID，簽章也有效；strict 與 permissive 的差別"
        "只在 origin allowlist。若現場失敗，直接指這張截圖。"
    ))


def slide_usability(prs):
    image = FIGURES / "latency.png"
    standard_slide(
        prs, 19, "Usability", "登入快，但復原才是成本",
        "Measured ceremony latency vs KLM analytic model",
        image,
        [
            "Measured：158 / 103 / 100 ms",
            "KLM：13.5 / 3.5 / 4.0 s",
            "Recovery code：94 ms / 9.2 s KLM",
            "Email reset：18.2 s + delivery (KLM)",
            "Hardware loss = support incident, not 10 seconds",
        ],
        "45 秒。左邊的 measured latency 只量 ceremony，不包含人的思考；"
        "KLM 是分析模型，不是真人資料。硬體金鑰遺失的成本不是登入時間，"
        "而是復原與支援流程。",
    )


def slide_deployment(prs):
    slide = new_slide(prs)
    add_header(slide, "Deployment", "把 lab 變成一個可以開的 URL",
               "Docker + Render blueprint + /healthz；HTTPS 與 RP ID 必須對齊")
    box(slide, 0.7, 1.95, 3.3, 1.15, "GitHub", "repo: IERG4220Project")
    box(slide, 4.65, 1.95, 3.5, 1.15, "Render", "Docker image\none SQLite writer")
    box(slide, 8.85, 1.95, 3.65, 1.15, "HTTPS URL", "https://<service>.onrender.com")
    add_arrow(slide, 4.02, 2.52, 4.6, 2.52, color=ACCENT)
    add_arrow(slide, 8.18, 2.52, 8.8, 2.52, color=ACCENT)
    add_bullets(slide, 0.75, 3.55, 7.5, 2.7, [
        "Dockerfile + wsgi.py + gunicorn（1 worker / 8 threads）",
        "ProxyFix：X-Forwarded-Proto / Host → secure cookie + https URL",
        "環境變數：AUTHLAB_RP_ID、AUTHLAB_ORIGINS、AUTHLAB_SECRET_KEY",
        "免費 instance 重啟後 SQLite 會消失；要保留就掛 /data volume",
    ], size=13, space_after=8)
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
        "60 秒。這頁回答「可不可以給老師一個網址」。GitHub repo 已經有 "
        "render.yaml，Render New → Blueprint → Apply 就會建 Docker service。"
        "RP ID 和 origin 由 RENDER_EXTERNAL_HOSTNAME 推導；自訂網域要設 "
        "AUTHLAB_PUBLIC_HOST。公開實例記得 AUTHLAB_LAB=0、"
        "AUTHLAB_SHOW_RECOVERY_LINK=0。"
    ))


def slide_limits(prs):
    slide = new_slide(prs)
    add_header(slide, "Conclusion", "限制與結論",
               "控制實驗，不是大規模田野研究")
    add_bullets(slide, 0.75, 1.9, 5.7, 3.9, [
        "CDP 虛擬認證器，不是實體金鑰",
        "Loopback，不是 WAN；沒有真實 email",
        "每情境 3–5 次，Wilson 區間很寬",
        "沒有真人受試者資料；KLM 是模型",
        "Permissive verifier 是 lab-only 漏洞",
    ], size=13.5, space_after=10)
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(6.55), Inches(1.95), Inches(0.02),
        Inches(3.7),
    )
    line.fill.solid()
    line.fill.fore_color.rgb = LINE
    line.line.fill.background()
    add_bullets(slide, 6.9, 1.9, 5.7, 3.9, [
        "TOTP：防重放 ≠ 防釣魚",
        "Passkey：安全與否取決於 verifier",
        "硬體金鑰：備份與復原才是弱點",
        "復原流程就是另一個登入系統",
    ], size=13.5, space_after=10)
    textbox(slide, 0.75, 5.95, 11.8, 0.6,
            "Phishing resistance is a system property.",
            size=24, bold=True, color=ACCENT)
    add_footer(slide, 21)
    add_notes(slide, (
        "50 秒。主動講限制，會讓 demo 更可信。結論三句：TOTP 防重放不防釣魚；"
        "passkey 的抗釣魚是 verifier 的屬性；復原流程是最弱環節。最後把 "
        "「system property」講清楚。"
    ))


def slide_thanks(prs):
    slide = new_slide(prs)
    add_header(slide, "Q & A", "Thank you", None)
    textbox(slide, 0.75, 1.9, 11.8, 0.8, "Questions?", size=40, bold=True)
    add_bullets(slide, 0.8, 3.1, 11.5, 2.4, [
        "Repo：github.com/yyyyyyynw/IERG4220Project",
        "Live demo：http://localhost:5010/protocol",
        "部署指南：docs/DEPLOYMENT.md",
        "技術 demo：docs/TECHNICAL_DEMO.md",
    ], size=16, space_after=12)
    textbox(slide, 0.75, 5.75, 11.8, 0.4,
            "Backup slides: concrete verifier · live P3/P4 · deployment",
            size=12, color=MUTED)
    add_footer(slide, 22)
    add_notes(slide, (
        "最後留 2–3 分鐘問答。備用回答：\n"
        "1) 為什麼沒有真人資料？→ survey/ 有 ready-to-run protocol，但沒有 "
        "ethics approval 與 recruitment，所以不把合成資料當真人資料。\n"
        "2) 為什麼只有 3–5 次？→ 這些是確定性協定情境，不是母體抽樣；"
        "Wilson 區間描述二項不確定性。\n"
        "3) 為什麼用虛擬認證器？→ 要可重現地模擬裝置遺失、備份、counter "
        "rollback；協定訊息是真的 WebAuthn。"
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
