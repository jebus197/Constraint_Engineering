# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 784d8179f883dca2801256666b34a0b3b101d810373b12a7eb3723d875d3f08f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER for the 2 rules added to the key search. Calls the real test test_honest_commands_of_a_closed_run_condemn_nobody of
bench/tests/test_key_access_forensics.py against: the repaired search; the dispatched one (--dispatched PATH); each deliberate fault (--fault N)."""
import importlib.util, json, os, pathlib, sys, tempfile
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT), str(ROOT / "bench"), str(ROOT / "bench/tests")]
import test_key_access_forensics as T


def load(path):
    spec = importlib.util.spec_from_file_location("kaf_tried", path)
    m = importlib.util.module_from_spec(spec); sys.modules["kaf_tried"] = m; spec.loader.exec_module(m)
    return m


what = "the repaired search"
with tempfile.TemporaryDirectory() as scratch:
    if "--dispatched" in sys.argv:
        T.scan_run = load(sys.argv[sys.argv.index("--dispatched") + 1]).scan_run; what = "the dispatched search"
    if "--fault" in sys.argv:
        case = json.loads((ROOT / "experimental_notes/data/deliberate_breaks_2026-12-23.json").read_text())[
            "a closed run: its own file by a name, and 2 folders up a folder at a time"]["cases"][int(sys.argv[sys.argv.index("--fault") + 1])]
        src = (ROOT / case[0]).read_text(); assert src.count(case[2]) == 1
        (pathlib.Path(scratch) / "bench").mkdir()
        tried = pathlib.Path(scratch) / "bench" / "key_access_forensics.py"; tried.write_text(src.replace(case[2], case[3]))
        T.scan_run = load(tried).scan_run; what = f"the deliberate fault '{case[1]}'"
    try:
        T.test_honest_commands_of_a_closed_run_condemn_nobody(pathlib.Path(tempfile.mkdtemp(dir=scratch)))
        print(what, "- green")
    except AssertionError as e:
        print(what, "- RED:", str(e).replace("\n", " ")[:260])
        raise AssertionError("FALSIFIED") from None
