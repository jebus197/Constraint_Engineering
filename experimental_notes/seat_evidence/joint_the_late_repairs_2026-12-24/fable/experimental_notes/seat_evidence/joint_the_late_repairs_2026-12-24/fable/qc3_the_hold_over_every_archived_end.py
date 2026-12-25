# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: be345846ea5393e6c9d3a65c99163d47dbcb16d2ec2bd0d0e4888b44f02cc239
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION C, the HOLD: what the actuator would have written at the end of every archived run.

For every run folder in bench/logs that holds a completion_signal.json or a report: the watch's
verdict by the REAL read_outcome, the row by the REAL classify (exit 0, the process gone), and
what the run's own report says. Counts the ends where the row and the report disagree.
usage: python3 -B qc3_...py <REPO>
"""
import collections, importlib.util, json, pathlib, sys
REPO = pathlib.Path(sys.argv[1]).resolve()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


W = load(REPO / "scripts/cy_watchdog_2026-10-02.py", "watch")
A = load(REPO / "bench/tools/cy_actuator_2026-11-03.py", "act")
n, table, odd = collections.Counter(), collections.Counter(), []
seen = set()
for d in sorted((REPO / "bench/logs").iterdir()):
    if not d.is_dir() or d.is_symlink():
        continue
    sig = d / "completion_signal.json"
    reports = [p for p in sorted(d.glob("*_report.json")) if ".errata" not in p.name]
    if not sig.is_file() or not reports:
        continue
    try:
        rep = json.loads(reports[0].read_text(encoding="utf-8"))
        s = json.loads(sig.read_text(encoding="utf-8"))
    except ValueError:
        continue
    if not isinstance(rep, dict) or "rounds" not in rep:
        continue
    key = (rep.get("start_time"), rep.get("end_time"), rep.get("total_findings"))
    if key in seen:
        continue
    seen.add(key)
    verdict, detail = W.read_outcome(d / "console.log", d)
    row = A.classify(0, {"written_at": 1e9, "pid": 999999, "ended": True,
                         "verdict": verdict, "detail": detail})
    standin = any(str(m).endswith("-SIM") for m in (rep.get("models") or [])) or "sim" in d.name
    end = ("converged" if rep.get("converged_at") is not None else
           "halted" if rep.get("halted") else
           "not converged")
    table[("stand-in" if standin else "real"), end, verdict, row["decision"]] += 1
    if (end == "converged") != (row["decision"] == "DONE"):
        odd.append((d.name[:48], end, s.get("status"), str(s.get("reason"))[:60], row["decision"]))
for k, v in sorted(table.items()):
    print(f"{v:4d}  {k}")
print(f"\nends where the report's own verdict and the row disagree: {len(odd)}")
for o in odd[:12]:
    print("   ", o)
