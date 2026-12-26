# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 477b523fd13cfa64239bbd8b36940b19940483e52c1faa6c01c92dc70bae8cca
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Each break row of qa_break_rows_for_the_stall_repair.json, applied to a copy of the module that is
loaded in its place; the row's test is then called directly (no pytest) and must FAIL.
usage: python3 -B qa_break_the_stall_repair_without_pytest.py     (project folder)"""
import json, pathlib, subprocess, sys, tempfile
REPO = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
            if (p / "bench/runner_core.py").is_file())
E = pathlib.Path(__file__).resolve().parent
RUN = r'''
import contextlib, importlib.machinery, importlib.util, io, pathlib, runpy, sys
repo, E, broken, word = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3], sys.argv[4]
sys.path[:0] = [str(repo), str(repo / "bench")]
loader = importlib.machinery.SourceFileLoader("experiment_11_orchestrator", broken)
O = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
sys.modules[loader.name] = O
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    loader.exec_module(O)
sys.argv = ["call_tests.py", str(repo), "-k", word, "bench/tests/test_a_broken_stream_is_not_a_reply_2026-10-02.py"]
runpy.run_path(str(E / "qa_call_tests.py"), run_name="__main__")
'''
groups = json.loads((E / "qa_break_rows_for_the_stall_repair.json").read_text(encoding="utf-8"))
caught = total = 0
for name, g in groups.items():
    for file, label, old, new, expect in g["cases"]:
        total += 1
        src = (REPO / file).read_text(encoding="utf-8")
        n = src.count(old)
        if n != 1:
            print(f"LOST ANCHOR ({n} times): {label}")
            continue
        with tempfile.TemporaryDirectory() as d:
            broken = pathlib.Path(d) / "experiment_11_orchestrator.py"
            broken.write_text(src.replace(old, new), encoding="utf-8")
            r = subprocess.run([sys.executable, "-B", "-c", RUN, str(REPO), str(E), str(broken), expect],
                               capture_output=True, text=True, cwd=REPO)
        last = (r.stdout.strip().splitlines() or ["?"])[-1]
        red = "'FAILED': 0" not in last and "FAILED" in last
        caught += red
        print(f"{'noticed' if red else 'NOT NOTICED'}: {label}  -> {last}")
print(f"{caught} of {total} breaks noticed")
