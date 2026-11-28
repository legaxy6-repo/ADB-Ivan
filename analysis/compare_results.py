"""Compare two result JSON files for exact equality, ignoring only timing, and reporting environment fields.

Run from the repo root:
    python analysis/compare_results.py COMMITTED.json REGENERATED.json [--rtol 0] [--show 20]

Used by the regeneration check of docs/CLASSICAL_EXTENSION.md (section "Regeneration"): a result file is regenerated
by the command listed there, from a clean worktree, and compared with the committed copy. Exit code 0 = identical.

Every leaf of the two JSON trees is classified by the NAMES of the keys on its path:
  timing       a key containing "seconds", "elapsed" or "wall", a key ending in "_ms" or containing "ms_per", and the
               whole subtrees "timing" and "classical_wall_clock". Wall-clock values differ between runs by nature;
               they are counted and never compared.
  environment  keys named python, numpy, scipy, platform, cpu_count, workers, date, git, machine, diagnostics,
               cpu_load*, or containing "commit", and "code_modified_since_commit". They describe the machine, the
               load and the git state of a run. A difference is PRINTED but does not fail the check (re-running at
               another commit or on another machine changes them).
  result       everything else. Must be equal: integers, strings, booleans and null exactly, floats exactly (==, NaN
               equals NaN) unless --rtol is given, in which case math.isclose(rel_tol=rtol) is used and the largest
               relative difference is printed. A missing or extra key is a difference.
Nothing else is ignored, and the classes of every ignored or reported path are printed so that nothing is hidden.
"""
import argparse
import json
import math
import re
import sys
from collections import Counter

TIMING_KEY = re.compile(r"(seconds|elapsed|wall)|(_ms$)|(ms_per)|^(timing|classical_wall_clock)$", re.I)
ENV_KEY = re.compile(r"^(python|numpy|scipy|platform|cpu_count|workers|date|git|machine|diagnostics|code_modified_since_commit|cpu_load\w*)$|commit", re.I)


def classify(path):
    """'timing' > 'environment' > 'result', by the key names on the path (list indices are ignored)."""
    keys = [p for p in path if isinstance(p, str)]
    if any(TIMING_KEY.search(k) for k in keys):
        return "timing"
    if any(ENV_KEY.search(k) for k in keys):
        return "environment"
    return "result"


def _same(a, b, rtol):
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, float) or isinstance(b, float):
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            if math.isnan(a) and math.isnan(b):
                return True
            return a == b if rtol == 0 else math.isclose(a, b, rel_tol=rtol, abs_tol=0.0)
        return False
    return a == b


def _rel(a, b):
    try:
        return abs(a - b) / max(abs(a), abs(b), 1e-300)
    except TypeError:
        return float("nan")


def walk(a, b, path, out, rtol):
    """Append (class, path, a, b, kind) for every leaf difference and ('equal', path, ...) counts via out['n']."""
    cls = classify(path)
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                c = classify(path + [k])
                out["diff"].append((c, path + [k], a.get(k, "<missing>"), b.get(k, "<missing>"), "key set"))
                continue
            walk(a[k], b[k], path + [k], out, rtol)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out["diff"].append((cls, path, f"len {len(a)}", f"len {len(b)}", "list length"))
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, path + [i], out, rtol)
    else:
        if cls == "timing":
            out["n"]["timing"] += 1
            out["paths"]["timing"][_pattern(path)] += 1
            return
        out["n"][cls] += 1
        if cls == "result":
            out["paths"]["result"][_pattern(path)] += 1
        if type(a) is not type(b) and not (isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) and not isinstance(b, bool)):
            out["diff"].append((cls, path, a, b, "type"))
        elif not _same(a, b, rtol):
            out["diff"].append((cls, path, a, b, "value"))
        elif isinstance(a, float) and a != b:
            out["close"] = max(out["close"], _rel(a, b))


def _pattern(path):
    """Path with list indices and scenario / n-like keys collapsed, for compact reporting."""
    parts = []
    for p in path:
        if isinstance(p, int):
            parts.append("[]")
        elif re.fullmatch(r"(adb-[a-z-]+|n?\d+(\.\d+)?(e-?\d+)?)", str(p)):
            parts.append("*")
        else:
            parts.append(str(p))
    return "/" + "/".join(parts)


def compare(a, b, rtol=0.0):
    out = {"diff": [], "n": Counter(), "paths": {"timing": Counter(), "result": Counter()}, "close": 0.0}
    walk(a, b, [], out, rtol)
    return out


def main():
    if hasattr(sys.stdout, "reconfigure"):                      # the Windows console is cp1252; values may contain non-ASCII text
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("committed")
    ap.add_argument("regenerated")
    ap.add_argument("--rtol", type=float, default=0.0, help="relative tolerance for floats (default 0 = exact)")
    ap.add_argument("--show", type=int, default=20, help="maximum number of differences to print per class")
    args = ap.parse_args()
    with open(args.committed, encoding="utf-8") as fh:
        a = json.load(fh)
    with open(args.regenerated, encoding="utf-8") as fh:
        b = json.load(fh)
    r = compare(a, b, args.rtol)
    bad = [d for d in r["diff"] if d[0] == "result"]
    env = [d for d in r["diff"] if d[0] == "environment"]
    n = r["n"]
    print(f"compared {n['result']} result leaves; ignored {n['timing']} timing leaves; {n['environment']} environment leaves reported")
    print(f"timing paths ignored ({len(r['paths']['timing'])} distinct):")
    for p, c in sorted(r["paths"]["timing"].items()):
        print(f"    {c:6d}  {p}")
    if env:
        print(f"environment differences ({len(env)}, informational):")
        for _, p, x, y, _k in env[: args.show]:
            print(f"    {_pattern(p)}: {str(x)[:60]!r} -> {str(y)[:60]!r}")
    if args.rtol:
        print(f"largest relative difference among unequal floats: {r['close']:.3g} (rtol {args.rtol:g})")
    if bad:
        print(f"RESULT DIFFERENCES: {len(bad)}")
        for _, p, x, y, k in bad[: args.show]:
            rel = f"  rel {_rel(x, y):.3g}" if isinstance(x, (int, float)) and isinstance(y, (int, float)) else ""
            print(f"    {k}: {_pattern(p)} {p[-3:]}: {str(x)[:70]} vs {str(y)[:70]}{rel}")
        print("DIFFERENT")
        return 1
    print("IDENTICAL (result fields exactly equal; timing ignored; environment reported above)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
