#!/usr/bin/env python3
"""P-PASS ON THE 2026-11-29 BATCH: 23 REVERSIONS, EACH MUST TURN A GUARD RED.

Entry B285 A GUARD ON THE COMMIT BOARD REWRITES 2 LIVE VERSIONED FILES. The
repair put the renderer's write behind `--write` (default off) and moved the 1
real write into `hooks/pre-commit` STAGE 0, above the Desktop mirror refresh.

A fix that has not been attacked is a hypothesis. This attacks it 5 ways.

★ WHY EACH MUTATION IS HERE RATHER THAN BEING A ROUND NUMBER. Mutations 1 and 3
are the repair itself, reverted. Mutation 2 is the gap this harness's own first
draft EXPOSED: the 5 literal-fed re-staging tests exercise the `sed` and not the
producer, so deleting the `STAGE:` print left all 5 green while the hook staged
nothing -- the A2 defect re-entering through the new stage. Mutation 4 is the
ordering the mirror-drift guard depends on. Mutation 5 is the `sed` itself.

HYPOTHESIS: each of the 23 reversions below turns at least 1 named guard RED.
FALSIFIED BY: any reversion the guards accept.
WHY NOT ONE CONTEXT: it is 1 context -- this runs here, in series, because the
heavy-work budget on this machine is 1 and a pytest tree peaks at 364.7 MiB.

★ RESTORE DISCIPLINE. Every subject's bytes are captured BEFORE any edit and
rewritten in a `finally`, then compared. `a_harness_must_restore_what_it_found`:
a previous harness in this project used `git checkout --` and ate uncommitted
work, so nothing here consults git at all.
"""
from __future__ import annotations
import pathlib, subprocess, sys

REPO = pathlib.Path(__file__).resolve().parents[1]
for _c in (pathlib.Path(__file__).resolve().parent, *pathlib.Path(__file__).resolve().parents):
    if (_c / "_cli_help.py").is_file():
        sys.path.insert(0, str(_c)); break
from _cli_help import answer_help  # noqa: E402
#: `takes_no_arguments=False` for `--check-anchors`; the refusal is
#: reinstated in `main()`.
answer_help(__doc__, __file__, takes_no_arguments=False)

RENDER = REPO / "scripts/render_the_task_list_as_one_line_each_2026-11-26.py"
HOOK = REPO / "hooks/pre-commit"
LIB = REPO / "hooks/stage0_restage.sh"
BURNDOWN = REPO / "scripts/how_much_of_his_burndown_list_is_done_2026-11-27.py"
DRILLDOWN = REPO / "experimental_notes/His_Verdicts_Drilldown_2026-11-26.md"
ONPATH = REPO / "bench/on_path.py"
RAISER = REPO / "scripts/raise_an_entry_2026-11-02.py"
ONPATH_T = "bench/tests/test_the_on_path_partition_binds_2026-11-29.py"
PRODUCERS = REPO / "bench/tests/test_the_new_producers_actually_execute_2026-11-26.py"
DEVBOARD = REPO / "scripts/dev_board_2026-11-26.py"
PRODUCERS_T = "bench/tests/test_the_new_producers_actually_execute_2026-11-26.py"
RESTAGE_T = "bench/tests/test_precommit_restages_repairs_2026-09-11.py"
ORDER_T = "bench/tests/test_precommit_stage0_order_2026-09-10.py"

