# AuthLab Demo Runbook（Windows／繁體中文）

這份文件是 `docs/DEMO_GUIDE_zh.md` 的 Windows 版，指令都改成 PowerShell，
並補上「已在這台電腦驗證過」的實際步驟。macOS 版仍保留在原本的檔案。

---

## 0. 一句話講這個專案

> 先做一個可控制、可觀察的登入系統 AuthLab，再用真實瀏覽器與虛擬認證器跑
> 受控實驗，最後把原始結果分析成表格、圖表與報告。

```text
研究問題／威脅模型
   → AuthLab（Flask RP：密碼+TOTP、同步 passkey、硬體 FIDO2、復原碼、Email 重設）
   → experiments/harness.py（Playwright + Chrome CDP 虛擬認證器）
   → experiments/run_experiments.py（25 個情境）
   → experiments/results/results.json（原始資料）
   → experiments/analyze.py（Wilson CI、延遲、KLM、五張圖）
   → docs/REPORT.md、docs/INTERIM_REPORT.pdf、docs/slides.md
```

**AuthLab 是被測系統；experiments 是測試方法；results 是證據；docs 是論述。**

---

## 1. 啟動（這台電腦已裝好環境）

```powershell
cd D:\4220
$env:AUTHLAB_DB="D:\4220\demo.sqlite3"
.\.venv\Scripts\python.exe run.py
```

然後開 **http://localhost:5010**。

> 一定要用 `localhost`，不要用 `127.0.0.1`。預設 WebAuthn RP ID 是
> `localhost`，RP ID 必須是 origin host 的後綴。

停止：在該終端機按 `Ctrl+C`，或關掉視窗。

### 每次 demo 想要乾淨資料庫

```powershell
# 先停止 run.py
Remove-Item -Force .\demo.sqlite3, .\demo.sqlite3-wal, .\demo.sqlite3-shm -ErrorAction SilentlyContinue
$env:AUTHLAB_DB="D:\4220\demo.sqlite3"
.\.venv\Scripts\python.exe run.py
```

`demo.sqlite3` 已被 `.gitignore` 的 `*.sqlite3` 忽略，不會被 commit。

### 檢查／清掉佔用 5010 的程式

```powershell
Get-NetTCPConnection -LocalPort 5010 -State Listen -ErrorAction SilentlyContinue

# 如果有舊的 run.py：
Get-NetTCPConnection -LocalPort 5010 -State Listen -ErrorAction SilentlyContinue |
  ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
```

---

## 2. 十分鐘 demo 腳本

### 0:00–1:30　先講問題，不要先講程式

> 這個專案比較三種登入方式：密碼 + TOTP、同步 passkey、硬體 FIDO2 金鑰。
> 但我不只看「登入當下能不能擋釣魚」，也看「裝置遺失後怎麼復原」。
> 因為帳號的安全強度，往往取決於最弱的復原路徑。

三個研究問題：

1. 即時釣魚能不能接管帳號？
2. 捕獲的 TOTP 或 WebAuthn assertion 能不能重放？
3. 裝置遺失、備份、復原碼、Email 重設會不會重新打開攻擊面？

### 1:30–5:00　操作 AuthLab

#### 步驟 1：首頁與語言切換

1. 開 `http://localhost:5010`。
2. 右上角點 `繁體中文`，介面切成繁體中文。
3. 再點 `EN` 切回英文。

> 介面支援 English／繁體中文，語言存在 cookie，不影響任何表單 ID 或
> WebAuthn 行為；英文仍是預設，所以自動化實驗不受影響。

#### 步驟 2：建立帳號

1. 點「Create account／建立測試帳號」。
2. 輸入：
   - Username：`demo01`
   - Password：`DemoPass!2026`
   - Confirm：`DemoPass!2026`
3. 按「Create account／建立帳號」。

預期進入 `/enroll`，看到：TOTP QR code、TOTP secret、10 組一次性復原碼、
「Add synced passkey」「Add hardware key」按鈕。

> 註冊時同時產生 TOTP secret 與一次性復原碼；復原碼只顯示一次，資料庫只存
> scrypt 雜湊。

> 密碼規則：至少 10 個字元，且不能包含使用者名稱。

#### 步驟 3：用 TOTP 登入

1. 右上角「Sign out／登出」。
2. 點「Sign in／登入」→ 選「Password + TOTP」。
3. 輸入 `demo01`／`DemoPass!2026`，按「Continue to TOTP」。
4. 輸入目前的 6 位數 TOTP。

沒有手機驗證器時，用頁面上的 secret 產生（把 `你的SECRET` 換掉）：

