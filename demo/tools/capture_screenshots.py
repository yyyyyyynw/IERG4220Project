"""Capture the AuthLab demo screenshots used by the PPT decks.

Run from the repository root with port 5010 free:

    .\\.venv\\Scripts\\python.exe demo\\tools\\capture_screenshots.py

The script starts its own Flask server with a temporary database on 5010,
creates demo01/demo02, drives a real Chrome with a CDP virtual authenticator,
and writes screenshots to demo/screenshots/{zh,en}/. It then runs the P3/P4
demo and renders its output as demo/assets/terminal_p3p4.png. The temporary
database is deleted at the end; the normal demo database is never touched.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import requests
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

from authlab import create_app
from authlab.security import totp_at

BASE = "http://localhost:5010"
HERE = Path(__file__).resolve().parent
DEMO = HERE.parent


def cli_value(flag: str, default: str) -> str:
    if flag in sys.argv:
        index = sys.argv.index(flag)
        if index + 1 < len(sys.argv):
            return sys.argv[index + 1]
    return default


LANG = cli_value("--lang", "zh-Hant")
SHOTS = DEMO / "screenshots" / ("en" if LANG.lower().startswith("en") else "zh")
DB = DEMO / "screenshots.sqlite3"
TERMINAL = DEMO / "assets" / "terminal_p3p4.png"

PASSWORD = "DemoPass!2026"
NEW_PASSWORD = "NewPass!2026"


def clean_db() -> None:
    for suffix in ("", "-wal", "-shm"):
        path = Path(str(DB) + suffix)
        if path.exists():
            path.unlink()


def shot(page, name: str, locator=None, full: bool = False) -> None:
    target = SHOTS / name
    if locator is not None:
        locator.screenshot(path=str(target))
    else:
        page.screenshot(path=str(target), full_page=full)
    print(f"  {name}")


def add_virtual_authenticator(context, page) -> None:
    cdp = context.new_cdp_session(page)
    cdp.send("WebAuthn.enable")
    cdp.send("WebAuthn.addVirtualAuthenticator", {
        "options": {
            "protocol": "ctap2",
            "transport": "internal",
            "hasResidentKey": True,
            "hasUserVerification": True,
            "isUserVerified": True,
            "automaticPresenceSimulation": True,
        }
    })


def make_terminal_image(output: str, target: Path) -> None:
    raw_lines = [line.rstrip() for line in output.replace("—", "-").splitlines()]
    lines: list[str] = []
    for line in raw_lines:
        if line.strip().startswith("latest ") and " expected=" in line:
            head, rest = line.split(" expected=", 1)
            expected, observed = (rest.split(" observed=", 1) + [""])[:2]
            lines.extend([
                head,
                "    expected=" + expected,
                "    observed=" + observed,
            ])
        else:
            lines.append(line)
    prompt = r"PS D:\4220> .\.venv\Scripts\python.exe experiments\demo_p3p4.py"
    all_lines = [prompt, ""] + lines
    font = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 22)
    bold = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 22)
    width, bar, line_h = 1240, 44, 34
    height = bar + 26 + line_h * len(all_lines) + 26
    image = Image.new("RGB", (width, height), (10, 16, 28))
    draw = ImageDraw.Draw(image)
    # window chrome
    draw.rectangle([0, 0, width, bar], fill=(20, 29, 48))
    for i, color in enumerate(((248, 113, 113), (252, 211, 77), (110, 231, 183))):
        draw.ellipse([18 + i * 26, 16, 34 + i * 26, 32], fill=color)
    draw.text((width - 150, 12), "PowerShell", font=font, fill=(159, 176, 201))
    y = bar + 18
    for line in all_lines:
        color = (232, 238, 249)
        if line.startswith("PS "):
            color = (110, 231, 183)
        elif line.startswith("    expected=") or line.startswith("    observed="):
            color = (159, 176, 201)
        elif "attack successes" in line:
            color = (252, 211, 77)
        elif "verdict=reject" in line or "FAIL" in line:
            color = (248, 113, 113)
        elif "verdict=accept" in line or "PASS" in line:
            color = (110, 231, 183)
        draw.text((34, y), line, font=bold if line.startswith("P") else font, fill=color)
        y += line_h
    image.save(target)
    print(f"  terminal_p3p4.png ({len(lines)} lines)")


def main() -> int:
    if not (
        shutil.which("chrome")
        or Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe").exists()
        or Path("/Applications/Google Chrome.app").exists()
    ):
        print("Chrome not found", file=sys.stderr)
        return 1

    SHOTS.mkdir(parents=True, exist_ok=True)
    clean_db()

    app = create_app({
        "DB_PATH": str(DB),
        "SECRET_KEY": "demo-screenshot-key",
        "RP_ID": "localhost",
        "ORIGINS": [BASE],
        "SHOW_RECOVERY_LINK": True,
        "LAB_MODE": False,
        "TOTP_REPLAY_PROTECTION": True,
        "SESSION_TTL": 3600,
    })
    server = make_server("127.0.0.1", 5010, app, threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.7)

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            context = browser.new_context(
                viewport={"width": 1440, "height": 1000}, locale="zh-TW"
            )
            page = context.new_page()
            add_virtual_authenticator(context, page)

            page.goto(BASE + f"/language/{LANG}?next=/", wait_until="load")
            shot(page, "01_index.png", full=True)

            page.goto(BASE + "/register", wait_until="load")
            shot(page, "02_register.png", full=True)

            page.fill("#username", "demo01")
            page.fill("#password", PASSWORD)
            page.fill("#confirm", PASSWORD)
            page.click("#register-submit")
            page.wait_for_url("**/enroll")
            secret = page.locator("#totp-secret").inner_text().strip()
            shot(page, "03_enroll_totp.png", locator=page.locator("#totp-card"))
            shot(page, "04_recovery_codes.png",
                 locator=page.locator("#recovery-codes-card"))

            page.click("#enroll-passkey")
            page.wait_for_selector("#enroll-status.ok", timeout=20000)
            page.wait_for_timeout(1400)
            shot(page, "05_webauthn_card.png",
                 locator=page.locator("#webauthn-card"))

            page.locator("a.btn[href='/dashboard']").first.click()
            page.wait_for_url("**/dashboard")
            shot(page, "06_dashboard_registration.png", full=True)

            page.goto(BASE + "/protocol", wait_until="load")
            shot(page, "07_protocol_latest_register.png",
                 locator=page.locator("#latest-ceremony"))
            shot(page, "08_protocol_decoded_register.png",
                 locator=page.locator("#decoded-data"))
            shot(page, "09_protocol_checks_register.png",
                 locator=page.locator("#decision-table"))

            # Password + TOTP login, with the code visible in the form.
            page.evaluate("document.querySelector('form[action=\"/logout\"]').submit()")
            page.wait_for_url(BASE + "/")
            page.goto(BASE + "/login", wait_until="load")
            page.fill("#login-username", "demo01")
            page.fill("#login-password", PASSWORD)
            page.click("#login-password-submit")
            page.wait_for_url("**/login/totp")
            page.fill("#totp-code", totp_at(secret)[0])
            shot(page, "10_totp_login.png", full=True)
            page.click("#totp-submit")
            page.wait_for_url("**/dashboard")

            # Passkey login, then capture the authentication ceremony.
            page.evaluate("document.querySelector('form[action=\"/logout\"]').submit()")
            page.wait_for_url(BASE + "/")
            page.goto(BASE + "/login", wait_until="load")
            page.click('.tab[data-tab="passkey"]')
            page.click("#login-passkey")
            page.wait_for_url("**/dashboard", timeout=20000)
            shot(page, "11_dashboard_passkey.png", full=True)

            page.goto(BASE + "/protocol", wait_until="load")
            shot(page, "12_protocol_latest_auth.png",
                 locator=page.locator("#latest-ceremony"))
            shot(page, "13_protocol_checks_auth.png",
                 locator=page.locator("#decision-table"))

            # demo02 exists only for the recovery walkthrough.
            rs = requests.Session()
            rs.post(BASE + "/register", data={
                "username": "demo02", "password": PASSWORD, "confirm": PASSWORD,
            }, allow_redirects=False, timeout=15)

            page.goto(BASE + "/recovery", wait_until="load")
            page.fill("#recovery-username", "demo02")
            page.click("#recovery-request-submit")
            page.wait_for_load_state("load")
            shot(page, "14_recovery_request.png",
                 locator=page.locator("#recovery-panels"))
            reset_link = page.locator("#reset-link").get_attribute("href")
            page.goto(reset_link, wait_until="load")
            shot(page, "15_reset_form.png", full=True)
            page.fill("#reset-password", NEW_PASSWORD)
            page.fill("#reset-confirm", NEW_PASSWORD)
            page.click("#reset-submit")
            page.wait_for_load_state("load")
            shot(page, "16_reset_done.png", full=True)

            page.goto(BASE + "/healthz", wait_until="load")
            shot(page, "17_healthz.png", full=True)

            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)

    # The P3/P4 live demo needs 5010/5011; the capture server is now stopped.
    if "--skip-demo" in sys.argv:
        print("skipped P3/P4 (--skip-demo)")
    else:
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        proc = subprocess.run(
            [sys.executable, str(ROOT / "experiments" / "demo_p3p4.py")],
            cwd=str(ROOT), capture_output=True, text=True, timeout=300, env=env,
            encoding="utf-8", errors="replace",
        )
        output = (proc.stdout or "") + (proc.stderr or "")
        print(output.strip())
        if proc.returncode != 0:
            print("P3/P4 demo failed; keeping existing terminal image if any",
                  file=sys.stderr)
        else:
            make_terminal_image(output, TERMINAL)

    clean_db()
    print("done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
