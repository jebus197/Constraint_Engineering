# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1d40cbf8b6c269db9b138f75e148ac11af2c4e0320393f39158538f806e1974f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION C (b): what happens when the count at the moment of the end itself fails?

The thread `_count_at_the_end` calls `seen()` once, when the run has ended. `seen()` reads 3 files.
Here the read of the HIL's words fails ONCE, in that thread only (as a file that is being written,
or a machine out of file handles, would make it), and works for the loop ever after.

    python3 C_the_count_fails.py [path of a cy_actuator to test]

Prints FALSIFIED when `conduct` dies of it, `held` when the run's end is still handled.
"""
import sys
import tempfile
import threading
import traceback

import harness

A, sim, T = harness.load(sys.argv[1] if len(sys.argv) > 1 else None)


class Once(T._Scripted):
    """The scripted orchestrator; its `rows` fails once, when asked from another thread."""
    def __init__(self, *a):
        super().__init__(*a)
        real, self.failed = self.rows, 0

        def rows(folder, name):
            if name == "hil" and threading.current_thread() is not threading.main_thread() \
                    and not self.failed:
                self.failed += 1
                raise OSError(24, "Too many open files")
            return real(folder, name)
        self.rows = rows


with tempfile.TemporaryDirectory() as tmp:
    orch = Once(sim, ("GO ON",), {})
    try:
        code, calls, told, rows, here = harness.play(
            A, sim, T, tmp, [[("turn", 1), ("exit", 0)]], orch=orch)
    except Exception:                                               # noqa: BLE001
        last = traceback.format_exc().strip().splitlines()
        print(f"the count failed {orch.failed} time(s); turns the orchestrator had: {len(orch.told)}")
        print("conduct died:", last[-1], "|", last[-2].strip())
        print("FALSIFIED: the run had ended with exit code 0, and the orchestrator was never told")
        raise SystemExit(1)
    print(f"the count failed {orch.failed} time(s); exit code {code}; legs {len(calls)}; told: "
          f"{[t[:40] for t in told]}")
    assert orch.failed == 1 and code == 0 and told[-1].startswith("The run has ended with exit code 0")
    print("held: the end was told to the orchestrator although the count had failed")
