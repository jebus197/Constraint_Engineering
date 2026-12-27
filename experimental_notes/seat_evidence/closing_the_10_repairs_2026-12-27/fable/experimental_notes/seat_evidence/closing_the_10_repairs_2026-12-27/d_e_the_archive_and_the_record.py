# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ee3931174855d3029d38efb2f9e43dac04aaa15cfe35ccc167dfb150b44bfeb4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat `fable`, questions D and E. (D) over the register of every archived run (each once): the findings that ended CLOSED and
proven, how many of them have a trial with an outcome and no detail or an attempted trial without an answer (the reason
"no repair of it was tried" would be untrue for them), and how many have a control that says DISCRIMINATES beside a trial that
says the stored repair does NOT cure (no row for a person). (E) the replay's record: per class of fault the number of
admitted repairs, and the risk that RR's own compute_rk gives after that many credits at S_k = 1; and whether a kept
judgement ADMISSIBLE stands exactly where the trial says CURES."""
import collections, contextlib, io, json, os, pathlib, sys
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_closing_shadow")
REPO = pathlib.Path(__file__).resolve().parents[3]
EV = REPO / "experimental_notes/evidence/the_10_repairs_2026-12-26"
sys.path[:0] = [str(EV), str(REPO / "bench"), str(REPO)]
from registers import registers  # noqa: E402
with contextlib.redirect_stderr(io.StringIO()):
    import bench.reference_runner_v3 as R  # noqa: E402
n = collections.Counter()
for path, rep, entries in registers():
    for cid, e in entries.items():
        if e.get("status") == "CLOSED" and e.get("falsifier_verdict") == "CONFIRMED":
            t = e.get("fix_efficacy")
            n["closed and proven"] += 1
            n["a trial was attempted and no answer is kept"] += bool(t is None and e.get("fix_efficacy_attempted"))
            n["a trial with an outcome and no detail"] += bool(isinstance(t, dict) and t.get("outcome") and not t.get("detail"))
            n["control DISCRIMINATES, trial says the repair does NOT cure"] += bool(
                isinstance(t, dict) and t.get("outcome") == "FIX_DOES_NOT_CURE_ITS_OWN_FALSIFIER"
                and (e.get("discrimination") or {}).get("outcome") == "DISCRIMINATES")
print("D:", dict(n))
d = json.loads((EV / "the_run_again_record.json").read_text())
per = collections.defaultdict(list)
for cid, e in d["entries"].items():
    per[e["flaw_class"]].append(e)
for fc in sorted(per):
    adm = [e for e in per[fc] if (e.get("gate") or {}).get("tristate") == "ADMISSIBLE"]
    r = 0.5
    for _ in adm:
        r = R.compute_rk(R_old=r, q=0.5, sk=1.0, nu_b=0.05, nu_f=0.20)
    low = min(e["gate"]["R_new"] for e in adm)
    print(f"E: class {fc}: {len(per[fc])} findings, {len(adm)} admitted; compute_rk after {len(adm)} credits {r:.6f}; lowest R_new in the record {low:.6f}"
          + ("" if abs(r - low) < 1e-9 else "   FALSIFIED: they differ"))
odd = [c for c, e in d["entries"].items() if ((e.get("gate") or {}).get("tristate") == "ADMISSIBLE") != (e.get("trial") == "FIX_CURES_ITS_OWN_FALSIFIER")]
print("E: kept judgement ADMISSIBLE without a trial that says CURES, or the reverse:", odd or "none",
      "| rows for a person:", [(r["finding"], r["severity"]) for r in d["hil_flags"]])
