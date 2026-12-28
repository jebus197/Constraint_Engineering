# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8f15cd6a417cffc7ba8e08fe0bb5888f29ede5a8a55b382ff92ed587c71950e0
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""fork_A: every test of the REPAIRED file, called directly against the real tree and the real archive,
and the class of every settings file under the old and the new rule (must not differ today)."""
import importlib.machinery, importlib.util, os, pathlib, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
assert os.environ.get("CDSFL_SHADOW_LOG_DIR")
import pytest
import bench.reference_runner_v3 as rr
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path, loader=importlib.machinery.SourceFileLoader(name, str(path)))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
NEW = load("quiet_new", REPO / "bench/tests/test_the_quiet_run_is_seven_where_it_can_be_2026-10-17.py")
OLD = load("quiet_old", pathlib.Path(__file__).with_name("fork_A_before_test_the_quiet_run_is_seven.py.orig"))
OLD.LOGS, OLD.CONFIG_ROOT = NEW.LOGS, NEW.CONFIG_ROOT      # the copy stands in another folder
green = 0; names = sorted(n for n in dir(NEW) if n.startswith("test_"))
for n in names:
    fn = getattr(NEW, n); mp = pytest.MonkeyPatch(); args = []
    for a in fn.__code__.co_varnames[:fn.__code__.co_argcount]:
        args.append({"runner": rr, "monkeypatch": mp, "tmp_path": pathlib.Path(tempfile.mkdtemp(prefix="forkA_tmp_"))}[a])
    try:
        fn(*args); res = "GREEN"; green += 1
    except BaseException as e:
        res = f"{type(e).__name__}: {str(e)[:200]}"
    finally:
        mp.undo()
    print(f"   {n}: {res}")
print(f"{green} of {len(names)} green")
rows = [(p.parent.name + "/" + p.name, OLD._has_archived_run(c), NEW._has_archived_run(c)) for p, c in NEW._configs()]
print(f"settings files: {len(rows)}; archived by the old rule: {sum(r[1] for r in rows)}; by the new rule: {sum(r[2] for r in rows)}; "
      f"class differs: {[r for r in rows if r[1] != r[2]]}")
