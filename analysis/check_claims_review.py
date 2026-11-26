"""Check docs/CLAIMS_REVIEW.md against the files it reviews (quotes, line numbers, evidence, wording rules).

Run from the repo root:
    python analysis/check_claims_review.py                        # checks docs/claims_review_rows.json
    python analysis/check_claims_review.py ROWS.json [ROWS2.json] [--write-resolved OUT.json]

Input: JSON file(s), each a list of rows or {"rows": [...]}; every row has
    id, file, lines ("a-b", 1-based), current (verbatim text), proposed, evidence [{file, line, contains}],
    scope, basis, has_quantum_number, consequence, positive_finding.
Per row it checks, reading the files as they are (CRLF read as LF):
  QUOTE      "current" occurs verbatim in "file", and one occurrence lies inside "lines". A row whose "current"
             is gone but whose "proposed" is present is reported as APPLIED (the edit was made); otherwise a
             missing quote is a hard failure.
  EVIDENCE   every evidence item's "contains" occurs on its cited line; if not, it is searched within +-8 lines
             and then in the whole file (MOVED, with the new line) or reported MISSING (hard failure).
  RULES      heuristic warnings, never failures, to direct a human read: a quantum number whose replacement does
             not say "ideal"/"noiseless", does not say "quer"/"oracle call", or does not name the IQAE alpha; any
             Stage 2 sampler wording (primitive-variable / term-level / latent-factor importance sampler or its
             0.26% / 0.0026 figures) in the same row as a v2 IW-IQAE figure.
--write-resolved writes the rows with every MOVED evidence line corrected (a unique new location only).
Exit code 0 when there is no hard failure.
"""
import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

_cache = {}


def read_lines(root, rel):
    key = (str(root), rel)
    if key not in _cache:
        p = Path(root) / rel
        _cache[key] = p.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n") if p.is_file() else None
    return _cache[key]


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def occurrences(text, needle):
    out, start = [], 0
    while True:
        i = text.find(needle, start)
        if i < 0:
            return out
        out.append(i)
        start = i + 1


def parse_lines(s):
    a, _, b = str(s).partition("-")
    return int(a), int(b or a)


ALPHA = re.compile(r"alpha|α|&alpha;|\\u03b1", re.I)
IDEAL = re.compile(r"ideal|noiseless", re.I)
QUERY = re.compile(r"quer(y|ies)|oracle call|oracle application|calls", re.I)
STAGE2_SAMPLER = re.compile(r"primitive[- ]variable|primitive level|term-level importance|latent-factor importance|0\.26\s?%|0\.0026|\bBB\b", re.I)
V2_IWIQAE = re.compile(r"1\.80\s?%|1\.8\s?%|1\.71\s?%|1\.7\s?%|0\.018\b|IW-IQAE", re.I)


