"""Reproduce our results on the official ADB benchmark package with its own tools.

Usage:
    pip install -e /path/to/adb-challenge-quantum-joint-loss-scenario-public-main
    python run_official.py --official-root /path/to/adb-challenge-quantum-joint-loss-scenario-public-main

Writes results/official/:
    submissions/<scenario>.json     one submission per public scenario (README format), seed 2026
    validation/<scenario>.csv       official `qjlb validate` comparison for each submission
    public-suite/                   official `qjlb evaluate` on the 7 public scenarios
    practice-holdout/               official `qjlb evaluate` on a 6-case holdout suite generated
                                    by `qjlb holdout` with the public practice seed 2026
    SUMMARY.md                      tables built from the official summary.csv / report.json files

Every run uses the official evaluator (fresh process per run, 60 s deadline, 10 repeats,
8,192 baseline samples) with this repository's team_solver.py declared as quantum_simulator.
"""
import argparse
import csv
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from qjlb.holdout import DATA_FILES, digest, generate

REPO = Path(__file__).resolve().parent
OUT = REPO / "results" / "official"
SOLVER = REPO / "team_solver.py"
SEED = 2026


def qjlb(*args, cwd=None):
    exe = shutil.which("qjlb")
    cmd = [exe, *args] if exe else [sys.executable, "-m", "qjlb.cli", *args]
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def public_suite(root, target):
    """A holdout-format suite (manifest + hashes) containing the 7 public scenarios."""
    (target / "cases").mkdir(parents=True)
    (target / "data").mkdir()
    for name in DATA_FILES:
        shutil.copyfile(root / "data" / name, target / "data" / name)
    cases = []
    for path in sorted((root / "scenarios").glob("*.json")):
        shutil.copyfile(path, target / "cases" / path.name)
        cases.append(f"cases/{path.name}")
    manifest = {"schema_version": 1, "generator_version": "holdout-v1", "seed": SEED, "cases": cases,
                "files": {str(p.relative_to(target)): digest(p) for p in sorted(target.rglob("*")) if p.is_file()}}
    (target / "suite.json").write_text(json.dumps(manifest, indent=2) + "\n")


def evaluate(suite, report, repeats):
    proc = qjlb("evaluate", str(suite), "--output", str(report), "--repeats", str(repeats),
                "--execution", "quantum_simulator", "--trusted-code", "--", sys.executable, str(SOLVER))
    if proc.returncode not in (0, 1):
        raise RuntimeError(proc.stderr[-2000:])
    return proc.stdout


def submissions(root, scratch):
    """One submission per public scenario through the official worker interface, then validate."""
    rows = []
    for path in sorted((root / "scenarios").glob("*.json")):
        work = scratch / "submit" / path.stem
        (work / "cases").mkdir(parents=True)
        (work / "data").mkdir()
        shutil.copyfile(path, work / "cases" / "case.json")
        for name in DATA_FILES:
            shutil.copyfile(root / "data" / name, work / "data" / name)
        from qjlb.cli import load_model
        model, _ = load_model(work / "cases" / "case.json")
        request = {"schema_version": 1, "run_id": f"public-{path.stem}", "problem_id": model.fingerprint,
                   "track": model.config["track"], "config_file": "cases/case.json", "seed": SEED,
                   "samples": 8192, "targets": list(model.metric_names)}
        (work / "request.json").write_text(json.dumps(request, indent=2))
        subprocess.run([sys.executable, str(SOLVER), "--request", "request.json", "--output", "result.json"],
                       cwd=work, check=True)
        dest = OUT / "submissions" / f"{path.stem}.json"
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(work / "result.json", dest)
        vdir = scratch / "validate" / path.stem
        proc = qjlb("validate", str(dest), "--config", str(path), "--output", str(vdir))
        (OUT / "validation").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(vdir / "comparison.csv", OUT / "validation" / f"{path.stem}.csv")
        with open(vdir / "comparison.csv") as f:
            worst = max(float(r["relative_error"]) for r in csv.DictReader(f) if r["relative_error"])
        rows.append((path.stem, proc.returncode, worst))
    return rows


def describe(config):
    if config["track"] == "adb_drb":
        return f"ADB bonds, {config['term_years']}-year term"
    return f"World Bank ELT, {len(config['countries'])} countries ({', '.join(config['countries'])})"


