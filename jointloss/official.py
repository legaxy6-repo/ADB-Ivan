"""Quantum-simulator solver for the official ADB benchmark package (`qjlb`), both tracks.

Entry point: `solve(model, samples, seed)`, used by `team_solver.py` through
`qjlb.worker.run_solver`. The model is the official `qjlb` model object (`BondModel` for the
ADB Disaster Relief Bond track, `ELTModel` for the World Bank event-loss-table track). The solver
never calls the official exact solver and never sees reference values.

Method, per target (five per scenario):

1. Oracle A. Load the scenario's outcome distribution into amplitudes and rotate one objective
   qubit by RY(2 arcsin sqrt f(x)), where f is the target's payoff scaled into [0, 1] by its
   physical upper bound. Then P(objective = 1) = E[f] = a.
   * ADB track: the 3-year (or 1..10-year) *term* law of the two bonds. Earthquake payouts follow a
     capped two-country CTMC and caps commute with sums, so the term law is the CTMC at time Y.
     Precipitation over Y years is the annual law with rates multiplied by Y. The register is
     6 qubits (quarter steps a, b) + 2 qubits (precipitation triggers) + 1 objective qubit = 9.
   * World Bank track: catalogue rows, amplitude sqrt(rate_i / total_rate), 19 index qubits for
     the 421,968 rows + 1 objective qubit = 20. Payoffs use the official per-row definitions.
2. Simulation. ADB circuits are simulated gate by gate with `qiskit.quantum_info.Statevector`.
   World Bank circuits apply the exact defining action of their two gates (StatePreparation,
   uniformly-controlled RY) to a NumPy state vector, since gate-level synthesis of a 19-qubit
   arbitrary state preparation is impractical; tests check this against Qiskit on a sub-catalogue.
3. Amplitude estimation. Grover iterates Q^k A|0> stay in the two-dimensional span of the
   simulated good and bad components, so P(1 at power k) = sin^2((2k+1) theta) with
   sin^2 theta read from the simulated state (checked against explicit iterates in tests).
   Shots are binomial draws from that distribution. Iterative QAE (Grinko et al. 2021) runs at
   confidence 1 - 1e-6 and stops when its interval is tight enough for the public evaluation
   tolerances. The reported intervals are therefore conservative (coverage well above 95%).

Execution is labelled `quantum_simulator`; no hardware is used, and no speed-up is claimed for
these problem sizes: classically simulating the circuit costs as much as the exact sum.
"""
from __future__ import annotations

import hashlib
import io
import math
import time

import numpy as np

from .iqae import iqae_adaptive

METHOD = "qubit-happens-iqae-statevector"
SAFETY = 0.5           # interval half-width target as a fraction of the evaluator tolerance
SHOTS_PER_ROUND = 100
ALPHA = 1e-6           # IQAE failure probability per target; a failure locks onto a wrong alias,
                       # so it must be negligible across 10 repeats x 5 targets x all cases

# Public evaluation tolerances (EVALUATION.md, protocol evaluation-v1): relative, absolute floor.
ADB_REL = (0.01, 0.05, 0.05, 0.05, 0.10)
WB_REL = (0.01, 0.01, 0.05, 0.05, 0.05)
WB_ABS = (1000.0, 1000.0, 1e-5, 1e-5, 100.0)


def adb_abs(principal):
    return (principal * 1e-4, 1e-4, 1e-4, principal * 1e-5, 1e-6)


# --------------------------------------------------------------------------- oracles
def adb_term_law(model):
    """Joint term law of the two bonds: (5x5 earthquake quarter steps, 2x2 precipitation)."""
    from qjlb.bond import earthquake_year, precipitation_year

    years = model.dimension
    rates = model.earthquake_rates * years
    quake = earthquake_year(rates[0], rates[1], model.earthquake_common_rate * years)
    c = model.config
    rain = precipitation_year(c["precipitation_annual_trigger_probability"],
                              c["precipitation_common_rate_share"],
                              c["precipitation_rate_multiplier"] * years)
    return quake, rain


