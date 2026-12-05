"""One-shot live demo: run the P3 (strict) and P4 (permissive) scenarios.

Usage (from the repository root, with the normal AuthLab app stopped):

    .\\.venv\\Scripts\\python.exe experiments\\demo_p3p4.py

Takes about 1-2 minutes.  Starts loopback servers on ports 5010/5011 and a
headless Chrome with CDP virtual authenticators, then prints attack-success
counts and the verifier's origin decision for the last trial.  It uses a
temporary database and never touches experiments/results.
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from experiments import run_experiments as rx
from experiments.harness import Lab


def latest_origin_decision(lab: Lab) -> dict | None:
    rows = lab.db_rows(
        "SELECT verdict, policy, payload FROM ceremonies ORDER BY id DESC LIMIT 1"
    )
    if not rows:
        return None
    payload = json.loads(rows[0]["payload"])
    origin = next(
        (c for c in payload.get("checks", []) if c.get("id") == "origin"), {}
    )
    return {
        "verdict": rows[0]["verdict"],
        "policy": rows[0]["policy"],
        "status": (origin.get("status") or "—").upper(),
        "expected": origin.get("expected") or "—",
        "observed": origin.get("observed") or "—",
        "note": origin.get("note"),
    }


def report(label: str, result: dict, lab: Lab) -> None:
    print(
        f"{label} — attack successes:"
        f" {result['successes']} / {result['trials']}"
    )
    decision = latest_origin_decision(lab)
    if decision:
        line = (
            f"  latest verdict={decision['verdict']}"
            f" origin={decision['status']}"
            f" expected={decision['expected']}"
            f" observed={decision['observed']}"
        )
        if decision["note"]:
            line += f" note={decision['note']}"
        print(line)


def main() -> int:
    with Lab() as lab:
        strict = rx.scenario_p3_passkey_strict(lab)
        report("P3 strict origin check", strict, lab)
        permissive = rx.scenario_p4_passkey_permissive(lab)
        report("P4 permissive origin check", permissive, lab)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
