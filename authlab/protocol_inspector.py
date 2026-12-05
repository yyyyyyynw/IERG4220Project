"""Decode WebAuthn ceremonies into an inspectable protocol record.

The experiment harness proves *that* a verifier rejects or accepts an
assertion.  This module answers *why*: it keeps the decoded
``clientDataJSON`` and ``authenticatorData`` for the last ceremonies and
turns each verifier check into a pass/fail row.

Nothing here makes a security decision.  It only records the inputs and the
decision that the authentication code already made, so the result can be shown
in the UI (``/protocol``) and used in tests.  Recording is best-effort: a
failure to decode a ceremony must never break login.
"""
from __future__ import annotations

import hashlib
import json

from flask import current_app
from webauthn.helpers import (
    aaguid_to_string,
    base64url_to_bytes,
    bytes_to_base64url,
    parse_attestation_object,
    parse_authenticator_data,
)

from .db import execute
from .security import now, parse_client_data


# ---------------------------------------------------------------------------
# Decoders
# ---------------------------------------------------------------------------

def _b64u(value: str | None) -> bytes | None:
    if not value:
        return None
    try:
        return base64url_to_bytes(value)
    except Exception:
        return None


def _b64u_norm(value: str | None) -> str:
    return (value or "").rstrip("=")


def authenticator_data_of(credential: dict) -> dict | None:
    """Return the decoded authenticatorData for reg or auth credentials.

    Registration credentials carry ``attestationObject`` (CBOR) rather than
    ``authenticatorData``; py_webauthn already has a parser for both.
    """
    response = (credential or {}).get("response") or {}
    try:
        if response.get("authenticatorData"):
            data = parse_authenticator_data(
                base64url_to_bytes(response["authenticatorData"])
            )
        elif response.get("attestationObject"):
            attestation = parse_attestation_object(
                base64url_to_bytes(response["attestationObject"])
            )
            data = attestation.auth_data
        else:
            return None
    except Exception:
        return None

    flags = data.flags
    attested = data.attested_credential_data
    return {
        "rp_id_hash": data.rp_id_hash.hex(),
        "sign_count": data.sign_count,
        "flags": {
            "up": bool(flags.up),
            "uv": bool(flags.uv),
            "be": bool(flags.be),
            "bs": bool(flags.bs),
            "at": bool(flags.at),
            "ed": bool(flags.ed),
        },
        "aaguid": (
            aaguid_to_string(attested.aaguid) if attested is not None else None
        ),
        "credential_id": (
            bytes_to_base64url(attested.credential_id)
            if attested is not None else None
        ),
    }


def credential_id_of(credential: dict) -> str | None:
    if not isinstance(credential, dict):
        return None
    return credential.get("id") or credential.get("rawId")


