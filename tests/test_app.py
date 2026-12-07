from __future__ import annotations

import hashlib
import json
import struct

import pytest
from webauthn.helpers import bytes_to_base64url

from authlab import create_app
from authlab.db import query_one
from authlab.protocol_inspector import record_ceremony


@pytest.fixture()
def app(tmp_path):
    return create_app({
        "TESTING": True,
        "DB_PATH": str(tmp_path / "test.sqlite3"),
        "SECRET_KEY": "test-secret",
        "RP_ID": "app.lvh.me",
        "ORIGINS": ["http://app.lvh.me:5010"],
        "SHOW_RECOVERY_LINK": True,
    })


@pytest.fixture()
def client(app):
    return app.test_client()


def registered_client(client) -> str:
    response = client.post(
        "/register",
        data={
            "username": "tester",
            "password": "DemoPass!2026",
            "confirm": "DemoPass!2026",
        },
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/enroll")
    return "tester"


def test_healthz_is_public(app, client):
    response = client.get("/healthz")
    assert response.status_code == 200
    body = response.get_json()
    assert body["ok"] is True
    assert body["service"] == "authlab"
    assert body["rp_id"] == "app.lvh.me"


def test_protocol_page_requires_login(app, client):
    response = client.get("/protocol")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_protocol_page_renders_recorded_ceremony(app, client):
    username = registered_client(client)
    with app.app_context():
        user = query_one("SELECT * FROM users WHERE username = ?", (username,))
        challenge = bytes_to_base64url(b"\x02" * 64)
        client_data = {
            "type": "webauthn.get",
            "challenge": challenge,
            "origin": "http://app.lvh.me:5010",
            "crossOrigin": False,
        }
        auth_data = (
            hashlib.sha256(b"app.lvh.me").digest()
            + bytes([0x05])
            + struct.pack(">I", 3)
        )
        credential = {
            "id": "cred-1",
            "rawId": "cred-1",
            "type": "public-key",
            "response": {
                "clientDataJSON": bytes_to_base64url(
                    json.dumps(client_data).encode()
                ),
                "authenticatorData": bytes_to_base64url(auth_data),
            },
        }
        record_ceremony(
            user_id=user["id"], username=username,
            purpose="authenticate", kind="passkey", policy="strict",
            flow={"challenge": challenge, "used": 0, "purpose": "authenticate"},
            credential=credential,
            expected_rp_id="app.lvh.me",
            policy_origins=["http://app.lvh.me:5010"],
            strict_origins=["http://app.lvh.me:5010"],
            verdict="accept", signature_ok=True, account_ok=True,
            counter={"ok": True, "reason": "monotonic", "stored": 2,
                     "new": 3, "policy": "strict"},
        )
        row = query_one("SELECT * FROM ceremonies WHERE user_id = ?", (user["id"],))
        assert row is not None
        ceremony_id = row["id"]

    response = client.get("/protocol")
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "Verifier decision table" in body
    assert "Origin allowlist" in body
    assert "PASS" in body

    response = client.get(f"/protocol?id={ceremony_id}")
    assert response.status_code == 200
    assert "cred-1" in response.get_data(as_text=True)


def test_cheatsheet_roundtrip(client):
    registered_client(client)
    response = client.post(
        "/cheatsheet",
        data={"body": "demo01 totp: JBSWY3DPEHPK3PXP"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"demo01 totp: JBSWY3DPEHPK3PXP" in response.data
