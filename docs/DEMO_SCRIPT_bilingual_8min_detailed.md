# AuthLab 8 分鐘 Demo 講稿：零基礎詳細版（中英對照）

**給第一次接觸 TOTP、passkey、FIDO2 的人。**  
**對應簡報：** `demo/decks/short-zh.pptx` / `short-en.pptx`（13 頁，8 分鐘）  
**用法：** 粗體是上台可以照念的句子；「背景知識」是準備時看的；「如果老師問」是備用答案。  
**對照方式：** 每一頁先中文講稿，再 English script；兩段說同一件事。

---

## 0. 先搞懂這個 project 在做什麼（讀 5 分鐘）

### 0.1 一句話

> 這個 project 比較三種登入方式：**密碼 + TOTP**、**passkey**、**硬體安全金鑰**。  
> 不只看「能不能登入」，還看「會不會被釣魚」、「捕獲的資料能不能重放」、以及「裝置丟掉後能不能安全復原」。

English:

> This project compares three login methods: **password + TOTP**, **passkeys**, and **hardware security keys**.  
> It looks at login, but also at **phishing**, **replay**, and **account recovery after device loss**.

### 0.2 為什麼要做這個題目？

很多人以為帳號被盜是因為「密碼被破解」。但常見的路徑其實是：

1. **釣魚（phishing）**：攻擊者做一個很像真網站的假網站，你在假網站輸入密碼和驗證碼，他立刻轉給真網站。這叫 **real-time relay**。
2. **重放（replay）**：攻擊者拿到你剛才用過的驗證碼或簽章，想再用一次。
3. **復原（recovery）**：攻擊者不去破解登入，而是去攻擊「忘記密碼 / email reset / 復原碼」這條路。

所以這個 project 把「登入」和「復原」放在一起看。  
**帳號的安全強度，往往取決於最弱的復原路徑。**

English:

> Account takeover is not only about cracking a password. It can be a **real-time phishing relay**, a **replay**, or an attack on **recovery** (email reset or recovery codes). That is why this project studies login and recovery together.

### 0.3 三種登入方式，用生活比喻

| 方法 | 白話比喻 | 好處 | 弱點 |
| --- | --- | --- | --- |
| **密碼 + TOTP** | 密碼 + 手機 app 每 30 秒變一次的 6 位數 | 大家都熟悉、成本低 | 驗證碼可以被即時轉送；沒有網站來源綁定 |
| **Passkey** | 手機/電腦裡的一把數位鑰匙，用指紋/臉/PIN 解鎖 | 私鑰不傳給網站；可同步備份 | 抗釣魚取決於網站有沒有檢查 origin |
| **硬體安全金鑰** | 一支 USB/NFC 小鑰匙，要插上/碰一下 | 私鑰在鑰匙裡，不能匯出 | 丟掉就沒了，需要第二把備份金鑰 |

**TOTP** 全名是 **Time-based One-Time Password**：用「時間 + 共享密鑰」算出 6 位數，每 30 秒換一次。Google Authenticator、Microsoft Authenticator 都是這種。

**Passkey** 是 **WebAuthn** 憑證：裝置產生一對金鑰，**私鑰留在裝置**，**公鑰傳給網站**。登入時裝置用私鑰簽名，網站用公鑰驗證。私鑰不會傳給網站。

**硬體安全金鑰**（hardware security key）是 **FIDO2 roaming authenticator**：像 YubiKey 那種 USB/NFC 小鑰匙。私鑰在鑰匙裡，不能匯出，通常也不能同步；所以需要第二把備份。

### 0.4 這個 project 的兩個核心結論

**結論一：Passkey 和硬體金鑰不是「自動」抗釣魚。**

- 它們會在簽章裡簽一個 `clientDataJSON.origin`，告訴網站「我是在哪個網站登入」。
- 但**網站（RP）必須真的去比對這個 origin**。
- 我們的實驗：**同一個 credential、同一個簽章**，在 strict verifier 下 **0/5 被攻破**，在 permissive verifier 下 **5/5 被攻破**。
- 所以：**抗釣魚不是憑證的屬性，是整個系統的屬性。**

**結論二：復原流程是每一種方法的共同弱點。**

- Email reset token、復原碼、備份金鑰，本身都是「另一種登入方式」。
- 它們必須：**一次性、會過期、可撤銷、會輪替**。
- 如果復原流程做不好， attacker 不用破解 passkey，直接走復原就好。

### 0.5 實驗編號 P / R / S / U 怎麼看？

| 編號 | 意思 | 例子 |
| --- | --- | --- |
| **P1–P7** | **P**hishing，釣魚 | P1 = 密碼+TOTP 即時 relay；P3 = passkey 嚴格 origin；P4 = passkey 寬鬆 origin |
| **R1–R7** | **R**eplay / counter，重放與計數器 | R5 = 落後 counter 的 clone；R6 = 偽造更高 counter 的 clone |
| **S1–S8** | **S**ync / device loss / recovery，同步、遺失、復原 | S1 = 同步 passkey 還原；S2/S3 = 沒有備份會鎖死；S6 = 復原碼重複使用 |
| **U1–U2** | **U**sability，可用性 | U1 = ceremony latency；U2 = 錯誤路徑 |

**P3 不是分數，是「第三個釣魚情境」。**  
**0/5** = 5 次實驗中，0 次攻擊成功（防禦成功）。  
**5/5** = 5 次實驗中，5 次攻擊成功（被攻破）。

### 0.6 strict vs permissive 是什麼？

- **strict verifier（嚴格）**：RP 真的拿 `clientDataJSON.origin` 去比對允許清單。
- **permissive verifier（寬鬆）**：RP 偷懶，直接相信瀏覽器送來的 origin。
- **P3 vs P4** 的唯一差別就是這個。同一個 passkey、同一個簽章，strict 拒絕、permissive 接受。

