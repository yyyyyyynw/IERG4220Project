"""One-shot live demo: run the P3 (strict) and P4 (permissive) scenarios.

Usage (from the repository root, with the normal AuthLab app stopped):

    .\\.venv\\Scripts\\python.exe experiments\\demo_p3p4.py

Takes about 1-2 minutes.  Starts loopback servers on ports 5010/5011 and a
headless Chrome with CDP virtual authenticators, then prints attack-success
counts.  It uses a temporary database and never touches experiments/results.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from experiments import run_experiments as rx
from experiments.harness import Lab


def main() -> int:
    with Lab() as lab:
        strict = rx.scenario_p3_passkey_strict(lab)
        permissive = rx.scenario_p4_passkey_permissive(lab)
    print("P3 strict origin check — attack successes:",
          strict["successes"], "/", strict["trials"])
    print("P4 permissive origin check — attack successes:",
          permissive["successes"], "/", permissive["trials"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