def check_row(row, root):
    res = {"id": row.get("id", "?"), "hard": [], "warn": [], "notes": []}
    text = read_lines(root, row["file"])
    if text is None:
        res["hard"].append(f"QUOTE: file not found: {row['file']}")
        return res
    cur = row["current"].replace("\r\n", "\n")
    a, b = parse_lines(row["lines"])
    occ = occurrences(text, cur)
    inside = [o for o in occ if a <= line_of(text, o) <= b or a <= line_of(text, o + max(len(cur) - 1, 0)) <= b]
    if inside:
        res["notes"].append("quote ok")
    elif occ:
        res["hard"].append(f"QUOTE: found at line {line_of(text, occ[0])} but the row says lines {row['lines']}")
    else:
        prop = row.get("proposed", "").replace("\r\n", "\n")
        if len(prop) >= 20 and prop in text:
            res["notes"].append("APPLIED: the current text is gone and the proposed text is present")
        else:
            res["hard"].append("QUOTE: the current text does not occur in the file")
    if len(occ) > 1:
        res["notes"].append(f"current text occurs {len(occ)} times")
    resolved = []
    for ev in row.get("evidence", []):
        et = read_lines(root, ev["file"])
        new = dict(ev)
        if et is None:
            res["hard"].append(f"EVIDENCE: file not found: {ev['file']}")
            resolved.append(new)
            continue
        lines = et.split("\n")
        ln = int(ev["line"])
        needle = ev["contains"]
        if 1 <= ln <= len(lines) and needle in lines[ln - 1]:
            resolved.append(new)
            continue
        near = [i + 1 for i in range(max(0, ln - 9), min(len(lines), ln + 8)) if needle in lines[i]]
        if near:
            new["line"] = near[0]
            res["warn"].append(f"EVIDENCE MOVED: {ev['file']} {needle!r} line {ln} -> {near[0]}")
        else:
            anywhere = sorted({line_of(et, o) for o in occurrences(et, needle)})
            if len(anywhere) == 1:
                new["line"] = anywhere[0]
                res["warn"].append(f"EVIDENCE MOVED: {ev['file']} {needle!r} line {ln} -> {anywhere[0]}")
            elif anywhere:
                res["warn"].append(f"EVIDENCE AMBIGUOUS: {ev['file']} {needle!r} not at line {ln}; occurs on {len(anywhere)} lines")
            else:
                res["hard"].append(f"EVIDENCE MISSING: {ev['file']} line {ln} does not contain {needle!r} (nowhere in the file)")
        resolved.append(new)
    res["resolved_evidence"] = resolved
    prop = row.get("proposed", "")
    if row.get("has_quantum_number"):
        if not IDEAL.search(prop):
            res["warn"].append("RULES: quantum number without 'ideal'/'noiseless'")
        if not QUERY.search(prop):
            res["warn"].append("RULES: quantum number without 'queries'/'oracle calls'")
        if not ALPHA.search(prop):
            res["warn"].append("RULES: quantum number without the IQAE alpha")
    if STAGE2_SAMPLER.search(prop) and V2_IWIQAE.search(prop) and row.get("scope") != "scaling-study":
        res["warn"].append("RULES: Stage 2 sampler wording next to an IW-IQAE figure in a non-scaling row")
    elif STAGE2_SAMPLER.search(prop) and re.search(r"1\.80\s?%|1\.71\s?%|\b7[x×] more accurate", prop):
        res["warn"].append("RULES: Stage 2 sampler wording next to the v2 IW-IQAE figure")
    return res


def main():
    if hasattr(sys.stdout, "reconfigure"):                      # the Windows console is cp1252; the quotes contain en dashes and the multiplication sign
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("rows", nargs="*", default=[str(REPO / "docs" / "claims_review_rows.json")])
    ap.add_argument("--root", default=str(REPO))
    ap.add_argument("--write-resolved", default=None, help="write the rows with corrected evidence lines to this file")
    ap.add_argument("--quiet", action="store_true", help="print only failures and the summary")
    args = ap.parse_args()
    rows = []
    for f in args.rows:
        d = json.loads(Path(f).read_text(encoding="utf-8"))
        rows += d["rows"] if isinstance(d, dict) else d
    ids = [r["id"] for r in rows]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    results = [check_row(r, args.root) for r in rows]
    n_hard = sum(bool(r["hard"]) for r in results)
    n_warn = sum(bool(r["warn"]) for r in results)
    n_applied = sum(any(n.startswith("APPLIED") for n in r["notes"]) for r in results)
    for r in results:
        if r["hard"] or (r["warn"] and not args.quiet):
            print(f"{r['id']}:")
            for m in r["hard"]:
                print(f"   FAIL  {m}")
            for m in r["warn"]:
                print(f"   warn  {m}")
    if dup:
        print("duplicate ids:", ", ".join(dup))
    by_file = {}
    for r in rows:
        by_file[r["file"]] = by_file.get(r["file"], 0) + 1
    print(f"{len(rows)} rows in {len(by_file)} files: " + ", ".join(f"{k} {v}" for k, v in sorted(by_file.items())))
    print(f"hard failures: {n_hard} rows; warnings: {n_warn} rows; applied edits: {n_applied} rows; duplicate ids: {len(dup)}")
    if args.write_resolved:
        out = []
        for r, res in zip(rows, results):
            r2 = dict(r)
            r2["evidence"] = res["resolved_evidence"]
            out.append(r2)
        Path(args.write_resolved).write_text(json.dumps({"rows": out}, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"wrote {args.write_resolved}")
    return 1 if (n_hard or dup) else 0


if __name__ == "__main__":
    sys.exit(main())
