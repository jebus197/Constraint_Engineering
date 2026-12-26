# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 608da87a3c304f55b0c9f38c47de6a53f8e7912cc81838cddea03aa2e97d44bc
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""C0007's test on 3 repairs of its fault: the hand repair of tests_that_can_only_confirm.py (a silent default), a repair that
refuses the value as the file's own _check_count does for decay_rate, and the repair the run itself stored for C0007.
usage: c0007_other_repair.py COPY      (COPY = a copy of the project outside the repository tree; its file is put back)"""
import json, os, pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
NAME = "orchestrator_sim_20261225T234012Z"
ROOT = next(p for p in HERE.parents if (p / "bench/logs" / NAME).is_dir())
COPY = pathlib.Path(sys.argv[1]).resolve()
sys.argv = [sys.argv[0], str(ROOT / "bench/logs" / NAME), str(COPY)]
sys.path.insert(0, str(HERE))
from recheck_findings import ALONE, TARGET, fv, here  # noqa: E402
sys.path[:0] = [str(COPY / "bench"), str(COPY)]
from endocrine import _apply_fix_to_source  # noqa: E402
E = json.loads((ROOT / "bench/logs" / NAME / "b20_memory_report.json").read_text())["registry"]["entries"]
file = COPY / TARGET; given = file.read_text()
OLD = "self.drift_threshold = drift_threshold"
assert given.count(OLD) == 1
silent = given.replace(OLD, OLD + " if drift_threshold > 0 else 2.0")
refuse = given.replace(OLD, "if not (isinstance(drift_threshold, (int, float)) and drift_threshold == drift_threshold and 0 < drift_threshold < float('inf')):\n"
                            "            raise ValueError(f'drift_threshold must be a finite positive number, got {drift_threshold!r}')\n        " + OLD)
stored = _apply_fix_to_source(given, E["C0007"]["proposed_fix"])
print("the stored repair of C0007:\n" + E["C0007"]["proposed_fix"][:700])
try:
    for name, text in (("as given", given), ("hand repair, silent default", silent), ("hand repair, refuses the value", refuse), ("the run's stored repair", stored)):
        assert text is not None and (name == "as given" or text != given), name
        file.write_text(text); (ALONE / "_memory.py").write_text(text); code = here(E["C0007"]["falsifier_code"])
        r = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, cwd=ALONE, timeout=300, env={**os.environ, "PYTHONPATH": str(COPY)})
        last = ((r.stderr.strip() if r.returncode else r.stdout.strip()).splitlines() or ["(nothing)"])[-1]
        print(f"C0007 on the file {name}: ends with {last[:100]!r} | checker: {fv.reverify_falsifier(code, repo_root=str(COPY), cwd=str(COPY))}")
finally:
    file.write_text(given); (ALONE / "_memory.py").write_text(given)
print("the file of the copy is as it was:", file.read_text() == given)
for c in ("C0004", "C0005"):
    print("=====", c, "\n" + E[c]["falsifier_code"])
