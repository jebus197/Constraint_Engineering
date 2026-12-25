# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 94b58db24a7c3ae420957324022fed38abe78f10b34212ee7766cd68f856bad4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A(a): a run HALTED by the irreducible-queue alarm, cut off in its close, carried on.

usage: python3 -B qa1_a_halted_run_cut_off_in_its_close.py REPO WORKDIR HALT_AT

It plays the project's own rehearsal (`PLAYS` in
bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py, lifted unchanged by `ast`) with
2 additions, both stated:
  * the REAL `build_irreducible_queue_alarm` is asked with `max_irreducible_queue=-1` from
    round HALT_AT on, so the alarm fires from that round in every leg, as it would on a live
    registry whose queue stays over its bound (a carry-on does not clear it);
  * HOW == "haltcut" ends the process in the residual-clearing sweep, the close's panel
    dispatch, exactly as the rehearsal's own "close" leg does for a converged run.
Leg A plays straight through. Leg B is cut off in its close and carried on. FALSIFIED is printed
when the carried-on report differs from the uninterrupted one in a field a reader uses.
"""
import ast
import json
import os
import pathlib
import subprocess
import sys

REPO, WORK, HALT_AT = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]), sys.argv[3]
TEST = REPO / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py"
plays = next(n.value.value for n in ast.parse(TEST.read_text()).body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "PLAYS")
ADD = '''
import dataclasses as _dc
_real_alarm = R.build_irreducible_queue_alarm
def _alarm(registry, cfg, round_idx):
    if round_idx >= int(os.environ["HALT_AT"]):
        return _real_alarm(registry, _dc.replace(cfg, max_irreducible_queue=-1), round_idx)
    return None
R.build_irreducible_queue_alarm = _alarm
if HOW == "haltcut":
    R._post_convergence_sweep = lambda *a, **k: os._exit(137)
'''
anchor = 'core = REPO / "bench/directives/universal/cdsfl_core_formal.md"'
assert plays.count(anchor) == 1
plays = plays.replace(anchor, ADD + anchor)
old = 'resume=HOW not in ("through", "agree", "cut0", "close")'
assert plays.count(old) == 1
plays = plays.replace(old, 'resume=HOW not in ("through", "agree", "cut0", "close", "haltcut")')
WORK.mkdir(parents=True, exist_ok=True)
driver = WORK / "driver.py"
driver.write_text(plays)


def play(name, how):
    r = subprocess.run([sys.executable, "-B", str(driver), str(REPO), str(WORK / name), how],
                       capture_output=True, text=True, timeout=600,
                       env={**os.environ, "HALT_AT": HALT_AT})
    print(f"  leg {name}/{how}: exit {r.returncode}")
    return r


a = play("whole", "through")
b1 = play("carried", "haltcut")
b2 = play("carried", "on")
if a.returncode != 0 or b2.returncode != 0:
    print((a.stdout + a.stderr)[-1500:], (b2.stdout + b2.stderr)[-1500:])


def report(name):
    return json.loads((WORK / name / "played_report.json").read_text())


def signal(name):
    p = WORK / name / "completion_signal.json"
    return json.loads(p.read_text()) if p.exists() else {}


A, B = report("whole"), report("carried")
for k in ("halted", "halted_at_round", "convergence_reason", "total_rounds", "carried_on_at"):
    print(f"  {k:20s} uninterrupted={A.get(k)!r:45.45s} carried_on={B.get(k)!r:.45s}")
print(f"  {'rounds in report':20s} uninterrupted={len(A['rounds'])!r:45.45s} "
      f"carried_on={len(B['rounds'])!r}")
print(f"  {'alarm in report':20s} uninterrupted={'irreducible_queue_alarm' in A!r:45.45s} "
      f"carried_on={'irreducible_queue_alarm' in B!r}")
sa, sb = signal("whole"), signal("carried")
print(f"  {'signal status':20s} uninterrupted={sa.get('status')!r:45.45s} "
      f"carried_on={sb.get('status')!r}")
print(f"  {'signal stop_reason':20s} uninterrupted={str(sa.get('stop_reason'))[:40]!r:45.45s} "
      f"carried_on={str(sb.get('stop_reason'))[:40]!r}")
words = {p.name for p in (WORK / "whole_words").iterdir()}
words_b = {p.name for p in (WORK / "carried_words").iterdir()}
print(f"  seat prompts sent: uninterrupted={len(words)} carried_on={len(words_b)}; "
      f"only in the carried-on run: {sorted(words_b - words)}")
bad = [k for k in ("halted", "halted_at_round", "convergence_reason") if A.get(k) != B.get(k)]
bad += ["rounds"] if len(A["rounds"]) != len(B["rounds"]) else []
print("FALSIFIED: the carried-on run differs in " + ", ".join(bad) if bad
      else "NOT FALSIFIED: the halt survives a cut in the close")
