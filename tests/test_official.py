"""Checks for the official-benchmark solver (jointloss/official.py).

Requires the official package (`pip install -e <official root>`) and the environment variable
QJLB_ROOT pointing at the official folder (for its scenarios/ and data/). Run:
    QJLB_ROOT=/path/to/adb-challenge-quantum-joint-loss-scenario-public-main python -m pytest tests -q
"""
import copy
import json
import os
import subprocess
import sys
from pathlib import Path
import shutil

import numpy as np
import pytest

qjlb = pytest.importorskip("qjlb")
ROOT = Path(os.environ.get("QJLB_ROOT", ""))
pytestmark = pytest.mark.skipif(not (ROOT / "scenarios").is_dir(), reason="set QJLB_ROOT to the official folder")

from qjlb.bond import BondModel                      # noqa: E402
from qjlb.cli import load_model, methods_for         # noqa: E402
from qjlb.evaluation import strict_submission       # noqa: E402
from jointloss import official as O                  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
SCENARIOS = sorted((ROOT / "scenarios").glob("*.json")) if (ROOT / "scenarios").is_dir() else []


@pytest.mark.parametrize("years", [1, 2, 3, 5, 10])
def test_term_law_matches_official_term_distribution(years):
    base = json.loads((ROOT / "scenarios" / "adb-base.json").read_text())
    rng = np.random.default_rng(years)
    for _ in range(3):
        c = copy.deepcopy(base)
        c.update(term_years=years, earthquake_common_rate_multiplier=float(rng.uniform(0, 2.5)),
                 precipitation_annual_trigger_probability=[float(rng.uniform(0.005, 0.04)) for _ in range(2)],
                 precipitation_common_rate_share=float(rng.uniform(0, 0.5)),
                 precipitation_rate_multiplier=float(rng.uniform(0.5, 2)))
        model = BondModel(c, ROOT / "data" / "adb_terms.json")
        quake, rain = O.adb_term_law(model)
        mine = np.array([quake[a, b] * rain[x, y] for a, b, x, y in model.states])
        assert np.abs(mine - model.term_distribution()).max() < 1e-12


@pytest.mark.parametrize("path", SCENARIOS, ids=lambda p: p.stem)
def test_simulated_circuit_amplitudes_equal_exact_targets(path):
    model, _ = load_model(path)
    oracle = O.adb_oracles(model) if model.config["track"] == "adb_drb" else O.wb_oracles(model)
    reference = methods_for(model)["exact"](model)["estimates"]
    for j, name in enumerate(model.metric_names):
        qc = O.build_circuit(oracle, j) if model.config["track"] == "adb_drb" else None
        value = O.simulate_good_probability(oracle, j, qc) * oracle["multiplier"][j]
        assert value == pytest.approx(reference[name]["estimate"], rel=1e-9, abs=1e-12)


def test_grover_closed_form_matches_explicit_iterates():
    model, _ = load_model(ROOT / "scenarios" / "adb-base.json")
    oracle = O.adb_oracles(model)
    amp = np.kron(oracle["amp"][1], oracle["amp"][0])
    for j in range(5):
        f = oracle["f"][:, j]
        psi = np.stack([amp * np.sqrt(1 - f), amp * np.sqrt(f)], axis=1)
        law = O.grover_p1(float(np.sum(psi[:, 1] ** 2)))
        for k in (0, 1, 2, 5, 13, 40):
            assert O.explicit_grover_p1(psi, k) == pytest.approx(law(k), abs=1e-12)


def test_row_loader_semantics_match_gate_level_simulation():
    """World Bank simulation applies gate definitions directly; compare with Qiskit on 512 rows."""
    from qiskit.quantum_info import Statevector
    model, _ = load_model(ROOT / "scenarios" / "kaz-kgz-base.json")
    full = O.wb_oracles(model)
    rows = np.argsort(-full["amp"][0])[:512]                 # 512 largest-rate rows
    amp = full["amp"][0][rows] / np.linalg.norm(full["amp"][0][rows])
    small = {"amp": (amp,), "f": full["f"][rows], "multiplier": full["multiplier"], "qubits": 10}
    for j in range(5):
        qc = O.build_circuit(small, j)
        gate_level = float(Statevector(qc).probabilities([9])[1])
        assert O.simulate_good_probability(small, j) == pytest.approx(gate_level, abs=1e-10)


@pytest.mark.parametrize("name", ["adb-base", "tjk-uzb-base"])
def test_solver_output_passes_official_strict_checks(tmp_path, name):
    shutil.copytree(ROOT / "data", tmp_path / "data")
    (tmp_path / "cases").mkdir()
    shutil.copyfile(ROOT / "scenarios" / f"{name}.json", tmp_path / "cases" / "case.json")
    model, _ = load_model(tmp_path / "cases" / "case.json")
    request = {"schema_version": 1, "run_id": "test", "problem_id": model.fingerprint,
               "track": model.config["track"], "config_file": "cases/case.json", "seed": 11,
               "samples": 8192, "targets": list(model.metric_names)}
    (tmp_path / "request.json").write_text(json.dumps(request))
    subprocess.run([sys.executable, str(REPO / "team_solver.py"), "--request", "request.json",
                    "--output", "result.json"], cwd=tmp_path, check=True)
    submission = json.loads((tmp_path / "result.json").read_text())
    assert strict_submission(submission, request, model, "quantum_simulator", wall=60.0) == "evidence_review_required"
    assert submission["resources"]["qubits"] == (9 if model.config["track"] == "adb_drb" else 20)