def expected_rp_id_hash(rp_id: str) -> str:
    return hashlib.sha256(rp_id.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Decision table
# ---------------------------------------------------------------------------

def _check(check_id: str, status: str, *, expected=None, observed=None,
           note: str | None = None) -> dict:
    return {
        "id": check_id,
        "status": status,          # pass | fail | skip
        "expected": expected,
        "observed": observed,
        "note": note,
    }


def _flow_value(flow, key: str):
    if flow is None:
        return None
    try:
        return flow[key]
    except (KeyError, IndexError, TypeError):
        return None


def inspect_ceremony(
    *,
    purpose: str,
    kind: str,
    policy: str,
    flow,
    credential: dict | None,
    expected_rp_id: str,
    policy_origins: list[str],
    strict_origins: list[str] | None = None,
    verdict: str,
    error: str | None = None,
    signature_ok: bool | None = None,
    account_ok: bool | None = None,
    credential_new: bool | None = None,
    counter: dict | None = None,
) -> dict:
    """Build a JSON-serialisable record of one registration or assertion."""
    credential = credential if isinstance(credential, dict) else {}
    client = parse_client_data(credential)
    auth = authenticator_data_of(credential)

    strict_origins = list(strict_origins or policy_origins or [])
    policy_origins = list(policy_origins or [])
    expected_type = "webauthn.create" if purpose == "register" else "webauthn.get"
    expected_hash = expected_rp_id_hash(expected_rp_id)

    checks: list[dict] = []

    # 1. The server-side flow is the only place a challenge can come from.
    flow_ok = flow is not None and _flow_value(flow, "used") in (0, None)
    checks.append(_check(
        "flow_single_use",
        "pass" if flow_ok else "fail",
        expected="unused, unexpired, purpose=%s" % purpose,
        observed=(
            "flow consumed once" if flow_ok else "missing, used, or expired"
        ),
    ))

    # 2. clientData.type
    client_type = client.get("type")
    checks.append(_check(
        "client_type",
        "pass" if client_type == expected_type else "fail",
        expected=expected_type,
        observed=client_type or "—",
    ))

    # 3. challenge
    stored_challenge = _flow_value(flow, "challenge")
    client_challenge = client.get("challenge")
    challenge_ok = (
        stored_challenge is not None
        and _b64u_norm(client_challenge) == _b64u_norm(stored_challenge)
    )
    checks.append(_check(
        "challenge",
        "pass" if challenge_ok else ("fail" if stored_challenge else "skip"),
        expected=_short(stored_challenge),
        observed=_short(client_challenge),
    ))

    # 4. origin allowlist.  Under the deliberately permissive lab policy the
    # verifier substitutes the client-supplied origin; record that honestly.
    client_origin = client.get("origin")
    policy_ok = client_origin in policy_origins
    strict_ok = client_origin in strict_origins
    origin_note = None
    if policy == "permissive" and policy_ok and not strict_ok:
        origin_note = "permissive_origin"
    checks.append(_check(
        "origin",
        "pass" if policy_ok else "fail",
        expected=", ".join(strict_origins) or "—",
        observed=client_origin or "—",
        note=origin_note,
    ))

    # 5. rpIdHash
    if auth is None:
        checks.append(_check("rp_id_hash", "skip", expected=expected_hash,
                             observed="—"))
    else:
        rp_ok = auth["rp_id_hash"] == expected_hash
        checks.append(_check(
            "rp_id_hash",
            "pass" if rp_ok else "fail",
            expected=expected_hash,
            observed=auth["rp_id_hash"],
        ))

    # 6-7. UP / UV flags
    flags = (auth or {}).get("flags") or {}
    checks.append(_check(
        "user_presence",
        "pass" if flags.get("up") else ("fail" if auth else "skip"),
        expected="UP=1",
        observed=_flag(auth, "up"),
    ))
    checks.append(_check(
        "user_verification",
        "pass" if flags.get("uv") else ("fail" if auth else "skip"),
        expected="UV=1 (required)",
        observed=_flag(auth, "uv"),
    ))

    # 8. Signature.  When verification failed earlier we may not know whether
    # the signature itself was checked; mark it skip rather than pass/fail.
    if signature_ok is None:
        checks.append(_check("signature", "skip", expected="valid ECDSA/RSA",
                             observed="not reached"))
    else:
        checks.append(_check(
            "signature",
            "pass" if signature_ok else "fail",
            expected="valid ECDSA/RSA",
            observed="verified" if signature_ok else (error or "invalid"),
        ))

    # 9. Account binding (credential owner / userHandle).
    if account_ok is None:
        checks.append(_check("account_binding", "skip",
                             expected="credential owner == account"))
    else:
        checks.append(_check(
            "account_binding",
            "pass" if account_ok else "fail",
            expected="credential owner == account",
            observed="matched" if account_ok else "mismatch",
        ))

    # 10. Counter policy
    if counter is None:
        checks.append(_check("counter", "skip",
                             expected="n/a for registration"))
    else:
        checks.append(_check(
            "counter",
            "pass" if counter.get("ok") else "fail",
            expected="stored=%s → new>stored (%s)" % (
                counter.get("stored"), counter.get("policy")),
            observed="new=%s (%s)" % (
                counter.get("new"), counter.get("reason")),
        ))

    # 11. Registration only: credential must not already exist.
    if credential_new is None:
        checks.append(_check("credential_new", "skip",
                             expected="n/a for authentication"))
    else:
        checks.append(_check(
            "credential_new",
            "pass" if credential_new else "fail",
            expected="credential ID not already registered",
            observed="new" if credential_new else "duplicate",
        ))

    return {
        "ts": now(),
        "purpose": purpose,
        "kind": kind,
        "policy": policy,
        "verdict": verdict,
        "error": error,
        "expected": {
            "rp_id": expected_rp_id,
            "origins": policy_origins,
            "strict_origins": strict_origins,
            "user_verification": "required",
        },
        "client": {
            "type": client.get("type"),
            "challenge": client.get("challenge"),
            "origin": client.get("origin"),
            "cross_origin": client.get("crossOrigin"),
        },
        "auth_data": auth,
        "credential_id": credential_id_of(credential),
        "counter": counter,
        "checks": checks,
    }


def _short(value: str | None, limit: int = 28) -> str:
    if not value:
        return "—"
    return value if len(value) <= limit else value[:limit] + "…"


def _flag(auth: dict | None, name: str) -> str:
    if not auth:
        return "—"
    return "1" if (auth.get("flags") or {}).get(name) else "0"


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------

def record_ceremony(
    *,
    user_id: int | None,
    username: str | None,
    purpose: str,
    kind: str,
    policy: str,
    flow,
    credential: dict | None,
    expected_rp_id: str,
    policy_origins: list[str],
    strict_origins: list[str] | None,
    verdict: str,
    error: str | None = None,
    **kwargs,
) -> None:
    """Best-effort insert; inspection must never break authentication."""
    try:
        payload = inspect_ceremony(
            purpose=purpose,
            kind=kind,
            policy=policy,
            flow=flow,
            credential=credential,
            expected_rp_id=expected_rp_id,
            policy_origins=policy_origins,
            strict_origins=strict_origins,
            verdict=verdict,
            error=error,
            **kwargs,
        )
        execute(
            "INSERT INTO ceremonies(ts, user_id, username, purpose, kind,"
            " policy, verdict, error, credential_id, payload)"
            " VALUES (?,?,?,?,?,?,?,?,?,?)",
            (
                payload["ts"], user_id, username, purpose, kind, policy,
                verdict, error, payload["credential_id"],
                json.dumps(payload, ensure_ascii=False),
            ),
        )
    except Exception:
        current_app.logger.exception("failed to record WebAuthn ceremony")
