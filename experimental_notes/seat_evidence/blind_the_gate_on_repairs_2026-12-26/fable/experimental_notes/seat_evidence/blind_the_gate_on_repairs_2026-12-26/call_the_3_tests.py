# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 2468ee8f606b1486eda3b7f567de24184e5bb119937bbb13de052d417c2be022
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The 3 repaired test functions, called directly (no pytest run), on a project tree given as argument.
usage: call_the_3_tests.py TREE [which]     which = on_path | word | mode | all (default)
Prints PASS, FAIL (the assertion's first line) or SKIP for each. It writes only into a temporary folder."""
import importlib.util, pathlib, sys, tempfile, traceback
TREE = pathlib.Path(sys.argv[1]).resolve(); which = sys.argv[2] if len(sys.argv) > 2 else "all"
sys.path.insert(0, str(TREE)); sys.dont_write_bytecode = True
import pytest  # noqa: E402  (only for its skip exception; no test run is started)


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_").replace(".py", ""), TREE / "bench/tests" / name)
    mod = importlib.util.module_from_spec(spec); sys.modules[spec.name] = mod; spec.loader.exec_module(mod)
    return mod


def call(label, fn, *a):
    try:
        fn(*a); print(f"PASS  {label}")
    except AssertionError as e:
        print(f"FAIL  {label}: {(str(e).splitlines() or [traceback.format_exc().splitlines()[-2].strip()])[0][:230]}")
    except pytest.skip.Exception as e:
        print(f"SKIP  {label}: {e}")
    except Exception as e:  # noqa: BLE001
        print(f"ERROR {label}: {type(e).__name__}: {str(e)[:200]}")


if which in ("on_path", "all"):
    m = load("test_the_on_path_partition_binds_2026-11-29.py")
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); lst = t / "MINI_TASK_LIST.md"; lst.write_text(m.MINI, encoding="utf-8")
        call("on_path: test_unreachable_blockers_are_counted_not_dropped (made-up store)",
             m.TestTheDisagreementIsReportedNotHidden().test_unreachable_blockers_are_counted_not_dropped, lst, m.TicketStore(t / "tickets.jsonl"))
    s = m.on_path.survey()
    print(f"      the live store today: blocking tickets {len(s.tickets)}, unreachable {len(s.unreachable)} -> the old form "
          f"`assert s.unreachable` on the live store would {'pass' if s.unreachable else 'FAIL'}")
if which in ("word", "all"):
    m = load("test_a_models_word_does_not_close_a_finding_2026-11-03.py")
    call("word: test_the_unbacked_closure_count_is_still_what_the_comment_says (the archive)",
         m.TestTheArchiveFigureIsRecomputed().test_the_unbacked_closure_count_is_still_what_the_comment_says)
if which in ("mode", "all"):
    m = load("test_a_declared_mode_is_reconciled_2026-10-18.py")
    call("mode: test_no_archived_report_yields_a_disagreement (the archive)", m.test_no_archived_report_yields_a_disagreement)
