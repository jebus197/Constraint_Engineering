# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_class_and_the_sanity_question_2026-12-15', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 806b32b97ed17c263394d1b2a6a05855fc853103b4b44c8400252f8e9130ee6b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
# MATERIAL-IMPACT: NEITHER-PARK-IT -- panel round
# `joint_the_class_and_the_sanity_question_2026-12-15`, seat `fable`. Measures
# in a temporary directory; reads the tree and writes nothing into it.
"""Does a SEALED guard still DETECT, or has it merely stopped complaining?

HIS QUESTION, 2026-12-14, verbatim: *"how do we fix a 'class' of faults, when we
only know what some of these faults are and cannot predict what they might be in
the future?"* The class is the guard whose subject set is built from the living
tree at run time. The proposed repair is the sealed fixture.

THE ANSWER IS A DERIVATION FIRST AND A MEASUREMENT SECOND. A sealed guard's
verdict is a function of its fixture F alone. For any member x outside F,
verdict(tree + x) = verdict(tree): the verdict cannot move, because x is not an
input. So a sealed guard's recall on a violator ADDED AFTER THE SEAL is 0 by
construction, whatever its predicate. Sealing alone therefore always "stops
complaining" about the living tree. What it buys is something else, and that is
what this producer measures.

A guard of this class fuses 2 questions into 1 assertion:
  (a) IS THE CHECKER RIGHT?      -- answered on inputs whose answer is known.
  (b) IS THE TREE CONFORMANT?    -- answered on the members a change touches.
4 SHAPES are measured, over the REAL per-file predicate of a guard that is in the
failing record -- `answers_help` and `WRITES`, imported from
`bench/tests/test_help_never_acts_2026-09-11.py`, never retyped:

  LIVING   reads every member of the tree             (the shape today)
  SEALED   reads a fixture of known answers only      (the proposed repair)
  DIFF     reads only the members a change adds       (a linter on the diff)
  BOTH     SEALED for (a) and DIFF for (b)

AND 4 THINGS ARE PLANTED, each a way one of the shapes can be wrong:
  new violators      3 writers that ignore --help, added AFTER the seal
  broken checkers    2 mutants of the predicate that can flag nothing
  benign growth      1 conforming member added; an exact PIN on the count moves
  unreadable form    1 member that answers --help BY HAND. It is EXECUTED here
                     and writes nothing, yet the static predicate flags it --
                     the real case of 2026-12-14, when 3 mutation harnesses
                     were edited to satisfy this guard though each already
                     returned from `main()` on `--help`.

THE MEASUREMENT THAT SEPARATES "STILL DETECTS" FROM "STOPPED COMPLAINING" IS THE
PAIR (broken checkers caught, new violators caught). A shape that scores 0 on the
second has stopped looking; a shape that scores 0 on the first cannot tell a
working checker from a dead one. FALSIFIED is printed if SEALED alone catches a
new violator (the derivation above would be wrong), or if BOTH fails to beat each
single shape on that pair (composition would then be unearned and 1 shape
should be preferred).

SECTION 2 MEASURES HOW MUCH OF THE CLASS THE PROJECT'S OWN PREDICATE SEES.
`bench/board_budget.py::derives_subjects_at_runtime` looks for a glob call in
the guard file. A guard that hands its sweep to a script holds no such call.
Every guard file is re-read with 1 hop of delegation followed, and the count
it adds is printed beside the predicate's own.

    python3 scripts/does_a_sealed_guard_still_detect_2026-12-15.py [--json]
"""
from __future__ import annotations

import argparse
import ast
import importlib.util
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
GUARD = REPO / "bench" / "tests" / "test_help_never_acts_2026-09-11.py"
BUDGET = REPO / "bench" / "board_budget.py"

