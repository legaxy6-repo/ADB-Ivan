"""Render the generated blocks of docs/CLAIMS_REVIEW.md from docs/claims_review_rows.json.

Run from the repo root:
    python analysis/build_claims_review.py                 # rewrites the marked blocks of docs/CLAIMS_REVIEW.md in place
    python analysis/build_claims_review.py --check         # exit 1 if the md is out of date with the rows (writes nothing)

The md keeps its hand-written text (scope, rules, positive findings, provenance); only the text between these marker
pairs is replaced:
    <!-- index:begin --> ... <!-- index:end -->        counts and the one-row-per-sentence index table
    <!-- rows:begin -->  ... <!-- rows:end -->         one section per row: verbatim current text, the single proposed
                                                       replacement, the evidence (file and line), the reconciliation
    <!-- unchanged:begin --> ... <!-- unchanged:end --> sentences that were considered and left alone, with the reason
Verify the rows themselves (quotes, lines, evidence, wording rules) with analysis/check_claims_review.py.
"""
import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FILE_ORDER = ["README.md", "docs/V2_NOTES.md", "docs/SCALING.md", "docs/OFFICIAL_BENCHMARK.md",
              "submission/proposal/proposal.html", "submission/deck/build_deck.js"]
LANG = {".md": "markdown", ".html": "html", ".js": "js"}
RANK = {"high": 0, "medium": 1, "low": 2}


def fence(text, lang):
    longest = max([len(m) for m in re.findall(r"`+", text)] + [2])
    bar = "`" * max(3, longest + 1)
    return f"{bar}{lang}\n{text}\n{bar}"


def cell(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def inline(s):
    s = str(s)
    longest = max([len(m) for m in re.findall(r"`+", s)] + [0])
    bar = "`" * (longest + 1)
    pad = " " if s.startswith("`") or s.endswith("`") else ""
    return f"{bar}{pad}{s}{pad}{bar}"


def start_line(r):
    return int(str(r["lines"]).partition("-")[0])


def sort_rows(rows):
    order = {f: i for i, f in enumerate(FILE_ORDER)}
    return sorted(rows, key=lambda r: (order.get(r["file"], 99), start_line(r), r["id"]))


def build_index(rows):
    by_file, by_cons = {}, {"high": 0, "medium": 0, "low": 0}
    for r in rows:
        by_file[r["file"]] = by_file.get(r["file"], 0) + 1
        by_cons[r.get("consequence", "low")] = by_cons.get(r.get("consequence", "low"), 0) + 1
    out = [f"**{len(rows)} rows** (one per affected sentence): "
           + ", ".join(f"{f} {by_file[f]}" for f in FILE_ORDER if f in by_file)
           + f". Consequence: {by_cons['high']} high, {by_cons['medium']} medium, {by_cons['low']} low.", "",
           "| ID | File : lines | Scope | Basis | Consequence | Why it matters |", "|---|---|---|---|---|---|"]
    for r in sort_rows(rows):
        out.append(f"| {r['id']} | {r['file']} : {r['lines']} | {cell(r.get('scope', ''))} | {cell(r.get('basis', ''))} | "
                   f"{r.get('consequence', '')} | {cell(r.get('why', ''))} |")
    return "\n".join(out)


def build_rows(rows):
    out, cur = [], None
    for r in sort_rows(rows):
        if r["file"] != cur:
            cur = r["file"]
            out += ["", f"## {cur}", ""]
        lang = LANG.get(Path(r["file"]).suffix, "text")
        out.append(f"### {r['id']} · {r['file']}:{r['lines']}")
        out.append("")
        meta = [f"**Scope:** {r.get('scope', '')}", f"**Basis:** {r.get('basis', '')}", f"**Consequence:** {r.get('consequence', '')}"]
        if r.get("positive_finding", "none") != "none":
            meta.append(f"**Positive finding kept:** {r['positive_finding']}")
        out.append(" · ".join(meta))
        out += ["", "Current (verbatim):", "", fence(r["current"], lang), "", "Proposed replacement:", "", fence(r["proposed"], lang), "",
                "Evidence:", ""]
        for ev in r.get("evidence", []):
            out.append(f"- {inline(ev['file'] + ':' + str(ev['line']))}: {inline(ev['contains'])}")
        if not r.get("evidence"):
            out.append("- (no number in the replacement needs a source)")
        if r.get("derivation"):
            out += ["", f"Derivation: {r['derivation']}"]
        if r.get("conflict"):
            out += ["", f"Reconciliation of the two earlier proposals: {r['conflict']}"]
        if r.get("sources"):
            out += ["", f"Earlier proposals covering this sentence: {r['sources']}."]
        out.append("")
    return "\n".join(out).strip("\n")


def build_unchanged(items):
    if not items:
        return "(none recorded)"
    out = ["| File : lines | Text starts with | Why it is left unchanged |", "|---|---|---|"]
    order = {f: i for i, f in enumerate(FILE_ORDER)}
    for u in sorted(items, key=lambda u: (order.get(u.get("file", ""), 99), u.get("lines", ""))):
        out.append(f"| {u.get('file', '')} : {u.get('lines', '')} | {cell(u.get('text_start', ''))} | {cell(u.get('reason', ''))} |")
    return "\n".join(out)


def replace_block(md, name, body):
    pat = re.compile(rf"(<!-- {name}:begin -->)(.*?)(<!-- {name}:end -->)", re.S)
    if not pat.search(md):
        raise SystemExit(f"marker pair '{name}' not found in the md")
    return pat.sub(lambda m: f"{m.group(1)}\n{body}\n{m.group(3)}", md, count=1)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--rows", default=str(REPO / "docs" / "claims_review_rows.json"))
    ap.add_argument("--md", default=str(REPO / "docs" / "CLAIMS_REVIEW.md"))
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    data = json.loads(Path(args.rows).read_text(encoding="utf-8"))
    rows = data["rows"] if isinstance(data, dict) else data
    unchanged = data.get("unchanged", []) if isinstance(data, dict) else []
    md_path = Path(args.md)
    old = md_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    new = replace_block(old, "index", build_index(rows))
    new = replace_block(new, "rows", build_rows(rows))
    new = replace_block(new, "unchanged", build_unchanged(unchanged))
    if args.check:
        print("up to date" if new == old else "OUT OF DATE: run analysis/build_claims_review.py")
        return 0 if new == old else 1
    if new != old:
        md_path.write_text(new, encoding="utf-8")
        print(f"rewrote {md_path} ({len(rows)} rows, {len(unchanged)} unchanged entries)")
    else:
        print("already up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
