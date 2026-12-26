#!/usr/bin/env python3
"""Do the 2 surfaces that tell him what he must decide agree on the SAME SET?

WHY THIS EXISTS. He challenged a decision count on 2026-11-01: *"Before I went
to sleep you said there were 10 decisions awaiting me. Now you say there are
4?"* The count was repaired that morning and the CLASS was not, so it recurred
the same evening in the worse direction: the generated report derived
{B21, B60, B61, B63} while the spoken file he was actually handed carried
{B21, B60, B61, B71}. Each surface was internally consistent, each was missing a
different decision, and no instrument compared them -- the `execute-do-not-grep`
shape, where 2 declarations of 1 fact have no comparator.

MEMBERSHIP IS THE FAULT, NOT THE COUNT. Both surfaces said 4. A count check
would have passed. The sets differed, so 1 real decision reached him and another
did not, which is why this script compares SETS and reports both directions
separately: a derived decision with no spoken heading (he is never asked) and a
spoken heading with no derived decision (he is asked for something the record
does not track).

HOW THE 2 SURFACES ARE JOINED. The spoken file deliberately carries no entry
codes, because a code read aloud is noise and the note standard forbids it. So
each authored decision carries a `spoken_heading` field, and that field is the
join. A decision with no `spoken_heading` is itself a finding: it cannot be
checked, which is the unwired-addition shape `additive-standard` forbids.

TOOLS. z3 decides the bijection rather than a loop asserting it, and SymPy's
FiniteSet equality is the independent second opinion, per the 2-tool rule.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
DETAIL = REPO / "experimental_notes" / "data" / "morning_report_decisions.json"
SPOKEN_GLOB = "Decisions_Awaiting_You_*.txt"
SPOKEN_DIR = REPO / "experimental_notes"
#: `DECISION 7.` or `### DECISION 7.`, then the heading text on the same line.
_HEADING = re.compile(r"^(?:#+\s*)?DECISION\s+(\d{1,2})\.\s*(.+?)\s*$", re.M)


def _load(path: pathlib.Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class GeneratorRefused(RuntimeError):
    """The report generator did not produce a readable report, so NO agreement
    verdict can be computed. This is distinct from the 2 surfaces disagreeing,
    and the exit code keeps it distinct: 0 agree, 3 disagree, 4 the 2 tools
    disagree, 5 COULD NOT DETERMINE."""

    def __init__(self, code: int, missing: list[str], anchors_ok: bool):
        self.code = code
        self.missing = missing
        self.anchors_ok = anchors_ok
        super().__init__(f"the report generator exited {code}")


def derived() -> list[tuple[str, str]]:
    """(ident, spoken_heading) for every decision the generator would print."""
    sys.path.insert(0, str(REPO / "scripts"))
    #: THE IN-PROCESS ROUTE WAS DEAD AND IS REMOVED, 2026-11-24. The binding
    #: `mrb = _load(...)` goes WITH it, and that is measured rather than
    #: assumed: the name `mrb` had exactly 1 Store and 3 Loads, and all 3 Loads
    #: sat on the deleted line, so keeping the assignment would leave a variable
    #: assigned and never read -- which ruff reports as F841 and a board guard
    #: would refuse. Dropping it also stops this producer EXECUTING the
    #: generator's module body in-process, which it no longer needs because the
    #: generator runs as a subprocess below. `_load` itself is KEPT though it now
    #: has 0 callers in this file: removing a defined helper is a larger change
    #: that buys nothing measurable, and an unused private helper is a lint
    #: matter rather than a defect. `sys.path` is left inserted above, because
    #: nothing shows it to be unreachable and removing it risks an import.
    #: The deleted line read
    #: `mrb.build(mrb._session_start()) if hasattr(mrb, "build") else None`, and
    #: the generator defines NO `build` at module level -- confirmed by walking
    #: its syntax tree over every function, class and assignment name -- so `md`
    #: was None on every run and the subprocess the old comment called a
    #: fallback was in fact the only route. It is NOT a rename: the real
    #: renderer is `render_md` and it takes 7 positional parameters, 6 of them
    #: required, against the 1 value that call passed, so wiring it up would
    #: mean re-implementing the generator's entry point inside this caller.
    import subprocess
    gen = REPO / "scripts" / "morning_report_build_2026-10-12.py"
    p = subprocess.run([sys.executable, str(gen)], capture_output=True, text=True)
    md = p.stdout
    #: AND `check=True` IS GONE. It turned a REPORTABLE finding about the world
    #: into an unhandled CalledProcessError, so this producer DIED rather than
    #: saying what was wrong. The anchors are checked as well as the exit code,
    #: because a generator that exits 0 while renaming its own section headings
    #: would otherwise reach the `.index` calls below and raise ValueError.
    A1 = "## 1. Decisions that need you"
    A2 = "## 2. Work done this session"
    if p.returncode != 0 or A1 not in md or A2 not in md:
        raise GeneratorRefused(
            p.returncode,
            [line.strip() for line in (md + p.stderr).splitlines()
             if "NO AUTHORED DETAIL" in line],
            A1 in md and A2 in md)
    return decisions_in(md, json.loads(DETAIL.read_text(encoding="utf-8")))


def decisions_in(md: str, detail: dict) -> list[tuple[str, str]]:
    """(ident, spoken_heading) for each decision in a report's own text.

    ON ITS OWN SINCE 2026-12-23, so that a test can hand it a fixed report. An empty
    answer then means he owes nothing, and not that this stopped reading: until then
    nothing told the 2 apart once the live queue had reached 0.
    """
    i1 = md.index("## 1. Decisions that need you")
    i2 = md.index("## 2. Work done this session")
    out = []
    for block in md[i1:i2].split("\n### ")[1:]:
        head = block.splitlines()[0]
        m = re.match(r"\d+\.\s+([A-Za-z]\d+|\S+)", head)
        ident = m.group(1) if m else head[:12]
        key = f"task:{ident}"
        spoken = (detail.get(key) or {}).get("spoken_heading")
        out.append((ident, spoken))
    return out


def spoken() -> tuple[pathlib.Path, list[tuple[int, str]]]:
    files = sorted(SPOKEN_DIR.glob(SPOKEN_GLOB))
    if not files:
        return None, []
    newest = files[-1]
    text = newest.read_text(encoding="utf-8")
    return newest, [(int(n), h.upper()) for n, h in _HEADING.findall(text)]


#: ★ DATE-BOUNDED EXEMPTION, 2026-11-06. The spoken file is a DATED deliverable
#: and the derived set is LIVE, so every ruling he makes turns the heading he
#: was handed into an orphan and this checker returned 3 for it. A heading is
#: forgiven ONLY where the file could not have known: the decision carrying it
#: has a `ruled` date strictly later than the file's own date. A heading the
#: record never tracked, or one ruled before the file was written, is still
#: caught -- that is the defect this checker was built for and it is untouched.
def ruled_after(head: str, cutoff, detail: dict):
    """(exempt, ident, ruled) for the decision whose spoken_heading is `head`."""
    import datetime as _dt
    for k, v in detail.items():
        if not isinstance(v, dict):
            continue
        if (v.get("spoken_heading") or "").upper() == head.upper():
            r = v.get("ruled")
            if not r:
                return False, k, None
            try:
                return _dt.date.fromisoformat(str(r)[:10]) > cutoff, k, r
            except ValueError:
                return False, k, r
    return False, None, None


def spoken_file_date(path):
    """The date in the spoken file's NAME, which is what he was handed."""
    import datetime as _dt
    import re as _re
    m = _re.search(r"(\d{4}-\d{2}-\d{2})", path.name)
    return _dt.date.fromisoformat(m.group(1)) if m else None