### 0.7 五個最重要的名詞

| 名詞 | 白話解釋 |
| --- | --- |
| **TOTP** | 每 30 秒變一次的 6 位數驗證碼；用時間和共享密鑰算出來。 |
| **Passkey** | 存在裝置裡的數位鑰匙；私鑰不傳給網站，用指紋/臉/PIN 解鎖。 |
| **Hardware security key** | 一支 USB/NFC 小鑰匙；私鑰在鑰匙裡，不能匯出。 |
| **RP / verifier** | RP = 你登入的網站（relying party）；verifier = 網站裡負責檢查登入的程式。 |
| **Origin** | 網站來源，例如 `https://bank.com`；包含 scheme、host、port。 |

其他名詞在後面的「名詞表」有完整解釋。

---

## 1. 上台前 10 分鐘

### 1.1 啟動網站

```powershell
cd D:\4220
.\start_demo.bat clean
```

- 黑色視窗出現 `http://localhost:5010` 就代表成功。
- **不要關這個視窗**。
- 想保留舊資料就不要加 `clean`。

### 1.2 先開好分頁

1. `http://localhost:5010`
2. `experiments/results/summary.md`
3. `figures/phishing.png`
4. `docs/INTERIM_REPORT.pdf`
5. `demo/decks/short-zh.pptx`（或 `short-en.pptx`）

### 1.3 先建好兩個帳號（建議）

- `demo01` / `DemoPass!2026`
- `demo02` / `DemoPass!2026`

並在 `demo01` 新增一個 passkey。沒有先建也可以，照 Slide 4–5 現場做。

### 1.4 測試 TOTP 指令

```powershell
cd D:\4220
.\.venv\Scripts\python.exe -c "from authlab.security import totp_at; print(totp_at('JBSWY3DPEHPK3PXP')[0])"
```

有印出 6 位數字就好。上台時把 `JBSWY3DPEHPK3PXP` 換成頁面上的 secret。

### 1.5 8 分鐘時間分配

| 時間 | 頁 | 內容 |
| --- | --- | --- |
| 0:00–0:15 | 1 | 開場、這是什麼 |
| 0:15–0:55 | 2 | 三種方法 |
| 0:55–1:25 | 3 | AuthLab 與路線 |
| 1:25–2:10 | 4 | 帳號與復原材料 |
| 2:10–2:55 | 5 | Passkey 與 TOTP 登入 |
| 2:55–3:25 | 6 | Dashboard |
| 3:25–4:05 | 7 | 協定檢視：解碼訊息 |
| 4:05–4:55 | 8 | 驗證器判定表 |
| 4:55–5:35 | 9 | 復原不變量 |
| 5:35–6:25 | 10 | 實驗結果 |
| 6:25–7:15 | 11 | Live strict vs permissive |
| 7:15–7:55 | 12 | 部署與結論 |
| 7:55–8:00 | 13 | Q&A |

---

## 2. 逐頁講稿（照著 PPT 講）

### Slide 1 — Title（0:00–0:15）

**投影片上：** 標題 Beyond TOTP、副標題。

**先指哪裡：** 指標題。

**中文講稿（照念）：**

> 大家好，這個 project 叫 **Beyond TOTP**，中文可以翻成「超越 TOTP」。  
> TOTP 就是我們常用的一次性驗證碼，例如 Google Authenticator 每 30 秒換一次的那種 6 位數。  
> 我們比較三種登入方式：第一種是**密碼 + TOTP**；第二種是**passkey**，也就是手機或電腦內建的數位鑰匙；第三種是**硬體安全金鑰**，像一支 USB 小鑰匙。  
> 今天用 8 分鐘，看三個問題：**即時釣魚能不能接管帳號、捕獲的資料能不能重放、裝置遺失後怎麼復原。**

**English script (say this):**

> Hi everyone. This project is called **Beyond TOTP**. TOTP is the six-digit code that changes every 30 seconds, like Google Authenticator.  
> We compare three login methods: **password + TOTP**, **passkeys**, and **hardware security keys** such as a USB key.  
> In eight minutes, we look at three questions: **can real-time phishing take over the account, can captured data be replayed, and how does recovery work after device loss.**

**背景知識：**

- **TOTP** = Time-based One-Time Password。不是密碼，是 30 秒內有效的一次性碼。
- **Passkey** = WebAuthn credential，存在裝置裡；私鑰不傳給網站。
- **Hardware security key** = FIDO2 roaming authenticator，例如 YubiKey。
- 這個 project 不是產品，是一個 controlled testbed。

**如果老師問：**

- **TOTP 是什麼？**  
  「Time-based One-Time Password，用時間和共享密鑰算出 6 位數，30 秒換一次。」
- **Passkey 和硬體金鑰差在哪？**  
  「Passkey 是平台內建、通常可同步；硬體金鑰是獨立 USB/NFC 裝置，私鑰不能匯出，通常不能同步。」

**不要說錯：**

- 不要說「TOTP 是密碼」；它是驗證碼。
- 不要說「passkey 存在網站」；私鑰在裝置裡。

---

### Slide 2 — Three methods（0:15–0:55）

**投影片上：** 三列方法 × 四個欄位（Origin binding、Recovery、Phishing）。

**先指哪裡：** 先指三列，再指 `Phishing` 欄。

**中文講稿（照念）：**

