# Official benchmark entry (evaluation protocol `evaluation-v1`)

This document describes our entry for the official ADB challenge benchmark package
(`adb-challenge-quantum-joint-loss-scenario-public`, Python package `qjlb` v0.5.0) and its
results under the official evaluator. The headline numbers are reproduced by `run_official.py`;
every table here is generated from the official tools' own output files in `results/official/`.

## What the entry does

`team_solver.py` implements the official request/response interface. The evaluator runs
`python team_solver.py --request request.json --output result.json` in a fresh directory, and
the solver returns the README submission format: `problem_id`, `method`, `execution`, the five
`estimates`, `intervals`, `resources` (`elapsed_seconds`, `preparation_seconds`, `shots`,
`qubits`, `model_evaluations`), `run_id`, `seed`, plus `evidence`. The entry is declared as
**`quantum_simulator`**. The solver never calls the official exact solver and never sees a
reference value.

It covers **both tracks and every workload the hidden suite can generate**: ADB Disaster Relief
Bond cases with 1-, 3- and 10-year terms and any contract terms, and World Bank event-loss-table
portfolios of 2, 3 or 5 countries.

For each target, the method (`jointloss/official.py`) is:

1. **Oracle A.** Load the scenario's outcome distribution into amplitudes, then rotate one
   objective qubit by RY(2 arcsin √f), where f is the target's payoff divided by its physical
   upper bound. Then P(objective = 1) = E[f].
   * **ADB track: the term law, 9 qubits.** Earthquake payouts follow the official capped
     two-country CTMC. Caps commute with sums, so the Y-year term law is the CTMC run for time Y.
     Precipitation over Y years is the annual law with its rates multiplied by Y. The register
     is 6 qubits for the quarter steps (a, b), 2 for the precipitation triggers, and 1 objective
     qubit. Payoffs use the official `BondModel.observables`.
   * **World Bank track: the catalogue rows, 20 qubits.** Each row's amplitude is
     √(rate / total rate). There are 19 index qubits for the 421,968 seismic and flood rows,
     plus 1 objective qubit. Payoffs use the official per-row definitions
     (`ELTModel.evaluate`), so the number of countries only changes the rotation angles.
2. **Simulation.**
   * ADB circuits are simulated gate by gate with `qiskit.quantum_info.Statevector`.
   * World Bank circuits apply the exact defining action of their two gates (state preparation
     and a uniformly-controlled RY) to a NumPy state vector. Gate-level synthesis of a 19-qubit
     arbitrary state preparation is impractical; a test checks this method against Qiskit's
     gate-level simulation on a 512-row sub-catalogue.
3. **Amplitude estimation.** The Grover iterates Q^k A|0⟩ stay in the two-dimensional span of
   the simulated good and bad components. So P(1 | k) = sin²((2k+1)θ), with sin²θ read from
   the simulated state; a test checks this against explicit iterates. Shots are binomial draws.
   Iterative QAE (Grinko et al. 2021) uses 100 shots per round at confidence 1 − 10⁻⁶. It stops
   when the interval half-width is at most half of the evaluator's tolerance,
   max(relative × value, absolute floor).
4. **Evidence and resources.**
   * `evidence.circuit_sha256` is the SHA-256 of the Qiskit QPY serialisation of each target's
     circuit, combined in target order; per-target digests are also included.
   * `model_evaluations` counts applications of A (a shot at Grover power k costs 2k + 1).
   * `shots` and `qubits` are the simulated totals.

### Why α = 10⁻⁶: a failure mode we found and fixed

The first full run used the textbook IQAE confidence α = 0.05, and two of the seven public cases
failed. In about 1 run in 20, an early interval excludes the true angle. IQAE then locks onto a
wrong alias and returns a tight, wrong interval, for example half the true stop-loss. The
evaluator scores the RMSE over 10 repeats of 5 targets, so one such run fails the case.

We measured the failure rate directly over 1,500 runs per target on the hardest public targets:

| α | Safety factor | Worst P(error > tolerance) per run | Worst normalised RMSE |
|---|---|---|---|
| 0.05 | 0.35 | 1.0% | 1.90 |
| 10⁻³ | 0.5 | 0.07% | 0.17 |
| 10⁻⁵ | 0.5 | 0 | 0.08 |
| 10⁻⁷ | 0.5 | 0 | 0.07 |

α = 10⁻⁶ removes the failures for about the same number of oracle calls, because the safety
factor can be relaxed at the same time. The reported intervals are therefore conservative:
they cover the truth well above the nominal 95%.

## Verification

Run with `QJLB_ROOT=<official folder> python -m pytest tests -q` (16 tests, about 10 s):

