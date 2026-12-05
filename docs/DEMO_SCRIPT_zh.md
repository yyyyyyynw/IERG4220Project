# AuthLab Demo 講稿（搭配 `demo/decks/full-zh.pptx`）

**長度：** 約 14 分鐘（22 頁；可依時間壓縮到 8 分鐘）  
**場合：** IERG 4220 project demo  
**主題：** Beyond TOTP — phishing resistance and account recovery in synced
passkeys and hardware security keys

> 這份稿子逐頁對應 PPT。每一頁都有「操作」、「講稿」與「備註」。
> 上台前先看第 0 節；如果真的緊張，直接照第 2 節的 3 分鐘版本。

---

## 0. 上台前 10 分鐘

### 0.1 啟動網站（乾淨 demo 資料庫）

```powershell
cd D:\4220
.\start_demo.bat clean
```

- 黑色視窗出現 `http://localhost:5010` 就代表成功。
- **不要關這個視窗**；關掉就斷線。
- 想保留舊資料就不要加 `clean`。

### 0.2 先開好分頁

1. `http://localhost:5010`（網站）
2. `experiments/results/summary.md`
3. `figures/phishing.png`
4. `docs/INTERIM_REPORT.pdf`
5. `demo/decks/full-zh.pptx`（這份簡報）

### 0.3 先建好兩個帳號（建議）

如果時間允許，先在網站建立：

- `demo01` / `DemoPass!2026`
- `demo02` / `DemoPass!2026`

並在 `demo01` 新增一個 passkey。這樣上台時可以直接用；如果沒有先建，
照 Slide 6–8 現場做也可以。

### 0.4 測試 TOTP 產生指令

```powershell
cd D:\4220
.\.venv\Scripts\python.exe -c "from authlab.security import totp_at; print(totp_at('JBSWY3DPEHPK3PXP')[0])"
```

有印出 6 位數字就好。上台時把 `JBSWY3DPEHPK3PXP` 換成頁面上的 secret。

### 0.5 虛擬認證器備援（沒有 Windows Hello 時）

Chrome 按 `F12` → 右上 `⋮` → **More tools** → **WebAuthn** → 勾
**Enable virtual authenticator environment** → **Add**：

- Protocol：`CTAP2`
- Transport：`internal`
- Resident keys：勾
- User verification：勾

先設定好，**還不要按網站上的新增通行金鑰**。

---

## 1. 逐頁講稿

### Slide 1 — Title（0:00–0:20）

**操作：** 停在標題頁。

**講稿：**

> 大家好，我是……。今天要 demo 的專案是 Beyond TOTP。
> 我們比較三種登入方式：密碼加 TOTP、同步 passkey、硬體 FIDO2 金鑰。
> 但我們不只看登入，也看釣魚、重放，以及裝置遺失後怎麼復原。
> 這個 demo 會把 WebAuthn 的協定檢查直接顯示在畫面上。

**備註：** 不要急著操作網站；先讓聽眾知道「這不是產品發表，是協定實驗室」。

---

### Slide 2 — 登入只是帳號的一部分（0:20–0:50）

**操作：** 切到網站首頁，指一下三張方法卡片，再切回 PPT。

**講稿：**

> 先講為什麼要做這個題目。TOTP 的 code 是 bearer secret，攻擊者只要即時
> 轉送就能用。Passkey 和硬體金鑰把 bearer secret 拿掉，但抗釣魚不是自動的：
> 它取決於 RP 有沒有檢查 origin。還有一個常被忽略的點：復原碼、Email
> reset、備份金鑰，本身也是認證面。帳號的安全強度往往取決於最弱的復原路徑。

**備註：** 這頁建立三個研究問題：即時釣魚、重放、復原。

---

### Slide 3 — 三種方法，三個威脅模型（0:50–1:25）

**操作：** 指表格的三列。

**講稿：**

> 這張表是整個專案的地圖。密碼加 TOTP 沒有 origin 的概念；passkey 的
> origin 在簽章的 clientDataJSON 裡；硬體金鑰也一樣。但兩者都有一個條件：
> RP 必須真的比對 origin。復原方式也不同：TOTP 靠 email 或復原碼；
> passkey 靠同步或第二台裝置；硬體金鑰需要第二把金鑰。等一下的實驗就是
> 把這些差異變成可測量的結果。

