#!/usr/bin/env python3
"""F13: decide PER FILE whether a board guard's verdict depends on the committed tree.

THE RULE IS `fable`'s, NOT MINE, AND BOTH SEATS REFUTED THE 2 ALTERNATIVES.
My own 5-bucket judgement and `cc2`'s transitive-closure reachability were both
refuted in the round `batch_the_gate_is_the_blocker_2026-12-10`: the closure keeps
321 of 373 = 0.86059, Wilson [0.82175, 0.892078], and BOTH variants keep the 2
guards he had already ruled out. `fable`'s rule instead:

    A FILE WHOSE VERDICT CHANGES WITH NO CHANGE TO THE COMMITTED TREE
    LEAVES THE COMMIT TIER -- decided by a present/absent probe PER FILE,
    never moved wholesale.

WHY THIS CRITERION AND NOT COST, measured 2026-12-11 and it is the whole point.
The 12 files already quarantined were chosen from the per-guard durations table,
i.e. by COST. Driven: **0 of those 12 derive their subject set at runtime**, while
**72 of the 371 board files do**. The 2 criteria select DISJOINT sets, so
de-boarding the expensive files did nothing at all for the spurious-refusal
problem -- which is the problem F13 exists to address. A guard whose verdict is
not a function of the committed tree turns red with no code change, and that is
what makes a commit board refuse work that is correct.

WHY A PROBE AND NOT A PATTERN. Holding `.glob(` is NECESSARY and NOT SUFFICIENT: a
guard may glob `bench/tests/test_*.py`, every member of which is tracked, and its
verdict is then a perfectly good function of the committed tree. Only EXECUTION
distinguishes the 2, which is `execute-do-not-grep`. The pattern gives candidates;
the probe gives the answer.

THE PROBE, and it is deliberately conservative in the SAFE direction:
  1. Run the candidate on the tree as it stands                 -> verdict A
  2. Place 1 UNTRACKED artefact in each directory the file names, re-run -> verdict B
  3. Remove the artefacts and assert `git status --porcelain` is byte-identical
     to what it was before.
  A != B  =>  the verdict is NOT a function of the committed tree  =>  CANDIDATE
             to leave the commit tier.
  A == B  =>  no evidence it drifts. STAYS. Absence of a flip is NOT proof of
             stability -- only this probe's artefacts were tried -- and the output
             says so rather than claiming the file is sound.

SAFETY. Nothing is deleted and nothing is committed. Artefacts are written only
under directories the candidate itself names, carry an unmistakable name, and are
removed in a `finally`. The run ABORTS if the pre-state and post-state of
`git status --porcelain` ever differ, because a probe that dirties the tree it
measures is the shape recorded as `a guard can write to the live file it guards`.

IT IS NOT A BOARD. Each probe runs 1 NAMED FILE. `hooks/chunk_the_board.py` refuses
a whole-tree pytest and explicitly permits named files: "a run of SPECIFIC FILES is
not refused and never was".
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys
import time

REPO = pathlib.Path(__file__).resolve().parents[1]
PROBE_STEM = "_f13_probe_do_not_commit"
RUNTIME = re.compile(r"\.glob\(|\.rglob\(|\.iterdir\(|os\.walk\(|listdir\(")
#: directories a guard may be pointed at, extracted from its own source
DIRISH = re.compile(r"""["']((?:bench|scripts|hooks|experimental_notes|resources|docs)/[\w/\.-]*)["']""")


def porcelain() -> str:
    out = subprocess.run(["git", "status", "--porcelain"], cwd=str(REPO),
                         capture_output=True, text=True, timeout=180)
    if out.returncode != 0:
        raise RuntimeError(f"git status failed rc={out.returncode}: {out.stderr[:200]}")
    return out.stdout


def board_files() -> list:
    """The board's own declared population, from the hook that runs it."""
    hook = (REPO / "hooks" / "pre-commit").read_text(encoding="utf-8")
    m = (re.search(r'GUARDS="([^"]+)"', hook) or re.search(r"GUARDS='([^']+)'", hook)
         or re.search(r"GUARDS=\(([^)]+)\)", hook))
    if not m:
        raise RuntimeError("could not read GUARDS from hooks/pre-commit")
    names = re.findall(r"[\w/\.-]*test_[\w\.-]+\.py", m.group(1))
    out = []
    for n in names:
        p = REPO / n if n.startswith("bench/") else REPO / "bench" / "tests" / n
        if p.is_file():
            out.append(p)
    return out


def candidates(files=None) -> list:
    """Board files that build a subject set at RUNTIME. NECESSARY, not sufficient."""
    return [p for p in (files if files is not None else board_files())
            if RUNTIME.search(p.read_text(encoding="utf-8", errors="replace"))]


#: ★ THE SITE SET IS FIXED, NOT PARSED FROM THE SOURCE -- 2026-12-11, AND THE FIRST
#: VERSION FAILED ITS OWN VALIDATION FOR EXACTLY THIS.
#:
#: The first `dirs_named` read directory names out of the guard's source with a
#: regex over STRING LITERALS. The positive control builds its path by JOINS --
#: `root / 'bench' / 'tests'` -- so the regex matched nothing, the probe returned
#: NO_PROBE_SITE, and the known-answer validation reported FAIL. That is the
#: instrument caught by its own control before a single verdict was quoted, which
#: is the whole reason the control exists: a probe that reports STAYS for
#: everything is indistinguishable from a probe that does nothing.
#:
#: SO THE SITES ARE DECLARED. It is also the more faithful instrument: the
#: criterion is "does the verdict change with NO CHANGE TO THE COMMITTED TREE",
#: and an untracked artefact leaves the committed tree unchanged WHEREVER it
#: lands. Which directory a guard happens to name is irrelevant to the question.
#:
#: These 9 are the directories this project's guards actually walk, every one
#: already known to churn: panel rounds write logs, harvests write tickets, the
#: notes folder grows on every delivery.
PROBE_SITES = (
    "bench/logs", "bench/tests", "bench/tickets", "scripts", "hooks",
    "experimental_notes", "resources", "docs", ".cdsfl_tmp",
)

#: ★★★ THE SITE SET WAS TOO NARROW AND ITS NEGATIVE RESULT WAS WORTHLESS UNTIL
#: THIS WAS ADDED -- 2026-12-11, caught by a KNOWN-ANSWER TEST of my own answer.
#:
#: The first full sweep returned 0 of 72 LEAVES_COMMIT_TIER: 70 STAYS and 2 too
#: slow. A clean negative, and it would have been reported as "the criterion does
#: not discriminate". IT WAS AN ARTEFACT OF THESE SITES.
#:
#: The record names a known positive: the board of 2026-11-23 refused with 6
#: failures across 4 guard files, every one runtime-subject, caused by a
#: persistent-memory file written OUTSIDE THE REPOSITORY at 21:59 while the board
#: ran from 21:12. Every site above is INSIDE the repository, and the sweep duly
#: reported STAYS for `test_recovery_memory_doc_repairs.py` -- one of those very 4.
#:
#: DRIVEN: 1 inert file written to the out-of-repo memory folder flips that guard
#: 0 -> 1. So the criterion DOES discriminate and the instrument could not reach
#: it. A negative result from an instrument that cannot reach a known positive is
#: not evidence of absence.
#:
#: 2 FURTHER FINDINGS FROM THE SAME 4-FILE TEST, each recorded separately rather
#: than folded in: `test_panel_records_are_preserved_2026-09-11.py` and
#: `test_panel_rounds_have_a_full_record_2026-09-11.py` BOTH RETURN 1 ON A CLEAN
#: TREE RIGHT NOW -- 2 board guards are red before any probe touches them -- and
#: `test_tonights_producers_are_reached_2026-11-08.py` exceeds 150 s per run.
#:
#: IT IS OUTSIDE THE REPOSITORY, SO `porcelain()` CANNOT SEE IT. Removal is
#: therefore ASSERTED after every probe rather than inferred from git.
OUT_OF_REPO_SITES = (
    pathlib.Path.home() / ".claude" / "projects"
    / "-Users-georgejackson-Developer-Projects" / "memory",
)


def dirs_named(p: pathlib.Path) -> list:
    """The declared probe sites that exist, plus any the file names itself.

    The declared set is what makes the probe work at all; the parsed additions
    are kept because a guard reading an unusual directory is exactly the kind
    this is hunting, and a union can only ever find MORE.
    """
    out, seen = [], set()
    for d in OUT_OF_REPO_SITES:
        if d.is_dir():
            r = d.resolve()
            if r not in seen:
                seen.add(r); out.append(d)
    for d in PROBE_SITES:
        cand = REPO / d
        if cand.is_dir():
            r = cand.resolve()
            if r not in seen:
                seen.add(r); out.append(cand)
    txt = p.read_text(encoding="utf-8", errors="replace")
    for d in DIRISH.findall(txt):
        cand = REPO / d
        target = cand if cand.is_dir() else cand.parent
        if target.is_dir() and target.resolve() != REPO.resolve():
            r = target.resolve()
            if r not in seen:
                seen.add(r); out.append(target)
    return out[:12]


#: ★ A TIMEOUT IS A VERDICT, NOT A CRASH -- 2026-12-11, after the first full run
#: died at candidate 13 and discarded 12 good results with it.
#: `test_the_parked_file_regenerates_without_losing_him_2026-10-17.py` exceeded
#: 300 s, `subprocess.TimeoutExpired` propagated out of `probe`, and the whole
#: sweep ended. 2 separate defects in 1 line: an unhandled exception where a
#: recordable outcome belonged, and no incremental write, so a crash at 13 of 72
#: cost all 12 earlier answers. `cap the test that HANGS, not the one you suspect`.
#:
#: AND THE TIMEOUT IS ITSELF A FINDING. A guard on the per-commit board taking
#: over 300 s is a cost defect whatever its verdict does, so it is reported with
#: its own marker rather than folded into STAYS.
TIMEOUT_RC = -9


def run_one(p: pathlib.Path, timeout=150) -> tuple:
    t0 = time.time()
    try:
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "--no-header",
                            "-p", "no:cacheprovider", str(p.relative_to(REPO))],
                           cwd=str(REPO), capture_output=True, text=True,
                           timeout=timeout)
        return r.returncode, (r.stdout or "")[-300:], round(time.time() - t0, 2)
    except subprocess.TimeoutExpired:
        return TIMEOUT_RC, f"TIMED OUT after {timeout}s", round(time.time() - t0, 2)