> 這張表是三種方法的三個面向。  
> 第一個是 **origin binding**，也就是「這個登入憑證有沒有綁定網站來源」。  
> **TOTP 沒有 origin 的概念**，所以攻擊者做一個假網站，把你在假網站輸入的密碼和 TOTP 即時轉給真網站，真網站會覺得是本人登入。  
> **Passkey 和硬體金鑰會簽 `clientDataJSON.origin`**，也就是「我是在哪個網站登入」；但只有 **RP 真的去比對 origin**，才有抗釣魚效果。  
> 第二個是 recovery，丟掉裝置怎麼救。第三個是 phishing，能不能被即時轉送。

**English script (say this):**

> This table compares three methods on three dimensions.  
> **Origin binding** means whether the credential is tied to the website's origin.  
> **TOTP has no origin**, so an attacker can proxy the password and code to the real site in real time.  
> **Passkeys and hardware keys sign `clientDataJSON.origin`**, but the **RP must actually compare it**.  
> Recovery is how you survive device loss; phishing is whether a real-time relay works.

**背景知識：**

- **Origin** 例如 `https://app.example.com:5010`；包含 scheme、host、port。
- 攻擊者可以控制 `evil.app.example.com`；瀏覽器允許它使用 `app.example.com` 當 RP ID，因為是後綴。這就是 P3/P4 的攻擊。
- TOTP 是 `HMAC(secret, time)`，沒有地方放 origin。
- WebAuthn 的簽章覆盖 `authenticatorData + SHA-256(clientDataJSON)`，所以 origin 被簽進去。

**如果老師問：**

- **什麼是 origin？**  
  「網站來源，例如 `https://bank.com`；包含 scheme、host、port。」
- **為什麼 subdomain 可以？**  
  「瀏覽器只檢查 RP ID 是否是 host 的後綴；`evil.app.example.com` 可以使用 `app.example.com` 當 RP ID，但 origin 不同。」

**不要說錯：**

- 不是瀏覽器自動幫 RP 檢查 origin；RP 要自己比對。
- TOTP 不是「比較不安全」，是它**根本沒有 origin 的位置**。

---

### Slide 3 — AuthLab and roadmap（0:55–1:25）

**投影片上：** Browser → AuthLab RP → Hostile proxy；下面六個步驟。

**先指哪裡：** 指三個方塊，再指六個步驟。

**中文講稿（照念）：**

> 這是我們的測試系統 **AuthLab**。  
> 左邊是瀏覽器，裡面用 Chrome 的**虛擬認證器**模擬 passkey 和硬體金鑰。  
> 中間是我們自己寫的 **RP**，也就是 relying party，負責檢查登入的網站；用 Flask 和 SQLite。  
> 右邊是我們故意做的**惡意 proxy**，用來模擬釣魚轉送。  
> 今天的路線是六步：建立帳號、TOTP 登入、看 dashboard、新增 passkey、打開協定檢視、做復原。

**English script (say this):**

> This is our testbed, **AuthLab**.  
> On the left is the browser, using Chrome's **virtual authenticator** to simulate passkeys and hardware keys.  
> In the middle is the **RP**, the relying party that checks the login; it is Flask plus SQLite.  
> On the right is a **hostile proxy** that simulates a phishing relay.  
> The demo path is six steps: account, TOTP login, dashboard, passkey, protocol inspector, recovery.

**背景知識：**

- **RP** = relying party = 你登入的網站。
- **Verifier** = RP 裡面負責檢查 challenge、origin、簽章的程式。
- **虛擬認證器** = Chrome DevTools 的功能；protocol 是真的，硬體是模擬的。
- **Hostile proxy** 只綁 loopback，不會連到真實網站。

**如果老師問：**

- **這是真的產品嗎？**  
  「不是，是研究/教學用的 controlled testbed；每個 trial 用新的 DB、browser context、authenticator。」
- **為什麼要自己做 RP？**  
  「框架會把 origin 檢查、counter policy 藏起來；自己寫才能把每個決策變成實驗變數。」

**不要說錯：**

- 不要說「這是 mock」；clientDataJSON 和簽章都是真的。
- 不要說「proxy 在網路上」；它在 loopback。

---

### Slide 4 — Account and recovery material（1:25–2:10）

**投影片上：** TOTP QR code、secret、10 組一次性復原碼。

**先指哪裡：** 指 QR code，再指下面的 secret，再指右邊的復原碼。

**中文講稿（照念）：**

> 建立帳號時，系統不是只存密碼。  
> 密碼用 **scrypt** 雜湊，這是一種故意算很慢的雜湊，讓資料庫被偷時比較難破解。  
> 同時產生一個 **20 bytes 的 TOTP secret**，這就是產生 6 位數驗證碼的種子。  
> 還有 **10 組一次性復原碼**，只顯示一次；資料庫只存 scrypt 雜湊。  
> 為什麼要這些？因為後面的復原實驗需要真的東西可以測。

**English script (say this):**

> Registration does not store only a password.  
> The password is hashed with **scrypt**, a deliberately slow hash that makes a stolen database harder to crack.  
> The server also creates a **20-byte TOTP secret**, the seed for the six-digit codes.  
> It creates **ten one-time recovery codes**, shown once and stored as scrypt hashes.  
> These give the recovery experiments something real to test.

**背景知識：**

- **scrypt** = 密碼雜湊函數，慢且加鹽。
- **TOTP secret** = 共享密鑰；伺服器和 authenticator app 都有。
- **復原碼** = 備用的一次性密碼；40 bits each，單次使用。
- 資料庫只存雜湊，不能還原明文。

**如果老師問：**

- **為什麼復原碼只顯示一次？**  
  「避免被別人看到；使用者要自己保存。資料庫只存雜湊，不能還原。」
- **什麼是 scrypt？**  
  「一種密碼雜湊函數，故意耗 CPU/記憶體，讓離線暴力破解變慢。」

**不要說錯：**

