"""Regenerate the committed result files from a clean worktree and compare them with the committed copies.

Run from the repo root, on an otherwise idle machine (nothing else running: the wall-clock figures it records are
the "quiet" measurements quoted in docs/CLASSICAL_EXTENSION.md and docs/SCALING_IS.md):
    python analysis/regeneration_check.py                   # the fast steps (each under about 5 minutes)
    python analysis/regeneration_check.py --include-slow    # also the full tilt benchmark (about 30 minutes)
    python analysis/regeneration_check.py --only reproduction scaling_is
    python analysis/regeneration_check.py --list            # the table of steps, commands and output files

What it does
  1. Reads the CPU load for a few seconds and refuses to start above --max-load percent (override: --force).
  2. Creates a clean `git worktree` (detached HEAD) in a temporary folder, so that nothing in your working tree is
     read or written. The comparison is against the files as committed at HEAD (git show), not against your files.
  3. Runs each step's command there with a stopwatch (the same command that docs/CLASSICAL_EXTENSION.md lists), with
     QJLB_ROOT removed from the environment (no step needs the official package).
  4. Compares each regenerated file with the committed one. JSON: analysis/compare_results.py (every result leaf
     exactly equal; timing leaves ignored; environment fields reported). Markdown: line by line (CRLF read as LF);
     lines that carry wall-clock values are expected to differ and are listed. PNG: SHA-256 (informative).
  5. Copies the freshly measured timing blocks into "micro_timings" and writes everything to
     results/classical_extension/regeneration_check.json (use --no-write to only print).
  6. Removes the worktree.
It never runs run_*.py. analysis/reproduce_scaling.py itself runs run_scaling.py, but only in a throwaway copy that it
extracts from git into a temporary folder (see its docstring); that copy is never your working tree.
Steps whose outputs have a committed counterpart are compared; the others only record the runtime and the exit code.
"""
import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import scipy

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "analysis"))
import compare_results as CR                                    # noqa: E402

RC = "results/classical_extension"
OUT_JSON = REPO / RC / "regeneration_check.json"

