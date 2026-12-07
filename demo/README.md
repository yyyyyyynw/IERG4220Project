# Demo package

Everything for the supervisor demo lives here. Pick a deck and a script; the
full set of screenshots and the generator scripts are below.

## Which deck should I use?

| Time | Language | File |
| --- | --- | --- |
| 8 minutes | 繁體中文 | `decks/short-zh.pptx` |
| 8 minutes | English | `decks/short-en.pptx` |
| 14 minutes | 繁體中文 | `decks/full-zh.pptx` |
| 14 minutes | English | `decks/full-en.pptx` |
| Process-in-slides, no live demo | English | `decks/process-en.pptx` |

Every deck is 16:9 and has speaker notes on every slide. PDF versions sit next
to each `.pptx` with the same name.

## Which script should I use?

| Script | Language | File |
| --- | --- | --- |
| **Zero-background detailed script** | 中文 + English | `../docs/DEMO_SCRIPT_bilingual_8min_detailed.pdf` |
| 8-minute on-stage cheat sheet | 中文 + English | `../docs/DEMO_SCRIPT_bilingual_8min.pdf` |
| Full script | 繁體中文 | `../docs/DEMO_SCRIPT_zh.pdf` |
| Full script | English | `../docs/DEMO_SCRIPT_en.pdf` |

Editable versions (`.docx`, `.md`) are in `../docs/`.

## Folder map

```
demo/
  decks/
    full-zh.pptx / .pdf    22-slide Chinese deck
    full-en.pptx / .pdf    22-slide English deck
    short-zh.pptx / .pdf   13-slide Chinese 8-minute deck
    short-en.pptx / .pdf   13-slide English 8-minute deck
    process-en.pptx / .pdf 15-slide process deck, no live demo
  screenshots/
    zh/                    screenshots of the Chinese UI
    en/                    screenshots of the English UI
  assets/
    terminal_p3p4.png      rendered strict/permissive output
  tools/
    capture_screenshots.py Playwright capture (temporary database)
    build_deck.py          full Chinese deck
    build_deck_en.py       full English deck
    build_deck_8min.py     both 8-minute decks
    build_script_docx.py   Markdown → DOCX
    build_bilingual_script.py  bilingual 8-minute script
  README.md
```

## Regenerate

Stop the normal `start_demo.bat` server first; the capture script starts its own
server on 5010 with a temporary database and never touches `demo.sqlite3`.

```powershell
cd D:\4220

# screenshots
.\.venv\Scripts\python.exe demo\tools\capture_screenshots.py --skip-demo
.\.venv\Scripts\python.exe demo\tools\capture_screenshots.py --lang en --skip-demo

# full decks
.\.venv\Scripts\python.exe demo\tools\build_deck.py
.\.venv\Scripts\python.exe demo\tools\build_deck_en.py

# 8-minute decks
.\.venv\Scripts\python.exe demo\tools\build_deck_8min.py
.\.venv\Scripts\python.exe demo\tools\build_deck_8min.py --lang en

# scripts
.\.venv\Scripts\python.exe demo\tools\build_script_docx.py
.\.venv\Scripts\python.exe demo\tools\build_script_docx.py docs\DEMO_SCRIPT_en.md docs\DEMO_SCRIPT_en.docx
.\.venv\Scripts\python.exe demo\tools\build_bilingual_script.py
```

The PDFs are exported with PowerPoint and Word:

```powershell
# PowerPoint (ppSaveAsPDF = 32)
$pp = New-Object -ComObject PowerPoint.Application
$pres = $pp.Presentations.Open("D:\4220\demo\decks\full-zh.pptx", $true, $false, $false)
$pres.SaveAs("D:\4220\demo\decks\full-zh.pdf", 32)
$pres.Close(); $pp.Quit()

# Word (wdFormatPDF = 17)
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$doc = $word.Documents.Open("D:\4220\docs\DEMO_SCRIPT_zh.docx", $false, $true)
$doc.SaveAs("D:\4220\docs\DEMO_SCRIPT_zh.pdf", 17)
$doc.Close(); $word.Quit()
```

Repeat with the other deck names (`full-en`, `short-zh`, `short-en`) and script
names (`DEMO_SCRIPT_en`, `DEMO_SCRIPT_bilingual_8min`).

The screenshots were captured with `demo01` / `DemoPass!2026` and
`demo02` / `DemoPass!2026` in a disposable database. The live demo can create
the same accounts with `start_demo.bat clean`.