- 不要說「secret 存在瀏覽器」；它是伺服器產生、顯示一次。
- 不要說「復原碼是密碼」；它們是備用的一次性碼。

---

### Slide 5 — Passkey and TOTP login（2:10–2:55）

**投影片上：** 左邊 passkey credential 表；右邊 TOTP 輸入頁。

**先指哪裡：** 指 passkey 那一列，再指 TOTP 的 6 位數。

**中文講稿（照念）：**

> Passkey 是存在你裝置裡的數位鑰匙。  
> 註冊時，裝置產生一對金鑰：**私鑰留在裝置裡，公鑰傳給網站**。  
> 登入時，網站給一個 challenge，裝置用私鑰簽名；網站用公鑰驗證。私鑰不會傳給網站。  
> 這裡的 passkey 是 platform credential，要求 resident key 和 **user verification**，也就是要有指紋、臉或 PIN。  
> **BE/BS** 是 backup eligible / backup state，表示這把鑰匙可不可以備份、目前有沒有備份。  
> TOTP 這邊，6 位數每 30 秒換一次，伺服器記住 **last_step**，所以同一組碼不能重複使用；但**即時 relay 還是可以成功**，因為攻擊者可以在同一個時間窗內把碼轉給真網站。

**English script (say this):**

> A passkey is a digital key stored on your device.  
> During registration, the device creates a key pair: **the private key stays on the device, the public key goes to the website**.  
> At login, the website sends a challenge; the device signs it with the private key, and the website verifies with the public key. The private key never goes to the website.  
> This passkey is a platform credential with a resident key and **user verification**, meaning fingerprint, face, or PIN.  
> **BE/BS** means backup eligible and backup state: whether the key can be backed up and whether it currently is.  
> For TOTP, the six-digit code changes every 30 seconds, and the server remembers **last_step**, so the same code cannot be reused. But a **real-time relay still works**, because the attacker forwards the code inside the same window.

**背景知識：**

- **公鑰/私鑰**：公鑰像鎖，私鑰像鑰匙；私鑰留在裝置。
- **Resident key** = 存在 authenticator 裡、可被發現的 credential。
- **UV** = user verification（指紋/臉/PIN）；**UP** = user presence（有人在場）。
- **last_step** = 伺服器端重放保護；同一組碼第二次使用會被拒。
- **BE/BS** = backup eligible / backup state。

**如果老師問：**

- **Passkey 會不會被偷？**  
  「私鑰在裝置裡，通常不能匯出；但如果裝置解鎖被攻破，或 sync account 被攻破，風險不同。」
- **為什麼 TOTP 防重放但不防釣魚？**  
  「last_step 只擋第二次使用；第一次即時轉送已經成功。」

**不要說錯：**

- 不要說「passkey 是密碼」；它是非對稱金鑰。
- 不要說「TOTP 抗釣魚」；它只防重放。

---

### Slide 6 — Dashboard（2:55–3:25）

**投影片上：** Dashboard 四個區塊：WebAuthn 憑證、帳號復原、最近 session、稽核紀錄。

**先指哪裡：** 依序指四個區塊。

**中文講稿（照念）：**

> 這個 dashboard 直接讀 SQLite，不是前端假資料。  
> 左上是 **WebAuthn 憑證**，可以看到剛才的 passkey、BE/BS、counter。  
> 右上是**帳號復原**，還有幾組復原碼。  
> 下面是**最近的 session**，也就是登入狀態；還有**稽核紀錄**，每個事件都寫進去。  
> 實驗 harness 也是讀同一份 state 來判定結果。

**English script (say this):**

> This dashboard reads SQLite directly; it is not mocked in the browser.  
> Top left: **WebAuthn credentials**, including the passkey, BE/BS, and counter.  
> Top right: **account recovery**, and how many recovery codes are left.  
> Below: **recent sessions**, meaning login state; and the **audit log**, where every event is recorded.  
> The experiment harness reads the same state to decide outcomes.

**背景知識：**

- **Session** = 伺服器端的登入狀態；cookie 裡是 token。
- **Audit log** = 事件紀錄。
- **Ground truth** = 資料庫的真實狀態，不是 UI。

**如果老師問：**

- **為什麼要顯示這個？**  
  「讓觀眾看到系統真的記錄了什麼；也讓實驗可以驗證 state。」

**不要說錯：**

- 不要說「這是前端寫死的」；它是讀資料庫。

---

### Slide 7 — Protocol inspector: decoded messages（3:25–4:05）

**投影片上：** 左邊 clientDataJSON；右邊 authenticatorData。

**先指哪裡：** 指 `type`、`challenge`、`origin`；再指 `rpIdHash`、`flags`、`signCount`。

**中文講稿（照念）：**

> 這頁是**協定檢視**，把瀏覽器剛剛送出的 bytes 解碼。  
> 左邊 **clientDataJSON** 有三個重要欄位：**type** 是 `webauthn.create` 或 `webauthn.get`；**challenge** 是伺服器產生的隨機值；**origin** 是使用者實際所在的網站。  
> 右邊 **authenticatorData** 有 **rpIdHash**，這是 RP ID 的 SHA-256，告訴認證器「這是哪個網站」；**UP/UV** 是使用者存在和使用者驗證；**signCount** 是計數器。  
> 這些欄位被簽章保護，所以攻擊者不能隨便改。

**English script (say this):**

> This is the **protocol inspector**, decoding the bytes the browser just sent.  
> On the left, **clientDataJSON** has three important fields: **type** is `webauthn.create` or `webauthn.get`; **challenge** is the random value from the server; **origin** is the website the user is actually on.  
> On the right, **authenticatorData** has **rpIdHash**, the SHA-256 of the RP ID, which tells the authenticator which website this is; **UP/UV** are user presence and user verification; **signCount** is the counter.  
> These fields are protected by the signature, so an attacker cannot change them.

