# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e6b27a5fce1566313817997507b328e06bc25f6e2cf0d8dc6ee431bdc190fad3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question C. The real chain (bench/arc_sequencer.sh) in the made-up project of bench/tests/test_arc_containment_gates_2026-09-08.py,
every program a stand-in. Each play: what the chain began (a line 'playedNN [--resume] textNN' is 1 start that would be paid) and what it said."""
import importlib.util, os, pathlib, sys, tempfile
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT), str(ROOT / "bench"), str(ROOT / "bench/tests")]
spec = importlib.util.spec_from_file_location("t", ROOT / "bench/tests/test_arc_containment_gates_2026-09-08.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
make = getattr(T.chain, "__wrapped__", None) or T.chain._get_wrapped_function()


def fresh():
    return make(pathlib.Path(tempfile.mkdtemp(prefix="fable_chain_")))


def show(name, r, *want):
    words = [w for w in ("CONVERGED", "PAUSED FOR A PERSON", "passed over", "STOPPED", "stopped by an alarm", "KEY-ACCESS EVIDENCE", "read by a person",
                         "has not come to its end", "THREE LEGS COMPLETE", "CDSFL_ARC_CARRY_ON=", "CDSFL_ARC_STANDS=") if w in r.said]
    print(f"{name}\n    code {r.code}; began {r.began}; searched {r.searched}\n    said: {words}")


R53, R50 = "played53_20260101T000000Z", "played50_20260101T000000Z"
# P1: CARRY_ON names a leg that has CONVERGED: is it begun (and paid) again?
c = fresh(); c({"played53": ["converged", "converged"], "played50": ["alarm", "converged"], "played51": ["converged"]})
show("P1 CARRY_ON names the converged leg 53 (and nothing for 50)", c(CDSFL_ARC_CARRY_ON=R53))
show("P1b STANDS names the converged leg 53", c(CDSFL_ARC_STANDS=R53))
# P2: STANDS names a leg that paused for a person
c = fresh(); first = c({"played53": ["paused", "converged"], "played50": ["converged"], "played51": ["converged"]})
show("P2 first start, 53 pauses", first)
show("P2 STANDS names the paused leg 53", c(CDSFL_ARC_STANDS=R53))
# P3: CARRY_ON names a leg with traces of a look at the key
c = fresh(); c({"played53": ["saw the keys", "converged"], "played50": ["converged"], "played51": ["converged"]})
show("P3 CARRY_ON names the leg 53 that holds traces of a look at the key", c(CDSFL_ARC_CARRY_ON=R53))
# P4: both variables name the same stopped leg
c = fresh(); c({"played53": ["alarm", "converged"], "played50": ["converged"], "played51": ["converged"]})
show("P4 both variables name the stopped leg 53", c(CDSFL_ARC_CARRY_ON=R53, CDSFL_ARC_STANDS=R53))
# P5: STANDS for 53 (stopped by an alarm), and traces in 50 afterwards; then both named
c = fresh(); c({"played53": ["alarm"], "played50": ["saw the keys"], "played51": ["converged"]})
show("P5 STANDS names the stopped 53; 50 then leaves traces", c(CDSFL_ARC_STANDS=R53))
show("P5b a start with no variable afterwards (is the stopped 53 still held?)", c())
show("P5c STANDS names both", c(CDSFL_ARC_STANDS=f"{R53} {R50}"))
# P6: a pause in 53 together with CARRY_ON for the wrong folder
c = fresh(); c({"played53": ["paused", "converged"], "played50": ["converged"], "played51": ["converged"]})
show("P6 53 paused; CARRY_ON names a folder of 50 that does not exist", c(CDSFL_ARC_CARRY_ON=R50))

# The folder of a leg whose plan holds 2 steps ends in 000001Z: the plays P1, P3, P4 and P2 above named a folder that does not exist
# (so they show a variable for the wrong folder). The same with the right name:
R53b = "played53_20260101T000001Z"
c = fresh(); c({"played53": ["converged", "converged"], "played50": ["alarm", "converged"], "played51": ["converged"]})
show("P1' CARRY_ON names the converged leg 53 by its right name", c(CDSFL_ARC_CARRY_ON=R53b))
c = fresh(); c({"played53": ["saw the keys", "converged"], "played50": ["converged"], "played51": ["converged"]})
show("P3' CARRY_ON names the leg 53 that holds traces, by its right name", c(CDSFL_ARC_CARRY_ON=R53b))
c = fresh(); c({"played53": ["alarm", "converged"], "played50": ["converged"], "played51": ["converged"]})
show("P4' both variables name the stopped leg 53 by its right name", c(CDSFL_ARC_CARRY_ON=R53b, CDSFL_ARC_STANDS=R53b))
c = fresh(); c({"played53": ["paused", "converged"], "played50": ["converged"], "played51": ["converged"]})
show("P2' STANDS names the paused leg 53 by its right name", c(CDSFL_ARC_STANDS=R53b))
c = fresh(); c({"played53": ["cut off", "converged"], "played50": ["converged"], "played51": ["converged"]})
show("P7 STANDS names a leg 53 that was cut off (not stopped by an alarm)", c(CDSFL_ARC_STANDS=R53b))
