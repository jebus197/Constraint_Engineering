# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f46ca428dfc9492ad179424717a100255b382dbedaebb1f3bc77a196e4342560
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, Q5. Is the sentence "an end without convergence is likely and is no fault by itself" true of
the file it stands in?  FALSIFIER: prints FALSIFIED and exits 1 for every waiting settings file whose
`_stop_rule_note` calls such an end "no fault" while the same file's own fail_condition calls it a failure
with a mechanical cause; and for the control with nothing planted, when the note does not say that its 23
runs are runs on texts with faults.   --repair rewrites that 1 sentence (nothing else) and checks itself.
Usage: fable_Q5_the_sentence.py <tree root> [--repair]"""
import glob, json, pathlib, sys
root = pathlib.Path(sys.argv[1])
files = sorted(glob.glob(str(root / "bench/exp5[0126]_configs/*.json"))) + [str(root / "bench/exp53_configs/53_control_zero_restart_2026-12-27.json")]
OLD = ", so an end without convergence is likely and is no fault by itself."
NEW = (", so an end without convergence is likely. fail_condition in _convergence_criteria still calls such an end a "
       "failure and assumes a mechanical cause, which this count does not support; which of the 2 holds is the "
       "founder's to rule.")
CONTROL = (" The 23 are runs on texts with faults: this control has nothing planted and predicts convergence by the "
           "vacuous path (_pre_registration), so an end without convergence here is the outcome it measures.")
if "--repair" in sys.argv:
    for f in files:
        p = pathlib.Path(f); text = p.read_text(encoding="utf-8"); before = json.loads(text)
        assert text.count(OLD) == 1, (f, text.count(OLD))
        new = NEW + (CONTROL if "53_control_zero_restart" in f else "")
        out = text.replace(OLD, new)
        after = json.loads(out)
        changed = [k for k in set(before) | set(after) if before.get(k) != after.get(k)]
        assert changed == ["_stop_rule_note"], (f, changed)
        p.write_text(out, encoding="utf-8")
    print("repaired:", len(files), "files; only _stop_rule_note changed in each")
bad = []
for f in files:
    c = json.loads(pathlib.Path(f).read_text(encoding="utf-8"))
    note, fail = c["_stop_rule_note"], c["_convergence_criteria"]["fail_condition"]
    name = pathlib.Path(f).name
    if "non-convergence" in fail and "MECHANICAL" in fail and "no fault by itself" in note:
        bad.append(f"{name}: the note says 'no fault by itself'; fail_condition of the same file says: ...{fail[fail.index('non-convergence'):][:70]}")
    if "53_control_zero_restart" in name and "nothing planted" not in note:
        bad.append(f"{name}: the note gives the count of 23 runs on texts with faults as what to expect of a text with nothing planted, whose own _pre_registration predicts: ...{c['_pre_registration'][c['_pre_registration'].index('PREDICTION'):][:95]}")
print(len(files), "waiting settings files read")
for b in bad:
    print("FALSIFIED:", b)
print("clean: each note agrees with its own file" if not bad else f"{len(bad)} sentence(s) not true of their own file")
sys.exit(1 if bad else 0)
