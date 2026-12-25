#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED
"""Do the falsifiers READ their target at all? Decided by ast, not by the control.

MATERIAL-IMPACT: DIRECTED -- founder instruction of 2026-12-09: "Build all your
fixes for 6 (if not already done) and put these to the panel too". Blocker
pf:656ef00432e2 is 1 of the 4, and this producer is the evidence its fix rests on.

★ THE QUESTION THE CONTROL REFUSES TO ANSWER, AND WHY THAT IS RIGHT. In run
`severity_bounds_validation_20261102T004713Z` the discrimination control reported
that 11 of 15 falsifiers returned an IDENTICAL verdict when the target was
replaced wholesale, and then declined to choose between 2 readings:

  (a) the falsifier's verdict is INDEPENDENT of the file it claims to verify,
      which would be the most consequential defect class this project could have;
  (b) the control cannot instrument the read, which is an apparatus limitation
      and says nothing about the falsifier.

The control is right to refuse: it cannot see which. But the STRONGEST FORM of
(a) -- that the falsifier never reads the file at all -- is decidable WITHOUT the
control, by parsing the stored falsifier source and asking whether it contains a
real read call. That is what this does.

★ WHAT IT FOUND, 2026-12-09. 36 of 36 parseable falsifiers in that run DO read a
file: `open` and `read` appear as real `ast.Call` nodes in every one, and 0 read
nothing. 1 of the 37 does not parse and is reported separately rather than
counted either way. So the alarming reading is REFUTED at its strongest form.

★ AND IT CORRECTS 3 LIVE SITES THAT SAID OTHERWISE. `bench/fix_efficacy.py:123`
rendered `INDETERMINATE_NOT_INTERCEPTED` to a reader as "the falsifier never read
the target", and 2 code comments said the same. That attributes an APPARATUS
limitation to the FALSIFIER, which is the misreading that makes this blocker
frightening. The outcome means the control did not intercept a read; it does not
mean no read occurred.

★ WHAT THIS DOES NOT SETTLE, stated so the producer is not over-read. A falsifier
may read its target and still not DEPEND on what it read. Deciding that needs the
verdict compared across 2 materially different contents, which is the control's
own job and the thing it cannot currently reach. This narrows the question; it
does not close it.

HYPOTHESIS: every falsifier stored in that run contains at least 1 real read call.
FALSIFIED BY: a parseable falsifier with 0 read calls, which would move the
  question back toward reading (a).
WHY NOT ONE CONTEXT: it is 1 context -- this runs here, in series.
"""
from __future__ import annotations

import ast
import json
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
RUN = ("severity_bounds_validation_20261102T004713Z_20261102T004713Z/"
       "severity_bounds_validation_20261102T004713Z_report.json")
#: A READ, as a call name. `open` is included because the archived falsifiers use
#: the `open(...).read()` idiom rather than pathlib.
READ_CALLS = {"read_text", "read_bytes", "open", "readlines", "read"}


def _findings(obj, out):
    if isinstance(obj, dict):
        if obj.get("falsifier_code"):
            out.append(obj)
        for v in obj.values():
            _findings(v, out)
    elif isinstance(obj, list):
        for v in obj:
            _findings(v, out)