def probe(p: pathlib.Path, timeout=300) -> dict:
    """Does this file's verdict change with NO change to the committed tree?"""
    before = porcelain()
    rc_a, tail_a, sec_a = run_one(p, timeout)
    written = []
    try:
        for d in dirs_named(p):
            #: the extension is chosen to be INERT: not .py, not *report*.json,
            #: not a name any collector would pick up as a test.
            f = d / f"{PROBE_STEM}.txt"
            if f.exists():
                continue
            f.write_text("f13 probe artefact; safe to delete\n", encoding="utf-8")
            written.append(f)
        if not written:
            return {"file": str(p.relative_to(REPO)), "verdict": "NO_PROBE_SITE",
                    "rc_a": rc_a, "rc_b": None, "flipped": None, "seconds": sec_a,
                    "why": "the file names no writable directory, so this probe "
                           "cannot reach it; NOT evidence of stability"}
        rc_b, tail_b, sec_b = run_one(p, timeout)
    finally:
        for f in written:
            try:
                f.unlink()
            except OSError as exc:
                print(f"could not remove {f}: {exc}", file=sys.stderr)
        #: ★ ASSERTED, NOT INFERRED. `porcelain()` is blind to anything outside the
        #: repository, so an out-of-repo artefact left behind would be invisible to
        #: the check below and would sit in his persistent-memory folder.
        _left = [str(f) for f in written if f.exists()]
        if _left:
            raise RuntimeError(
                "PROBE ARTEFACTS WERE NOT REMOVED and some may be OUTSIDE the "
                f"repository, where git cannot see them. Remove by hand: {_left}")
        after = porcelain()
        if after != before:
            raise RuntimeError(
                "THE PROBE CHANGED THE TREE IT MEASURES and could not restore it. "
                f"Remove any {PROBE_STEM}.txt by hand before trusting any result.\n"
                f"  before {len(before)} chars, after {len(after)} chars")
    if TIMEOUT_RC in (rc_a, rc_b):
        #: A FLIP CANNOT BE CLAIMED ACROSS A TIMEOUT. The 2 runs did not both
        #: complete, so rc_a != rc_b may be the clock rather than the tree.
        return {"file": str(p.relative_to(REPO)), "verdict": "TOO_SLOW_TO_PROBE",
                "rc_a": rc_a, "rc_b": rc_b, "flipped": None,
                "seconds": round(sec_a + (sec_b if 'sec_b' in dir() else 0.0), 2),
                "probe_sites": len(written),
                "why": "exceeded the probe timeout, so no flip can be claimed -- "
                       "but a per-commit board guard this slow is a COST defect "
                       "regardless of what its verdict does"}
    return {"file": str(p.relative_to(REPO)), "verdict":
            "LEAVES_COMMIT_TIER" if rc_a != rc_b else "STAYS",
            "rc_a": rc_a, "rc_b": rc_b, "flipped": rc_a != rc_b,
            "seconds": round(sec_a + sec_b, 2), "probe_sites": len(written),
            "why": (f"verdict moved {rc_a} -> {rc_b} with 0 change to the committed "
                    f"tree" if rc_a != rc_b else
                    f"both runs returned {rc_a}; no flip on THESE artefacts, which "
                    f"is not proof of stability")}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--only", nargs="*", help="probe just these files")
    ap.add_argument("--limit", type=int, default=0, help="probe at most N candidates")
    ap.add_argument("--validate", action="store_true",
                    help="run the KNOWN-ANSWER validation and nothing else")
    ap.add_argument("--out", default="")
    a = ap.parse_args(argv)

    all_board = board_files()
    cands = candidates(all_board)
    print(f"board files declared : {len(all_board)}")
    print(f"runtime-subject      : {len(cands)}  "
          f"({len(cands)/len(all_board):.6f} of the board)")
    import importlib.util as _il
    _s = _il.spec_from_file_location("_bb", REPO / "bench" / "board_budget.py")
    _m = _il.module_from_spec(_s); _s.loader.exec_module(_m)
    q = set(_m.QUARANTINE)
    overlap = [str(p.relative_to(REPO)) for p in cands if str(p.relative_to(REPO)) in q]
    print(f"already quarantined  : {len(q)}")
    print(f"★ runtime-subject AND quarantined: {len(overlap)} -- the cost criterion "
          f"and this one select DISJOINT sets" if not overlap else
          f"runtime-subject AND quarantined: {len(overlap)}")
    print()

    if a.validate:
        return validate(cands)

    todo = ([REPO / f for f in a.only] if a.only
            else (cands[:a.limit] if a.limit else cands))
    rows = []
    for i, p in enumerate(todo, 1):
        try:
            r = probe(p)
        except Exception as exc:                                   # noqa: BLE001
            #: RECORDED, NEVER SWALLOWED. A probe that cannot answer says so and
            #: the sweep continues; the exception type is kept because "it
            #: failed" is not a finding and the type usually is.
            r = {"file": str(p.relative_to(REPO)), "verdict": "PROBE_FAILED",
                 "rc_a": None, "rc_b": None, "flipped": None, "seconds": 0.0,
                 "why": f"{type(exc).__name__}: {str(exc)[:120]}"}
        rows.append(r)
        if a.out:                       #: incremental, so a crash costs 1 row
            pathlib.Path(a.out).write_text(json.dumps(rows, indent=1),
                                           encoding="utf-8")
        print(f"  [{i}/{len(todo)}] {r['verdict']:18} {r['file'].split('/')[-1][:58]} "
              f"({r['seconds']}s)")
        if r["flipped"]:
            print(f"          {r['why']}")
    leaves = [r for r in rows if r.get("flipped")]
    print(f"\n{len(leaves)} of {len(rows)} probed file(s) LEAVE the commit tier")
    if a.out:
        pathlib.Path(a.out).write_text(json.dumps(rows, indent=1), encoding="utf-8")
        print(f"  written to {a.out}")
    print("\nSTATED LIMIT: a STAYS verdict means this probe's artefacts did not flip "
          "it.\n  It is NOT proof that the file's verdict depends only on the "
          "committed tree.")
    return 0