#: (label, subject, old, new, test file, -k selector or "")
MUTATIONS = [
    ("1. the one-line write becomes unconditional again",
     RENDER,
     "    if write:\n        one_line.write_text(body)",
     "    one_line.write_text(body)",
     RESTAGE_T, "bare_run_announces_no_stage"),
    ("2. the STAGE: announcement is deleted",
     RENDER,
     'print(f"  STAGE: {q.relative_to(REPO)}")',
     'pass  # announcement removed',
     RESTAGE_T, "write_run_does_announce"),
    ("3. sizes go back to stat() on files a dry run never wrote",
     RENDER,
     "    one_bytes = len(body.encode())\n    arch_bytes = len(arch_body.encode())",
     "    one_bytes = one_line.stat().st_size\n    arch_bytes = arch.stat().st_size",
     RESTAGE_T, "bare_run_announces_no_stage"),
    ("4. the render block moves BELOW the Desktop mirror refresh",
     HOOK,
     "if [ -f scripts/render_the_task_list_as_one_line_each_2026-11-26.py ]; then",
     "if [ -f scripts/render_the_task_list_as_one_line_each_2026-11-26.py ] && false; then\n"
     "    :\nfi\nif [ -f scripts/sync_desktop_mirrors.py ] && false; then",
     ORDER_T, "every_writing_repair_runs_before_it"),
    ("5. the re-staging pattern stops matching the renderer's line",
     LIB,
     "    sed -n 's/^  STAGE: \\(.*\\)$/\\1/p' | cdsfl_restage_paths",
     "    sed -n 's/^  STAGED: \\(.*\\)$/\\1/p' | cdsfl_restage_paths",
     RESTAGE_T, "stage_line_stages_that_path"),
    #: ── FIX C: THE BURNDOWN COUNT'S OWN SELF-CHECK ────────────────────────
    #: Before 2026-11-29 the headline "17 of 27" had no failable assertion:
    #: deleting CLOSED from the settled set gave a wrong number and exit 0.
    ("6. CLOSED is dropped from the settled set",
     BURNDOWN,
     "SETTLED = set(TERMINAL) | {REJECTED}",
     'SETTLED = (set(TERMINAL) | {REJECTED}) - {"CLOSED"}',
     "scripts/how_much_of_his_burndown_list_is_done_2026-11-27.py", ""),
    ("7. the settled tally is inverted",
     BURNDOWN,
     "    done = sum(1 for _, s, *_ in rows if s in SETTLED)",
     "    done = sum(1 for _, s, *_ in rows if s not in SETTLED)",
     "scripts/how_much_of_his_burndown_list_is_done_2026-11-27.py", ""),
    #: ★ AND THE FLOOR MUST NOT BE SATISFIABLE BY DELETING THE DOCUMENT'S
    #: CLAIM. A cross-check whose reference can vanish silently is not a
    #: cross-check -- `a_grep_verdict_cannot_see_its_subject_removed`.
    #: ★ RE-AIMED 2026-11-30 OFF THE VOLATILE COUNTS AND ONTO THE CLAIM.
    #: The anchor was the whole sentence including "17 resolved, 10 open."; the
    #: document now reads "19 resolved, 8 open." because 2 of his actions were
    #: settled, so the anchor resolved 0 times and the harness reported
    #: FALSIFIED on a document that had simply been kept up to date. That is
    #: `an_open_entrys_measurement_is_a_snapshot` applied to a mutation anchor:
    #: pinning a count makes the harness a treadmill. The PURPOSE of this
    #: mutation is unchanged -- it checks that the document's combined claim
    #: cannot silently vanish -- so the anchor is now the stable phrase that
    #: carries the claim and not the numbers inside it.
    ("8. the document's combined tally is reworded away",
     DRILLDOWN,
     "of his actions across both halves",
     "of his positions, recorded elsewhere and not totalled here",
     "scripts/how_much_of_his_burndown_list_is_done_2026-11-27.py", ""),

    #: ── THE ON-PATH PREDICATE, THE PARTITION AND THE STOPPING RULE ────────
    #: Entry B269 + B274 + B20's partition. These 6 attack the mechanism that
    #: answers 3 of his verdicts at once, so a hole here is a hole in all 3.
    ("9. the task-list predicate is hand-written again instead of loaded",
     ONPATH,
     "    if milestone != blk.GOAL_ENTRY:\n        return set()",
     "    if True:\n        return set()",
     ONPATH_T, "equals_the_existing_falsifiers_answer"),
    ("10. the union becomes the intersection, so a blocker can be dropped",
     ONPATH,
     "        entries=tuple(sorted(set(from_list) | set(from_tickets))),",
     "        entries=tuple(sorted(set(from_list) & set(from_tickets))),",
     ONPATH_T, "union_covers_both_surfaces"),
    ("11. the stopping rule stops reading the ticket surface",
     ONPATH,
     "        return not self.entries and not self.tickets",
     "        return not self.entries",
     ONPATH_T, "occupied_ticket_surface_alone_blocks_the_stop"),
    ("12. untriaged tickets are admitted to the on-path set",
     ONPATH,
     "    blocking = [t for t in st.blocking_milestone(milestone)]",
     "    blocking = [t for t in st.blocking_milestone(milestone)] + "
     "[t for t in st.open_tickets() if not (t.severity or '')]",
     ONPATH_T, "no_severity_and_no_blocks_is_not_on_path"),
    ("13. the share divides without its zero guard",
     ONPATH,
     "        return (len(self.entries) / self.open_entries) if self.open_entries else 0.0",
     "        return len(self.entries) / self.open_entries",
     ONPATH_T, "zero_rather_than_an_exception"),
    ("14. the parentage surface is removed from the entry raiser",
     RAISER,
     '    # 8 -- PARENTAGE, so the depth limit is not inert on this entry',
     '    if False:  # 8th surface removed',
     ONPATH_T, "raiser_reports_parentage"),

    #: ── WHAT THE FREE PANEL FOUND, AND WHAT TESTING IT PRODUCED ───────────
    #: Joint round `batch_89_problems_2026-11-26_joint`, 2026-11-29. BOTH free
    #: seats independently found that the exemption predicate's WRITE half was
    #: satisfied by `str.replace`, so all 14 harnesses passed it for the wrong
    #: reason. Reproduced here by execution before adoption; these 4 reversions
    #: are what stop it coming back.
    ("15. the ambiguous builtin names go back onto the bare write list",
     PRODUCERS,
     '_WRITE_CALLS_UNAMBIGUOUS = ("write_text", "write_bytes", "writelines", "copy2",\n'
     '                            "copyfile", "move", "rmtree", "mkdir", "unlink")',
     '_WRITE_CALLS_UNAMBIGUOUS = ("write_text", "write_bytes", "writelines", "copy2",\n'
     '                            "copyfile", "move", "rmtree", "mkdir", "unlink",\n'
     '                            "replace", "copy")',
     PRODUCERS_T, "Exempted"),
    ("16. the receiver check is dropped, so any .replace( reads as a write",
     PRODUCERS,
     "            elif (name in _WRITE_CALLS_ON_MODULE\n"
     "                  and isinstance(f, ast.Attribute)\n"
     "                  and _receiver(f) in _MODULE_RECEIVERS):\n"
     "                writes = True",
     "            elif name in _WRITE_CALLS_ON_MODULE:\n                writes = True",
     PRODUCERS_T, "Exempted"),
    ("17. a bare mention of pytest in a list counts as an invocation again",
     PRODUCERS,
     '                if v == "pytest" and i > 0 and vals[i - 1] == "-m":\n'
     '                    invokes = True',
     '                if v == "pytest":\n                    invokes = True',
     PRODUCERS_T, "Exempted"),
    #: The `fable` seat's 2nd finding, reproduced with a control: with the
    #: variable UNSET a real run writes `.pytest_cache`; with it SET the run
    #: exited 0 and wrote nothing, so the tier silently lost its resume state.
    ("18. the development tier stops reading PYTEST_ADDOPTS",
     DEVBOARD,
     '    if _flag in _addopts or any(_flag in r for r in (*rest, *a.paths)):',
     '    if any(_flag in r for r in (*rest, *a.paths)):',
     PRODUCERS_T, "environment_route_is_refused"),

    #: ── WHAT THE FREE PANEL REFUTED IN THIS BATCH'S OWN CENTRAL CLAIM ─────
    #: Round `batch_the_on_path_partition_2026-11-29`. BOTH seats independently
    #: found that the stock-share product is the wrong quantity, and `fable`
    #: went further and MEASURED the flow I had said was unmeasurable. Every
    #: figure was reproduced here before adoption. These 5 reversions are what
    #: stop the refuted claim returning.
    ("19. BLOCKED is dropped from the live states again",
     ONPATH,
     'LIVE_STATES = ("OPEN", "BLOCKED")',
     'LIVE_STATES = ("OPEN",)',
     ONPATH_T, "blocked_entry_is_on_path"),
    ("20. the repository root stops going on sys.path, so the script form dies",
     ONPATH,
     "if str(REPO) not in sys.path:\n    sys.path.insert(0, str(REPO))",
     "if False:\n    sys.path.insert(0, str(REPO))",
     ONPATH_T, "module_runs_as_a_script"),
    ("21. q is reported as a number instead of UNMEASURED",
     ONPATH,
     '    if n_parents == 0:\n        verdict = "UNMEASURED"',
     '    if n_parents == 0:\n        verdict = "SUBCRITICAL"',
     ONPATH_T, "unmeasured_rather_than_estimated"),
    ("22. founder statements stop counting as immigration",
     ONPATH,
     'EXOGENOUS_KINDS = ("fr", "frx", "stm")',
     'EXOGENOUS_KINDS = ()',
     ONPATH_T, "immigration"),
    ("23. the draining verdict is inverted",
     ONPATH,
     "                      draining=(d > (n - e)))",
     "                      draining=(d <= (n - e)))",
     ONPATH_T, "not_draining"),
]