---

### Slide 4 — AuthLab 架構（1:25–2:05）

**操作：** 指三個方塊與箭頭。

**講稿：**

> 這是我們的 testbed，AuthLab。左邊是瀏覽器，用 Chrome CDP 的虛擬認證器；
> 中間是我們自己寫的 RP，Flask 加 SQLite；右邊是故意做壞的 reverse proxy，
> 在 evil.app.lvh.me:5011。重點是：這不是 mock。瀏覽器真的產生
> clientDataJSON、真的簽章；我們只是把認證器換成可控制、可重現的版本。
> 每次 trial 都用新的資料庫、新的 browser context、新的 authenticator。

---

### Slide 5 — Demo 路線圖（2:05–2:30）

**操作：** 指六個步驟。

**講稿：**

> 今天的順序是：建立帳號、TOTP 登入、看 dashboard、新增 passkey、
> 打開協定檢視、最後做復原。每一步都對應一個安全性質，不是只展示 UI。
> 後半段會看實驗結果，以及 strict 與 permissive verifier 的差別。

---

### Slide 6 — Step 1：建立帳號（2:30–3:10）

**操作：**

1. 切到網站，點 **「建立測試帳號」**。
2. 輸入 `demo01` / `DemoPass!2026` / `DemoPass!2026`。
3. 按 **「建立帳號」**。

**講稿：**

> 建立帳號時，我們同時做三件事：用 scrypt 存密碼、產生 20 bytes 的 TOTP
> secret、產生 10 組一次性復原碼。資料庫只存 scrypt 雜湊，不存明文。
> 這個設計讓後面的「復原」有東西可以測。

**備註：** 如果 `demo01` 已存在，改用 `demo01b`，或先執行
`.\start_demo.bat clean`。

---

### Slide 7 — Step 2：TOTP 密鑰與復原碼（3:10–3:55）

**操作：** 指 enroll 頁的 QR code、secret、10 組復原碼。

**講稿：**

> 這一頁有兩個重要東西。左邊是 TOTP secret，20 bytes、base32；你可以用手機
> 掃 QR，或等一下用指令產生 6 位碼。右邊是 10 組一次性復原碼，只顯示這一次，
> 資料庫只存 scrypt 雜湊。注意：這些碼用一次就失效，這是後面的 S6 實驗。

---

### Slide 8 — Step 3：新增 passkey（3:55–4:35）

**操作：**

1. 在 enroll 頁點 **「新增同步通行金鑰」**。
2. Windows Hello 或 DevTools 虛擬認證器完成。
3. 等頁面自動重整，指著表格的新資料列。

**講稿：**

> 這顆是 platform credential，resident key，要求 user verification。
> 表格會記錄 BE/BS：BE 是可不可以備份，BS 是目前有沒有備份。這次 Chrome
> 虛擬認證器回報 BE=0，所以標籤是 device-bound；如果是同步 passkey，
> BE/BS 會是 1。這個差異會影響後面的 counter policy。

**備註：** 如果 passkey 按了沒反應，直接說「這台沒設定 Windows Hello，
我用截圖說明」，不要現場 debug。

---

### Slide 9 — Step 4：用 TOTP 登入（4:35–5:15）

**操作：**

1. 右上 **「登出」** → **「登入」**。
2. 輸入 `demo01` / `DemoPass!2026` → **「繼續輸入 TOTP」**。
3. 產生 6 位碼：
   - 手機 authenticator，或
   - 終端機：
     ```powershell
     .\.venv\Scripts\python.exe -c "from authlab.security import totp_at; print(totp_at('貼上SECRET')[0])"
     ```
4. 貼上碼 → **「驗證並登入」**。

**講稿：**

> TOTP 接受正負一個 30 秒的時間步長，伺服器會記住 last_step，所以同一組碼
> 不能重複使用。但這只防重放，不防即時釣魚。攻擊者可以在同一個時間窗內
> 把密碼和碼轉給真站，P1 就是 5/5 成功。P1b 才是重放，兩者要分開講。

