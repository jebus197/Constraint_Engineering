# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 2377c681ac0744733cc901e863dd91db4f3a96a2e71ec9cb6e4c58609e513539
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question C: the real chain with stand-ins for reviewers, runs, keys and window (the fixture of test_arc_containment_gates_2026-09-08.py)."""
import importlib.util, json, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
spec = importlib.util.spec_from_file_location("arc", ROOT / "bench/tests/test_arc_containment_gates_2026-09-08.py")
arc = importlib.util.module_from_spec(spec); spec.loader.exec_module(arc)
make = getattr(arc.chain, "__wrapped__", None) or arc.chain.__pytest_wrapped__.obj
# a run that was stopped by an alarm and left traces of a look at a key as well
arc.A_RUN = arc.A_RUN.replace('if end == "saw the keys":', 'if end in ("saw the keys", "alarm and keys"):').replace(
    '{"alarm": "HALTED_IRREDUCIBLE_QUEUE_ALARM"}', '{"alarm": "HALTED_IRREDUCIBLE_QUEUE_ALARM", "alarm and keys": "HALTED_IRREDUCIBLE_QUEUE_ALARM"}')
assert "alarm and keys" in arc.A_RUN


def show(title, r):
    print(f"-- {title}: code {r.code}, began {r.began}, searched {r.searched}")
    print("     " + "\n     ".join(l[:230] for l in r.said.splitlines() if "pre-flight" not in l and "starts as process" not in l))


def play(title, plan, *starts):
    with tempfile.TemporaryDirectory(dir="/tmp") as t:
        chain = make(pathlib.Path(t).resolve())
        print(f"\n=== {title}")
        for i, more in enumerate(starts):
            show(f"start {i + 1} {more or ''}", chain(plan if i == 0 else None, **more))


R = "played{}_20260101T00000{}Z"
if __name__ == "__main__":
    play("stopped by an alarm, with traces too: is the person told of both before the leg is passed over?",
         {"played53": ["alarm and keys"], "played50": ["cut off"], "played51": []},
         {}, {"CDSFL_ARC_STANDS": R.format(53, 0)})
    play("the same, carried on", {"played53": ["alarm and keys", "converged"], "played50": ["cut off"], "played51": []},
         {}, {"CDSFL_ARC_CARRY_ON": R.format(53, 1)}, {"CDSFL_ARC_CARRY_ON": R.format(53, 1), "CDSFL_ARC_STANDS": R.format(53, 1)})
    play("carried on, and the same alarm again", {"played53": ["alarm", "alarm"], "played50": [], "played51": []},
         {}, {"CDSFL_ARC_CARRY_ON": R.format(53, 1)}, {})
    play("a converged leg named in both", {"played53": ["converged"], "played50": ["cut off"], "played51": []},
         {}, {"CDSFL_ARC_CARRY_ON": R.format(53, 0), "CDSFL_ARC_STANDS": R.format(53, 0)})
    play("a pause of a run that was carried on after an alarm", {"played53": ["alarm", "paused"], "played50": ["cut off"], "played51": []},
         {}, {"CDSFL_ARC_CARRY_ON": R.format(53, 1)})
    play("a whole path instead of a name", {"played53": ["alarm", "converged"], "played50": [], "played51": []},
         {}, {"CDSFL_ARC_CARRY_ON": "bench/logs/" + R.format(53, 1)})