# name, fast?, command (run with this interpreter from the worktree root; {tmp} = a fresh temporary folder),
# files to copy from the committed tree into {tmp} first, outputs [(where, committed path, kind)], micro-timing blocks to keep
STEPS = [
    # --- Stage 2 (n-country scaling study); reproduction first: scaling_is.json embeds reproduction.json
    dict(name="reproduction", fast=True, cmd=["analysis/reproduce_scaling.py"],
         outputs=[("wt", f"{RC}/reproduction.json", "json")], micro=[]),
    dict(name="scaling_is", fast=True, cmd=["analysis/benchmark_scaling_is.py", "--workers", "8"],
         outputs=[("wt", f"{RC}/scaling_is.json", "json"), ("wt", f"{RC}/scaling_is.md", "text"),
                  ("wt", f"{RC}/scaling_is_budget.png", "binary")],
         micro=[(f"{RC}/scaling_is.json", "timing", "scaling_is_serial_timing_pass")]),
    dict(name="scaling_crossover", fast=True, cmd=["analysis/scaling_crossover.py"],
         outputs=[("wt", f"{RC}/scaling_crossover.json", "json")], micro=[]),
    dict(name="scaling_exact_facts", fast=True, cmd=["analysis/scaling_exact_facts.py"],
         outputs=[("wt", f"{RC}/scaling_exact_facts.json", "json")], micro=[]),
    dict(name="scaling_truncation_check", fast=True, cmd=["analysis/scaling_truncation_check.py"],
         outputs=[("wt", f"{RC}/scaling_truncation_check.json", "json")], micro=[]),
    dict(name="scaling_enumeration_check", fast=True, cmd=["analysis/scaling_enumeration_check.py"],
         outputs=[("wt", f"{RC}/scaling_enumeration_check.json", "json")], micro=[]),
    dict(name="scaling_answer_free_check", fast=True, cmd=["analysis/scaling_answer_free_check.py"],
         outputs=[("wt", f"{RC}/scaling_answer_free_check.json", "json")], micro=[]),
    dict(name="scaling_bootstrap_coverage", fast=True, cmd=["analysis/scaling_bootstrap_coverage.py", "--workers", "8"],
         outputs=[("wt", f"{RC}/scaling_bootstrap_coverage.json", "json")], micro=[]),
    dict(name="scaling_guarantee_cost", fast=True, cmd=["analysis/scaling_guarantee_cost.py", "--workers", "8"],
         outputs=[("wt", f"{RC}/scaling_guarantee_cost.json", "json")], micro=[]),
    # --- Stage 1 (two-country path-level extension)
    dict(name="tilt_timing", fast=True, cmd=["analysis/benchmark_tilt.py", "--timing-only", "--out-dir", "{tmp}"],
         copy=[(f"{RC}/tilt_benchmark.json", "tilt_benchmark.json")],
         outputs=[("tmp:tilt_benchmark.json", f"{RC}/tilt_benchmark.json", "json"), ("tmp:tilt_benchmark.md", f"{RC}/tilt_benchmark.md", "text")],
         micro=[("tmp:tilt_benchmark.json", "classical_wall_clock", "tilt_classical_wall_clock_pass")]),
    dict(name="tilt_exact_extras", fast=True, cmd=["analysis/tilt_exact_extras.py", "--workers", "8"],
         outputs=[("wt", f"{RC}/tilt_exact_extras.json", "json")], micro=[]),
    dict(name="conditioning_variance", fast=True, cmd=["analysis/conditioning_variance.py"],
         outputs=[("wt", f"{RC}/conditioning_variance.json", "json")], micro=[]),
    dict(name="independent_exact_check", fast=True, cmd=["analysis/independent_exact_check.py", "--workers", "8"],
         outputs=[("wt", f"{RC}/independent_exact_check.json", "json")], micro=[]),
    dict(name="independent_iqae_check", fast=True, cmd=["analysis/independent_iqae_check.py", "--workers", "8"],
         outputs=[("wt", f"{RC}/independent_iqae_check.json", "json")], micro=[]),
    dict(name="ce_side_check", fast=True, cmd=["analysis/ce_side_check.py", "--workers", "8"],
         outputs=[("wt", f"{RC}/ce_side_check.json", "json")], micro=[]),
    dict(name="mutation_check", fast=True, cmd=["analysis/mutation_check_tilt.py", "--workers", "8"],
         outputs=[("wt", f"{RC}/mutation_check.json", "json")], micro=[]),
    dict(name="tilt_quick", fast=True, cmd=["analysis/benchmark_tilt.py", "--quick", "--workers", "8", "--out-dir", "{tmp}"],
         outputs=[], micro=[]),
    # --- tests (QJLB_ROOT removed from the environment of every step)
    dict(name="tests_reference", fast=True, cmd=["-m", "pytest", "tests/test_reference.py", "-q", "-p", "no:cacheprovider"], outputs=[], micro=[], pytest=True),
    dict(name="tests_scaling_is", fast=True, cmd=["-m", "pytest", "tests/test_scaling_is.py", "-q", "-p", "no:cacheprovider"], outputs=[], micro=[], pytest=True),
    dict(name="tests_tilt", fast=True, cmd=["-m", "pytest", "tests/test_tilt.py", "-q", "-p", "no:cacheprovider"], outputs=[], micro=[], pytest=True),
    dict(name="tests_all", fast=True, cmd=["-m", "pytest", "tests", "-q", "-p", "no:cacheprovider"], outputs=[], micro=[], pytest=True),
    # --- slow (about 30 minutes with 14 workers): only with --include-slow or --only tilt_full
    dict(name="tilt_full", fast=False, cmd=["analysis/benchmark_tilt.py", "--workers", "14"],
         outputs=[("wt", f"{RC}/tilt_benchmark.json", "json"), ("wt", f"{RC}/tilt_benchmark.md", "text")], micro=[]),
]

# ---------------------------------------------------------------------------------------------- helpers


def git(*args, cwd=REPO, binary=False):
    p = subprocess.run(["git", *args], cwd=cwd, capture_output=True)
    if p.returncode:
        raise RuntimeError(f"git {' '.join(args)} failed: {p.stderr.decode(errors='replace')[:300]}")
    return p.stdout if binary else p.stdout.decode("utf-8", errors="replace").strip()


def cpu_load_percent(seconds=3):
    """Mean total CPU utilisation over a few seconds; None if it cannot be measured."""
    try:
        if os.name == "nt":
            cmd = (f"(Get-Counter '\\Processor(_Total)\\% Processor Time' -SampleInterval 1 -MaxSamples {seconds})"
                   ".CounterSamples | Measure-Object CookedValue -Average | Select-Object -ExpandProperty Average")
            out = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True, timeout=60).stdout
            return round(float(out.strip().replace(",", ".")), 1)
        if hasattr(os, "getloadavg"):
            time.sleep(seconds)
            return round(os.getloadavg()[0] / (os.cpu_count() or 1) * 100, 1)
    except Exception:
        return None
    return None


def machine_state():
    return {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
            "platform": platform.platform(), "cpu_count": os.cpu_count()}


def committed(rel):
    return git("show", f"HEAD:{rel}", binary=True)


def lines_of(b):
    return b.decode("utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n").split("\n")