**備註：** 碼過期就重新產生一組，立刻貼上。

---

### Slide 10 — Step 5：Dashboard（5:15–5:50）

**操作：** 指 dashboard 的四個區塊。

**講稿：**

> 這個 dashboard 直接讀 SQLite。WebAuthn 憑證、剩下的復原碼、最近的
> session、稽核紀錄，都在同一頁。實驗 harness 也是讀同一份狀態，不是
> 前端假資料。你可以看到剛才的 passkey、counter、以及每個登入事件。

---

### Slide 11 — Step 6：協定檢視（5:50–6:30）

**操作：** 點上方 **「協定檢視」**，指 `clientDataJSON` 與
`authenticatorData`。

**講稿：**

> 這頁是這次改版的重點。它不是示意圖，是把瀏覽器剛剛送出的 bytes 解出來。
> 左邊是 clientDataJSON：type 是 webauthn.create、challenge、origin。
> 右邊是 authenticatorData：rpIdHash 是 SHA-256("localhost")、UP/UV flags、
> signCount、AAGUID。這些欄位就是 RP 必須檢查的東西。

---

### Slide 12 — Step 6：驗證器判定表（6:30–7:20）

**操作：** 指判定表的每一列。

**講稿：**

> 這一頁把「RP 有沒有正確驗證」變成逐項的 PASS/FAIL。Flow/challenge 一次性、
> clientData type、challenge、origin allowlist、rpIdHash、UP、UV、signature、
> account binding、credential 是不是新的。註冊時 counter 不適用。
> 這些不是口號，是每次登入都會跑的檢查。

---

### Slide 13 — Step 7：Passkey 登入與 counter（7:20–8:05）

**操作：**

1. 登出 → 登入 → **「同步通行金鑰」** → 用 passkey 登入。
2. 回到 **「協定檢視」**。
3. 指 **Signature counter** 那一列。

**講稿：**

> 這次 purpose 是 authenticate。counter 從 stored=1 變成 new=2，
> monotonic，所以通過。UP 和 UV 也都通過；account binding 也對到同一個
> 帳號。Counter 可以抓「落後」的 clone，但抓不到偽造更高值的 clone，
> 這是 R6，屬於協定限制。

---

### Slide 14 — Step 8：Email reset token（8:05–8:45）

**操作：**

1. 控制台點 **「開啟復原」**。
2. 輸入 `demo02` → **「寄送重設連結」**。
3. 指 **「示範 Email」** 與連結。

**講稿：**

> 復原頁有兩條路：Email token 和復原碼。Email token 是 256-bit，資料庫只存
> SHA-256，15 分鐘過期，一次性。回應一律是「If that account exists…」，
> 不洩漏帳號是否存在。畫面會顯示 demo link，只有 local demo 開啟；公開
> 部署會关掉。

**備註：** 如果沒有先建 `demo02`，現在用另一個分頁花 20 秒建立，或直接跳過
這段，用截圖講。

---

### Slide 15 — Step 8：復原完成後（8:45–9:25）

**操作：** 點 demo link → 設定新密碼 → 送出 → 指新的 TOTP QR。

**講稿：**

> 重設成功後不是只換密碼：token 被原子性消費、所有舊 session 撤銷、舊復原碼
> 刪除、TOTP secret 輪替。這就是「復原流程本身也是認證面」的具体實作。
> 如果 attacker 已經有 session，也會在這裡被踢掉。

---

### Slide 16 — 實驗結果：釣魚（9:25–10:05）

**操作：** 指 `figures/phishing.png` 或 PPT 的圖。

**講稿：**

> 這張圖是整份報告最重要的一張。P1 密碼加 TOTP 的即時 relay 是 5/5 成功。
> P2/P3 passkey 在 naive lookalike 和 strict origin 下是 0/3、0/5。
> P4 同一個 passkey，permissive verifier 是 5/5。P5/P6 硬體金鑰也一樣，
> P7 是 5/5。注意：P4/P7 不是密碼學被破解，是 RP 沒有檢查 origin。

---

### Slide 17 — 實驗結果：重放、counter、復原（10:05–10:50）

