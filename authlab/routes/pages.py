from __future__ import annotations

import json
from urllib.parse import urlparse

from flask import (
    Blueprint, current_app, jsonify, redirect, render_template, request,
    url_for,
)

from ..db import query_all, query_one
from ..i18n import COOKIE_NAME, normalize_locale
from ..security import current_user, require_login

bp = Blueprint("pages", __name__)


@bp.get("/language/<lang>")
def language(lang: str):
    """Persist the interface language and return to the current page."""
    locale = normalize_locale(lang)

    # The app sends ``Referrer-Policy: no-referrer``, so the toggle passes an
    # explicit same-site return path. Only a local absolute path is accepted.
    requested = request.args.get("next") or ""
    referrer = request.referrer or ""
    target = url_for("pages.index")

    if (requested.startswith("/") and not requested.startswith("//")
            and "\r" not in requested and "\n" not in requested):
        target = requested
    elif referrer:
        parsed = urlparse(referrer)
        if parsed.netloc == request.host:
            target = parsed.path or url_for("pages.index")
            if parsed.query:
                target = f"{target}?{parsed.query}"

    response = redirect(target)
    response.set_cookie(
        COOKIE_NAME,
        locale,
        max_age=60 * 60 * 24 * 365,
        samesite="Lax",
        httponly=True,
        secure=request.is_secure,
    )
    return response


@bp.get("/")
def index():
    return render_template("index.html")


@bp.get("/dashboard")
@require_login
def dashboard():
    user = current_user()
    uid = user["user_id"]
    credentials = query_all(
        "SELECT * FROM credentials WHERE user_id = ? ORDER BY created_at", (uid,)
    )
    sessions = query_all(
        "SELECT method, created_at, expires_at, ip, revoked FROM sessions"
        " WHERE user_id = ? ORDER BY created_at DESC LIMIT 20",
        (uid,),
    )
    audit = query_all(
        "SELECT * FROM audit_log WHERE user_id = ? ORDER BY ts DESC LIMIT 25", (uid,)
    )
    recovery_left = query_one(
        "SELECT COUNT(*) AS n FROM recovery_codes WHERE user_id = ? AND used_at IS NULL",
        (uid,),
    )["n"]
    return render_template(
        "dashboard.html",
        user=user,
        credentials=credentials,
        sessions=sessions,
        audit=audit,
        recovery_left=recovery_left,
        lab_mode=current_app.config["LAB_MODE"],
    )


@bp.get("/protocol")
@require_login
def protocol():
    """Show the decoded protocol inputs and verifier checks for this user."""
    user = current_user()
    rows = query_all(
        "SELECT * FROM ceremonies WHERE user_id = ? ORDER BY ts DESC LIMIT 20",
        (user["user_id"],),
    )
    entries = []
    for row in rows:
        item = dict(row)
        try:
            payload = json.loads(item.pop("payload"))
        except (TypeError, ValueError):
            payload = {}
        entries.append({"row": item, "payload": payload})

    selected = entries[0] if entries else None
    wanted = request.args.get("id", type=int)
    if wanted is not None:
        for entry in entries:
            if entry["row"]["id"] == wanted:
                selected = entry
                break

    raw_json = (
        json.dumps(selected["payload"], indent=2, ensure_ascii=False)
        if selected else ""
    )
    config = {
        "rp_id": current_app.config["RP_ID"],
        "origins": current_app.config["ORIGINS"],
        "counter_policy": current_app.config["COUNTER_POLICY"],
        "flow_ttl": current_app.config["FLOW_TTL"],
        "lab_mode": current_app.config["LAB_MODE"],
    }
    return render_template(
        "protocol.html", entries=entries, selected=selected,
        raw_json=raw_json, cfg=config,
    )


@bp.get("/healthz")
def healthz():
    """Liveness/readiness probe for container and platform deployments."""
    try:
        query_one("SELECT 1 AS ok")
        db_ok = True
    except Exception:
        db_ok = False
    return (
        jsonify(ok=db_ok, service="authlab",
                rp_id=current_app.config["RP_ID"]),
        200 if db_ok else 503,
    )


@bp.get("/lab")
def lab():
    return render_template(
        "lab.html",
        lab_mode=current_app.config["LAB_MODE"],
        rp_id=current_app.config["RP_ID"],
        origins=current_app.config["ORIGINS"],
        counter_policy=current_app.config["COUNTER_POLICY"],
    )
