# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_class_and_the_sanity_question_2026-12-15', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 51b704380c294f68765446765b6020314e88b3cb1bd48831ed311634b6d0d3a2
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
# MATERIAL-IMPACT: DIRECTED -- his instruction 2026-12-14 to run the applied fixes
# past a further panel; this is the falsifier for fix 2, "budget absent" vs
# "budget refused", in panel round joint_the_class_and_the_sanity_question_2026-12-15.
"""DOES THE COMMIT GATE'S "BUDGET ABSENT" PROBE READ A CRASHING MODULE AS ABSENT?

THE CONTRACT the fix states in its own comment (`hooks/pre-commit`, the block
between the board-budget markers): module ABSENT -> NOT APPLICABLE, skipped;
module PRESENT but raising -> FAIL CLOSED, unchanged.

THE DEFECT TESTED. The probe exits 3 ("absent") for any ModuleNotFoundError whose
`e.name` STARTS WITH 'bench'. A module that EXISTS and raises ModuleNotFoundError
for a missing `bench.*` dependency, or for any top-level name beginning 'bench'
(e.g. `benchmark_x`), therefore reads as ABSENT and the commit proceeds with the
budget unconsulted. That is the fail-closed half of the contract failing open.
`test_a_module_that_CRASHES_still_refuses` cannot see it: it raises RuntimeError,
which the probe routes correctly.

NOTHING HERE IS TYPED FROM THE SUBJECT. The block markers are read by AST from
the guard that already extracts this block
(`bench/tests/test_the_board_ceiling_only_falls_2026-12-08.py`, `_OPEN`/`_CLOSE`),
and the block is cut from the hook by whole-line match exactly as that guard does.

EXIT: 0 when every case meets the contract; 1 and the token FALSIFIED when any
case does not. It runs 7 tiny `sh` subprocesses in temporary directories and no
pytest, no board, no suite.

    python3 scripts/the_budget_absent_probe_reads_a_crash_as_absence_2026-12-15.py [--hook PATH]
"""
from __future__ import annotations

import argparse
import ast
import pathlib
import subprocess
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parents[1]
GUARD = REPO / "bench" / "tests" / "test_the_board_ceiling_only_falls_2026-12-08.py"


def markers() -> tuple[str, str]:
    """`_OPEN` and `_CLOSE` as the guard declares them -- read, never typed."""
    found = {}
    for node in ast.parse(GUARD.read_text(encoding="utf-8")).body:
        if (isinstance(node, ast.Assign) and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name)
                and node.targets[0].id in ("_OPEN", "_CLOSE")):
            found[node.targets[0].id] = ast.literal_eval(node.value)
    if set(found) != {"_OPEN", "_CLOSE"}:
        raise LookupError(f"{GUARD.name} no longer declares _OPEN and _CLOSE")
    return found["_OPEN"], found["_CLOSE"]


def block(hook: pathlib.Path) -> str:
    opener, closer = markers()
    lines = hook.read_text(encoding="utf-8").splitlines()
    o = [i for i, l in enumerate(lines) if l.strip() == opener]
    c = [i for i, l in enumerate(lines) if l.strip() == closer]
    if len(o) != 1 or len(c) != 1 or c[0] < o[0]:
        raise LookupError(f"markers resolve {len(o)}/{len(c)} times in {hook}")
    return "\n".join(lines[o[0] + 1:c[0]])


#: (case, files to write relative to the temp root, expected rc, why).
CASES = (
    ("A  no bench/ at all", {}, 0,
     "ABSENT: the package itself is missing -> NOT APPLICABLE"),
    ("A2 bench/ present, module absent", {"bench/__init__.py": ""}, 0,
     "ABSENT: the module is missing -> NOT APPLICABLE"),
    ("B  module raises RuntimeError", {"bench/__init__.py": "",
     "bench/board_budget.py": "raise RuntimeError('boom')\n"}, 1,
     "PRESENT and raising -> FAIL CLOSED (the existing guard's own case)"),
    ("C  module imports a missing bench.* sibling", {"bench/__init__.py": "",
     "bench/board_budget.py": "import bench._a_sibling_that_does_not_exist\n"
                              "def main(argv=None):\n    return 0\n"}, 1,
     "PRESENT and raising -> FAIL CLOSED"),
    ("D  module imports a missing 'bench'-prefixed package", {"bench/__init__.py": "",
     "bench/board_budget.py": "import benchmark_package_that_is_not_installed\n"
                              "def main(argv=None):\n    return 0\n"}, 1,
     "PRESENT and raising -> FAIL CLOSED"),
    ("E  budget refuses", {"bench/__init__.py": "",
     "bench/board_budget.py": "def main(argv=None):\n    print('REFUSES')\n    return 1\n"}, 1,
     "the budget's own refusal is honoured"),
    ("F  budget allows", {"bench/__init__.py": "",
     "bench/board_budget.py": "def main(argv=None):\n    print('OK')\n    return 0\n"}, 0,
     "the budget's own permission is honoured"),
)


def run_case(text: str, files: dict) -> subprocess.CompletedProcess:
    with tempfile.TemporaryDirectory(prefix="cdsfl_bb_absent_") as td:
        root = pathlib.Path(td)
        for rel, body in files.items():
            p = root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(body, encoding="utf-8")
        script = root / "block.sh"
        script.write_text("#!/bin/sh\n" + text + "\nexit 0\n", encoding="utf-8")
        return subprocess.run(["sh", str(script)], cwd=str(root), capture_output=True,
                              text=True, timeout=60,
                              env={"PATH": "/usr/bin:/bin:/usr/local/bin:"
                                   + str(pathlib.Path(sys.executable).parent),
                                   "HOME": str(root)})


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--hook", type=pathlib.Path, default=REPO / "hooks" / "pre-commit")
    a = ap.parse_args(argv[1:])
    text = block(a.hook)
    bad = 0
    print(f"hook: {a.hook}")
    for name, files, want, why in CASES:
        r = run_case(text, files)
        skipped = "NOT APPLICABLE" in r.stderr
        ok = r.returncode == want
        bad += not ok
        print(f"  {'ok ' if ok else 'BAD'}  {name:52s} rc={r.returncode} want={want}"
              f"  skipped={skipped}  -- {why}")
    if bad:
        print(f"FALSIFIED: {bad} of {len(CASES)} cases break the block's own stated "
              f"contract -- a module that EXISTS and raises read as ABSENT.")
        return 1
    print(f"0 of {len(CASES)} cases break the contract.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