**操作：** 指 `figures/replay_recovery.png` 或 PPT 的圖。

**講稿：**

> 重放這邊：TOTP 的 last_step 讓第二次使用被擋，但第一次的接管已經發生。
> WebAuthn 的 assertion replay 靠 flow 加 challenge，3/3 被擋。Counter 呢？
> R5 落後的 clone 3/3 被擋，R6 偽造更高 counter 的 clone 3/3 被接受。
> Counter 是 rollback detector，不是 clone detector。復原這邊：S1 同步還原
> 5/5；S2/S3 沒有備份就鎖死；S6/S7 的一次性與撤銷都成立。

---

### Slide 18 — Live：strict vs permissive（10:50–11:40）

**操作：**

1. 停掉 `run.py`（Ctrl+C）。
2. 執行：
   ```powershell
   .\.venv\Scripts\python.exe experiments\demo_p3p4.py
   ```
3. 指輸出的 P3/P4 與 `origin=FAIL/PASS`。

**講稿：**

> 這段是現場實驗。同一個 passkey、同一個 challenge 類型、同一個 relay，
> 唯一差別是 RP 信不信 clientDataJSON 裡的 origin。strict 是 0/5，
> permissive 是 5/5。注意 rpIdHash 兩邊都通過：瀏覽器允許子網域使用 RP ID，
> 簽章也有效；唯一差別是 origin allowlist。這就是 verifier correctness
> dominates。

**備註：** 這段會啟動 5010/5011，約 1–2 分鐘。如果現場失敗，直接指 PPT 的
截圖；不要 debug。跑完重開：

```powershell
.\start_demo.bat
```

---

### Slide 19 — Usability（11:40–12:15）

**操作：** 指 `figures/latency.png`。

**講稿：**

> 量測到的 ceremony latency 是 158、103、100 毫秒；passkey 和硬體金鑰大約
> 快 1.5 倍。但 KLM 的人類估算才是 13.5、3.5、4.0 秒。復原碼的 ceremony
> 只有 94 毫秒，但 KLM 任務是 9.2 秒；Email reset 是 18.2 秒再加送信。
> 所以硬體金鑰遺失不是「多等 10 秒」，是一次 support incident。

**備註：** 強調 measured 只量 ceremony，KLM 是分析模型，不是真人資料。

---

### Slide 20 — Deployment（12:15–12:55）

**操作：** 指 GitHub → Render → HTTPS URL，與 `/healthz` 卡片。

**講稿：**

> 老師回饋說希望有 demo code 或 deployment，所以我們把 lab 做成可以開的
> URL。Repo 裡有 Dockerfile、wsgi.py、render.yaml；Render 用 Blueprint
> 建 Docker service，RP ID 和 origin 由 public hostname 推導。HTTPS 是
> 必須的，localhost 例外。ProxyFix 讓 secure cookie 和 reset link 用
> https。免費 instance 重啟後 SQLite 會消失；要保留就掛 /data volume。

**備註：** 如果已經有公開 URL，直接開給老師看；沒有就指這頁與
`docs/DEPLOYMENT.md`。

---

### Slide 21 — 限制與結論（12:55–13:40）

**操作：** 指左右兩欄，最後指底下的句子。

**講稿：**

> 限制要主動講：虛擬認證器不是實體金鑰；loopback 不是 WAN；每情境 3–5 次；
> 沒有真人資料；permissive verifier 是 lab-only。結論三句：TOTP 防重放不防
> 釣魚；passkey 的安全取決於 verifier；硬體金鑰的弱點是備份與復原。
> 最後一句：Phishing resistance is a system property.

---

### Slide 22 — Q&A（13:40–14:00）

**操作：** 停在 Q&A 頁，打開 `docs/DEMO_SCRIPT_zh.md` 的 Q&A 部分以備用。

**講稿：**

> 這是 repo、live demo、部署指南和技術 demo 文件。有問題嗎？

---

## 2. 只有 3 分鐘的版本

如果老師時間不夠：

1. **Slide 3**：三種方法與 origin binding。
2. **Slide 12**：驗證器判定表，指 origin、rpIdHash、UP/UV。
3. **Slide 18**：P3 0/5、P4 5/5，說「唯一差別是 origin」。
4. **Slide 21**：三句結論。