```powershell
cd D:\4220
.\.venv\Scripts\python.exe -c "from authlab.security import totp_at; print(totp_at('你的SECRET')[0])"
```

把輸出的 6 位數貼到 `#totp-code`，預期進入 `/dashboard`。

> TOTP 驗證有伺服器端 `totp_last_step`，同一組碼不能重複使用；但這只防重放，
> 不防即時釣魚。後面 P1/P1b 就是在區分這兩件事。

#### 步驟 4：看 dashboard

指出四個區塊：

- **WebAuthn credentials**：目前沒有，等等新增。
- **Account recovery**：剩下幾組未使用復原碼。
- **Recent sessions**：session 的方法、建立時間、到期時間。
- **Audit log**：註冊、密碼步驟、TOTP、登入等事件。

> 這個 dashboard 直接讀資料庫，不是前端假資料；實驗 harness 也會讀同樣的
> ground-truth state 來判定實驗結果。

#### 步驟 5：新增 passkey（可選，很推薦）

**方法 A：Windows Hello（若這台電腦已設定 PIN／臉部／指紋）**

1. 在 `/enroll` 或 dashboard 點「Add synced passkey／新增通行金鑰」。
2. Chrome 跳出 Windows Hello 視窗，完成驗證。
3. 頁面重新載入，credentials 表格出現一筆 passkey。

**方法 B：Chrome DevTools 虛擬認證器（沒有 Windows Hello 時的備援）**

1. 在 Chrome 按 `F12` 開 DevTools。
2. 右上 `⋮` → **More tools** → **WebAuthn**。
3. 勾選 **Enable virtual authenticator environment**。
4. 按 **Add**：
   - Protocol：`CTAP2`
   - Transport：`internal`
   - Resident keys：勾選
   - User verification：勾選
5. 回到 AuthLab，點「Add synced passkey」。

> 平台 passkey 是 backup-eligible 的 WebAuthn 憑證，綁定 RP ID 與 origin。
> 但「綁定」只有在 RP 真的檢查 origin 時才有意義，這是 P3/P4 的重點。

#### 步驟 5.5　打開「協定檢視」（強烈建議）

1. 點上方導覽的 **「協定檢視」**（或控制台右上「檢視協定」）。
2. 指著畫面講：
   - **RP ID hash**：`SHA-256("localhost")`，憑證綁定的 RP。
   - **Flags**：`UP=1`（有人在場）、`UV=1`（PIN／生物辨識）、`BE/BS`（可備份／已備份）。
   - **Origin allowlist**：`http://localhost:5010`，和簽章裡的 `clientDataJSON.origin` 比對。
   - **Challenge**：伺服器存的 64 bytes，和簽章裡的 challenge 比對。
   - **Signature**、**Account binding**、**Credential is new**。
3. 登出，再用 passkey 登入一次，重新整理 `/protocol`，指出 **Signature counter** 從 `stored=1 → new=2 (monotonic)`。

> 這頁不是靜態示意圖，是把剛才瀏覽器送出的 `clientDataJSON` 和
> `authenticatorData` 解碼後，逐項顯示 RP 的檢查結果。P3/P4 的差別在
> 這裡就是 **Origin allowlist** 那一列：strict 是 FAIL、permissive 是 PASS。

#### 步驟 6：復原流程（建議用第二個帳號）

先用另一個瀏覽器分頁或無痕視窗建立 `demo02`（`DemoPass!2026`），避免弄亂
`demo01`。然後：

1. 登出，前往 `/recovery`。
2. 輸入 `demo02`，按「Send reset link／寄送重設連結」。
3. demo 模式 `SHOW_RECOVERY_LINK=1`，頁面會出現「Demo email」連結。
4. 點連結，設定新密碼。
5. 看到「Password reset／密碼已重設」頁面與新的 TOTP secret。

> Email 重設 token 是 256-bit、資料庫只存 SHA-256、15 分鐘過期、一次性。
> 重設成功後會撤銷所有舊 session、刪除舊復原碼、輪替 TOTP secret。
> 復原流程本身也是認證面。

### 5:00–7:00　展示實驗結果

不需要現場跑完整 suite。直接開這些檔案：

```text
experiments/results/summary.md
experiments/results/klm.md
experiments/results/latency.csv
figures/phishing.png
figures/replay_recovery.png
figures/latency.png
figures/klm.png
```

用 `summary.md` 的表格講這幾個數字：

