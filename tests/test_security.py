from __future__ import annotations

from authlab.security import totp_at, totp_at_counter, verify_totp
from authlab.webauthn_service import counter_allows
from authlab.security import validate_password

SECRET = "JBSWY3DPEHPK3PXP"
AT = 1_700_000_000.0  # fixed step boundary for deterministic TOTP tests


def test_totp_accepts_current_and_adjacent_steps():
    code, counter = totp_at(SECRET, at_time=AT)
    for offset in (-1, 0, 1):
        candidate = totp_at_counter(SECRET, counter + offset)
        ok, seen, reason = verify_totp(
            SECRET, candidate, last_step=-1, window=1, at_time=AT
        )
        assert ok, (offset, reason)
        assert seen == counter + offset


def test_totp_rejects_steps_outside_window():
    _, counter = totp_at(SECRET, at_time=AT)
    for offset in (-2, 2):
        candidate = totp_at_counter(SECRET, counter + offset)
        ok, _, reason = verify_totp(
            SECRET, candidate, last_step=-1, window=1, at_time=AT
        )
        assert not ok
        assert reason == "mismatch"


def test_totp_replay_is_rejected_after_first_use():
    code, counter = totp_at(SECRET, at_time=AT)
    ok, seen, _ = verify_totp(SECRET, code, last_step=-1, at_time=AT)
    assert ok and seen == counter

    ok, _, reason = verify_totp(SECRET, code, last_step=seen, at_time=AT)
    assert not ok
    assert reason == "replayed"


def test_totp_replay_protection_can_be_disabled_for_naive_scenario():
    code, _ = totp_at(SECRET, at_time=AT)
    ok1, seen, _ = verify_totp(SECRET, code, last_step=-1, at_time=AT)
    ok2, _, _ = verify_totp(
        SECRET, code, last_step=seen, at_time=AT, enforce_replay=False
    )
    assert ok1 and ok2


def test_counter_policy_matrix():
    # Hardware / roaming: strict monotonic increase only.
    assert counter_allows("roaming", False, 1, 2)[0]
    assert not counter_allows("roaming", False, 1, 1)[0]
    assert counter_allows("roaming", False, 1, 11)[0]  # forged-high clone passes
    # Synced platform credential: non-monotonic counters are expected.
    assert counter_allows("platform", True, 1, 0)[0]
    assert counter_allows("platform", True, 1, 1)[0]
    # Device-bound platform credential at zero.
    assert counter_allows("platform", False, 0, 0)[0]
    assert not counter_allows("platform", False, 1, 1)[0]
    # Lab-only permissive policy accepts everything.
    assert counter_allows("roaming", False, 5, 1, policy="permissive")[0]


def test_password_policy():
    assert validate_password("DemoPass!2026", "demo01") is None
    assert "at least 10" in validate_password("short", "demo01")
    assert "must not contain" in validate_password("demo01-secret", "demo01")