**背景知識：**

- **challenge** = 64 random bytes，一次性 flow。
- **rpIdHash** = `SHA-256(RP ID)`，把 credential 綁到 RP。
- **UP** = user present；**UV** = user verified。
- **signature** = 對 `authData + SHA-256(clientDataJSON)` 簽名。

**如果老師問：**

- **什麼是 challenge？**  
  「伺服器每次產生一個隨機值，簽章要包含它；舊的 assertion 不能用在新的 challenge。」
- **為什麼 origin 在 clientDataJSON 裡？**  
  「瀏覽器把使用者所在的 origin 寫進去，認證器簽名；RP 必須比對。」

**不要說錯：**

- 不要說「browser 會幫 RP 檢查 origin」；browser 只檢查 RP ID 範圍。
- 不要說「challenge 是密碼」；它是一次性隨機值。

---

### Slide 8 — Verifier decision table（4:05–4:55）

**投影片上：** 11 項檢查的表格，全部 PASS。

**先指哪裡：** 指 `Origin allowlist`、`RP ID hash`、`User presence`、`User verification`、`Signature counter`。

**中文講稿（照念）：**

> 這張表是 **RP 的檢查清單**。  
> Flow single-use 表示 challenge 只能用一次；type 必須是正確的 ceremony；challenge 要符合伺服器存的；**origin 要在允許清單**；**rpIdHash 要等於 SHA-256(RP ID)**；**UP 和 UV 要通過**；**簽章要有效**；credential 要屬於這個帳號；counter 要符合政策；註冊時 credential 必須是新的。  
> 任何一項錯，登入就應該失敗。  
> **P3 和 P4 的差別，就是 origin 這一列。**

**English script (say this):**

> This table is the **RP's checklist**.  
> Flow single-use means the challenge can be used once; type must be the right ceremony; the challenge must match the server's; **origin must be in the allowlist**; **rpIdHash must equal SHA-256(RP ID)**; **UP and UV must pass**; **the signature must be valid**; the credential must belong to this account; the counter must satisfy policy; for registration, the credential must be new.  
> If any check fails, login should fail.  
> **The only difference between P3 and P4 is the origin row.**

**背景知識：**

- **signature** = 證明私鑰在裝置裡。
- **account binding** = credential 屬於這個帳號（userHandle）。
- **counter policy** = 硬體 strict，同步 passkey 放寬。

**如果老師問：**

- **哪一項最重要？**  
  「抗釣魚是 origin；防重放是 challenge/flow；counter 只能抓落後的 clone。」
- **為什麼 counter 對同步 passkey 放寬？**  
  「同步服務可能不保證全域單調 counter；放寬是可用性與 clone detection 的取捨。」

**不要說錯：**

- 不要說「所有檢查一樣重要」；origin 是抗釣魚的關鍵。
- 不要說「counter 可以抓所有 clone」；它只抓落後的。

---

### Slide 9 — Recovery invariants（4:55–5:35）

**投影片上：** 左邊 Email reset 頁；右邊重設完成頁與新的 TOTP QR。

**先指哪裡：** 指 demo email link，再指右邊新的 TOTP secret。

**中文講稿（照念）：**

> 復原流程本身也是認證面。  
> 這裡有兩條路：**email reset token** 和**復原碼**。  
> Email token 是 **256-bit**，資料庫只存 **SHA-256**，**15 分鐘過期，一次性**。  
> 重設成功後，系統會**撤銷所有舊 session、刪除舊復原碼、輪替 TOTP secret**。  
> 為什麼要輪替？因為如果 attacker 曾經拿到舊 secret，重設後舊 secret 就不能再用。

**English script (say this):**

> Recovery is itself an authentication surface.  
> There are two paths: an **email reset token** and **recovery codes**.  
> The email token is **256-bit**, stored as **SHA-256**, expires in **15 minutes**, and is **single-use**.  
> After a successful reset, the system **revokes all old sessions, deletes old recovery codes, and rotates the TOTP secret**.  
> Why rotate? If an attacker ever had the old secret, it stops working after the reset.

**背景知識：**

- **token** = 隨機 URL-safe 字串；只存雜湊。
- **session revocation** = 舊登入狀態全部失效。
- **TOTP rotation** = 換新的 secret。
- **復原碼** = 一次性。

**如果老師問：**

- **為什麼 email reset 危險？**  
  「Email 帳號是 trust anchor；如果 email 被入侵，reset 就變成 takeover path。」
- **為什麼重設不刪 passkey？**  
  「Passkey 比密碼強；如果懷疑帳號被入侵，另外用 revoke all。」

**不要說錯：**

- 不要說「email reset 一定安全」；email 本身也是攻擊面。
- 不要說「重設只換密碼」；它還撤銷 session、刪復原碼、輪替 TOTP。

---

### Slide 10 — Results（5:35–6:25）

**投影片上：** 左邊三個結果 bullets；右邊 phishing 長條圖。

**先指哪裡：** 指 P1、P3、P4 的長條，再指 R5/R6、S1 的 bullets。

**中文講稿（照念）：**

> 這張圖是釣魚結果。  
> **P1** 是密碼加 TOTP 的即時 relay，**5/5 成功**。  
> **P3** 是 passkey，RP 嚴格檢查 origin，**0/5 成功**。  
> **P4** 是同一個 passkey，但 RP 偷懶，直接相信瀏覽器送來的 origin，**5/5 成功**。  
> 注意：**P4 不是密碼學被破解**，是同一個簽章、同一個 credential，只是 verifier 少做一個檢查。  
> **R5** 是落後的 clone，counter 抓到，**3/3 被擋**；**R6** 是偽造更高 counter 的 clone，**3/3 被接受**。  
> **S1** 是同步 passkey 還原，**5/5 成功**。

