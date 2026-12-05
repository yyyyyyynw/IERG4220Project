# Deploying AuthLab

AuthLab is a WebAuthn relying party. A deployment is only usable if the
browser origin and the RP ID line up:

| Deployment | RP ID | Origin |
| --- | --- | --- |
| Local (default) | `localhost` | `http://localhost:5010` |
| Docker on this machine | `localhost` | `http://localhost:8000` |
| Render | `<service>.onrender.com` | `https://<service>.onrender.com` |
| Custom domain | `auth.example.com` | `https://auth.example.com` |

`http://127.0.0.1` is **not** the same origin as `http://localhost`; use the
name that matches `AUTHLAB_RP_ID`. HTTPS is mandatory everywhere except
`localhost`.

---

## Option A — Render (one-click from GitHub)

The repository contains `render.yaml`, `Dockerfile`, and a `/healthz` probe.

1. Push this repository to GitHub.
2. In Render: **New → Blueprint**, select the repository, and apply.
3. Render builds the Docker image and starts one process.
4. Open the generated URL `https://<service>.onrender.com`.
5. Register an account and add a passkey.

`authlab/__init__.py` derives the RP ID and origin from
`RENDER_EXTERNAL_HOSTNAME` when `AUTHLAB_RP_ID` / `AUTHLAB_ORIGINS` are unset,
so the default onrender.com URL works without extra configuration.

For a custom domain, set either:

```text
AUTHLAB_PUBLIC_HOST = auth.example.com
```

or set both explicitly:

```text
AUTHLAB_RP_ID  = auth.example.com
AUTHLAB_ORIGINS = https://auth.example.com
```

Then redeploy. Point the DNS record at Render before testing WebAuthn.

> **Free instances are ephemeral.** The SQLite file lives in the container
> filesystem (`/data`) and disappears when the instance restarts. For a
> persistent demo, attach a disk mounted at `/data` (paid plan) and set
> `AUTHLAB_DB=/data/authlab.sqlite3`.

---

## Option B — Docker on a laptop or VM

```bash
docker build -t authlab .
docker run --rm -p 8000:8000 \
  -e AUTHLAB_RP_ID=localhost \
  -e AUTHLAB_ORIGINS=http://localhost:8000 \
  -e AUTHLAB_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')" \
  -v authlab-data:/data \
  authlab
```

Open `http://localhost:8000`. The volume keeps the SQLite database across
container restarts.

To put it behind a TLS-terminating reverse proxy (Caddy example):

```caddyfile
auth.example.com {
    reverse_proxy 127.0.0.1:8000
}
```

```bash
docker run --rm -p 127.0.0.1:8000:8000 \
  -e AUTHLAB_RP_ID=auth.example.com \
  -e AUTHLAB_ORIGINS=https://auth.example.com \
  -e AUTHLAB_BEHIND_PROXY=1 \
  -e AUTHLAB_SECRET_KEY="<random>" \
  -v authlab-data:/data \
  authlab
```

`AUTHLAB_BEHIND_PROXY=1` enables Werkzeug `ProxyFix` for exactly one proxy hop.
Without it, Flask sees plain HTTP, secure cookies are not marked secure, and
generated reset links use `http://`.

---

## Option C — Fly.io

```bash
fly launch --no-deploy
fly volumes create authlab_data --size 1
fly secrets set AUTHLAB_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
fly secrets set AUTHLAB_RP_ID=<app>.fly.dev AUTHLAB_ORIGINS=https://<app>.fly.dev AUTHLAB_BEHIND_PROXY=1 AUTHLAB_DB=/data/authlab.sqlite3
fly deploy
```

Mount the volume at `/data` in `fly.toml`. Use one machine/process while the
database is SQLite.

---

## Environment variables

