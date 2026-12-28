# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8823c1ea54ae03505550faa663a8bb70d2877f5e95ed1e496486c864bcebec16
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, question E: breaks of `bench/paid_start.py` that the record of 2026-12-23 does not hold, each
made in MEMORY (the file on disk is never edited) and judged by calling the 2 tests that play the start.
`sandbox-exec` is reported absent, because this seat already stands behind a fence (see fable_E_call_tests.py)."""
import importlib.util, os, pathlib, shutil, sys, tempfile, types
REPO = pathlib.Path(__file__).resolve().parents[3]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="fable_shadow_"))
os.environ["CDSFL_NO_CY_WATCHDOG"] = "1"
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
import pytest, bench
import bench.reference_runner_v3 as runner
_which = shutil.which
shutil.which = lambda name, *a, **k: None if name == "sandbox-exec" else _which(name, *a, **k)
SRC = (REPO / "bench" / "paid_start.py").read_text(encoding="utf-8")
BREAKS = [
    ("nothing broken (control)", "", ""),
    ("the run's folder is not handed to the experiment", "        exp_config.logs_dir = folder\n", ""),
    ("no folder is made for the reviewer of a code run", 'own = "" if cfg.panel_cwd else tempfile.mkdtemp(prefix="cdsfl_paid_seat_")', 'own = ""'),
    ("the streams are not given back", "        sys.stdout, sys.stderr = out, err\n", ""),
    ("a resume takes a folder without a checkpoint", ' and (d / "checkpoint.json").is_file()', ""),
    ("a resume takes the oldest run", "return begun[-1]", "return begun[0]"),
    ("the record leaves out what was not committed", '            "changed_files": _says("git", "status", "--porcelain").splitlines(),\n', ""),
    ("the record leaves out the closed list", '            "closed_to_the_reviewers": CLOSED,\n', ""),
    ("a value the variable had before is not put back", '        if before is not None:\n            os.environ["CDSFL_SEAT_UNSEEN"] = before\n', ""),
]
def load_tests():
    spec = importlib.util.spec_from_file_location("ps_tests", REPO / "bench/tests/test_nothing_simulation_only_reaches_a_paid_run_2026-10-17.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def plain(f):
    return f._get_wrapped_function() if hasattr(f, "_get_wrapped_function") else (getattr(f, "__wrapped__", None) or f.__pytest_wrapped__.obj)
caught = 0
for label, old, new in BREAKS:
    assert not old or SRC.count(old) == 1, (label, SRC.count(old))
    mod = types.ModuleType("bench.paid_start"); mod.__file__ = str(REPO / "bench" / "paid_start.py")
    exec(compile(SRC.replace(old, new) if old else SRC, mod.__file__, "exec"), mod.__dict__)
    sys.modules["bench.paid_start"] = mod; bench.paid_start = mod
    ps = load_tests(); red = []
    for test, extra in ((ps.test_a_paid_start_has_what_the_simulated_runs_taught, (runner,)),
                        (ps.test_a_resume_goes_on_with_its_own_run_or_is_refused, ())):
        out, err = sys.stdout, sys.stderr
        devnull = open(os.devnull, "w"); sys.stdout = sys.stderr = devnull
        try:
            with pytest.MonkeyPatch.context() as mp:
                play = plain(ps.paid_start)(runner, mp, pathlib.Path(tempfile.mkdtemp(prefix="fable_tmp_")))
                test(play, *extra)
        except BaseException as e:      # noqa: BLE001
            red.append(f"{test.__name__}: {type(e).__name__}")
        finally:
            sys.stdout, sys.stderr = out, err; os.environ.pop("CDSFL_SEAT_UNSEEN", None)
    verdict = "green (as it must be)" if not old else ("CAUGHT" if red else "NOT CAUGHT")
    caught += bool(old and red)
    print(f"{verdict:22} | {label}" + (f" | {red[0]}" if red else ""))
print(f"{caught} of {len(BREAKS) - 1} breaks caught")