**English script (say this):**

> This is the phishing result.  
> **P1**, password plus TOTP under a real-time relay, is **5/5 takeover**.  
> **P3**, passkey with a strict origin check, is **0/5**.  
> **P4** uses the same passkey, but the RP trusts the client-supplied origin, so it is **5/5**.  
> Note: **P4 is not a cryptographic break**; it is the same credential and the same signature, but the verifier skipped one check.  
> **R5**, a lagging clone, is blocked **3/3** by the counter; **R6**, a clone that forges a higher counter, is accepted **3/3**.  
> **S1**, restoring a synced passkey, succeeds **5/5**.

**背景知識：**

- **0/5** = 5 次中 0 次攻擊成功；**5/5** = 5 次都成功。
- **P4/P7** = permissive verifier bug；不是憑證被破解。
- **R5/R6** = counter 是 rollback detector，不是 clone detector。
- **S1** = 同步 passkey 的可用性優點。

**如果老師問：**

- **為什麼 P4 5/5 不是 passkey 被破解？**  
  「憑證和簽章都有效；RP 沒有比對 origin，所以接受攻擊者的 assertion。」
- **為什麼 R6 會被接受？**  
  「Counter 只看新值是否大於舊值；偽造更高值就通過。」

**不要說錯：**

- 不要說「passkey 被 hack」；是 verifier 少檢查。
- 不要說「counter 可以抓 clone」；它只抓落後的 clone。

---

### Slide 11 — Live: strict vs permissive（6:25–7:15）

**投影片上：** 終端機輸出 P3/P4。

**先指哪裡：** 指 P3 的 `origin=FAIL`，再指 P4 的 `origin=PASS`。

**中文講稿（照念）：**

> 這段是現場實驗。  
> 同一個 credential、同一個 relay、同一個 challenge 類型；唯一差別是 RP 信不信 `clientDataJSON` 裡的 origin。  
> **strict 是 0/5，permissive 是 5/5**。  
> 你看 **rpIdHash 兩邊都通過**，因為瀏覽器允許子網域使用 RP ID；簽章也有效。  
> 唯一 FAIL 的是 **origin**。  
> 所以我們說 **verifier correctness dominates**。

**English script (say this):**

> This is the live experiment.  
> Same credential, same relay, same challenge type; the only difference is whether the RP trusts the origin in `clientDataJSON`.  
> **Strict is 0/5; permissive is 5/5.**  
> Notice that **rpIdHash passes in both runs**, because the browser allows the subdomain to use the RP ID; the signature is also valid.  
> The only failing check is **origin**.  
> That is why we say **verifier correctness dominates**.

**背景知識：**

- **strict** = RP 比對 origin 允許清單。
- **permissive** = RP 相信 client 送來的 origin。
- 子網域攻擊：`evil.app.lvh.me` 可以使用 `app.lvh.me` 當 RP ID，因為是後綴。

**如果老師問：**

- **為什麼瀏覽器會允許？**  
  「WebAuthn 的 RP ID 規則是 host 的後綴；瀏覽器只保證 RP ID 範圍，不保證 origin 等於 RP。」
- **現場跑失敗怎麼辦？**  
  「直接指截圖，不要 debug。」

**不要說錯：**

- 不要說「簽章失敗」；簽章是有效的，失敗的是 origin 檢查。
- 不要說「瀏覽器沒有用」；瀏覽器有做 RP ID 範圍檢查。

---

### Slide 12 — Deployment and conclusion（7:15–7:55）

**投影片上：** GitHub → Render → HTTPS URL；下面部署 bullets 與三句結論。

**先指哪裡：** 指三個方塊，再指三句結論，最後指 `Phishing resistance is a system property.`

**中文講稿（照念）：**

> 最後，我們把 lab 做成可以開的 URL。  
> Repo 有 **Dockerfile、render.yaml 和 /healthz**；Render 會建 Docker service。  
> **HTTPS 和 RP ID 必須對齊**，否則 WebAuthn 會失敗；ProxyFix 讓 secure cookie 和 reset link 用 https。  
> 免費 instance 重啟後 SQLite 會消失，要保留就掛 `/data` volume。  
> 結論三句：**TOTP 防重放不防釣魚；passkey 的安全取決於 verifier；復原是最弱環節。**  
> 抗釣魚不是單一憑證的屬性，是整個系統的屬性。

**English script (say this):**

> Finally, we turn the lab into a URL you can open.  
> The repo has a **Dockerfile, render.yaml, and /healthz**; Render creates the Docker service.  
> **HTTPS and the RP ID must line up**, or WebAuthn fails; ProxyFix makes secure cookies and reset links use https.  
> A free instance loses SQLite after a restart; attach a `/data` volume to persist.  
> Three conclusions: **TOTP replay protection is not phishing protection; passkey security depends on the verifier; recovery is the weakest link.**  
> Phishing resistance is a property of the whole system, not a single credential.

**背景知識：**

- **Docker image** = 打包好的應用程式。
- **Render** = 部署平台。
- **/healthz** = 健康檢查端點。
- **HTTPS** = WebAuthn 在公開網域必須使用；localhost 例外。

**如果老師問：**

- **這是 production-ready 嗎？**  
  「不是，是教學/研究 lab；SQLite 單寫入、沒有 email provider、permissive verifier 是 lab-only。」
- **為什麼要部署？**  
  「讓老師可以直接開 URL 重跑，而不是只看截圖。」

**不要說錯：**

- 不要說「任何網域都可以」；RP ID 必須是 origin host 的後綴。
- 不要說「HTTP 也可以」；只有 localhost 例外。