def run(test: str, sel: str) -> tuple[int, str]:
    #: ★ A PRODUCER IS ITS OWN GUARD WHEN ITS CHECKS ARE INLINE `assert`s.
    #: Mutations 6 to 8 attack `how_much_of_his_burndown_list_is_done_2026-11-27.py`,
    #: whose cross-check is an assertion inside the script rather than a pytest
    #: file, so running it IS running the check. Routing both shapes through 1
    #: function keeps 1 definition of "did the guard refuse".
    if test.startswith("scripts/"):
        cmd = [sys.executable, test]
    else:
        cmd = [sys.executable, "-m", "pytest", test, "-q", "--no-header",
               "-p", "no:cacheprovider"]
        if sel:
            cmd += ["-k", sel]
    r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, timeout=600)
    return r.returncode, (r.stdout + r.stderr)[-300:]


def check_anchors() -> int:
    """★ ANCHOR CHECK -- RUNS NO PYTEST, SO A BOARD CAN EXECUTE IT.

    `a_mutation_harness_must_derive_its_anchors`: 2 of 5 misses in an earlier
    harness in this project were the PROBE rather than the subject. An anchor
    that no longer appears in its subject makes the mutation unrunnable, and the
    harness then reports a reversion as caught when nothing was reverted.

    This mode is what `bench/tests/test_this_batchs_producers_execute_2026-11-29.py`
    executes. Running the harness BARE inside a test would start pytest inside
    pytest, which entry B217 settled against and which the sibling guard
    `test_the_new_producers_actually_execute_2026-11-26.py` already refuses for
    `dev_board_2026-11-26.py` on the same grounds.
    """
    print("MUTATION ANCHOR CHECK -- no pytest is run")
    bad = []
    for label, subj, old, _new, test, _sel in MUTATIONS:
        if not subj.is_file():
            bad.append((label, f"subject missing: {subj}")); continue
        n = subj.read_text().count(old)
        tgt = REPO / test
        if not tgt.exists():
            bad.append((label, f"target missing: {test}"))
        print(f"  {n} hit(s)  {subj.name:<52} {label}")
        if n != 1:
            bad.append((label, f"anchor appears {n} times, needs exactly 1"))
    print(f"\n  mutations declared : {len(MUTATIONS)}")
    print(f"  anchors resolving 1:1 : {len(MUTATIONS) - len(bad)}")
    if bad:
        print("\nFALSIFIED: these mutations cannot be applied as written:")
        for label, why in bad:
            print(f"  - {label}: {why}")
        return 1
    print("\n  THE HYPOTHESIS HOLDS: every mutation's anchor resolves exactly")
    print("  once in its subject, so all 23 are runnable.")
    return 0


