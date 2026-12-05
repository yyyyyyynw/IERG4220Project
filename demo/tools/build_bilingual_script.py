"""Build the bilingual (Chinese/English) 8-minute demo script.

    .\\.venv\\Scripts\\python.exe demo\\tools\\build_bilingual_script.py

Outputs:
    docs/DEMO_SCRIPT_bilingual_8min.md
    docs/DEMO_SCRIPT_bilingual_8min.docx
"""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
MD_OUT = ROOT / "docs" / "DEMO_SCRIPT_bilingual_8min.md"
DOCX_OUT = ROOT / "docs" / "DEMO_SCRIPT_bilingual_8min.docx"

FONT = "Microsoft JhengHei"
ACCENT = RGBColor(0x0F, 0x76, 0x6E)
INK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x5B, 0x6B, 0x7C)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

SLIDES = [
    {
        "n": 1, "time": "0:00–0:15", "title": "Title / 標題",
        "action_zh": "停在標題頁。",
        "action_en": "Stay on the title slide.",
        "talk_zh": "這是 Beyond TOTP 的 8 分鐘短版。我們比較密碼 + TOTP、同步 passkey、硬體 FIDO2，重點是釣魚、重放與復原。",
        "talk_en": "This is the 8-minute version of Beyond TOTP. We compare password + TOTP, synced passkeys, and hardware FIDO2, focusing on phishing, replay, and recovery.",
        "note_zh": "不要開場太久，直接進三種方法。",
        "note_en": "Keep the opening short; move to the methods.",
    },
    {
        "n": 2, "time": "0:15–0:55", "title": "Three methods / 三種方法",
        "action_zh": "指表格的三列。",
        "action_en": "Point at the three rows.",
        "talk_zh": "TOTP 沒有 origin 的位置；passkey 與硬體金鑰的 origin 在簽章裡，但 RP 必須真的比對。復原方式也不同：email／復原碼、同步／第二台裝置、第二把金鑰。",
        "talk_en": "TOTP has nowhere to put an origin. Passkeys and hardware keys sign the origin, but the RP must actually compare it. Recovery differs too: email/codes, sync/second device, or a second key.",
        "note_zh": "這頁建立後面的對比：credential 不同，verifier 也不同。",
        "note_en": "This sets up the comparison: different credentials, different verifier responsibilities.",
    },
    {
        "n": 3, "time": "0:55–1:25", "title": "Testbed and roadmap / Testbed 與路線",
        "action_zh": "指三個方塊與六個步驟。",
        "action_en": "Point at the three boxes and the six steps.",
        "talk_zh": "AuthLab 用 Chrome 虛擬認證器跑真實 ceremony；RP 是 Flask + SQLite；右邊是惡意 proxy。今天只走六步：帳號、TOTP、dashboard、passkey、協定檢視、復原。",
        "talk_en": "AuthLab runs real ceremonies with Chrome virtual authenticators; the RP is Flask + SQLite; the right side is a hostile proxy. Today: account, TOTP, dashboard, passkey, protocol inspector, recovery.",
        "note_zh": "強調不是 mock：clientDataJSON 與簽章都是真的。",
        "note_en": "Emphasise it is not a mock: clientDataJSON and signatures are real.",
    },
    {
        "n": 4, "time": "1:25–2:10", "title": "Account and recovery material / 帳號與復原材料",
        "action_zh": "指 QR code 與 10 組復原碼。",
        "action_en": "Point at the QR code and the ten recovery codes.",
        "talk_zh": "註冊同時建立 scrypt 密碼、20-byte TOTP secret、10 組一次性復原碼。復原碼只顯示一次，DB 只存雜湊；這是後面 S6 的基礎。",
        "talk_en": "Registration creates the scrypt password, a 20-byte TOTP secret, and ten one-time recovery codes. Codes are shown once and stored as hashes; this is the basis for S6.",
        "note_zh": "帳號用 demo01 / DemoPass!2026。",
        "note_en": "Use demo01 / DemoPass!2026.",
    },
    {
        "n": 5, "time": "2:10–2:55", "title": "Passkey and TOTP login / Passkey 與 TOTP 登入",
        "action_zh": "指 passkey 卡與 TOTP 頁。",
        "action_en": "Point at the passkey card and the TOTP page.",
        "talk_zh": "Passkey 是 platform credential，resident key + UV，BE/BS 會被記錄。TOTP 有 ±1 時間窗與 last_step，所以防重放；但即時 relay 仍然成功，P1 是 5/5。",
        "talk_en": "The passkey is a platform credential with resident key and UV; BE/BS are recorded. TOTP has a ±1 window and last_step, so it stops replay; but a real-time relay still works, P1 is 5/5.",
        "note_zh": "區分 replay 與 phishing：這是兩個不同的問題。",
        "note_en": "Distinguish replay from phishing: they are different problems.",
    },
    {
        "n": 6, "time": "2:55–3:25", "title": "Dashboard / 控制台",
        "action_zh": "指 dashboard 的四個區塊。",
        "action_en": "Point at the four dashboard sections.",
        "talk_zh": "Dashboard 直接讀 SQLite：憑證、剩餘復原碼、session、稽核紀錄。這是 ground truth，harness 也讀同一份狀態。",
        "talk_en": "The dashboard reads SQLite: credential, recovery left, sessions, audit log. This is ground truth; the harness reads the same state.",
        "note_zh": "不要逐列唸，指四個區塊就好。",
        "note_en": "Do not read every row; point at the four sections.",
    },
    {
        "n": 7, "time": "3:25–4:05", "title": "Protocol inspector: decoded messages / 協定檢視",
        "action_zh": "點 Protocol，指 clientDataJSON 與 authenticatorData。",
        "action_en": "Open Protocol; point at clientDataJSON and authenticatorData.",
        "talk_zh": "這頁解碼真實 bytes。clientDataJSON 有 type、challenge、origin；authenticatorData 有 rpIdHash、UP/UV、signCount。rpIdHash 必須等於 SHA-256(RP ID)。",
        "talk_en": "This page decodes the real bytes. clientDataJSON has type, challenge, origin; authenticatorData has rpIdHash, UP/UV, signCount. rpIdHash must equal SHA-256(RP ID).",
        "note_zh": "這是「具體協定」的核心，不是示意圖。",
        "note_en": "This is the concrete protocol core, not a diagram.",
    },
    {
        "n": 8, "time": "4:05–4:55", "title": "Verifier decision table / 驗證器判定表",
        "action_zh": "指判定表的每一列。",
        "action_en": "Point at each row of the decision table.",
        "talk_zh": "11 項檢查：flow 一次性、type、challenge、origin、rpIdHash、UP、UV、簽章、帳號綁定、counter、credential 新舊。P3/P4 的差別就是 origin 這一列。",
        "talk_en": "Eleven checks: flow single-use, type, challenge, origin, rpIdHash, UP, UV, signature, account binding, counter, credential freshness. The P3/P4 difference is the origin row.",
        "note_zh": "時間不夠就只指 origin、rpIdHash、UP/UV。",
        "note_en": "If short on time, point only at origin, rpIdHash, and UP/UV.",
    },
    {
        "n": 9, "time": "4:55–5:35", "title": "Recovery invariants / 復原不變量",
        "action_zh": "指 recovery 與 reset done。",
        "action_en": "Point at recovery and the reset-done page.",
        "talk_zh": "Email token 256-bit、只存 SHA-256、15 分鐘、一次性。重設後撤銷所有 session、刪除舊復原碼、輪替 TOTP。復原流程本身就是認證面。",
        "talk_en": "The email token is 256-bit, stored as SHA-256, valid for 15 minutes, single-use. Reset revokes all sessions, deletes old codes, and rotates TOTP. Recovery is itself an authentication surface.",
        "note_zh": "demo02 是示範用帳號，不要弄亂 demo01。",
        "note_en": "demo02 is the demo account; do not disturb demo01.",
    },
    {
        "n": 10, "time": "5:35–6:25", "title": "Results / 實驗結果",
        "action_zh": "指 phishing 圖與 bullets。",
        "action_en": "Point at the phishing figure and the bullets.",
        "talk_zh": "P1 TOTP relay 5/5；P3 passkey 0/5；P4 permissive 5/5。R5 落後 clone 被擋、R6 超前 clone 被接受。S1 同步還原 5/5；S6/S7 不變量成立。",
        "talk_en": "P1 TOTP relay 5/5; P3 passkey 0/5; P4 permissive 5/5. R5 lagging clone is blocked; R6 forged-high clone is accepted. S1 restore 5/5; S6/S7 invariants hold.",
        "note_zh": "P4/P7 不是密碼學被破解，是 verifier 相信 client origin。",
        "note_en": "P4/P7 are not cryptographic breaks; the verifier trusted the client origin.",
    },
    {
        "n": 11, "time": "6:25–7:15", "title": "Live: strict vs permissive / 現場實驗",
        "action_zh": "停掉 run.py，執行 demo_p3p4.py。",
        "action_en": "Stop run.py; run demo_p3p4.py.",
        "talk_zh": "同一個 credential、同一個 relay；strict 是 0/5，permissive 是 5/5。rpIdHash 兩邊都通過，唯一差別是 origin。這就是 verifier correctness dominates。",
        "talk_en": "Same credential, same relay; strict is 0/5, permissive is 5/5. rpIdHash passes both; the only difference is origin. This is verifier correctness dominating.",
        "note_zh": "如果現場失敗，直接指截圖，不要 debug。",
        "note_en": "If it fails live, point at the screenshot; do not debug.",
    },
    {
        "n": 12, "time": "7:15–7:55", "title": "Deployment and conclusion / 部署與結論",
        "action_zh": "指部署流程與結論。",
        "action_en": "Point at the deployment flow and the conclusions.",
        "talk_zh": "Repo 有 Dockerfile、render.yaml、/healthz；HTTPS 與 RP ID 必須對齊。結論：TOTP 防重放不防釣魚；passkey 取決於 verifier；復原是最弱環節。抗釣魚是系統屬性。",
        "talk_en": "The repo has a Dockerfile, render.yaml, and /healthz; HTTPS and RP ID must line up. Conclusions: TOTP replay protection is not phishing protection; passkey security depends on the verifier; recovery is the weakest link. Phishing resistance is a system property.",
        "note_zh": "收尾句放慢：Phishing resistance is a system property.",
        "note_en": "Slow down on the closing line: phishing resistance is a system property.",
    },
    {
        "n": 13, "time": "7:55–8:00", "title": "Q&A / 問答",
        "action_zh": "停在 Q&A 頁。",
        "action_en": "Stay on the Q&A slide.",
        "talk_zh": "謝謝，有問題嗎？",
        "talk_en": "Thank you. Questions?",
        "note_zh": "完整版講稿有備用答案。",
        "note_en": "The full script has backup answers.",
    },
]