---

### Slide 13 — Q&A（7:55–8:00）

**投影片上：** Thank you / Questions?

**中文講稿（照念）：**

> 謝謝，有問題嗎？

**English script (say this):**

> Thank you. Questions?

**備用：** 下面第 5 節有 12 個常見問題的答案。

---

## 3. 名詞表（看不懂時查這裡）

| Term | 中文 | 白話解釋 | 在 demo 哪裡出現 |
| --- | --- | --- | --- |
| **TOTP** | 一次性驗證碼 | 每 30 秒變一次的 6 位數；用時間 + 共享密鑰算出 | Slide 1、4、5 |
| **WebAuthn** | 網頁認證標準 | 瀏覽器與認證器之間的協定；passkey 和硬體金鑰都用它 | Slide 5、7、8 |
| **Passkey** | 通行金鑰 | 存在裝置裡的數位鑰匙；私鑰不傳給網站 | Slide 2、5 |
| **Platform authenticator** | 平台認證器 | 手機/電腦內建的認證器（Touch ID、Windows Hello） | Slide 5 |
| **Hardware security key** | 硬體安全金鑰 | USB/NFC 小鑰匙；FIDO2 roaming authenticator | Slide 2、5 |
| **RP** | 依賴方 | Relying Party，你登入的網站 | Slide 3、7、8 |
| **Verifier** | 驗證器 | RP 裡負責檢查 challenge/origin/signature 的程式 | Slide 8、11 |
| **Origin** | 網站來源 | scheme + host + port，例如 `https://bank.com` | Slide 2、7、8、11 |
| **RP ID** | 依賴方 ID | 網站的身份，例如 `bank.com`；必須是 origin host 的後綴 | Slide 7、8、11 |
| **Challenge** | 挑戰值 | 伺服器每次產生的隨機值，防重放 | Slide 7、8 |
| **Credential** | 憑證 | 一組公鑰 + credential ID，代表一把鑰匙 | Slide 5、8 |
| **Private key** | 私鑰 | 留在裝置裡，用來簽名 | Slide 5 |
| **Public key** | 公鑰 | 傳給網站，用來驗證簽名 | Slide 5 |
| **Signature** | 簽章 | 用私鑰產生的證明；網站用公鑰驗證 | Slide 7、8 |
| **UP** | 使用者存在 | User Presence：有人在場（碰一下/按一下） | Slide 7、8 |
| **UV** | 使用者驗證 | User Verification：指紋/臉/PIN | Slide 5、7、8 |
| **BE / BS** | 可備份 / 已備份 | Backup Eligible / Backup State | Slide 5、6 |
| **Counter** | 計數器 | 每次簽名遞增；抓落後的 clone | Slide 6、8、10 |
| **Session** | 登入狀態 | 伺服器端的登入紀錄 | Slide 6、9 |
| **Recovery code** | 復原碼 | 一次性備用碼 | Slide 4、9 |
| **Reset token** | 重設權杖 | email reset 的一次性連結 | Slide 9 |
| **Phishing** | 釣魚 | 假網站騙取憑證 | Slide 2、10 |
| **Relay** | 轉送 | 攻擊者把請求即時轉給真網站 | Slide 2、10、11 |
| **Replay** | 重放 | 捕獲資料後再用一次 | Slide 0、10 |
| **strict / permissive** | 嚴格 / 寬鬆 | RP 是否真的比對 origin | Slide 8、11 |
| **KLM** | 人機互動模型 | 估算操作時間的分析模型，不是真人資料 | Slide 12、完整版 |

---

## 4. 實驗結果速查（被問數字時看這裡）

| ID | 情境 | 結果 | 一句話 |
| --- | --- | --- | --- |
| **P1** | 密碼+TOTP 即時 relay | **5/5 攻擊成功** | TOTP 可以被即時轉送 |
| **P1b** | 重放同一組 TOTP | **5/5 防禦成功** | 防重放 ≠ 防釣魚 |
| **P2** | passkey 假 RP ID | **3/3 防禦成功** | 攻擊者沒有可用憑證 |
| **P3** | passkey 嚴格 origin | **0/5 攻擊成功** | 正確 verifier 擋下 relay |
| **P4** | passkey 寬鬆 origin | **5/5 攻擊成功** | 同一個 credential，換 verifier 就失守 |
| **P5** | 硬體金鑰假 RP ID | **3/3 防禦成功** | 攻擊者沒有可用憑證 |
| **P6** | 硬體金鑰嚴格 origin | **0/5 攻擊成功** | 硬體金鑰也一樣 |
| **P7** | 硬體金鑰寬鬆 origin | **5/5 攻擊成功** | 問題在 RP，不在憑證 |
| **R5** | 落後 counter 的 clone | **3/3 被擋** | counter 可偵測 rollback |
| **R6** | 偽造超前 counter 的 clone | **3/3 被接受** | counter 不是 clone detector |
| **R7** | 同步 passkey 非單調 counter | **3/3 被接受** | 同步的取捨 |
| **S1** | 同步 passkey 還原 | **5/5 成功** | 裝置遺失可復原 |
| **S2/S3** | 沒有備份的平台憑證／硬體金鑰 | **3/3 鎖死** | 復原才是弱點 |
| **S4** | 備用硬體金鑰 | **3/3 成功** | 備份金鑰是營運必要 |
| **S5** | 硬體金鑰遺失後用復原碼 | **3/3 成功** | 復原碼是最後一條路 |
| **S6** | 復原碼重複使用 | **3/3 被擋** | 一次性 |
| **S7** | Email reset 不變量 | **3/3 成立** | 一次性、撤銷、輪替 |
| **S8** | 過期 reset token | **3/3 被拒** | 15 分鐘過期 |