| 情境 | 結果 | 要點 |
|---|---:|---|
| P1 密碼 + TOTP 即時轉送 | 攻擊 5/5 成功 | TOTP 可被即時釣魚 |
| P1b 重放同一組 TOTP | 防禦 5/5 | 防重放 ≠ 防釣魚 |
| P3 passkey 嚴格 origin 檢查 | 攻擊 0/5 | 正確 verifier 擋下 relay |
| P4 passkey 寬鬆 origin 檢查 | 攻擊 5/5 | 同一個 credential，換 verifier 就失守 |
| P6 硬體金鑰嚴格 origin | 攻擊 0/5 | 硬體金鑰也一樣 |
| P7 硬體金鑰寬鬆 origin | 攻擊 5/5 | 問題在 RP，不在憑證 |
| R5 落後 counter 的克隆 | 防禦 3/3 | counter 可偵測 rollback |
| R6 偽造超前 counter 的克隆 | 攻擊 3/3 | counter 不是克隆偵測器 |
| S1 同步 passkey 還原 | 5/5 完成 | 裝置遺失可復原 |
| S2/S3 沒有備份的平台憑證／硬體金鑰 | 3/3 鎖死 | 復原才是弱點 |
| S6 復原碼重複使用 | 3/3 被擋 | 一次性 |
| S7 Email reset 不變量 | 3/3 成立 | 一次性、撤銷、輪替 |

> **讀表提醒**：`summary.md` 的 P3 顯示「Defence held 5/5」，意思是
> 「5 次都守住」，攻擊成功是 **0/5**；P4 顯示「Attack succeeded 5/5」。
> 現場 live demo（§3）印的是「attack successes」，兩者方向相反，別講反。

核心結論：

> Passkey 和硬體金鑰不是「自動」抗釣魚。同一個 credential，在 strict
> verifier 下 0/5 被攻破，在 permissive verifier 下 5/5 被攻破。
> 真正決定安全的是 RP 有沒有正確檢查 origin、challenge、RP ID 與 UV。
> 另外，復原流程是每一種方法的共同弱點。

### 7:00–8:30　展示報告與專案結構

打開：

```text
docs/INTERIM_REPORT.pdf
docs/INTERIM_REPORT.md
docs/REPORT.md
docs/slides.md
docs/PROJECT_GUIDE_zh.pdf
```

> 這份 interim report 包含 protocol analysis、AuthLab 實作、25 個情境、
> 初步結果、討論、限制與剩下工作。中文摘要在前面，英文正文在後面。
> 我沒有捏造人類受試者資料；human study 目前是 ready-to-run protocol，
> 放在 `survey/`。

### 8:30–10:00　限制與未來工作

主動講限制，會讓 demo 更可信：

- 使用 Chrome CDP 虛擬認證器，不是實體金鑰；協定是真的，運輸與韌體不是。
- 沒有模擬 vendor sync cloud，只模擬 BE/BS 與非單調 counter 的可觀察效果。
- 迴環網路，沒有 WAN latency 與真實 Email 遞送。
- 每情境 3–5 次，Wilson 區間很寬；這些是協定性質，不是母體估計。
- 沒有人類受試者資料；KLM 是分析模型，不是實測。
- 未來工作：clean-machine rerun、可選的實體金鑰／其他瀏覽器驗證、最終報告與簡報。

---

## 3. 進階：15 分鐘版，加一段 live 實驗（已驗證可跑）

這一段 1–2 分鐘，比跑完整 suite 安全很多。**先停止 `run.py`**（它會佔用
5010；harness 也需要 5010／5011）：

```powershell
# 在 run.py 的終端機按 Ctrl+C，或：
Get-NetTCPConnection -LocalPort 5010 -State Listen -ErrorAction SilentlyContinue |
  ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
```

然後：

```powershell
cd D:\4220
.\.venv\Scripts\python.exe experiments\demo_p3p4.py
```

預期輸出（實測）：

```text
P3 strict origin check — attack successes: 0 / 5
P4 permissive origin check — attack successes: 5 / 5
```

> 這兩個情境使用同一個 passkey、同一種 challenge、同一個 relay，唯一差別是
> RP 是否相信 `clientDataJSON` 裡的 origin。strict 全部拒絕，permissive 全部
> 接受。這就是「verifier correctness dominates」的實驗證據。

跑完會自動刪除暫存資料庫，**不會**覆寫 `experiments/results/results.json`。

跑完重新啟動一般 app：

```powershell
$env:AUTHLAB_DB="D:\4220\demo.sqlite3"
.\.venv\Scripts\python.exe run.py
```

> 需要 `app.lvh.me` / `evil.app.lvh.me` 解析到 `127.0.0.1`。這台電腦已確認
> 可解析；若換網路後失敗，請在 `C:\Windows\System32\drivers\etc\hosts`
> （以系統管理員權限）加入：
>
> ```text
> 127.0.0.1 app.lvh.me evil.app.lvh.me
> ```

