"""Team Qubit Happens: solver for the official ADB benchmark evaluation interface.

Implements the `qjlb` request/response protocol (EVALUATION.md): the evaluator runs

    python /abs/path/team_solver.py --request request.json --output result.json

in a fresh directory. The official benchmark package must be installed
(`pip install -e <adb-challenge-quantum-joint-loss-scenario-public-main>`). The method is
iterative quantum amplitude estimation on simulated circuits; see jointloss/official.py.
Declare the entry as `--execution quantum_simulator`.
"""
from qjlb.worker import run_solver

from jointloss.official import solve

if __name__ == "__main__":
    run_solver(solve)
