# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 02f5396a3d8da2b720b1c91a5507b3aa3421261c3fcb28527f560f6ef0575c5b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 8b74ed2870b9d5544517fc5729d75b9cfca6423d8ab988914e22ce2fef98991b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question H (c): 5 functions of the calculator are broken 1 by 1 in a copy of `bench`, and the specialist's tests are called there.
usage: a_break_the_calculator.py [WORD ...]   (only the tests whose name holds 1 of the words; none: all of the module, 20 s a break)"""
import os, pathlib, shutil, subprocess, sys, tempfile
ROOT, HERE = pathlib.Path(__file__).resolve().parents[4], pathlib.Path(__file__).resolve().parent
M = pathlib.Path(tempfile.mkdtemp(prefix="cdsfl_break_")); f = M / "bench/checked_calculation.py"
shutil.copytree(ROOT / "bench", M / "bench", ignore=shutil.ignore_patterns("logs", "__pycache__")); (M / "bench/logs").mkdir()
(M / "a/b/c/d").mkdir(parents=True); shutil.copy(HERE / "by_hand.py", M / "a/b/c/d")
for x in ("scripts", "hooks", "docs", "resources"): os.symlink(ROOT / x, M / x)
was = f.read_text(encoding="utf-8")
for what, old, new in (("`about` is wider", "True if off <= 0.15 else", "True if off <= 0.5 else"),
        ("units of 2 kinds are the same", "    return kinds[0] == kinds[1]", "    return True"),
        ("degrees Celsius are left as they are", '    return q.to("kelvin") if q.units in (_units().degC, _units().degF) else q', "    return q"),
        ("the spread is divided by n", "(len(d) - 1))", "len(d))"),
        ("a stop codon is read through", "translate(to_stop=True)", "translate(to_stop=False)")):
    assert was.count(old) == 1, (what, was.count(old)); f.write_text(was.replace(old, new), encoding="utf-8")
    r = subprocess.run([sys.executable, str(M / "a/b/c/d/by_hand.py"), "bench/tests/test_prose_target_tool_bypass.py", *sys.argv[1:]], cwd=M,
                       capture_output=True, text=True, timeout=200)
    print(f"{what}: {(r.stdout.strip().splitlines() or [r.stderr[-200:]])[-1]}", flush=True)
shutil.rmtree(M)
