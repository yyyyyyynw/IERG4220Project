# AuthLab 8-Minute Demo Script ｜ 8 分鐘 Demo 講稿（中英對照）

**Beyond TOTP · IERG 4220 · total 8:00**

> 每一頁對應 `demo/AuthLab_Demo_8min.pptx`／`AuthLab_Demo_8min_en.pptx`。
> 左邊中文、右邊英文；操作、講稿、備註分開。

## Slide 1 — Title / 標題（0:00–0:15）

| 欄位 / Item | 中文 | English |
| --- | --- | --- |
| 操作 / Action | 停在標題頁。 | Stay on the title slide. |
| 講稿 / Talk | 這是 Beyond TOTP 的 8 分鐘短版。我們比較密碼 + TOTP、同步 passkey、硬體 FIDO2，重點是釣魚、重放與復原。 | This is the 8-minute version of Beyond TOTP. We compare password + TOTP, synced passkeys, and hardware FIDO2, focusing on phishing, replay, and recovery. |
| 備註 / Note | 不要開場太久，直接進三種方法。 | Keep the opening short; move to the methods. |

## Slide 2 — Three methods / 三種方法（0:15–0:55）

| 欄位 / Item | 中文 | English |
| --- | --- | --- |
| 操作 / Action | 指表格的三列。 | Point at the three rows. |
| 講稿 / Talk | TOTP 沒有 origin 的位置；passkey 與硬體金鑰的 origin 在簽章裡，但 RP 必須真的比對。復原方式也不同：email／復原碼、同步／第二台裝置、第二把金鑰。 | TOTP has nowhere to put an origin. Passkeys and hardware keys sign the origin, but the RP must actually compare it. Recovery differs too: email/codes, sync/second device, or a second key. |
| 備註 / Note | 這頁建立後面的對比：credential 不同，verifier 也不同。 | This sets up the comparison: different credentials, different verifier responsibilities. |

## Slide 3 — Testbed and roadmap / Testbed 與路線（0:55–1:25）

| 欄位 / Item | 中文 | English |
| --- | --- | --- |
| 操作 / Action | 指三個方塊與六個步驟。 | Point at the three boxes and the six steps. |
| 講稿 / Talk | AuthLab 用 Chrome 虛擬認證器跑真實 ceremony；RP 是 Flask + SQLite；右邊是惡意 proxy。今天只走六步：帳號、TOTP、dashboard、passkey、協定檢視、復原。 | AuthLab runs real ceremonies with Chrome virtual authenticators; the RP is Flask + SQLite; the right side is a hostile proxy. Today: account, TOTP, dashboard, passkey, protocol inspector, recovery. |
| 備註 / Note | 強調不是 mock：clientDataJSON 與簽章都是真的。 | Emphasise it is not a mock: clientDataJSON and signatures are real. |

## Slide 4 — Account and recovery material / 帳號與復原材料（1:25–2:10）

| 欄位 / Item | 中文 | English |
| --- | --- | --- |
| 操作 / Action | 指 QR code 與 10 組復原碼。 | Point at the QR code and the ten recovery codes. |
| 講稿 / Talk | 註冊同時建立 scrypt 密碼、20-byte TOTP secret、10 組一次性復原碼。復原碼只顯示一次，DB 只存雜湊；這是後面 S6 的基礎。 | Registration creates the scrypt password, a 20-byte TOTP secret, and ten one-time recovery codes. Codes are shown once and stored as hashes; this is the basis for S6. |
| 備註 / Note | 帳號用 demo01 / DemoPass!2026。 | Use demo01 / DemoPass!2026. |

## Slide 5 — Passkey and TOTP login / Passkey 與 TOTP 登入（2:10–2:55）

| 欄位 / Item | 中文 | English |
| --- | --- | --- |
| 操作 / Action | 指 passkey 卡與 TOTP 頁。 | Point at the passkey card and the TOTP page. |
| 講稿 / Talk | Passkey 是 platform credential，resident key + UV，BE/BS 會被記錄。TOTP 有 ±1 時間窗與 last_step，所以防重放；但即時 relay 仍然成功，P1 是 5/5。 | The passkey is a platform credential with resident key and UV; BE/BS are recorded. TOTP has a ±1 window and last_step, so it stops replay; but a real-time relay still works, P1 is 5/5. |
| 備註 / Note | 區分 replay 與 phishing：這是兩個不同的問題。 | Distinguish replay from phishing: they are different problems. |

## Slide 6 — Dashboard / 控制台（2:55–3:25）

| 欄位 / Item | 中文 | English |
| --- | --- | --- |
| 操作 / Action | 指 dashboard 的四個區塊。 | Point at the four dashboard sections. |
| 講稿 / Talk | Dashboard 直接讀 SQLite：憑證、剩餘復原碼、session、稽核紀錄。這是 ground truth，harness 也讀同一份狀態。 | The dashboard reads SQLite: credential, recovery left, sessions, audit log. This is ground truth; the harness reads the same state. |
| 備註 / Note | 不要逐列唸，指四個區塊就好。 | Do not read every row; point at the four sections. |

## Slide 7 — Protocol inspector: decoded messages / 協定檢視（3:25–4:05）