---

## 5. 老師可能問的 12 個問題

### Q1. 這個 project 到底在做什麼？

> 我們比較三種登入方式，並且把「釣魚、重放、復原」一起看。  
> 不是只問「哪個比較快」，而是問「哪個系統在被攻擊、裝置遺失後仍然安全」。

### Q2. TOTP 是什麼？跟密碼有什麼不同？

> TOTP 是每 30 秒變一次的 6 位數驗證碼，用時間和共享密鑰算出。  
> 密碼是你記得的東西；TOTP 是 app 產生的東西。兩個都是 bearer secret，誰拿到就能用。

### Q3. Passkey 是什麼？存在哪裡？

> Passkey 是存在裝置裡的數位鑰匙。私鑰留在裝置，公鑰傳給網站。  
> 登入時用指紋/臉/PIN 解鎖，裝置用私鑰簽名，網站用公鑰驗證。

### Q4. Passkey 和硬體金鑰差在哪？

> Passkey 是平台內建、通常可同步備份；硬體金鑰是獨立 USB/NFC 裝置，私鑰不能匯出，通常不能同步。  
> 所以硬體金鑰需要第二把備份金鑰，否則遺失就鎖死（S3）。

### Q5. 什麼是 WebAuthn？

> WebAuthn 是瀏覽器和認證器之間的標準協定。  
> 它定義了 challenge、clientDataJSON、authenticatorData、簽章等格式；passkey 和硬體金鑰都用它。

### Q6. 為什麼 P4 是 5/5？Passkey 不是抗釣魚嗎？

> Passkey 會簽 `clientDataJSON.origin`，但 RP 必須真的比對。  
> P4 的 RP 偷懶，直接相信 client 送來的 origin；同一個 credential、同一個簽章，所以 5/5。這不是密碼學被破解。

### Q7. Counter 是什麼？為什麼 R6 會被接受？

> Counter 是每次簽名遞增的數字。RP 可以檢查新值是否大於舊值，抓「落後」的 clone。  
> 如果 clone 偽造一個更高的值，RP 會接受，這就是 R6。Counter 是 rollback detector，不是 clone detector。

### Q8. 為什麼每個情境只有 3–5 次？

> 這些是確定性的協定情境，不是隨機抽樣的使用者研究。  
> 3–5 次用來暴露 flakiness；Wilson 區間很寬，描述的是二項不確定性，不是母體攻擊率。

### Q9. 為什麼沒有真人資料？

> 我們有完整的 human-subject protocol、問卷與分析流程，放在 `survey/`。  
> 但沒有 ethics approval 與 recruitment，所以不把合成資料當成真人資料。KLM 是分析模型，不是人類量測。

### Q10. 為什麼用虛擬認證器？

> 因為要可重現地模擬裝置遺失、備份、counter rollback、惡意 origin。  
> 協定訊息是真的 WebAuthn；只是硬體運輸層與韌體是模擬的。

### Q11. 這個可以上 production 嗎？

> 不行。AuthLab 是教學/研究 RP：SQLite 單寫入、沒有 email provider、permissive verifier 是 lab-only。  
> Demo 要展示的是 production invariant：RP ID、origin、challenge、UV、counter、recovery state 都必須在 server 端檢查。

### Q12. 一句話總結？

> 同一個 passkey，在 strict verifier 下 0/5 被攻破，在 permissive verifier 下 5/5 被攻破。  
> 抗釣魚不是憑證的屬性，是整個系統的屬性；復原流程是最弱環節。

---

## 6. 30 秒 / 2 分鐘 / 8 分鐘版本

### 30 秒版本

> 這個 project 比較三種登入方式：密碼+TOTP、passkey、硬體金鑰。  
> 我們發現 passkey 和硬體金鑰不是自動抗釣魚，RP 必須檢查 origin；同一個 credential，strict 0/5、permissive 5/5。  
> 另外，復原流程是最弱環節；所以我們把登入和復原一起設計、一起測試。

### 2 分鐘版本

> 我們做了一個 testbed AuthLab，用真實 Chrome 虛擬認證器跑 WebAuthn。  
> 三種方法：密碼+TOTP、passkey、硬體金鑰。  
> 三個問題：即時釣魚、重放、復原。  
> 25 個情境，P/R/S/U 四組。  
> 最重要的結果：P1 TOTP relay 5/5；P3 passkey strict 0/5；P4 permissive 5/5；R5/R6 顯示 counter 只抓落後 clone；S1 同步還原 5/5。  
> 結論：verifier 正確性與復原流程，才是帳號安全的關鍵。

### 8 分鐘版本

> 就是這份講稿的 Slide 1–13。  
> 如果時間不夠，優先講 Slide 2、8、10、11、12。

---

## 7. 上台練習 checklist

- [ ] 先念一次 30 秒版本，確認自己知道 project 在做什麼。
- [ ] 練習 Slide 2：能用自己的話解釋 TOTP 沒有 origin。
- [ ] 練習 Slide 8：能指出 origin、rpIdHash、UP/UV。
- [ ] 練習 Slide 10：能解釋 P4 不是 passkey 被破解。
- [ ] 練習 Slide 11：能解釋 strict vs permissive。
- [ ] 準備好 fallback：live P3/P4 失敗就指截圖。
- [ ] 準備好 Q&A 第 5 節，至少看過 Q6、Q7、Q11。

---

## 8. 收尾句

> 這個 project 不是要證明「passkey 一定安全」，而是要說：安全是整個系統的屬性。  
> Credential 只是其中一塊；verifier 的正確性、復原流程的單次性與撤銷，才是決定帳號會不會被接管的關鍵。謝謝。