def compare_json(old_bytes, new_bytes):
    r = CR.compare(json.loads(old_bytes.decode("utf-8")), json.loads(new_bytes.decode("utf-8")))
    bad = [d for d in r["diff"] if d[0] == "result"]
    env = [d for d in r["diff"] if d[0] == "environment"]
    return {"kind": "json", "identical": not bad, "result_leaves_compared": r["n"]["result"],
            "timing_leaves_ignored": r["n"]["timing"], "result_differences": len(bad),
            "diagnostics": {
                "environment_leaves": r["n"]["environment"],
                "result_difference_examples": [f"{CR._pattern(p)}: {str(x)[:50]} vs {str(y)[:50]}" for _, p, x, y, _k in bad[:5]],
                "environment_differences": [f"{CR._pattern(p)}: {str(x)[:40]!r} -> {str(y)[:40]!r}" for _, p, x, y, _k in env[:12]]}}


def compare_text(old_bytes, new_bytes):
    a, b = lines_of(old_bytes), lines_of(new_bytes)
    diff = [i + 1 for i in range(min(len(a), len(b))) if a[i] != b[i]]
    return {"kind": "text", "identical": a == b, "lines_committed": len(a), "lines_regenerated": len(b),
            "n_differing_lines": len(diff) + abs(len(a) - len(b)),
            "diagnostics": {"differing_line_numbers": diff[:60],
                            "differing_line_examples": [f"{i}: {a[i - 1][:90]!r} -> {b[i - 1][:90]!r}" for i in diff[:6]]}}


def compare_binary(old_bytes, new_bytes):
    ha, hb = hashlib.sha256(old_bytes).hexdigest(), hashlib.sha256(new_bytes).hexdigest()
    return {"kind": "binary", "identical": ha == hb, "sha256_committed": ha[:16], "sha256_regenerated": hb[:16]}


class Worktree:
    def __init__(self, existing=None, keep=False):
        self.existing, self.keep, self.path = existing, keep, None

    def __enter__(self):
        if self.existing:
            self.path = Path(self.existing)
            return self.path
        self.path = Path(tempfile.mkdtemp(prefix="adb-regen-wt-"))
        shutil.rmtree(self.path)                                      # git wants to create the folder itself
        git("worktree", "add", "--detach", str(self.path), "HEAD")
        return self.path

    def __exit__(self, *exc):
        if self.existing or self.keep:
            return
        try:
            git("worktree", "remove", "--force", str(self.path))
        except RuntimeError:
            shutil.rmtree(self.path, ignore_errors=True)
        git("worktree", "prune")


def step_failed(res):
    """A step fails if it exits non-zero or a compared JSON differs (markdown and PNG differences are informative only)."""
    return res["exit_code"] != 0 or any(o.get("kind") == "json" and not o.get("identical", False) or o.get("missing_regenerated_file")
                                        for o in res["outputs"].values())