def table(report_dir, suite_dir):
    report = json.loads((report_dir / "report.json").read_text())
    lines = ["| Case | Workload | Team accuracy | Worst normalised RMSE | Team median s | Fastest passing classical (s) | Time ratio |",
             "|---|---|---|---|---|---|---|"]
    for case in report["cases"]:
        config = json.loads((suite_dir / "cases" / f"{case['case']}.json").read_text())
        team = case["methods"]["team"]
        worst = max(m["normalised_rmse"] for m in team["metrics"]) if team["metrics"] else float("nan")
        passing = [(case["methods"][b]["median_seconds"], b) for b in ("exact", "mc", "qmc", "stratified", "importance")
                   if case["methods"][b]["accuracy_pass"]]
        fastest = min(passing) if passing else (float("nan"), "none")
        ratio = case["team_time_ratio"]
        lines.append(f"| {case['case']} | {describe(config)} | {'pass' if team['accuracy_pass'] else 'FAIL'} | "
                     f"{worst:.3f} | {team['median_seconds']:.2f} | {fastest[1]} ({fastest[0]:.3f}) | "
                     f"{'n/a' if ratio is None else f'{ratio:.1f}x'} |")
    tracks = ", ".join(f"{k}: all pass = {v['all_cases_pass']}, geometric time ratio = "
                       f"{'n/a' if v['geometric_time_ratio'] is None else round(v['geometric_time_ratio'], 1)}"
                       for k, v in report["tracks"].items())
    lines.append("")
    lines.append(f"Protocol eligible: {report['protocol_eligible']} (10 repeats: {report['official_repeat_count_met']}, "
                 f"workload coverage 1/3/10-year and 2/3/5-country: {report['workload_coverage_met']}). Tracks: {tracks}.")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--official-root", required=True, type=Path)
    parser.add_argument("--repeats", type=int, default=10)
    parser.add_argument("--summary-only", action="store_true",
                        help="rebuild SUMMARY.md from the saved results without re-running the evaluator")
    args = parser.parse_args()
    root = args.official_root.resolve()
    if args.summary_only:
        write_summary(saved_validation_rows(root), OUT / "public-suite", OUT / "public-suite",
                      OUT / "practice-holdout", OUT / "practice-holdout")
        return
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix="qh-official-") as tmp:
        scratch = Path(tmp)
        rows = submissions(root, scratch)
        print("submissions written and validated", flush=True)
        public_suite(root, scratch / "public-suite")
        print(evaluate(scratch / "public-suite", scratch / "public-report", args.repeats), flush=True)
        generate(scratch / "practice-suite", root / "data", count=6, seed=SEED)
        print(evaluate(scratch / "practice-suite", scratch / "practice-report", args.repeats), flush=True)
        for name, suite in (("public-suite", "public-suite"), ("practice-holdout", "practice-suite")):
            dest = OUT / name
            dest.mkdir()
            for f in ("summary.csv", "report.json"):
                shutil.copyfile(scratch / f"{name.split('-')[0]}-report" / f, dest / f)
            shutil.copytree(scratch / suite / "cases", dest / "cases")
        write_summary(rows, scratch / "public-report", scratch / "public-suite",
                      scratch / "practice-report", scratch / "practice-suite")
    print((OUT / "SUMMARY.md").read_text())


def saved_validation_rows(root):
    rows = []
    with tempfile.TemporaryDirectory(prefix="qh-validate-") as tmp:
        for path in sorted((root / "scenarios").glob("*.json")):
            proc = qjlb("validate", str(OUT / "submissions" / f"{path.stem}.json"), "--config", str(path),
                        "--output", str(Path(tmp) / path.stem))
            with open(OUT / "validation" / f"{path.stem}.csv") as f:
                worst = max(float(r["relative_error"]) for r in csv.DictReader(f) if r["relative_error"])
            rows.append((path.stem, proc.returncode, worst))
    return rows


def write_summary(rows, public_report, public_suite_dir, practice_report, practice_suite_dir):
    summary = ["# Official benchmark results (Team Qubit Happens)", "",
               "Generated by `run_official.py` with the official `qjlb` tools. Execution: `quantum_simulator`.", "",
               "## Submission files, validated with `qjlb validate`", "",
               "| Scenario | Validator exit code | Worst relative error (one run, seed 2026) |", "|---|---|---|"]
    summary += [f"| {n} | {c} | {w:.2e} |" for n, c, w in rows]
    summary += ["", "## Official evaluator on the 7 public scenarios", "",
                table(public_report, public_suite_dir), "",
                "## Official evaluator on a practice holdout suite (`qjlb holdout --seed 2026`, 6 cases)", "",
                table(practice_report, practice_suite_dir), ""]
    (OUT / "SUMMARY.md").write_text("\n".join(summary))


if __name__ == "__main__":
    main()
