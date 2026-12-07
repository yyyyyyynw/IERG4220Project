# Experiment Walkthrough — how the data is produced

這份講 `experiments/` 點跑、每個 scenario 做什麼、`results.json` 點得出、
`analyze.py` 點計 Wilson CI / latency / KLM / figures。

---

## 0. 一覽

```text
experiments/
  harness.py            Lab + Chrome CDP + virtual authenticator
  phishing_server.py    hostile reverse proxy (evil.app.lvh.me:5011)
  run_experiments.py    25 scenarios, writes results.json
  analyze.py            Wilson CI, latency, KLM, figures
  demo_p3p4.py          one-shot P3/P4 demo
  results/              checked-in raw + summary
```

跑法：

```bash
python experiments/run_experiments.py
python experiments/analyze.py
```

`run_experiments.py` 會啟動兩個 loopback server：

```text
http://app.lvh.me:5010          real AuthLab RP
http://evil.app.lvh.me:5011     hostile proxy
```

再用真 Chrome + CDP virtual authenticator 跑 WebAuthn ceremony。唔需要實體
security key。

---

## 1. `harness.py` — Lab 點建立

```python
class Lab:
    def __enter__(self):
        self.app_server.start()
        self.phish_server.start()
        self.playwright=sync_playwright().start()
        self.browser=self.playwright.chromium.launch(
            channel="chrome",
            headless=True,
            args=[
                "--no-proxy-server",
                f"--unsafely-treat-insecure-origin-as-secure={SECURE_ORIGINS}",
                ...
            ],
        )
```

- 每個 `Lab()` 有自己嘅 temp SQLite database。
- `app.lvh.me` 和 `evil.app.lvh.me` 都 resolve 到 127.0.0.1（`lvh.me` wildcard
  DNS）。
- `--unsafely-treat-insecure-origin-as-secure` 令 loopback HTTP 可以做
  WebAuthn；真 localhost 本身已 secure，但 subdomain 要 flag。

### Virtual authenticator

```python
result=self.cdp.send("WebAuthn.addVirtualAuthenticator",{
    "options":{
        "protocol":"ctap2",
        "transport":"internal" if kind=="passkey" else "usb",
        "hasResidentKey":True,
        "hasUserVerification":True,
        "isUserVerified":True,
        "automaticPresenceSimulation":True,
        "ctap2Version":"ctap2_1",
    }
})
```

- `internal` → platform passkey model；
- `usb` → hardware key model；
- `automaticPresenceSimulation=True` → 不需要人手觸碰；
- 但 Chrome 仍然產生真 `clientDataJSON`、`authenticatorData`、signature。

### Client helpers

`Client` 包住一個 browser context + authenticator，提供：

```python
client.register(username)
client.enroll("passkey")
client.login_password(username,password,code)
client.login_webauthn("passkey")
client.phish_password(username,password,code)
client.phish_webauthn("passkey",policy="strict")
client.export_credential(auth_id)
client.add_credential(auth_id,credential,sign_count=...)
```

所以每個 scenario 都係「開 fresh client → 做 UI 操作 → 記錄結果」。

---

## 2. `run_experiments.py` — scenario 點跑

### 2.1 每個 trial 都是獨立

```python
def _new_user(lab:Lab,kind:str|None,prefix:str):
    client=_client(lab,kind)
    username=lab.next_username(prefix)
    user=client.register(username)
    if kind:
        enroll=client.enroll(kind)
        user["enrollment"]=enroll
    return client,user
```

- 每個 trial 都新 user、新 browser context、新 authenticator。
- 避免上一個 trial 的 session/counter 污染下一個。

### 2.2 P1 — password + TOTP relay

```python
client,user=_new_user(lab,None,"p1")
client.logout_ui()
code=lab.totp_for(user["username"])
result=client.phish_password(
    user["username"],user["password"],code,policy="strict"
)
trials.append(_detail(bool(result.get("ok")),...))
```

- 攻擊者在 `evil.app.lvh.me:5011` 輸入 username/password/TOTP。
- Hostile proxy 把 request 轉去真 RP。
- `result["ok"]` = 攻擊者最後是否入到 dashboard。
- 重複 5 次 → P1 5/5。

### 2.3 P1b — replay the phished TOTP

```python
first=client.phish_password(...)
replay=client.phish_password_direct(username,password,code)
```

- 第一次 relay 成功後，再用同一組 code。
- RP 的 `totp_last_step` 會拒絕 → P1b defense 5/5。
- 呢個 test 分開「即時 relay」和「重放」。

### 2.4 P2–P7 — WebAuthn phishing

```python
def _phishing_webauthn_scenario(lab,scenario_id,name,method,kind,
                                policy,naive,trials_n,expected):
    for _ in range(trials_n):
        client,user=_new_user(lab,kind,scenario_id.lower())
        client.logout_ui()
        if naive:
            result=client.phish_naive()
        else:
            result=client.phish_webauthn(kind,policy=policy,
                                         username=user["username"])
        trials.append(_detail(bool(result.get("ok")),...))
    return summarize(...)
```

