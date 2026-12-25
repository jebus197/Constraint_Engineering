# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1243c129fc49d309074d0b7999d132d888a61c86e37036046d2e998e4955eaa3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION D(b), seat `fable` fork C, 2026-12-24.

`bench/tests/test_i31_slackless_cusum_2026-09-29.py::TestThePremisesStillHoldInTheLiveModule`
holds TODAY's bench/dm/_memory.py to 3 premises of a measurement of 2026-09-29: the threshold is
2.0, `save()` does not keep the accumulator, and `update_drift` has no slack term. The file's own
words call the missing slack "the whole finding: this is a random walk, not a CUSUM", so a seat
reviewing bench/dm/_memory.py in B20 may well repair exactly that. The repair check proposed for
B20 leaves this file out (rightly: it would refuse the repair). So the repair is accepted in the
run and these tests go red on the day it is merged.

The real target is NOT edited: each repair is made in a copy of its text, loaded as a module of
its own beside the real package, and the REAL test methods are called on it.

usage: python3 -B <this file> <project folder>
exit 1 and FALSIFIED if a repair turns a test red; exit 0 otherwise.
"""
import importlib.util
import pathlib
import sys
import tempfile

PROJECT = pathlib.Path(sys.argv[1]).resolve()
sys.path[:0] = [str(PROJECT), str(PROJECT / "bench"), str(PROJECT / "bench" / "tests")]
spec = importlib.util.spec_from_file_location(
    "i31_test", PROJECT / "bench/tests/test_i31_slackless_cusum_2026-09-29.py")
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
import bench.dm  # noqa: E402,F401 -- the real package, for the copy's relative imports

spec = importlib.util.spec_from_file_location("i31_slackless", T.SCRIPT)
script = importlib.util.module_from_spec(spec)
spec.loader.exec_module(script)

REAL = (PROJECT / "bench/dm/_memory.py").read_text(encoding="utf-8")
REPAIRS = {
    "no repair (the file as it is)": lambda s: s,
    "a slack term in update_drift": lambda s: s.replace(
        "ds.cusum_pos = max(0.0, ds.cusum_pos + residual)",
        "ds.cusum_pos = max(0.0, ds.cusum_pos + residual - 0.5)", 1),
    "save() keeps the accumulator": lambda s: s.replace(
        "    def save(self, path: str) -> None:\n",
        "    def save(self, path: str) -> None:\n"
        "        kept = {k: (v.cusum_pos, v.cusum_neg) for k, v in self._drift.items()}\n", 1),
    "a threshold of 3.0": lambda s: s.replace(
        "drift_threshold: float = 2.0,", "drift_threshold: float = 3.0,", 1),
}
TESTS = ["test_the_threshold_the_script_assumes_is_the_deployed_default",
         "test_save_still_does_not_persist_the_accumulator",
         "test_update_drift_still_has_no_slack_term"]

red = 0
with tempfile.TemporaryDirectory(prefix="qd_b2_") as tmp:
    for n, (name, repair) in enumerate(REPAIRS.items()):
        text = repair(REAL)
        assert (text == REAL) == (n == 0), f"the repair {name!r} changed nothing"
        path = pathlib.Path(tmp) / f"_memory_{n}.py"
        path.write_text(text, encoding="utf-8")
        spec = importlib.util.spec_from_file_location(f"bench.dm._memory_copy_{n}", path)
        mem = importlib.util.module_from_spec(spec)
        mem.__package__ = "bench.dm"
        sys.modules[spec.name] = mem
        spec.loader.exec_module(mem)
        outcome = []
        for t in TESTS:
            fn = getattr(T.TestThePremisesStillHoldInTheLiveModule(), t)
            try:
                fn(script, mem) if "threshold" in t else fn(mem)
                outcome.append("passes")
            except AssertionError:
                outcome.append("FAILS")
        print(f"{name:32s} threshold: {outcome[0]:6s} | save: {outcome[1]:6s} | slack: {outcome[2]}")
        if n == 0:
            assert outcome == ["passes"] * 3, outcome
        red += "FAILS" in outcome
if red:
    print(f"FALSIFIED: {red} of {len(REPAIRS) - 1} plausible repairs of the drift detector turn a test of "
          f"this file red once merged")
    raise SystemExit(1)
print("NOT FALSIFIED")
