# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 52fa23573d375453ebecb62f1f75686e5b1f9f24ed774510ea3223d958690809
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The supervisor's own wait (`settled_pulse` + `classify` through `main`), with a stand-in watch
that writes as the real one does: `ended` first, the verdict in a 2nd write. The clock is a
stand-in too, as in TestTheSupervisorWaitsForTheWatchAndPassesTheCodeOn.

usage: python3 -B qc1c_...py <actuator file>
Prints FALSIFIED iff a run the watch calls BAD is recorded DONE with "its watch agrees".
"""
import importlib.util, json, pathlib, sys, tempfile, time, types
spec = importlib.util.spec_from_file_location("_supervisor", sys.argv[1])
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
out = []
for name, second_write_after in (("the look falls between the 2 writes", 1), ("the look comes after both", 0)):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="qc1c_"))
    pulse = tmp / "cy_pulse.json"
    pulse.write_text(json.dumps({"ended": False, "pid": 999999}))
    clock, state = [0.0], {"first": None}

    def sleep(seconds):
        clock[0] += seconds
        if clock[0] >= 60 and state["first"] is None:
            state["first"] = clock[0]
            body = {"ended": True, "pid": 999999, "verdict": None, "detail": ""}
            if second_write_after == 0:
                body.update(verdict="BAD", detail="status='INCOMPLETE' reason='HALTED_IRREDUCIBLE_QUEUE_ALARM'")
            pulse.write_text(json.dumps(body))
        elif state["first"] is not None and clock[0] >= state["first"] + second_write_after:
            pulse.write_text(json.dumps({"ended": True, "pid": 999999, "verdict": "BAD",
                                         "detail": "status='INCOMPLETE' reason='HALTED_IRREDUCIBLE_QUEUE_ALARM'"}))
    S.time = types.SimpleNamespace(sleep=sleep, monotonic=lambda: clock[0], time=time.time,
                                   strftime=time.strftime)
    sys.argv = ["x", "--log-dir", str(tmp), "true"]
    code = S.main()
    row = json.loads((tmp / "actuator_decisions.jsonl").read_text().splitlines()[-1])
    out.append(row)
    print(f"{name:38s}: exit {code}, waited {clock[0]:.0f} s -> {row['decision']}: {row['reason'][:70]}")
bad = [r for r in out if r["decision"] == "DONE" and "agrees" in r["reason"]]
print("FALSIFIED: a halted run is recorded as DONE and agreed when the supervisor looks between "
      "the watch's 2 writes" if bad else "NOT FALSIFIED: the supervisor records HOLD both times")