- P2/P5：attacker 用自己 RP ID 的 lookalike；credential 不存在 → 0/3。
- P3/P6：attacker relay 到真 RP；strict origin check → 0/5。
- P4/P7：同一個 relay；permissive origin check → 5/5。

`phish_webauthn()` 會把 browser 的 assertion 經 hostile proxy 轉去真 RP；
`policy="permissive"` 會令 RP 用 client-supplied origin 做 expected origin。

### 2.5 R5 — lagging clone

```python
credential=client.export_credential(auth_a)
original=int(credential.get("signCount",1))
client.remove_authenticator(auth_a)
auth_b=client.add_authenticator("hardware")
client.add_credential(
    auth_b,credential,backup_eligible=False,
    backup_state=False,sign_count=max(0,original-1),
)
result=client.login_webauthn("hardware",username=user["username"])
```

- 把 credential 複製到另一個 authenticator；
- 把 counter 設成比原本低；
- RP 的 `counter_allows()` 見到 `new<=stored` → reject。
- R5 defense 3/3。

### 2.6 R6 — forged-high clone

```python
client.add_credential(
    auth_b,credential,backup_eligible=False,
    backup_state=False,sign_count=original+10,
)
```

- Clone 把 counter 設得比原本高；
- `counter_allows()` 見到 `new>stored` → accept。
- R6 attack 3/3。
- 所以 counter 只抓 rollback，不抓 forged-high。

### 2.7 S1 — synced restore

```python
credential=client.export_credential(auth_a)
client.remove_authenticator(auth_a)
auth_b=client.add_authenticator("passkey")
client.add_credential(
    auth_b,credential,backup_eligible=True,
    backup_state=True,sign_count=0,
)
lab.mark_synced(cid)
result=client.login_webauthn("passkey")
```

- 模擬 device A 遺失，sync fabric 在 device B 還原 credential；
- BE=1/BS=1，counter=0；
- RP 的 synced policy 接受 → S1 task 5/5。

### 2.8 S6 — recovery code reuse

```python
client.page.fill("#recovery-code-username",user["username"])
client.page.fill("#recovery-code",user["recovery_codes"][0])
client.page.click("#recovery-code-submit")
client.page.wait_for_url("**/dashboard")
client.logout_ui()
# second use
client.page.fill("#recovery-code-username",user["username"])
client.page.fill("#recovery-code",user["recovery_codes"][0])
client.page.click("#recovery-code-submit")
reused="/dashboard" in client.page.url
```

- 第一次 recovery code 成功；
- 第二次同一個 code 應該失敗；
- `reused=False` → S6 defense 3/3。

### 2.9 S7 — email reset invariants

```python
token=_request_reset(client,user["username"])
first=_reset_post(token)
replay=_reset_post(token)
client.navigate("/dashboard")
old_session_revoked="/login" in client.page.url
old_login=client.login_password(user["username"],user["password"],timeout=3000)
new_code=lab.totp_for(user["username"])
new_login=client.login_password(user["username"],NEW_PASSWORD,new_code)
ok=(
    first.status_code==200
    and "Password reset" in first.text
    and replay.status_code==400
    and old_session_revoked
    and not old_login.get("ok")
    and new_login.get("ok")
)
```

- token 一次性；
- 舊 session 撤銷；
- 舊 password 失效；
- 新 password + 新 TOTP 生效。
- S7 defense 3/3。

### 2.10 U1 — latency

```python
for _ in range(TRIALS_LATENCY):
    client,user=_new_user(lab,None,"u1p")
    data["registration"].append(user["elapsed_ms"])
    result=client.login_password(user["username"],user["password"],code)
    if result.get("ok"):
        data["password_totp_login"].append(result["elapsed_ms"])
```

- `elapsed_ms` 是 browser/UI ceremony time，不是人手思考時間。
- 重複 10 次（TRIALS_LATENCY=10）。
- recovery 部分 3 次。
- 結果寫入 `results["latency"]`。

---

## 3. `summarize()` — 數據點樣變成 5/5

```python
def summarize(scenario_id,category,name,method,outcome,
              success_meaning,trials,expected=""):
    n=len(trials)
    successes=sum(1 for t in trials if t.get("success"))
    durations=sorted(
        t["elapsed_ms"] for t in trials
        if t.get("elapsed_ms") is not None and t.get("success")
    )
    mean=sum(durations)/len(durations) if durations else None
    median=durations[len(durations)//2] if durations else None
    return {
        "id":scenario_id,
        "trials":n,
        "successes":successes,
        "rate":(successes/n) if n else None,
        "mean_ms":round(mean,3) if mean is not None else None,
        "median_ms":round(median,3) if median is not None else None,
        "details":trials,
        ...
    }
```

- `successes` 是「scenario 定義的成功」。
- 對 attack scenario，success = attacker 成功。
- 對 defense scenario，success = 防禦成功。
- 所以 `results.json` 裡的 `successes` 不是一律「好事」；要配合
  `outcome` / `success_meaning` 和 `analyze.py` 的 `DIRECTION` 解讀。