#: ★ THE MODEL TREE IS LITERAL, NOT COPIED FROM `scripts/`. A first version chose
#: its conforming members by globbing the living tree, which made this producer
#: a member of the class it measures: a batch adding a script could change which
#: files it read. 2 conformers, 1 per form the predicate recognises.
CONFORMERS = {
    "c_parser.py": ("import argparse, pathlib\n"
                    "argparse.ArgumentParser().parse_args()\n"
                    "pathlib.Path('out.txt').write_text('x')\n"),
    "c_helper.py": ("import pathlib, sys\n"
                    "from _cli_help import answer_help\n"
                    "answer_help(__doc__, __file__, sys.argv[1:])\n"
                    "pathlib.Path('out.txt').write_text('x')\n"),
}

#: 3 writers that ignore `--help`, 1 per form the guard's own anti-vacuity test
#: names. Each is a complete script: it WRITES when run with any argument.
VIOLATORS = {
    "v_write_text.py": "import pathlib\npathlib.Path('out.txt').write_text('x')\n",
    "v_open_w.py": "f = open('out.txt', 'w')\nf.write('x')\nf.close()\n",
    "v_copy2.py": "import shutil\nshutil.copy2(__file__, 'out.txt')\n",
}
#: Answers `--help` by hand, before it writes. Conformant in BEHAVIOUR.
BY_HAND = ('"""A writer that answers --help itself."""\n'
           "import pathlib, sys\n\n\n"
           "def main():\n"
           "    if '--help' in sys.argv or '-h' in sys.argv:\n"
           "        print(__doc__)\n"
           "        return 0\n"
           "    pathlib.Path('out.txt').write_text('x')\n"
           "    return 0\n\n\n"
           "if __name__ == '__main__':\n"
           "    raise SystemExit(main())\n")


def _load(path: pathlib.Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(REPO))
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path.remove(str(REPO))
    return mod


def offenders(paths, answers_help, writes) -> list:
    """The guard's own decision, per file: it WRITES and does not answer --help."""
    out = []
    for p in sorted(paths):
        src = p.read_text(encoding="utf-8", errors="replace")
        if not answers_help(src) and writes.search(src):
            out.append(p.name)
    return out


def behaves(script: pathlib.Path) -> bool:
    """EXECUTED, not read: does `--help` return 0 and leave nothing written?"""
    with tempfile.TemporaryDirectory() as cwd:
        r = subprocess.run([sys.executable, str(script), "--help"], cwd=cwd,
                           capture_output=True, text=True, timeout=30)
        return r.returncode == 0 and not any(pathlib.Path(cwd).iterdir())


