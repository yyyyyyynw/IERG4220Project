from __future__ import annotations

import hashlib
import json
import struct

from webauthn.helpers import bytes_to_base64url

from authlab.protocol_inspector import (
    authenticator_data_of,
    expected_rp_id_hash,
    inspect_ceremony,
)

RP_ID = "app.lvh.me"
GOOD = "http://app.lvh.me:5010"
EVIL = "http://evil.app.lvh.me:5011"
CHALLENGE = bytes_to_base64url(b"\x01" * 64)


def b64u(raw: bytes) -> str:
    return bytes_to_base64url(raw)


def auth_data(flags: int, sign_count: int) -> str:
    raw = (
        hashlib.sha256(RP_ID.encode()).digest()
        + bytes([flags])
        + struct.pack(">I", sign_count)
    )
    return b64u(raw)


def credential(origin: str, flags: int = 0x05, sign_count: int = 2) -> dict:
    client = {
        "type": "webauthn.get",
        "challenge": CHALLENGE,
        "origin": origin,
        "crossOrigin": False,
    }
    return {
        "id": "credential-1",
        "rawId": "credential-1",
        "type": "public-key",
        "response": {
            "clientDataJSON": b64u(json.dumps(client).encode()),
            "authenticatorData": auth_data(flags, sign_count),
        },
    }


def flow() -> dict:
    return {
        "challenge": CHALLENGE,
        "used": 0,
        "purpose": "authenticate",
        "kind": "passkey",
        "user_id": 1,
    }


def checks(record: dict) -> dict[str, dict]:
    return {check["id"]: check for check in record["checks"]}


def test_strict_verifier_accepts_matching_origin_and_rp_id():
    record = inspect_ceremony(
        purpose="authenticate", kind="passkey", policy="strict",
        flow=flow(), credential=credential(GOOD),
        expected_rp_id=RP_ID, policy_origins=[GOOD], strict_origins=[GOOD],
        verdict="accept", signature_ok=True, account_ok=True,
        counter={"ok": True, "reason": "monotonic", "stored": 1,
                 "new": 2, "policy": "strict"},
    )
    table = checks(record)
    for check_id in (
        "flow_single_use", "client_type", "challenge", "origin",
        "rp_id_hash", "user_presence", "user_verification", "signature",
        "account_binding", "counter",
    ):
        assert table[check_id]["status"] == "pass", (check_id, table[check_id])
    assert table["credential_new"]["status"] == "skip"
    assert record["auth_data"]["rp_id_hash"] == expected_rp_id_hash(RP_ID)
    assert record["client"]["origin"] == GOOD


def test_strict_verifier_rejects_subdomain_origin_but_rp_id_hash_passes():
    record = inspect_ceremony(
        purpose="authenticate", kind="passkey", policy="strict",
        flow=flow(), credential=credential(EVIL),
        expected_rp_id=RP_ID, policy_origins=[GOOD], strict_origins=[GOOD],
        verdict="reject", error="origin mismatch", signature_ok=None,
        account_ok=True,
    )
    table = checks(record)
    assert table["origin"]["status"] == "fail"
    # The subdomain attack is only possible because the RP ID hash is valid.
    assert table["rp_id_hash"]["status"] == "pass"
    assert table["signature"]["status"] == "skip"


def test_permissive_verifier_records_that_it_trusted_client_origin():
    record = inspect_ceremony(
        purpose="authenticate", kind="passkey", policy="permissive",
        flow=flow(), credential=credential(EVIL),
        expected_rp_id=RP_ID, policy_origins=[EVIL], strict_origins=[GOOD],
        verdict="accept", signature_ok=True, account_ok=True,
    )
    table = checks(record)
    assert table["origin"]["status"] == "pass"
    assert table["origin"]["note"] == "permissive_origin"
    assert table["origin"]["expected"] == GOOD
    assert table["origin"]["observed"] == EVIL


def test_backup_flags_are_decoded():
    auth = authenticator_data_of(credential(GOOD, flags=0x1D))  # UP+UV+BE+BS
    assert auth is not None
    assert auth["flags"] == {
        "up": True, "uv": True, "be": True, "bs": True, "at": False, "ed": False,
    }


def test_counter_regression_is_visible_in_decision_table():
    record = inspect_ceremony(
        purpose="authenticate", kind="hardware", policy="strict",
        flow=flow(), credential=credential(GOOD, flags=0x05, sign_count=1),
        expected_rp_id=RP_ID, policy_origins=[GOOD], strict_origins=[GOOD],
        verdict="reject", error="signature_counter_regression",
        signature_ok=True, account_ok=True,
        counter={"ok": False, "reason": "counter_regression", "stored": 5,
                 "new": 5, "policy": "strict"},
    )
    table = checks(record)
    assert table["counter"]["status"] == "fail"
    assert "counter_regression" in table["counter"]["observed"]
    assert table["signature"]["status"] == "pass"