def run_step(step, wt, max_load, force):
    tmp = Path(tempfile.mkdtemp(prefix="adb-regen-tmp-"))
    for rel, name in step.get("copy", []):
        (tmp / name).write_bytes(committed(rel))
    cmd = [sys.executable] + [a.replace("{tmp}", str(tmp)) for a in step["cmd"]]
    load = cpu_load_percent(3)
    if (load is None or load > max_load) and not force:
        raise SystemExit(f"CPU load before step {step['name']} is {'unavailable' if load is None else str(load) + '%'} "
                         f"(--max-load {max_load}%): cannot confirm that the machine is idle. Close other work, or use --force "
                         f"and treat the timings as 'measured under load'")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    env.pop("QJLB_ROOT", None)                                      # every step runs without the official package
    t0 = time.perf_counter()
    p = subprocess.run(cmd, cwd=wt, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    dt = time.perf_counter() - t0
    res = {"command": "python " + " ".join(step["cmd"]).replace("{tmp}", "<tmp>"), "fast": step["fast"],
           "exit_code": p.returncode, "runtime_seconds": round(dt, 1), "cpu_load_percent_before": load, "outputs": {}}
    if p.returncode:
        res["diagnostics"] = {"stderr_tail": (p.stderr or p.stdout)[-600:]}
    if step.get("pytest"):
        m = re.findall(r"(\d+) (passed|failed|skipped|error)", p.stdout.splitlines()[-1] if p.stdout else "")
        res["pytest_counts"] = {k: int(v) for v, k in m}
    micro = {}
    for where, rel, kind in step["outputs"]:
        new_path = (tmp / where.split(":", 1)[1]) if where.startswith("tmp:") else (Path(wt) / rel)
        if not new_path.is_file():
            res["outputs"][rel] = {"identical": False, "missing_regenerated_file": True}
            continue
        new, old = new_path.read_bytes(), committed(rel)
        res["outputs"][rel] = {"json": compare_json, "text": compare_text, "binary": compare_binary}[kind](old, new)
    for where, key, label in step["micro"]:
        src = (tmp / where.split(":", 1)[1]) if where.startswith("tmp:") else (Path(wt) / where)
        if src.is_file():
            micro[label] = json.loads(src.read_text(encoding="utf-8")).get(key)
    shutil.rmtree(tmp, ignore_errors=True)
    return res, micro


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--include-slow", action="store_true")
    ap.add_argument("--only", nargs="+", metavar="STEP")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--max-load", type=float, default=20.0, help="refuse to start above this CPU load in percent (default 20)")
    ap.add_argument("--force", action="store_true", help="run although the CPU is not idle (timings then count as measured under load)")
    ap.add_argument("--worktree", default=None, help="use this existing clean checkout instead of creating a temporary worktree")
    ap.add_argument("--keep-worktree", action="store_true")
    ap.add_argument("--no-write", action="store_true")
    ap.add_argument("--merge", action="store_true",
                    help="merge the steps of this run into the existing regeneration_check.json instead of replacing it "
                         "(e.g. --only tilt_full --merge after the fast steps)")
    args = ap.parse_args()
    if args.list:
        for s in STEPS:
            print(f"{s['name']:18s} {'fast' if s['fast'] else 'SLOW'}  python {' '.join(s['cmd'])}   -> {', '.join(o[1] for o in s['outputs']) or '(runtime and exit code only)'}")
        return 0
    chosen = [s for s in STEPS if (args.only and s["name"] in args.only) or (not args.only and (s["fast"] or args.include_slow))]
    if args.only:
        unknown = set(args.only) - {s["name"] for s in STEPS}
        if unknown:
            raise SystemExit(f"unknown steps: {sorted(unknown)}")
    dirty = git("status", "--porcelain", "--untracked-files=no")
    if dirty:
        print("note: the working tree has uncommitted changes; the check regenerates and compares HEAD, not your files:\n" + dirty[:400])
    head = git("rev-parse", "HEAD")
    load0 = cpu_load_percent(5)
    print(f"HEAD {head[:7]}; CPU load before starting: {load0}%; steps: {', '.join(s['name'] for s in chosen)}")
    steps, micro_all = {}, {}
    with Worktree(args.worktree, args.keep_worktree) as wt:
        for s in chosen:
            print(f"--- {s['name']}: python {' '.join(s['cmd'])}", flush=True)
            res, micro = run_step(s, wt, args.max_load, args.force)
            res["head_commit"] = head
            steps[s["name"]] = res
            micro_all.update(micro)
            print(f"    exit {res['exit_code']}, {res['runtime_seconds']} s, CPU before {res['cpu_load_percent_before']}%")
            for rel, o in res["outputs"].items():
                if o.get("kind") == "json":
                    print(f"    {rel}: {'IDENTICAL' if o['identical'] else 'DIFFERENT'} ({o['result_leaves_compared']} result leaves, "
                          f"{o['timing_leaves_ignored']} timing leaves ignored, {len(o['diagnostics']['environment_differences'])} environment differences)")
                elif o.get("kind") == "text":
                    print(f"    {rel}: {'identical' if o['identical'] else str(o['n_differing_lines']) + ' lines differ (timing text expected)'}")
                elif o.get("kind") == "binary":
                    print(f"    {rel}: {'identical bytes' if o['identical'] else 'bytes differ (informative)'}")
                else:
                    print(f"    {rel}: {o}")
    skipped = {s["name"]: {"reason": "slow step; add --include-slow", "command": "python " + " ".join(s["cmd"])}
               for s in STEPS if s not in chosen and not s["fast"]}
    if args.merge and OUT_JSON.is_file():
        prev = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        steps = {**prev.get("steps", {}), **steps}
        micro_all = {**prev.get("micro_timings", {}), **micro_all}
        skipped = {k: v for k, v in {**prev.get("skipped", {}), **skipped}.items() if k not in steps}
    ok = not any(step_failed(r) for r in steps.values())
    out = {"meta": {"title": "Regeneration check: committed result files rebuilt from a clean worktree", "head_commit": head,
                    "script": "analysis/regeneration_check.py"},
           "machine": {**machine_state(), "cpu_load_percent_before_first_step": load0, "max_load_percent_allowed": args.max_load,
                       "forced": bool(args.force)},
           "steps": steps, "micro_timings": micro_all, "skipped": skipped,
           "all_json_identical": bool(ok)}
    if not args.no_write:
        OUT_JSON.write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
        print("wrote", OUT_JSON.relative_to(REPO))
    print("ALL STEPS RAN AND EVERY COMPARED JSON IS IDENTICAL" if ok else "THERE ARE FAILURES OR DIFFERENCES: see above")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