def measure() -> dict:
    g = _load(GUARD, "help_guard_under_measurement")
    real = {"answers_help": g.answers_help, "writes": g.WRITES}
    mutants = {
        "the WRITES pattern matches nothing": {"answers_help": g.answers_help,
                                               "writes": re.compile(r"(?!x)x")},
        "answers_help is always True": {"answers_help": lambda src: True,
                                        "writes": g.WRITES},
    }
    work = pathlib.Path(tempfile.mkdtemp(prefix="sealed_or_silent_"))
    try:
        seal_pass, seal_flag, tree = work / "must_pass", work / "must_flag", work / "tree"
        for d in (seal_pass, seal_flag, tree):
            d.mkdir()
        for name, body in CONFORMERS.items():
            (seal_pass / name).write_text(body, encoding="utf-8")
            (tree / name).write_text(body, encoding="utf-8")
        for name, body in VIOLATORS.items():
            (seal_flag / name).write_text(body, encoding="utf-8")

        def sealed_red(pred) -> bool:
            """RED unless the checker flags EXACTLY the known violators."""
            return (offenders(seal_pass.glob("*.py"), **pred) != []
                    or offenders(seal_flag.glob("*.py"), **pred) != sorted(VIOLATORS))

        def living_red(pred, pin=None) -> bool:
            members = list(tree.glob("*.py"))
            return (bool(offenders(members, **pred))
                    or (pin is not None and len(members) != pin))

        def diff_red(pred, added) -> bool:
            return bool(offenders(added, **pred))

        base = {"LIVING": living_red(real), "SEALED": sealed_red(real),
                "DIFF": diff_red(real, [])}
        if any(base.values()):
            raise RuntimeError(f"a shape is red before anything is planted, so "
                               f"nothing below would be attributable: {base}")
        pin = len(list(tree.glob("*.py")))
        res = {k: {"new_violators": 0, "broken_checkers": 0, "red_on_growth": 0,
                   "red_on_growth_pinned": 0, "red_on_by_hand": 0}
               for k in ("LIVING", "SEALED", "DIFF", "BOTH")}

        def score(col, added, pred=real, use_pin=False):
            v = {"LIVING": living_red(pred, pin if use_pin else None),
                 "SEALED": sealed_red(pred), "DIFF": diff_red(pred, added)}
            v["BOTH"] = v["SEALED"] or v["DIFF"]
            for k, red in v.items():
                res[k][col] += bool(red)

        for name, body in VIOLATORS.items():              # 1. new violators
            p = tree / ("new_" + name)
            p.write_text(body, encoding="utf-8")
            score("new_violators", [p])
            p.unlink()
        for label, pred in mutants.items():               # 2. broken checkers
            score("broken_checkers", [], pred=pred)
        grown = tree / "new_c_parser.py"                   # 3. benign growth
        grown.write_text(CONFORMERS["c_parser.py"], encoding="utf-8")
        score("red_on_growth", [grown])
        score("red_on_growth_pinned", [grown], use_pin=True)
        grown.unlink()
        by_hand = tree / "new_answers_help_by_hand.py"     # 4. unreadable form
        by_hand.write_text(BY_HAND, encoding="utf-8")
        conformant = behaves(by_hand)
        flagged = bool(offenders([by_hand], **real))
        score("red_on_by_hand", [by_hand])
        by_hand.unlink()
        sealed_n = len(CONFORMERS) + len(VIOLATORS)
        reads = {"LIVING": "all", "SEALED": sealed_n, "DIFF": 1, "BOTH": sealed_n + 1}
        return {"shapes": res, "members_read": reads, "planted": {
            "new_violators": len(VIOLATORS), "broken_checkers": len(mutants)},
            "by_hand_behaves": conformant, "by_hand_flagged": flagged}
    finally:
        shutil.rmtree(work, ignore_errors=True)


_SWEEPS = re.compile(r"\.r?glob\(|\.iterdir\(|os\.walk\(|os\.scandir\(|os\.listdir\("
                     r"|ls-files|[\"']grep[\"']")