| Variable | Default | Meaning |
| --- | --- | --- |
| `AUTHLAB_DB` | `./authlab.sqlite3` | SQLite path; use a persistent volume in production |
| `AUTHLAB_RP_ID` | `localhost` | WebAuthn RP ID; must be a suffix of the origin host |
| `AUTHLAB_ORIGINS` | `http://localhost:5010,http://127.0.0.1:5010` | Comma-separated exact origin allowlist |
| `AUTHLAB_PUBLIC_HOST` | unset | Derive RP ID/origin for a single public hostname (no scheme or port) |
| `AUTHLAB_BEHIND_PROXY` | `0` | Trust `X-Forwarded-*` from one TLS proxy |
| `AUTHLAB_SECRET_KEY` | dev value | Sign/encrypt Flask session state; must be random |
| `AUTHLAB_LAB` | `0` | Enable token-guarded `/lab/*` instrumentation |
| `AUTHLAB_SHOW_RECOVERY_LINK` | `1` | Show the demo reset link instead of sending email |
| `AUTHLAB_SESSION_TTL` | `28800` | Session lifetime in seconds |
| `AUTHLAB_COUNTER_POLICY` | `strict` | Signature-counter policy for hardware keys |
| `PORT` | `8000` | Port used by the container command |

Set `AUTHLAB_SHOW_RECOVERY_LINK=0` and `AUTHLAB_LAB=0` on any public instance.
The hosted demo still demonstrates TOTP, passkeys, the protocol inspector, and
the counter policy; the email-reset link is a local-only convenience.

---

## Operational checklist

- [ ] `AUTHLAB_SECRET_KEY` is random and not the repository default.
- [ ] `AUTHLAB_LAB=0` and `AUTHLAB_SHOW_RECOVERY_LINK=0` on the public instance.
- [ ] `AUTHLAB_RP_ID` is exactly the origin host (no scheme, no port).
- [ ] `AUTHLAB_ORIGINS` contains the exact `https://` origin.
- [ ] `/healthz` returns `{"ok": true, ...}`.
- [ ] A passkey registration and login work on the public URL.
- [ ] `/protocol` shows the latest ceremony for the logged-in user.
- [ ] The database volume is backed up; SQLite needs one writer.
- [ ] Rate limits are acceptable for the demo; add a reverse-proxy limit for
      internet-facing use.

## Common failures

| Symptom | Cause | Fix |
| --- | --- | --- |
| `SecurityError` / `NotAllowedError` on passkey creation | RP ID is not a suffix of the origin host, or the page is not a secure context | Check `AUTHLAB_RP_ID` and use `https://` or `localhost` |
| Passkey works but login fails | Origin allowlist does not contain the exact origin | Add the full origin including scheme and port |
| Reset link points at `http://` behind a proxy | Proxy headers not trusted | Set `AUTHLAB_BEHIND_PROXY=1` |
| Cookie is not sent over HTTPS | `ProxyFix` missing or wrong RP/origin | Same fix; check `/protocol` and browser devtools |
| Accounts vanish after a restart | Free instance with ephemeral disk | Attach a volume and set `AUTHLAB_DB=/data/authlab.sqlite3` |
| 502 from the platform | App not listening on `$PORT` | Use the provided `Dockerfile` command |

---

## 中文快速版

1. 把 repo push 到 GitHub。
2. Render → **New → Blueprint** → 選這個 repo → Apply。
3. 開 `https://<service>.onrender.com`，建立帳號、新增 passkey。
4. 自訂網域：設 `AUTHLAB_PUBLIC_HOST=auth.example.com`，或同時設
   `AUTHLAB_RP_ID` 與 `AUTHLAB_ORIGINS`，然後重新部署。
5. 免費方案重啟後資料會消失；要保留帳號就掛一個 `/data` volume，並設
   `AUTHLAB_DB=/data/authlab.sqlite3`。
6. 公開實例請保持 `AUTHLAB_LAB=0`、`AUTHLAB_SHOW_RECOVERY_LINK=0`。