* **Term law.** Our ADB term law equals the official `BondModel.term_distribution()` for terms
  of 1, 2, 3, 5 and 10 years under random contract and dependence settings (max difference
  below 10⁻¹²; observed about 10⁻¹⁵).
* **Simulated circuits.** For all 7 public scenarios, the simulated good-state probability
  times the target scale equals the official exact value (observed relative difference
  10⁻¹⁴ to 10⁻¹²).
* **Grover statistics.** The closed form equals explicit Grover iterates to 10⁻¹².
* **World Bank simulation.** Applying the gate definitions directly equals Qiskit's gate-level
  simulation on a sub-catalogue.
* **Strict checks.** Solver outputs pass the evaluator's `strict_submission` checks for both
  tracks (status `evidence_review_required`, as for every quantum entry).

## Results (official evaluator, 10 repeats, 60 s deadline, 8,192 baseline samples)

Full tables: [`results/official/SUMMARY.md`](../results/official/SUMMARY.md). Raw official
outputs: `results/official/*/report.json` and `summary.csv`.

* **Submission files.** One JSON per public scenario (`results/official/submissions/`); all 7
  are accepted by `qjlb validate` (exit code 0), with worst single-run relative error 0.28–0.83%.
* **Seven public scenarios.** Accuracy passes in all 7, with worst normalised RMSE 0.06–0.10
  (1.0 is the pass line).
* **Practice holdout suite.** Generated by `qjlb holdout --seed 2026` with the evaluator's
  default design: 1-, 3- and 10-year ADB terms, and 2-, 3- and 5-country World Bank portfolios.
  **All 6 cases pass. The run is protocol-eligible** (10 repeats and full workload coverage).
  Worst normalised RMSE is 0.055–0.098.

| Track | All cases pass | Geometric time ratio vs fastest passing classical method |
|---|---|---|
| ADB Disaster Relief Bonds (1, 3, 10-year terms) | yes | 1.6× |
| World Bank event-loss tables (2, 3, 5 countries) | yes | 4.2× |

**Honest reading of the time ratio.** The fastest passing classical method is the official
exact solver in every case. A classical simulation of our circuits must do at least the work of
the exact sum, plus building and hashing the circuits and importing Qiskit. So a ratio above 1
is expected and is not a measure of quantum performance. A wall-clock advantage would require
fault-tolerant hardware: see `docs/V2_NOTES.md` for the resource estimate and
`docs/SCALING.md` for the portfolio-size argument. What this entry establishes is that the
quantum method meets every official accuracy tolerance, on every public scenario and on a full
practice holdout suite, with complete and reviewable execution evidence.

## Circuit resources of the entry

| Circuit | Logical qubits | CX | Depth | Notes |
|---|---|---|---|---|
| ADB oracle A (any term length) | 9 | 314 | about 1,500 | transpiled, Qiskit 2.6.2, {CX, RZ, SX, X}, all-to-all |
| ADB Grover operator Q | 9 | 854 | about 3,200 | |
| World Bank oracle A | 20 | about 1.0 × 10⁶ (estimate) | – | generic 19-qubit state preparation (about 2¹⁹ CX; Shende, Bullock and Markov 2006; Plesch and Brukner 2011) plus a 2¹⁹-angle uniformly-controlled RY (2¹⁹ CX) |

The ADB oracle fits a near-term two-qubit-gate budget for a single circuit (k = 0; about 690 CX
at 10⁻³ error), but Grover iterations do not. The World Bank row loader costs O(N) gates in the
number of catalogue rows. Compressing it, using the factor structure of `docs/SCALING.md` or a
QROM over distinct payoff values, is Phase 2 work.

## Reproduce

```bash
pip install -r requirements.txt
pip install -e /path/to/adb-challenge-quantum-joint-loss-scenario-public-main
python run_official.py --official-root /path/to/adb-challenge-quantum-joint-loss-scenario-public-main   # ~25 min
python run_official.py --official-root /path/to/... --summary-only      # rebuild SUMMARY.md only
QJLB_ROOT=/path/to/... python -m pytest tests -q
```

To score the entry on a private suite exactly as the organisers would:

```bash
qjlb holdout --output private-evaluation/suite
qjlb evaluate private-evaluation/suite --output private-evaluation/team-report \
  --execution quantum_simulator --trusted-code -- python "$PWD/team_solver.py"
```

The official benchmark source and the World Bank data are **not redistributed** here. Their
licences are Apache-2.0 for the code and CC BY 4.0 for the data. `results/official/` contains
only our outputs, the official tools' reports on them, and the six synthetic practice-case
configurations generated with the public practice seed.