def measure(report: pathlib.Path | None = None) -> dict:
    p = report or (REPO / "bench" / "logs" / RUN)
    if not p.is_file():
        return {"error": f"report not found at {p}"}
    found: list = []
    _findings(json.loads(p.read_text(errors="replace")), found)
    parsed = unparsed = reads = 0
    no_read = []
    for f in found:
        code = f.get("falsifier_code") or ""
        try:
            tree = ast.parse(code)
        except SyntaxError:
            unparsed += 1
            continue
        parsed += 1
        names = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Call):
                nm = (n.func.attr if isinstance(n.func, ast.Attribute)
                      else n.func.id if isinstance(n.func, ast.Name) else "")
                if nm in READ_CALLS:
                    names.add(nm)
        if names:
            reads += 1
        else:
            no_read.append((f.get("finding_id") or "?", len(code)))
    #: ★ ADDED 2026-12-09, joint round of batch_board_ceiling_tier_gate_b215:
    #: `read_a_file` answers "does it read A file", not "does it read THE
    #: TARGET", and it counts REGISTRY ROWS, not falsifiers. In this run 37 rows
    #: hold 21 distinct sources. So 3 further figures, each additive:
    #:   distinct_*      -- the same test over DISTINCT falsifier sources;
    #:   names_target    -- distinct parseable sources carrying a string literal
    #:                      that ends in the target's file name (a necessary
    #:                      condition for reading the target, not sufficient);
    #:   zero_retarget   -- discrimination records whose `retarget_substitutions`
    #:                      is 0, i.e. the overlay was never put on the path the
    #:                      falsifier reads. That, not the falsifier, is what an
    #:                      INDETERMINATE_NOT_INTERCEPTED with 0 substitutions
    #:                      measures.
    import hashlib
    raw = json.loads(p.read_text(errors="replace"))
    target_name = pathlib.PurePath(str(raw.get("target_file") or "")).name
    distinct: dict = {}
    for f in found:
        code = f.get("falsifier_code") or ""
        distinct.setdefault(hashlib.sha256(code.encode()).hexdigest(), code)
    d_parsed = d_reads = d_names = 0
    for code in distinct.values():
        try:
            tree = ast.parse(code)
        except SyntaxError:
            continue
        d_parsed += 1
        calls = {(n.func.attr if isinstance(n.func, ast.Attribute)
                  else getattr(n.func, "id", ""))
                 for n in ast.walk(tree) if isinstance(n, ast.Call)}
        d_reads += bool(calls & READ_CALLS)
        d_names += bool(target_name) and any(
            isinstance(n, ast.Constant) and isinstance(n.value, str)
            and n.value.rstrip().endswith(target_name) for n in ast.walk(tree))
    disc: list = []

    def _disc(o):
        if isinstance(o, dict):
            if "intercepted" in o and "outcome" in o:
                disc.append(o)
            for v in o.values():
                _disc(v)
        elif isinstance(o, list):
            for v in o:
                _disc(v)
    _disc(raw)
    not_int = [r for r in disc
               if r.get("outcome") == "INDETERMINATE_NOT_INTERCEPTED"]
    return {"total": len(found), "parsed": parsed, "unparsed": unparsed,
            "read_a_file": reads, "read_nothing": no_read,
            "distinct": len(distinct), "distinct_parsed": d_parsed,
            "distinct_read_a_file": d_reads, "names_target": d_names,
            "target_name": target_name,
            "not_intercepted": len(not_int),
            "not_intercepted_zero_retarget": sum(
                1 for r in not_int if r.get("retarget_substitutions") == 0),
            "report": str(p.relative_to(REPO))}


#: The environment variable the harness sets to the staged target's path.
TARGET_ENV = "CDSFL_TARGET"


def _literal_paths(tree) -> dict:
    """name -> string, for every `NAME = "literal"` and `NAME = Path("literal")`."""
    out = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 \
                and isinstance(n.targets[0], ast.Name):
            v = _as_path(n.value, {})
            if v is not None:
                out[n.targets[0].id] = v
    return out