def adb_oracles(model):
    """Loader amplitudes and per-target payoff tables on the 8-qubit term register."""
    quake, rain = adb_term_law(model)
    amp_quake = np.zeros(64)
    for a in range(5):
        for b in range(5):
            amp_quake[a + 8 * b] = math.sqrt(max(quake[a, b], 0.0))
    amp_rain = np.zeros(4)
    for r1 in range(2):
        for r2 in range(2):
            amp_rain[r1 + 2 * r2] = math.sqrt(max(rain[r1, r2], 0.0))
    amp_quake /= np.linalg.norm(amp_quake)
    amp_rain /= np.linalg.norm(amp_rain)
    x = np.arange(256)
    a, b, r1, r2 = x & 7, (x >> 3) & 7, (x >> 6) & 1, (x >> 7) & 1
    valid = (a <= 4) & (b <= 4)
    states = np.column_stack([np.minimum(a, 4), np.minimum(b, 4), r1, r2])
    metrics = np.asarray(model.observables(states), dtype=float)
    metrics[~valid] = 0.0
    total = float(model.principal.sum())
    scales = np.array([total, 1.0, 1.0, max(total - model.threshold, 0.0), 1.0])
    f = np.divide(metrics, scales, out=np.zeros_like(metrics), where=scales > 0)
    return {"amp": (amp_quake, amp_rain), "f": np.clip(f, 0.0, 1.0), "multiplier": scales,
            "qubits": 9, "rel": ADB_REL, "abs": adb_abs(total)}


def wb_oracles(model):
    """Row-indexed loader over the event catalogue and per-target payoff tables."""
    n = model.state_count
    m = max(1, math.ceil(math.log2(n)))
    amp = np.zeros(2 ** m)
    amp[:n] = np.sqrt(model.probabilities)
    amp /= np.linalg.norm(amp)
    per_row = model.evaluate(np.arange(n)[:, None])["per_event_metrics"]
    limit_total = float(model.limit.sum())
    scales = np.array([float(model.loss.sum(axis=1).max()), limit_total, 1.0, 1.0,
                       max(limit_total - model.threshold, 0.0)])
    f = np.zeros((2 ** m, 5))
    f[:n] = np.divide(per_row, scales, out=np.zeros_like(per_row), where=scales > 0)
    return {"amp": (amp,), "f": np.clip(f, 0.0, 1.0), "multiplier": model.total_rate * scales,
            "qubits": m + 1, "rel": WB_REL, "abs": WB_ABS}


# --------------------------------------------------------------------------- circuits
def build_circuit(oracle, j):
    """The Qiskit circuit A for target j (registers LSB-first; objective qubit last)."""
    from qiskit import QuantumCircuit
    from qiskit.circuit.library import StatePreparation, UCRYGate

    nq = oracle["qubits"]
    qc = QuantumCircuit(nq, name=f"A_target{j}")
    # The loader gates depend only on the amplitudes, not on the target, so each is built once per
    # oracle and shared by the five circuits (gate objects are immutable once appended).
    if "_loaders" not in oracle:
        oracle["_loaders"] = [StatePreparation(a) for a in oracle["amp"]]
    loaders = oracle["_loaders"]
    if len(oracle["amp"]) == 2:                      # ADB: quake (6q) x rain (2q)
        qc.append(loaders[0], list(range(6)))
        qc.append(loaders[1], [6, 7])
    else:                                            # World Bank: row index register
        qc.append(loaders[0], list(range(nq - 1)))
    angles = 2 * np.arcsin(np.sqrt(oracle["f"][:, j]))
    qc.append(UCRYGate(angles.tolist()), [nq - 1] + list(range(nq - 1)))
    return qc


def circuit_sha256(qc):
    from qiskit import qpy

    buf = io.BytesIO()
    qpy.dump(qc, buf)
    return hashlib.sha256(buf.getvalue()).hexdigest()


def simulate_good_probability(oracle, j, qc=None):
    """sin^2(theta) = P(objective = 1) of A|0>, from a state-vector simulation of A."""
    if len(oracle["amp"]) == 2:
        from qiskit.quantum_info import Statevector

        probs = Statevector(qc).probabilities([oracle["qubits"] - 1])
        return float(probs[1])
    amp = oracle["amp"][0]
    psi_good = amp * np.sqrt(oracle["f"][:, j])          # amplitudes on |i>|1>
    return float(np.dot(psi_good, psi_good))


