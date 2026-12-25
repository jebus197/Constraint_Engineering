# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 32923c95b50d19ce36593d07ad840ac10b822b3e437f19610b5c46f0e134ad82
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION E(d) and E(c). Seat `fable`, 2026-12-24. Starts no pytest and no run.

bench/tests/test_b20s_status_instrument_measures_2026-11-04.py::test_the_never_run_finding_is_unchanged
    assert "experiment_run" in real_output;  assert "NEVER RUN" in real_output
where `real_output` is what scripts/has_the_bound_orchestrator_been_built_or_run_2026-11-02.py
prints on the real project. That program calls the run "never run" for as long as no folder
under bench/logs has a name holding `orchestrat`, `bound_orch` or `b20_`.
scripts/launch_the_orchestrator_run_v2_2026-11-24.sh:91 makes `bench/logs/orchestrator_sim_<STAMP>`.

The program's own `main()` is run by the test file's own `_run`, on the test file's own planted
tree (`_planted`), twice: with bench/logs empty, and with 1 EMPTY folder of the name the
launcher gives. The test function is then CALLED on what each printed.
"""
from __future__ import annotations

import pathlib
import sys
import tempfile

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qd_harness as H                                                    # noqa: E402


def main() -> int:
    test = H.test_module("test_b20s_status_instrument_measures_2026-11-04.py")
    real_logs = H.REPO / "bench" / "logs"
    now = [d.name for d in real_logs.iterdir() if d.is_dir()
           and __import__("re").search(r"orchestrat|bound[_-]orch|b20[_-]", d.name, __import__("re").I)]
    print(f"on the real project today: {len(now)} folder(s) of such a name under bench/logs")
    red = 0
    for label, folder in (("bench/logs empty", None),
                          ("after a launch", "orchestrator_sim_20261224T190000Z")):
        sand = test._planted(pathlib.Path(tempfile.mkdtemp(prefix="qe2_")))
        if folder:
            (sand / "bench" / "logs" / folder).mkdir()
        mp = pytest.MonkeyPatch()
        m = test._load()
        mp.setattr(m, "REPO", sand)
        out = test._run(m)
        mp.undo()
        line = next(l for l in out.splitlines() if l.strip().startswith("experiment_run"))
        try:
            test.test_the_never_run_finding_is_unchanged(out)
            verdict = "PASSES"
        except AssertionError:
            verdict = "FAILS"
            red += 1
        print(f"{label:18}: the program says `{line.strip()}` -> the test {verdict}")
    if red:
        print("FALSIFIED: 1 empty folder of the launcher's own name turns the test red, "
              "and the code has no fault")
    return 1 if red else 0


if __name__ == "__main__":
    sys.exit(main())