def validate(cands) -> int:
    """★ VALIDATE THE INSTRUMENT AGAINST A KNOWN ANSWER before trusting it.

    A probe that reports STAYS for everything is indistinguishable from a probe
    that does nothing, which is this project's recorded failure
    `validate an instrument against a known answer` -- an instrument once said
    5 FALSIFIED / 4 ERROR / 1 XFAIL where the truth was 6 / 0 / 0.

    THE POSITIVE CONTROL is synthetic and its answer is known by construction: a
    throwaway guard that asserts NO probe artefact exists anywhere under a
    directory it globs MUST flip. If it does not, the probe is broken and no
    verdict from it may be quoted.
    """
    d = REPO / "bench" / "tests"
    ctl = d / "test__f13_positive_control_delete_me.py"
    ctl.write_text(
        "import pathlib\n"
        "def test_no_probe_artefact_exists():\n"
        "    root = pathlib.Path(__file__).resolve().parents[2]\n"
        "    hits = list((root / 'bench' / 'tests').glob('_f13_probe*'))\n"
        "    assert not hits, f'probe artefact present: {hits}'\n",
        encoding="utf-8")
    try:
        r = probe(ctl)
        ok = r.get("flipped") is True
        print("VALIDATION, positive control (answer known by construction):")
        print(f"  rc clean={r['rc_a']}  rc with artefact={r['rc_b']}  "
              f"flipped={r['flipped']}  -> {r['verdict']}")
        print(f"  {'PASS -- the probe can detect a flip' if ok else 'FAIL -- the probe detects nothing; NO verdict from it may be quoted'}")
        #: NEGATIVE CONTROL: a guard with no runtime subject must NOT flip
        neg = d / "test__f13_negative_control_delete_me.py"
        neg.write_text("def test_always():\n    assert 1 + 1 == 2\n", encoding="utf-8")
        try:
            rn = probe(neg)
            ok2 = rn.get("flipped") is False
            print(f"  negative control: flipped={rn['flipped']} -> "
                  f"{'PASS -- it does not flip what it should not' if ok2 else 'FAIL -- it flips a constant test, so every verdict is noise'}")
        finally:
            neg.unlink(missing_ok=True)
        return 0 if (ok and ok2) else 1
    finally:
        ctl.unlink(missing_ok=True)


if __name__ == "__main__":
    raise SystemExit(main())