def main() -> int:
    import sympy as sp
    import z3

    try:
        d = derived()
    except GeneratorRefused as e:
        #: REPORT, DO NOT DIE. Printed to STDOUT deliberately, because surface 5
        #: of `raise_an_entry` reads the last non-empty line of STDOUT and a
        #: traceback on STDERR left it printing the bare words `exit 1`.
        print("=" * 78)
        print("DO THE 2 DECISION SURFACES AGREE?")
        print("=" * 78)
        print("\nVERDICT")
        print(f"    COULD NOT DETERMINE. The report generator exited {e.code},")
        print("      so no decision set could be derived. This is NOT a")
        print("      disagreement between the 2 surfaces; it is an absence of")
        print("      1 of them.")
        if not e.anchors_ok:
            print("    Its output does not carry both section anchors this")
            print("      producer reads, so there was nothing to parse.")
        if e.missing:
            print(f"    {len(e.missing)} live item(s) have no authored detail,")
            print("      which is the generator's own stated reason:")
            for line in e.missing[:20]:
                print(f"        {line}")
            if len(e.missing) > 20:
                print(f"        ... and {len(e.missing) - 20} more")
            print("    FIX: author a detail block for each, then re-run.")
        return 5
    path, s = spoken()
    print("=" * 78)
    print("DO THE 2 DECISION SURFACES AGREE?")
    print("=" * 78)
    print(f"\ngenerated report : {len(d)} decision(s)")
    for ident, head in d:
        print(f"    {ident:6} -> {head or '*** NO spoken_heading, CANNOT BE CHECKED ***'}")
    print(f"\nspoken file      : {path.name if path else 'NONE FOUND'}, {len(s)} decision(s)")
    for n, head in s:
        print(f"    {n:>6} -> {head}")

    no_join = [i for i, h in d if not h]
    dset = {h for _, h in d if h}
    sset = {h for _, h in s}

    # ★ A RULING HE MAKES AFTER THE FILE WAS WRITTEN IS NOT A DIVERGENCE.
    # The spoken file is dated; the derived set is live. Without this, the
    # check returns 3 the moment he rules anything, which is failing with the
    # passage of his rulings rather than with any defect -- the same shape a
    # sibling guard carried until 2026-10-19, when a frozen date made it fail
    # with the passage of time. The exemption is BOUNDED by the file's own
    # date, so an untracked heading, or one ruled BEFORE the file was written,
    # is still caught. That is the defect this comparator exists for.
    detail_now = json.loads(DETAIL.read_text(encoding="utf-8"))
    cutoff = spoken_file_date(path) if path else None
    exempted = []
    if cutoff is not None:
        for head in sorted(sset - dset):
            ok, ident, ruled = ruled_after(head, cutoff, detail_now)
            if ok:
                exempted.append((head, ident, ruled))
        for head, _i, _r in exempted:
            sset.discard(head)
    if exempted:
        print(f"\nexempted, ruled AFTER {cutoff} so the file could not know "
              f"({len(exempted)}):")
        for head, ident, ruled in exempted:
            print(f"    {ident} ruled {ruled} -> {head[:58]}")

    # ── z3: a total injective map from derived headings into spoken headings ──
    names = sorted(dset | sset)
    idx = {h: k for k, h in enumerate(names)}
    solver = z3.Solver()
    # one boolean per (derived, spoken) pairing; a derived heading must match
    # exactly 1 spoken heading and vice versa, so an unmatched member on either
    # side makes the system unsatisfiable.
    pair = {(a, b): z3.Bool(f"m_{idx[a]}_{idx[b]}") for a in dset for b in sset}
    # ★ EMPTY-SIDE GUARD, 2026-11-01. `z3.PbEq([], 1)` raises
    # `ValueError: not enough values to unpack` inside z3's own argument
    # handling, so whenever ONE side is empty this comparator CRASHED instead of
    # reporting. It hit the day it was written: every derived item lacked a
    # `spoken_heading`, which this script's own docstring names as a FINDING in
    # its own right, and the finding became a traceback. A comparator that
    # crashes yields NO verdict, which is strictly worse than a wrong one --
    # and it was about to block a commit while appearing to be a z3 bug.
    if not dset or not sset:
        z3_ok = (not dset) and (not sset)
    else:
        for a in dset:
            solver.add(z3.PbEq([(pair[(a, b)], 1) for b in sset], 1))
        for b in sset:
            solver.add(z3.PbEq([(pair[(a, b)], 1) for a in dset], 1))
        for (a, b), v in pair.items():
            if a != b:
                solver.add(z3.Not(v))
        z3_ok = solver.check() == z3.sat

    # ── SymPy: the independent second opinion ──
    # ★ THE HEADINGS GO IN AS INTEGERS, NOT STRINGS. `FiniteSet` sympifies its
    # arguments, so a heading like "PERMISSION TO MODIFY MY OWN STOP HOOK" is
    # parsed as an expression and raises SyntaxError on the second word. The
    # index map above is already a stable string-to-integer bijection, so the
    # set comparison is done on the integers and carries exactly the same
    # information without handing prose to a parser.
    sympy_ok = bool(sp.FiniteSet(*[idx[h] for h in dset])
                    == sp.FiniteSet(*[idx[h] for h in sset]))

    print("\nVERDICT")
    print(f"    z3 bijection exists      : {z3_ok}")
    print(f"    SymPy FiniteSet equality : {sympy_ok}")
    if z3_ok != sympy_ok:
        print("    ★ THE 2 TOOLS DISAGREE, so neither answer may be used.")
        return 4
    missing = sorted(dset - sset)
    extra = sorted(sset - dset)
    for h in missing:
        print(f"    DERIVED BUT NOT SPOKEN: {h}")
        print("      he is never asked this; add it to the spoken file")
    for h in extra:
        print(f"    SPOKEN BUT NOT DERIVED: {h}")
        print("      he is asked for something the record does not track")
    for i in no_join:
        print(f"    NO JOIN FOR {i}: add `spoken_heading` to its authored detail,")
        print("      or this decision can never be checked against the spoken file")
    if z3_ok and not no_join:
        print(f"\n    AGREE on all {len(dset)} decision(s).")
        return 0
    return 3


if __name__ == "__main__":
    from _cli_help import answer_help   # scripts/ is sys.path[0] when run directly
    answer_help(__doc__, __file__)
    sys.exit(main())