def class_size() -> dict:
    """The project's predicate, and the same question with 1 hop of delegation."""
    bb = _load(BUDGET, "board_budget_under_measurement")
    names = {p.name for p in (REPO / "scripts").glob("*.py")}
    files = sorted((REPO / "bench" / "tests").glob("test_*.py"))
    direct, delegated = [], []
    for p in files:
        rel = f"bench/tests/{p.name}"
        if bb.derives_subjects_at_runtime(REPO, rel):
            direct.append(rel)
            continue
        try:
            tree = ast.parse(p.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            continue
        named = {n.value for n in ast.walk(tree)
                 if isinstance(n, ast.Constant) and isinstance(n.value, str)
                 and n.value in names}
        runs = any(isinstance(n, ast.Call) and getattr(n.func, "attr", "") in
                   ("run", "Popen", "check_output", "exec_module") for n in ast.walk(tree))
        if runs and any(_SWEEPS.search((REPO / "scripts" / s).read_text(
                encoding="utf-8", errors="replace")) for s in named):
            delegated.append(rel)
    rec = json.loads((REPO / "resources" / "suite_record.json").read_text(encoding="utf-8"))
    failing = sorted({n.split("::")[0] for n in rec.get("failed_tests") or []})
    return {"guard_files": len(files), "direct": len(direct), "scripts": len(names),
            "delegated_only": len(delegated),
            "failing_files": len(failing),
            "failing_direct": sum(f in set(direct) for f in failing),
            "failing_delegated_only": sorted(f for f in failing if f in set(delegated))}


def main(argv: list) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    a = ap.parse_args(argv[1:])
    m, c = measure(), class_size()
    if a.json:
        print(json.dumps({"measure": m, "class_size": c}, indent=2))
        return 0
    nv, bc = m["planted"]["new_violators"], m["planted"]["broken_checkers"]
    s = m["shapes"]
    print("=" * 78)
    print("DOES A SEALED GUARD STILL DETECT, OR HAS IT STOPPED COMPLAINING?")
    print("=" * 78)
    print(f"\n{'shape':8s} {'new violators':>14s} {'broken checkers':>16s} "
          f"{'red on growth':>14s} {'...with a pin':>14s} {'red on by-hand':>15s} {'reads':>6s}")
    for k in ("LIVING", "SEALED", "DIFF", "BOTH"):
        print(f"{k:8s} {s[k]['new_violators']:>9d} of {nv} {s[k]['broken_checkers']:>11d} of {bc} "
              f"{s[k]['red_on_growth']:>14d} {s[k]['red_on_growth_pinned']:>14d} "
              f"{s[k]['red_on_by_hand']:>15d} {str(m['members_read'][k]):>6s}")
    print(f"\n  the by-hand member, EXECUTED with --help: returned 0 and wrote nothing = "
          f"{m['by_hand_behaves']}; flagged by the static predicate = {m['by_hand_flagged']}")
    print(f"  LIVING reads every member on every run: {c['scripts']} scripts today. "
          f"SEALED and DIFF do not grow with the tree.")
    bad = []
    if s["SEALED"]["new_violators"]:
        bad.append("SEALED alone caught a violator outside its fixture; the derivation is wrong")
    pair = lambda k: (s[k]["broken_checkers"], s[k]["new_violators"])  # noqa: E731
    for k in ("LIVING", "SEALED", "DIFF"):
        if not (pair("BOTH")[0] >= pair(k)[0] and pair("BOTH")[1] >= pair(k)[1]
                and pair("BOTH") != pair(k)):
            bad.append(f"BOTH does not beat {k} on (broken checkers, new violators): "
                       f"{pair('BOTH')} against {pair(k)} -- prefer {k} alone")
    print("\nVERDICT")
    print(f"  SEALED alone : {s['SEALED']['new_violators']} of {nv} new violators. It has "
          f"STOPPED LOOKING at the tree, by construction.")
    print(f"  DIFF alone   : {s['DIFF']['broken_checkers']} of {bc} broken checkers. It "
          f"cannot tell a working checker from a dead one.")
    print(f"  LIVING       : {s['LIVING']['broken_checkers']} of {bc} broken checkers, "
          f"{s['LIVING']['red_on_growth_pinned']} false alarm on growth under a pin, and "
          f"it reads every member.")
    print(f"  BOTH         : {s['BOTH']['broken_checkers']} of {bc} and "
          f"{s['BOTH']['new_violators']} of {nv}.")
    print(f"  NO SHAPE repairs the by-hand false alarm: that is the PREDICATE, and a "
          f"sealed `must_pass` member in that form is what would have shown it.")
    print(f"\nHOW MUCH OF THE CLASS THE PROJECT'S OWN PREDICATE SEES")
    print(f"  guard files                                  : {c['guard_files']}")
    print(f"  flagged by derives_subjects_at_runtime       : {c['direct']}")
    print(f"  NOT flagged, but name a script that sweeps   : {c['delegated_only']}"
          f"   (UPPER bound: static, 1 hop, the guard runs SOMETHING)")
    print(f"  failing files in the suite record            : {c['failing_files']}")
    print(f"    flagged by the predicate                   : {c['failing_direct']}")
    print(f"    reached only through a script              : {len(c['failing_delegated_only'])}")
    for f in c["failing_delegated_only"]:
        print(f"        {f}")
    for b in bad:
        print("FALSIFIED:", b)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