---

## 4. 故障排除

| 問題 | 處理 |
|---|---|
| `Address already in use`／5010 被佔用 | 用 §1 的 `Get-NetTCPConnection ... Stop-Process` |
| TOTP 一直說過期 | 每 30 秒換碼；重新執行 §2 步驟 3 的 `totp_at(...)` 指令並立刻貼上 |
| 沒有 Windows Hello／passkey 按鈕失敗 | 用 §2 步驟 5 的 Chrome DevTools 虛擬認證器，或跳過 passkey，直接展示 checked-in 的 P3/P4 結果 |
| 不小心把 demo01 玩壞 | 刪 `demo.sqlite3` 重來（§1） |
| live 實驗失敗 | 直接切到 `experiments/results/summary.md` 與 `figures/phishing.png`，不要現場 debug |
| 想重跑完整實驗（不建議現場） | 停止 app 後 `python experiments\run_experiments.py`（6–10 分鐘），再 `python experiments\analyze.py` |

### 老師常問

**為什麼沒有真人實驗？**

> 我有準備完整的 human-subject protocol、問卷與分析流程，放在 `survey/`。
> 但沒有 ethics approval 與 recruitment 的情況下，我不會把合成資料當成真人
> 資料。KLM 是分析模型，用來估算互動成本，不是人類受試者量測。

**為什麼每個情境只有 3–5 次？**

> 這些不是隨機抽樣的使用者研究，而是確定性的協定情境。3–5 次用來暴露
> flakiness；Wilson 區間很寬，我在報告中明確說明它們描述的是二項不確定性，
> 不是母體攻擊率。

**為什麼要用虛擬認證器？**

> 因為要能重複、可控制地模擬裝置遺失、備份、counter rollback 與惡意
> origin。協定訊息是真的 WebAuthn，通過 Chrome 的 CTAP2 實作；只是沒有實體
> 金鑰的運輸層與韌體。

**TOTP 不是也會過期嗎？為什麼還會被釣魚？**

> 過期防的是「晚點重放」，不是「即時轉送」。P1 是 attacker 在同一時間窗內
> 把密碼與 TOTP 轉給真站；P1b 才是重放，兩者要分開看。

---

## 5. 最低限度 demo（只剩 3 分鐘）

1. 開 `http://localhost:5010`，切換 `EN | 繁體中文`。
2. 開 `experiments/results/summary.md`，指出 P1 攻擊 5/5、P3 攻擊 0/5、P4 攻擊 5/5。
3. 開 `figures/phishing.png`。
4. 說一句結論：

> 同一個 passkey，在 strict verifier 下 0/5 被攻破，在 permissive verifier
> 下 5/5 被攻破。抗釣魚不是憑證的屬性，是整個系統的屬性；而復原流程是
> 每一種方法最弱的環節。

---

## 6. Demo 當天攜帶清單

- [ ] 這份 `docs/DEMO_RUNBOOK_windows_zh.md`
- [ ] `demo/decks/full-zh.pptx`（22 頁，含講者備忘稿）
- [ ] `demo/decks/full-zh.pdf`（備援）
- [ ] `demo/decks/full-en.pptx`／`.pdf`（英文版）
- [ ] `demo/decks/short-zh.pptx`／`.pdf`（中文 8 分鐘短版）
- [ ] `demo/decks/short-en.pptx`／`.pdf`（英文 8 分鐘短版）
- [ ] `docs/DEMO_SCRIPT_zh.docx`／`.pdf`（逐頁講稿）
- [ ] `docs/DEMO_SCRIPT_en.docx`／`.pdf`（英文講稿）
- [ ] `docs/DEMO_SCRIPT_bilingual_8min.docx`／`.pdf`（中英對照）
- [ ] `docs/DEMO_SCRIPT_bilingual_8min_detailed.docx`／`.pdf`（零基礎詳細版）
- [ ] `docs/INTERIM_REPORT.pdf`
- [ ] `docs/PROJECT_GUIDE_zh.pdf`
- [ ] `experiments/results/summary.md`
- [ ] `figures/phishing.png`
- [ ] `figures/replay_recovery.png`
- [ ] `figures/latency.png`
- [ ] `figures/klm.png`
- [ ] 已啟動的 AuthLab（`$env:AUTHLAB_DB="D:\4220\demo.sqlite3"; .\.venv\Scripts\python.exe run.py`）
- [ ] 備用：Chrome DevTools WebAuthn 虛擬認證器已設定好
- [ ] 備用：TOTP 產生指令已在這個終端機測過
- [ ] 備用：live 實驗失敗就直接切到 checked-in 結果與 PDF