| 欄位 / Item | 中文 | English |
| --- | --- | --- |
| 操作 / Action | 點 Protocol，指 clientDataJSON 與 authenticatorData。 | Open Protocol; point at clientDataJSON and authenticatorData. |
| 講稿 / Talk | 這頁解碼真實 bytes。clientDataJSON 有 type、challenge、origin；authenticatorData 有 rpIdHash、UP/UV、signCount。rpIdHash 必須等於 SHA-256(RP ID)。 | This page decodes the real bytes. clientDataJSON has type, challenge, origin; authenticatorData has rpIdHash, UP/UV, signCount. rpIdHash must equal SHA-256(RP ID). |
| 備註 / Note | 這是「具體協定」的核心，不是示意圖。 | This is the concrete protocol core, not a diagram. |

## Slide 8 — Verifier decision table / 驗證器判定表（4:05–4:55）

| 欄位 / Item | 中文 | English |
| --- | --- | --- |
| 操作 / Action | 指判定表的每一列。 | Point at each row of the decision table. |
| 講稿 / Talk | 11 項檢查：flow 一次性、type、challenge、origin、rpIdHash、UP、UV、簽章、帳號綁定、counter、credential 新舊。P3/P4 的差別就是 origin 這一列。 | Eleven checks: flow single-use, type, challenge, origin, rpIdHash, UP, UV, signature, account binding, counter, credential freshness. The P3/P4 difference is the origin row. |
| 備註 / Note | 時間不夠就只指 origin、rpIdHash、UP/UV。 | If short on time, point only at origin, rpIdHash, and UP/UV. |

## Slide 9 — Recovery invariants / 復原不變量（4:55–5:35）

| 欄位 / Item | 中文 | English |
| --- | --- | --- |
| 操作 / Action | 指 recovery 與 reset done。 | Point at recovery and the reset-done page. |
| 講稿 / Talk | Email token 256-bit、只存 SHA-256、15 分鐘、一次性。重設後撤銷所有 session、刪除舊復原碼、輪替 TOTP。復原流程本身就是認證面。 | The email token is 256-bit, stored as SHA-256, valid for 15 minutes, single-use. Reset revokes all sessions, deletes old codes, and rotates TOTP. Recovery is itself an authentication surface. |
| 備註 / Note | demo02 是示範用帳號，不要弄亂 demo01。 | demo02 is the demo account; do not disturb demo01. |

## Slide 10 — Results / 實驗結果（5:35–6:25）

| 欄位 / Item | 中文 | English |
| --- | --- | --- |
| 操作 / Action | 指 phishing 圖與 bullets。 | Point at the phishing figure and the bullets. |
| 講稿 / Talk | P1 TOTP relay 5/5；P3 passkey 0/5；P4 permissive 5/5。R5 落後 clone 被擋、R6 超前 clone 被接受。S1 同步還原 5/5；S6/S7 不變量成立。 | P1 TOTP relay 5/5; P3 passkey 0/5; P4 permissive 5/5. R5 lagging clone is blocked; R6 forged-high clone is accepted. S1 restore 5/5; S6/S7 invariants hold. |
| 備註 / Note | P4/P7 不是密碼學被破解，是 verifier 相信 client origin。 | P4/P7 are not cryptographic breaks; the verifier trusted the client origin. |

## Slide 11 — Live: strict vs permissive / 現場實驗（6:25–7:15）

| 欄位 / Item | 中文 | English |
| --- | --- | --- |
| 操作 / Action | 停掉 run.py，執行 demo_p3p4.py。 | Stop run.py; run demo_p3p4.py. |
| 講稿 / Talk | 同一個 credential、同一個 relay；strict 是 0/5，permissive 是 5/5。rpIdHash 兩邊都通過，唯一差別是 origin。這就是 verifier correctness dominates。 | Same credential, same relay; strict is 0/5, permissive is 5/5. rpIdHash passes both; the only difference is origin. This is verifier correctness dominating. |
| 備註 / Note | 如果現場失敗，直接指截圖，不要 debug。 | If it fails live, point at the screenshot; do not debug. |

## Slide 12 — Deployment and conclusion / 部署與結論（7:15–7:55）

| 欄位 / Item | 中文 | English |
| --- | --- | --- |
| 操作 / Action | 指部署流程與結論。 | Point at the deployment flow and the conclusions. |
| 講稿 / Talk | Repo 有 Dockerfile、render.yaml、/healthz；HTTPS 與 RP ID 必須對齊。結論：TOTP 防重放不防釣魚；passkey 取決於 verifier；復原是最弱環節。抗釣魚是系統屬性。 | The repo has a Dockerfile, render.yaml, and /healthz; HTTPS and RP ID must line up. Conclusions: TOTP replay protection is not phishing protection; passkey security depends on the verifier; recovery is the weakest link. Phishing resistance is a system property. |
| 備註 / Note | 收尾句放慢：Phishing resistance is a system property. | Slow down on the closing line: phishing resistance is a system property. |

## Slide 13 — Q&A / 問答（7:55–8:00）

| 欄位 / Item | 中文 | English |
| --- | --- | --- |
| 操作 / Action | 停在 Q&A 頁。 | Stay on the Q&A slide. |
| 講稿 / Talk | 謝謝，有問題嗎？ | Thank you. Questions? |
| 備註 / Note | 完整版講稿有備用答案。 | The full script has backup answers. |

## Commands ｜ 常用指令

```powershell
cd D:\4220
.\start_demo.bat clean

.\start_demo.bat

.\venv\Scripts\python.exe -c "from authlab.security import totp_at; print(totp_at('PASTE_SECRET')[0])"

.\venv\Scripts\python.exe experiments\demo_p3p4.py
```

## Closing ｜ 收尾

> Phishing resistance is a system property. 抗釣魚不是憑證的屬性，是整個系統的屬性。