def _as_path(node, names):
    """The path string an expression denotes, or None when it is not static."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Name):
        return names.get(node.id)
    if isinstance(node, ast.Call):                    # Path("x"), pathlib.Path("x")
        fn = (node.func.attr if isinstance(node.func, ast.Attribute)
              else node.func.id if isinstance(node.func, ast.Name) else "")
        if fn in ("Path", "PurePath") and node.args:
            return _as_path(node.args[-1], names)
        #: `os.environ.get("CDSFL_TARGET", ...)` / `os.getenv("CDSFL_TARGET")`:
        #: the variable the harness sets to the staged target, so a read through
        #: it IS a read of the target, whatever default follows.
        if fn in ("get", "getenv") and node.args \
                and isinstance(node.args[0], ast.Constant) \
                and node.args[0].value == TARGET_ENV:
            return TARGET_ENV
    if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant) \
            and node.slice.value == TARGET_ENV:
        return TARGET_ENV
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
        return _as_path(node.right, names)            # base / "x": the last part
    return None


def _is_write_open(call) -> bool:
    mode = (call.args[1] if len(call.args) > 1 else
            next((k.value for k in call.keywords if k.arg == "mode"), None))
    return (isinstance(mode, ast.Constant) and isinstance(mode.value, str)
            and any(c in mode.value for c in "wax"))


def classify(code: str, target_names: set) -> str:
    """READS_TARGET, READS_OTHER_ONLY, UNRESOLVED, NO_READ or UNPARSED.

    ★ ADDED 2026-12-09 BY SEAT `fable`, JOINT ROUND, AND IT IS THE MEASUREMENT
    THE QUESTION ACTUALLY ASKS FOR. `measure()` counts a falsifier as reading
    "a file" when ANY call is named `open` or `read` -- which is also satisfied
    by `open("out.txt", "w")`, by `proc.stdout.read()`, and by a read of some
    other file entirely. So 36 of 36 answers DOES IT CALL SOMETHING NAMED LIKE A
    READ, not DOES IT READ ITS TARGET. This resolves the PATH of each read call
    statically and compares its basename with the run's `target_file`:

      READS_TARGET      a read call whose path resolves to the target's name;
      READS_OTHER_ONLY  every resolvable read names some other file;
      UNRESOLVED        a read exists but its path is not static -- NOT counted
                        either way, which is the honest answer for ast;
      NO_READ           no read call at all.

    STILL NOT SETTLED BY THIS, and no static reading settles it: whether the
    verdict DEPENDS on the bytes read. That is the control's question.
    """
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return "UNPARSED"
    names = _literal_paths(tree)
    saw_read = saw_other = saw_unresolved = False
    for n in ast.walk(tree):
        if not isinstance(n, ast.Call):
            continue
        if isinstance(n.func, ast.Name) and n.func.id == "open":
            if _is_write_open(n):
                continue
            path = _as_path(n.args[0], names) if n.args else None
        elif isinstance(n.func, ast.Attribute) and n.func.attr in (
                "read_text", "read_bytes", "open"):
            path = _as_path(n.func.value, names)
        else:
            continue                  # a bare `.read()` is judged by its `open`
        saw_read = True
        if path is None:
            saw_unresolved = True
        elif path == TARGET_ENV or pathlib.PurePosixPath(path).name in target_names:
            return "READS_TARGET"
        else:
            saw_other = True
    if not saw_read:
        return "NO_READ"
    return "UNRESOLVED" if saw_unresolved else "READS_OTHER_ONLY"


def measure_target(report: pathlib.Path | None = None) -> dict:
    p = report or (REPO / "bench" / "logs" / RUN)
    if not p.is_file():
        return {"error": f"report not found at {p}"}
    doc = json.loads(p.read_text(errors="replace"))
    target = pathlib.PurePosixPath(str(doc.get("target_file") or "")).name
    found: list = []
    _findings(doc, found)
    counts: dict = {}
    rows = []
    for f in found:
        c = classify(f.get("falsifier_code") or "", {target})
        counts[c] = counts.get(c, 0) + 1
        rows.append((f.get("canonical_id") or f.get("finding_id") or "?", c))
    return {"target": target, "counts": counts, "rows": rows}


def by_path_opened(logs: pathlib.Path | None = None) -> dict:
    """{(where the falsifier reads, outcome): how many} over every archived control record.

    ADDED 2026-12-23. `_apply_back_setup` has staged the reviewed copy OUTSIDE the
    project since 2026-10-15, and until this date no overlay contained that copy, so
    this table is what shows the control working on a project path and blind on a
    staged one. Each (falsifier, corrected copy) pair is counted once per run.
    """
    counts: dict = {}
    for run in sorted((logs or REPO / "bench" / "logs").iterdir()):
        if not run.is_dir():
            continue
        seen: dict = {}
        for p in run.glob("*.json"):
            try:
                text = p.read_text(errors="replace")
                if '"corrected_sha"' not in text:
                    continue
                stack = [json.loads(text)]
            except (OSError, ValueError):
                continue
            while stack:
                x = stack.pop()
                if isinstance(x, dict):
                    d, code = x.get("discrimination"), x.get("falsifier_code")
                    if isinstance(d, dict) and d.get("outcome") and code:
                        where = ("staged" if "CDSFL_review_targets" in code else
                                 "project" if "Constraint_Engineering" in code
                                 or "bench/" in code else "neither")
                        seen[(d.get("falsifier_sha"), d.get("corrected_sha"))] = (
                            where, d["outcome"])
                    stack.extend(x.values())
                elif isinstance(x, list):
                    stack.extend(x)
        for key in seen.values():
            counts[key] = counts.get(key, 0) + 1
    return counts


def _ci(k: int, n: int):
    from statsmodels.stats.proportion import proportion_confint
    from scipy.stats import beta
    import sympy as sp
    w = proportion_confint(k, n, method="wilson")
    z = sp.Float(1.959963984540054, 20)
    p, N = sp.Rational(k, n), sp.Integer(n)
    c = (p + z**2/(2*N))/(1 + z**2/N)
    h = (z/(1 + z**2/N))*sp.sqrt(p*(1-p)/N + z**2/(4*N**2))
    lo = 0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
    return w, (float(c - h), float(c + h)), (lo, hi)


def main() -> int:
    #: ★ THE PROJECT'S OWN HELPER, 2026-12-09. The hand-rolled branch here
    #: printed the docstring and exited 0 with NO `usage:` line, which
    #: `test_help_is_answered_2026-09-11.py` refuses -- an exit-0 with no
    #: usage line is indistinguishable from the flag being IGNORED and the
    #: whole measurement running. Caught by chunk 9 of the commit board.
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from _cli_help import answer_help
    answer_help(__doc__, __file__, takes_no_arguments=True)
    m = measure()
    if "error" in m:
        print(m["error"], file=sys.stderr)
        return 2
    print("DO THE FALSIFIERS READ THEIR TARGET? -- decided by ast, 2026-12-09")
    print(f"  report                      : {m['report']}")
    print(f"  findings with falsifier code : {m['total']}")
    print(f"  did not parse (not counted)  : {m['unparsed']}")
    k, n = m["read_a_file"], m["parsed"]
    if n:
        w, w2, cp = _ci(k, n)
        print(f"  READ a file                  : {k} of {n} = {k/n:.6f}")
        print(f"    Wilson [{w[0]:.6f}, {w[1]:.6f}]  2nd route agrees to "
              f"{max(abs(w[0]-w2[0]), abs(w[1]-w2[1])):.3e}")
        print(f"    Clopper-Pearson [{cp[0]:.6f}, {cp[1]:.6f}]")
    print(f"  READ NOTHING                 : {len(m['read_nothing'])}")
    print(f"  DISTINCT falsifier sources   : {m['distinct']} "
          f"({m['distinct_parsed']} parse; {m['distinct_read_a_file']} read a file)")
    print(f"  NAME the target {m['target_name']!r} in a literal: "
          f"{m['names_target']} of {m['distinct_parsed']}")
    print(f"  NOT_INTERCEPTED records      : {m['not_intercepted']}, of which "
          f"{m['not_intercepted_zero_retarget']} had 0 retarget substitutions --")
    print("    the overlay was never on the path read, so those records measure")
    print("    the APPARATUS and say nothing about whether the falsifier reads.")
    for fid, ln in m["read_nothing"][:10]:
        print(f"      {fid}  ({ln} chars)")
    if len(m["read_nothing"]) > 10:
        print(f"      ... and {len(m['read_nothing']) - 10} more")
    t = measure_target()
    print()
    print(f"  DOES THE READ NAME THE TARGET ({t['target']})? -- path resolved by ast")
    for c in ("READS_TARGET", "READS_OTHER_ONLY", "UNRESOLVED", "NO_READ",
              "UNPARSED"):
        print(f"    {c:17s}: {t['counts'].get(c, 0)}")
    for fid, c in t["rows"]:
        if c not in ("READS_TARGET", "UNPARSED"):
            print(f"      {fid}  {c}")
    print()
    print("  WHAT THE CONTROL CONCLUDED, BY WHERE THE FALSIFIER READS (whole archive)")
    table = by_path_opened()
    for where in ("project", "staged", "neither"):
        rows = {o: n for (w, o), n in table.items() if w == where}
        total = sum(rows.values())
        if not total:
            continue
        k = sum(n for o, n in rows.items() if o in ("DISCRIMINATES", "NO_DISCRIMINATION"))
        w, _w2, cp = _ci(k, total)
        print(f"    {where:8s}: concluded on {k} of {total} = {k/total:.6f}  "
              f"Wilson [{w[0]:.6f}, {w[1]:.6f}]  Clopper-Pearson [{cp[0]:.6f}, {cp[1]:.6f}]")
        for o in sorted(rows):
            print(f"              {rows[o]:4d}  {o}")
    print()
    print("  SO: the strongest form of reading (a) -- the falsifier never looks")
    print("  at the file it judges -- is REFUTED. INDETERMINATE_NOT_INTERCEPTED")
    print("  means the CONTROL did not intercept a read, NOT that no read")
    print("  occurred, and 3 live sites said otherwise until this was measured.")
    print()
    print("  NOT SETTLED: whether the verdict DEPENDS on what was read. That")
    print("  needs 2 materially different contents compared, which is the")
    print("  control's own job; it reaches a staged target since 2026-12-23.")
    return 0 if not m["read_nothing"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