def set_east_asian(run, font=FONT):
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), font)
    rfonts.set(qn("w:ascii"), font)
    rfonts.set(qn("w:hAnsi"), font)


def shade(cell, hex_fill):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcpr.append(shd)


def fill_cell(cell, text, *, bold=False, color=INK, size=9.5, fill=None):
    if fill:
        shade(cell, fill)
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.12
    run = p.add_run(text)
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    set_east_asian(run)


def add_header(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("AuthLab 8-Minute Demo Script ｜ 8 分鐘 Demo 講稿（中英對照）")
    run.font.name = FONT
    run.font.size = Pt(18)
    run.font.bold = True
    run.font.color.rgb = ACCENT
    set_east_asian(run)
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run2 = p2.add_run("Beyond TOTP · IERG 4220 · total 8:00")
    run2.font.name = FONT
    run2.font.size = Pt(10)
    run2.font.color.rgb = MUTED
    set_east_asian(run2)


def add_slide(doc, slide):
    heading = doc.add_paragraph()
    heading.paragraph_format.space_before = Pt(10)
    heading.paragraph_format.space_after = Pt(4)
    run = heading.add_run(
        f"Slide {slide['n']} · {slide['title']}（{slide['time']}）"
    )
    run.font.name = FONT
    run.font.size = Pt(13)
    run.font.bold = True
    run.font.color.rgb = ACCENT
    set_east_asian(run)

    table = doc.add_table(rows=4, cols=3)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    widths = [Cm(2.3), Cm(12.4), Cm(12.4)]
    for row in table.rows:
        for index, cell in enumerate(row.cells):
            cell.width = widths[index]

    fill_cell(table.cell(0, 0), "欄位 / Item", bold=True, color=WHITE,
              size=9, fill="0F766E")
    fill_cell(table.cell(0, 1), "中文", bold=True, color=WHITE,
              size=9, fill="0F766E")
    fill_cell(table.cell(0, 2), "English", bold=True, color=WHITE,
              size=9, fill="0F766E")

    rows = [
        ("操作 / Action", slide["action_zh"], slide["action_en"], "F0FDFA"),
        ("講稿 / Talk", slide["talk_zh"], slide["talk_en"], None),
        ("備註 / Note", slide["note_zh"], slide["note_en"], "F8FAFC"),
    ]
    for r, (label, zh, en, fill) in enumerate(rows, start=1):
        fill_cell(table.cell(r, 0), label, bold=True, size=9, fill=fill or "F1F5F9")
        fill_cell(table.cell(r, 1), zh, size=10, fill=fill)
        fill_cell(table.cell(r, 2), en, size=10, fill=fill)

    doc.add_page_break()


def build_md() -> None:
    lines = [
        "# AuthLab 8-Minute Demo Script ｜ 8 分鐘 Demo 講稿（中英對照）",
        "",
        "**Beyond TOTP · IERG 4220 · total 8:00**",
        "",
        "> 每一頁對應 `demo/decks/short-zh.pptx`／`demo/decks/short-en.pptx`。",
        "> 左邊中文、右邊英文；操作、講稿、備註分開。",
        "",
    ]
    for slide in SLIDES:
        lines += [
            f"## Slide {slide['n']} — {slide['title']}（{slide['time']}）",
            "",
            "| 欄位 / Item | 中文 | English |",
            "| --- | --- | --- |",
            f"| 操作 / Action | {slide['action_zh']} | {slide['action_en']} |",
            f"| 講稿 / Talk | {slide['talk_zh']} | {slide['talk_en']} |",
            f"| 備註 / Note | {slide['note_zh']} | {slide['note_en']} |",
            "",
        ]
    lines += [
        "## Commands ｜ 常用指令",
        "",
        "```powershell",
        "cd D:\\4220",
        ".\\start_demo.bat clean",
        "",
        ".\\start_demo.bat",
        "",
        ".\\venv\\Scripts\\python.exe -c \"from authlab.security import totp_at; print(totp_at('PASTE_SECRET')[0])\"",
        "",
        ".\\venv\\Scripts\\python.exe experiments\\demo_p3p4.py",
        "```",
        "",
        "## Closing ｜ 收尾",
        "",
        "> Phishing resistance is a system property. 抗釣魚不是憑證的屬性，是整個系統的屬性。",
        "",
    ]
    MD_OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {MD_OUT}")


def build_docx() -> None:
    doc = Document()
    section = doc.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width, section.page_height = section.page_height, section.page_width
    section.top_margin = Cm(1.4)
    section.bottom_margin = Cm(1.4)
    section.left_margin = Cm(1.2)
    section.right_margin = Cm(1.2)

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(10)
    normal.font.color.rgb = INK
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)

    footer = section.footer.paragraphs[0]
    footer.text = "AuthLab · Beyond TOTP · 8-minute bilingual script"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in footer.runs:
        run.font.size = Pt(8)
        run.font.color.rgb = MUTED
        set_east_asian(run)

    add_header(doc)
    for slide in SLIDES:
        add_slide(doc, slide)

    doc.save(DOCX_OUT)
    print(f"wrote {DOCX_OUT}")


if __name__ == "__main__":
    build_md()
    build_docx()
