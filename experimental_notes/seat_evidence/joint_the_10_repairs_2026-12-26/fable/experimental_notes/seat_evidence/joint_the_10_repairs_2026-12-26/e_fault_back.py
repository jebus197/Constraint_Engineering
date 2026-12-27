# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 23f1abd2453ee196bb618c9c73219a08257fc01984b742030e7d14526caa0001
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question E: put 1 fault back into a module IN MEMORY (no file is changed) and call the test
functions that are there for it. Says for each call whether the test NOTICES the fault.

usage: e_fault_back.py <case>      (cases below; needs CDSFL_SHADOW_LOG_DIR)
A test that PASSES WITH THE FAULT IN is printed as `FALSIFIED: ...`.
"""
import importlib.util
import pathlib
import sys
import types

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "bench"))
RR = REPO / "bench/reference_runner_v3.py"


def faulty_rr(pairs):
    """RR with each (repaired, fault) text swapped, registered under both of its names."""
    src = RR.read_text(encoding="utf-8")
    for good, bad in pairs:
        assert src.count(good) == 1, (src.count(good), good[:60])
        src = src.replace(good, bad)
    mod = types.ModuleType("bench.reference_runner_v3")
    mod.__file__ = str(RR)
    sys.modules["bench.reference_runner_v3"] = sys.modules["reference_runner_v3"] = mod
    import bench
    bench.reference_runner_v3 = mod
    exec(compile(src, str(RR), "exec"), mod.__dict__)
    return mod


def test_module(name):
    spec = importlib.util.spec_from_file_location("t_" + name[:20].replace("-", "_"),
                                                  REPO / "bench/tests" / name)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def call(label, fn, *a, **k):
    try:
        fn(*a, **k)
    except AssertionError as exc:
        print(f"  notices the fault : {label}  ({str(exc)[:70]!r})")
        return True
    except Exception as exc:                                    # noqa: BLE001
        print(f"  notices the fault : {label}  ({type(exc).__name__}: {str(exc)[:60]})")
        return True
    print(f"  FALSIFIED: passes with the fault in: {label}")
    return False


case = sys.argv[1]
if case == "control":
    # B3: the control's verdict on a test that is gone is NOT dropped any more
    faulty_rr([('''    for mark in ("fix_efficacy", "fix_efficacy_attempted",
                 "discrimination", "discrimination_indeterminate"):''',
                '''    for mark in ("fix_efficacy", "fix_efficacy_attempted"):''')])
    t = test_module("test_a4_scope_guards_2026-10-03.py")
    cls = [v for v in vars(t).values() if isinstance(v, type)
           and hasattr(v, "test_the_control_says_nothing_of_a_test_that_is_gone")][0]
    call("test_the_control_says_nothing_of_a_test_that_is_gone",
         cls().test_the_control_says_nothing_of_a_test_that_is_gone)
elif case == "trial_kept":
    # the old trial is kept when the test is replaced
    faulty_rr([('''    for mark in ("fix_efficacy", "fix_efficacy_attempted",
                 "discrimination", "discrimination_indeterminate"):''',
                '''    for mark in ("discrimination", "discrimination_indeterminate"):''')])
    t = test_module("test_a4_scope_guards_2026-10-03.py")
    cls = [v for v in vars(t).values() if isinstance(v, type)
           and hasattr(v, "test_a_repair_is_tried_again_once_its_finding_has_a_new_test")][0]
    call("test_a_repair_is_tried_again_once_its_finding_has_a_new_test",
         cls().test_a_repair_is_tried_again_once_its_finding_has_a_new_test)
elif case in ("itc_nothing_new", "itc_severity", "itc_row"):
    pairs = {
        "itc_nothing_new": [('''        if (_NOTHING_NEW_RE.search(response_text)
                and not _SEVERITY_LABEL_RE.search(response_text)):
            return None''', '''        if False:
            return None''')],
        "itc_severity": [('''        if (_NOTHING_NEW_RE.search(response_text)
                and not _SEVERITY_LABEL_RE.search(response_text)):''',
                          '''        if (_NOTHING_NEW_RE.search(response_text)):''')],
        "itc_row": [('''        if not entry.get("classification") or (
                count and entry["round"] != history[-1]["round"] - count):
            break
        count += 1''', '''        if entry.get("classification"):
            count += 1
        else:
            break''')],
    }[case]
    faulty_rr(pairs)
    t = test_module("test_itc_gamma_gate.py")
    c = t.TestAnAnswerIsNoFailure()
    fixtures = [n for n, v in vars(t).items() if getattr(v, "_pytestfixturefunction", None)
                or "fixture" in type(v).__name__.lower()]
    print("  fixtures of the module:", fixtures)
    if case == "itc_nothing_new":
        for said in ("No new findings this round.", "**NO NEW DISCOVERY FINDINGS**",
                     "Nothing novel is left.", "No genuinely novel material defect remains.",
                     "declare(CONVERGED, justification, evidence)", "## Convergence declaration",
                     "I declare convergence.", "I have no novel findings this round."):
            call(f"test_nothing_new_is_an_answer[{said}]", c.test_nothing_new_is_an_answer, said)
    elif case == "itc_severity":
        P = c.PROSE
        for reply in (P, P + "No new problem appears.\n**F001 — SEVERITY: 0.95 — FLAW_CLASS: 1**",
                      P + "Nothing further.\n{\"SEVERITY\": 0.83, \"DESCRIPTION\": \"a fault\"}",
                      "The background search has completed; it does not concern the review. " * 5):
            call(f"test_a_reply_that_holds...[{reply[-40:]!r}]",
                 c.test_a_reply_that_holds_no_answer_or_an_unread_finding_is_a_failure, reply)
    else:
        call("test_only_rounds_that_follow_each_other_are_a_row",
             c.test_only_rounds_that_follow_each_other_are_a_row)
elif case in ("rk_closed", "rk_each_round"):
    pairs = {
        "rk_closed": [('''        if entry["status"] not in ("OPEN", "CONFIRMED", "CONTESTED", "CLOSED"):
            continue
        fix_text = entry.get("proposed_fix", "")''',
                       '''        if entry["status"] not in ("OPEN", "CONFIRMED", "CONTESTED"):
            continue
        fix_text = entry.get("proposed_fix", "")''')],
        "rk_each_round": [('''        if entry.get("sk_judged") == _judged:
            continue''', '''        if False:
            continue''')],
    }[case]
    faulty_rr(pairs)
    t = test_module("test_rk_carries_forward_across_rounds_2026-10-31.py")
    cls = [v for v in vars(t).values() if isinstance(v, type)
           and hasattr(v, "test_1_repair_moves_the_risk_1_time_and_not_once_a_round")][0]
    call("test_1_repair_moves_the_risk_1_time_and_not_once_a_round",
         cls().test_1_repair_moves_the_risk_1_time_and_not_once_a_round)
elif case == "none":
    faulty_rr([])
    for name, meth in (("test_a4_scope_guards_2026-10-03.py",
                        "test_the_control_says_nothing_of_a_test_that_is_gone"),
                       ("test_rk_carries_forward_across_rounds_2026-10-31.py",
                        "test_1_repair_moves_the_risk_1_time_and_not_once_a_round"),
                       ("test_itc_gamma_gate.py",
                        "test_only_rounds_that_follow_each_other_are_a_row")):
        t = test_module(name)
        cls = [v for v in vars(t).values() if isinstance(v, type) and hasattr(v, meth)][0]
        try:
            getattr(cls(), meth)()
            print(f"  without a fault it passes: {meth}")
        except Exception as exc:                                # noqa: BLE001
            print(f"  WITHOUT A FAULT IT FAILS: {meth}: {type(exc).__name__}: {str(exc)[:200]}")