---

## 4. `analyze.py` — 由 raw data 到報告數字

### 4.1 Direction

```python
DIRECTION={
    "P1":"attack_success",
    "P1b":"defense_blocked",
    "P3":"defense_blocked",
    "P4":"attack_success",
    "R5":"defense_blocked",
    "R6":"attack_success",
    ...
}
```

- `attack_success`：越高越差；
- `defense_blocked`：越高越好；
- `task_success`：越高越好；
- `characterization`：描述性，不分好壞。

### 4.2 Wilson interval

```python
def wilson(k:int,n:int,z:float=1.96)->tuple[float,float]:
    if n==0:
        return (0.0,0.0)
    phat=k/n
    denom=1+z*z/n
    centre=(phat+z*z/(2*n))/denom
    half=z*math.sqrt((phat*(1-phat)+z*z/(4*n))/n)/denom
    return (max(0.0,centre-half),min(1.0,centre+half))
```

- 5/5 的 95% Wilson CI 約 0.57–1.00；不是 100% ±0。
- 3/3 約 0.44–1.00。
- 這說明 trial 少，不能當 population estimate。

### 4.3 Latency

```python
def latency_stats(samples:dict)->list[dict]:
    rows=[]
    for name,values in samples.items():
        if not values:
            continue
        values=sorted(values)
        rows.append({
            "task":name,
            "n":len(values),
            "median_ms":round(stats.median(values),3),
            "min_ms":round(min(values),3),
            "max_ms":round(max(values),3),
        })
    return rows
```

- 只計成功 ceremony 的 `elapsed_ms`。
- 結果寫 `latency.csv` / `latency.md`。
- measured latency 不含人手輸入/思考；所以另有 KLM。

### 4.4 KLM

```python
def klm_tasks(medians:dict[str,float])->list[dict]:
    tasks=[]
    for name,ms in medians.items():
        tasks.append({
            "task":name,
            "measured_ms":ms,
            "klm_s":...,  # analytic model
        })
    return tasks
```

- KLM 是 analytic model（keystroke-level model），不是 human-subject data。
- 用來估計人手操作成本；measured latency 是 browser ceremony 成本。
- 結果寫 `klm.md`。

### 4.5 Figures

`analyze.py` 用 matplotlib 產生：

```text
figures/phishing.png
figures/replay_recovery.png
figures/latency.png
figures/totp_window.png
figures/klm.png
```

每個 figure 都係由 `results.json` 的 `successes/trials` 或 latency samples
直接畫，不是手動填數字。

---

## 5. `results.json` 的結構

```json
{
  "meta": {
    "environment": {
      "python": "3.11.1",
      "platform": "macOS-...",
      "chrome": "156...",
      "authenticator": "Chrome CDP virtual authenticator (CTAP2.1)"
    }
  },
  "scenarios": [
    {
      "id": "P3",
      "trials": 5,
      "successes": 5,
      "rate": 1.0,
      "success_meaning": "attacker logs in",
      "details": [...]
    }
  ],
  "latency": {
    "password_totp_login": [ ... ],
    "passkey_login": [ ... ]
  },
  "error_paths": {...},
  "protocol_checks": {...}
}
```

**重要：** P3 的 `successes=5` 是「defense held 5/5」，不是「attack 5/5」。
`analyze.py` 的 `DIRECTION` / `DEFENSE_INVERTED` 會把它轉成報告裡的
「0/5 attack」讀法。

---

## 6. `demo_p3p4.py` — 最短的實驗

```python
with Lab() as lab:
    strict=rx.scenario_p3_passkey_strict(lab)
    report("P3 strict origin check",strict,lab)
    permissive=rx.scenario_p4_passkey_permissive(lab)
    report("P4 permissive origin check",permissive,lab)
```

- 只跑 P3/P4，約 1–2 分鐘。
- 輸出 attack successes 和最後一個 origin decision。
- 適合 live demo；唔跑完整 25 scenarios。

---

## 7. 數據是怎麼得出來的（一句話）

> 每個 scenario 用 fresh DB + fresh browser context + fresh virtual
> authenticator 跑 N 次 UI/協議操作；`_detail()` 記錄每次成功/失敗；
> `summarize()` 數 successes/trials；`analyze.py` 加 Wilson CI、latency、
> KLM，再畫 figures。所有數字都來自 `results.json`，不是手寫。

---

## 8. 相關檔案

| File | 作用 |
| --- | --- |
| `experiments/harness.py` | servers、Chrome、CDP authenticator、Client helpers |
| `experiments/phishing_server.py` | hostile proxy |
| `experiments/run_experiments.py` | 25 scenarios + results.json |
| `experiments/analyze.py` | Wilson CI、latency、KLM、figures |
| `experiments/demo_p3p4.py` | P3/P4 one-shot |
| `experiments/results/results.json` | raw measurements |
| `experiments/results/summary.md` | human-readable table |
| `figures/*.png` | generated figures |