def main() -> int:
    args = sys.argv[1:]
    if "--check-anchors" in args:
        args.remove("--check-anchors")
        if args:
            print(f"unrecognised argument(s): {' '.join(args)}", file=sys.stderr)
            return 2
        return check_anchors()
    if args:
        print(f"unrecognised argument(s): {' '.join(args)}", file=sys.stderr)
        print("usage: --check-anchors (verify the mutations are applicable) | "
              "no flags (apply all 23)", file=sys.stderr)
        return 2
    print("P-PASS ON THE 2026-11-29 BATCH: 23 REVERSIONS\n")
    captured = {p: p.read_bytes() for p in {m[1] for m in MUTATIONS}}
    results = []
    try:
        print("CONTROL: the tree as it stands must be GREEN")
        for t, sel in {(RESTAGE_T, ""), (ORDER_T, "")}:
            rc, tail = run(t, sel)
            print(f"  {t:<62} exit {rc}")
            if rc != 0:
                print(f"    {tail}")
                print("  CONTROL FAILED -- every verdict below would be "
                      "uninterpretable. Stopping.")
                return 2
        print()
        for label, subj, old, new, test, sel in MUTATIONS:
            text = captured[subj].decode()
            if text.count(old) != 1:
                results.append((label, None, f"anchor not unique: {text.count(old)}"))
                print(f"  {label}\n     ANCHOR MISSING ({text.count(old)} hits) "
                      f"-- the harness, not the subject")
                continue
            subj.write_text(text.replace(old, new))
            rc, tail = run(test, sel)
            subj.write_bytes(captured[subj])
            caught = rc != 0
            results.append((label, caught, tail))
            print(f"  {label}\n     {test} -k {sel or '(all)'} -> exit {rc}  "
                  f"{'RED (caught)' if caught else 'GREEN -- NOT CAUGHT'}")
    finally:
        ok = True
        for p, b in captured.items():
            p.write_bytes(b)
            ok &= p.read_bytes() == b
        print(f"\n  every subject restored byte-for-byte : {ok}")
        assert ok, "RESTORE FAILED"
    caught = sum(1 for _l, c, _t in results if c is True)
    total = len(results)
    print(f"\nVERDICT\n  {caught} of {total} reversions turned a guard RED")
    missed = [l for l, c, _t in results if c is not True]
    if missed:
        print("  NOT CAUGHT, and each is a real hole in the repair:")
        for m in missed:
            print(f"    - {m}")
        return 1
    print("  THE HYPOTHESIS HOLDS: no reversion of this batch's repairs passes")
    print("  the guards.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