def simulate_all_good(oracle, circuits):
    """sin^2(theta) for all five targets. ADB: the loader prefix is simulated gate by gate once and
    each target's UCRY gate is then applied to it (identical to simulating every circuit in full)."""
    if len(oracle["amp"]) != 2:
        return [simulate_good_probability(oracle, j, circuits[j]) for j in range(5)]
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector

    nq = oracle["qubits"]
    prefix = QuantumCircuit(nq)
    prefix.append(oracle["_loaders"][0], list(range(6)))
    prefix.append(oracle["_loaders"][1], [6, 7])
    base = Statevector(prefix)
    out = []
    for j in range(5):
        ucry = circuits[j].data[-1]                        # the target's UCRY instruction
        state = base.evolve(ucry.operation, [nq - 1] + list(range(nq - 1)))
        out.append(float(state.probabilities([nq - 1])[1]))
    return out


def grover_p1(a):
    theta = math.asin(math.sqrt(min(max(a, 0.0), 1.0)))
    return lambda k: math.sin((2 * k + 1) * theta) ** 2


def explicit_grover_p1(psi, k):
    """Reference: apply Q = -A S0 A^dag S_chi explicitly k times to psi = A|0> (shape [states, 2])."""
    v = psi.copy()
    for _ in range(k):
        v[:, 1] *= -1.0                                   # S_chi: flip sign of good states
        v = 2 * psi * float(np.sum(psi * v)) - v          # A S0 A^dag = 2|psi><psi| - I
        v = -v
    return float(np.sum(v[:, 1] ** 2))


# --------------------------------------------------------------------------- solver
def solve(model, samples, seed):
    """qjlb solver interface: returns estimates, resources and execution evidence."""
    t0 = time.perf_counter()
    track = model.config["track"]
    oracle = adb_oracles(model) if track == "adb_drb" else wb_oracles(model)
    circuits = [build_circuit(oracle, j) for j in range(5)]
    hashes = [circuit_sha256(qc) for qc in circuits]
    goods = simulate_all_good(oracle, circuits)
    preparation = time.perf_counter() - t0

    rng = np.random.default_rng(seed)
    estimates, total_shots, total_calls, details = {}, 0, 0, {}
    for j, name in enumerate(model.metric_names):
        mult = float(oracle["multiplier"][j])
        if mult <= 0:                                     # payoff identically zero by contract
            estimates[name] = {"estimate": 0.0, "standard_error": 0.0, "ci95_low": 0.0, "ci95_high": 0.0}
            details[name] = {"oracle_calls": 0, "shots": 0, "max_grover_power": 0}
            continue
        run = iqae_adaptive(grover_p1(goods[j]), SAFETY * oracle["rel"][j],
                            SAFETY * oracle["abs"][j] / mult, rng,
                            alpha=ALPHA, shots=SHOTS_PER_ROUND)
        lo, hi = run["ci"]
        estimates[name] = {"estimate": run["estimate"] * mult, "standard_error": None,
                           "ci95_low": lo * mult, "ci95_high": hi * mult}
        total_shots += run["shots"]
        total_calls += run["calls"]
        details[name] = {"oracle_calls": run["calls"], "shots": run["shots"],
                         "max_grover_power": run["max_k"], "iqae_rounds": run["rounds"]}

    combined = hashlib.sha256("".join(hashes).encode()).hexdigest()
    return {
        "estimates": estimates,
        "resources": {
            "method": METHOD,
            "execution": "quantum_simulator",
            "model_evaluations": int(total_calls),
            "shots": int(total_shots),
            "qubits": int(oracle["qubits"]),
            "preparation_seconds": preparation,
        },
        "evidence": {
            "provider": "local",
            "backend": ("qiskit.quantum_info.Statevector (gate-level)" if track == "adb_drb"
                        else "NumPy state vector applying exact StatePreparation and UCRY gate actions"),
            "circuit_sha256": combined,
            "circuit_sha256_per_target": dict(zip(model.metric_names, hashes)),
            "circuit_hash_scheme": "SHA-256 of Qiskit QPY serialisation of each target's A circuit; combined = SHA-256 of the concatenated hex digests in target order",
            "grover_statistics": "P(1 | Q^k A|0>) = sin^2((2k+1) theta), theta from the simulated A|0>; shots are binomial draws",
            "amplitude_estimation": f"iterative QAE (Grinko et al. 2021), alpha={ALPHA}, {SHOTS_PER_ROUND} shots per round, stop at {SAFETY} x evaluator tolerance",
            "oracle_calls_note": "model_evaluations = applications of A; a shot at Grover power k costs 2k+1",
            "per_target": details,
        },
        "uncertainty": "Conservative intervals: iterative-QAE confidence 1 - 1e-6 from simulated shots (coverage above the nominal 95%).",
    }