一句話總結：

> 同一個 passkey，strict verifier 下 0/5 被攻破，permissive verifier 下
> 5/5 被攻破。抗釣魚不是憑證的屬性，是整個系統的屬性；復原流程是最弱環節。

---

## 3. 老師可能問的問題

### Q1：為什麼沒有真人實驗？

> 我有準備完整的 human-subject protocol、問卷與分析流程，放在 `survey/`。
> 但沒有 ethics approval 與 recruitment，所以我不會把合成資料當成真人資料。
> KLM 是分析模型，不是人類受試者量測。

### Q2：為什麼每個情境只有 3–5 次？

> 這些不是隨機抽樣的使用者研究，而是確定性的協定情境。3–5 次用來暴露
> flakiness；Wilson 區間很寬，我在報告中明確說明它們描述的是二項不確定性，
> 不是母體攻擊率。

### Q3：為什麼用虛擬認證器？

> 因為要可重複、可控制地模擬裝置遺失、備份、counter rollback 與惡意 origin。
> 協定訊息是真的 WebAuthn，通過 Chrome 的 CTAP2 實作；只是沒有實體金鑰的
> 運輸層與韌體。

### Q4：TOTP 不是也會過期嗎？為什麼還會被釣魚？

> 過期防的是「晚點重放」，不是「即時轉送」。P1 是 attacker 在同一時間窗內
> 把密碼與 TOTP 轉給真站；P1b 才是重放，兩者要分開看。

### Q5：Passkey 不是天生抗釣魚嗎？

> 只有當 RP 正確檢查 clientDataJSON.origin 時才是。P3 與 P4 用同一個
> credential、同一個簽章，差別只在 verifier。這是報告最重要的一句話。

### Q6：Counter 為什麼抓不到 clone？

> Counter 是單調計數器，只能偵測「落後」的 clone。如果 clone 偽造一個更高
> 的值，RP 會接受（R6）。同步 passkey 甚至允許非單調 counter，這是
> availability 與 clone detection 的取捨。

### Q7：這個可以上 production 嗎？

> 不行。AuthLab 是教學/研究 RP：SQLite 單寫入、沒有 email provider、
> permissive verifier 是 lab-only。Demo 要展示的是 production invariant：
> RP ID、origin、challenge、UV、counter、recovery state 都必須在 server
> 端檢查，而且每個檢查都要可測試。

---

## 4. 故障排除

| 狀況 | 處理 |
|---|---|
| `Address already in use` | 關掉舊黑窗；或 `Get-NetTCPConnection -LocalPort 5010 -State Listen \| ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }` |
| TOTP 一直過期 | 重新產生一組，立刻貼上 |
| Passkey 按了沒反應 | 跳過，說「這台沒設定 Windows Hello」，指 PPT 截圖 |
| 帳號已存在 | 改用 `demo01b`，或 `.\start_demo.bat clean` |
| live P3/P4 失敗 | 直接指 Slide 18 截圖，不要現場 debug |
| 時間不夠 | 用第 2 節的 3 分鐘版本 |

---

## 5. 常用指令

```powershell
# 啟動（乾淨資料庫）
cd D:\4220
.\start_demo.bat clean

# 啟動（保留資料）
.\start_demo.bat

# TOTP
.\.venv\Scripts\python.exe -c "from authlab.security import totp_at; print(totp_at('貼上SECRET')[0])"

# 現場 P3/P4
.\.venv\Scripts\python.exe experiments\demo_p3p4.py

# 測試
.\.venv\Scripts\python.exe -m pytest -q

# 重新產生截圖與簡報
.\.venv\Scripts\python.exe demo\tools\capture_screenshots.py
.\.venv\Scripts\python.exe demo\tools\build_deck.py
```

---

## 6. 收尾句

> 這個專案不是要證明「passkey 一定安全」，而是要說：安全是整個系統的
> 屬性。Credential 只是其中一塊；verifier 的正確性、復原流程的單次性與
> 撤銷，才是決定帳號會不會被接管的關鍵。謝謝。
