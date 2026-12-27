# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9f2e8be6954fbe73cdce49a700bfdfa144703644ef63cd5e981592a2c8a842cf
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Every stored answer (each once, registers.py) read by the dispatched reader and by the reader with
this seat's repairs in; prints how many are read differently and the first few. Run from the root."""
import contextlib, io, json, os, pathlib, sys, types
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/opus_shadow")
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26"), str(ROOT / "bench"), str(ROOT)]
from registers import answers  # noqa: E402
import bench.runner_core as NOW  # noqa: E402
OLD = types.ModuleType("dispatched_reader")
OLD.__file__ = str(ROOT / "bench/runner_core.py")
sys.modules["dispatched_reader"] = OLD
exec(compile(pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/opus_orig/runner_core.py").read_text(),
             OLD.__file__, "exec"), OLD.__dict__)


def read(reader, seat, reply):
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        return [(f.finding_id, f.severity, f.flaw_class, f.description, f.proposed_fix, f.falsifier_code)
                for f in reader.parse_findings(seat, 0, reply)]


n = differ = 0
shown = []
for path in answers():
    try:
        d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    except ValueError:
        continue
    reply, seat = d.get("response") or "", d.get("model_label") or "X"
    if not isinstance(reply, str) or not reply:
        continue
    n += 1
    a, b = read(OLD, seat, reply), read(NOW, seat, reply)
    if a != b:
        differ += 1
        if len(shown) < 6:
            shown.append((path.split("bench/logs/")[-1][:80], [x[0] for x in a], [x[0] for x in b]))
print(f"stored answers read: {n}; read differently: {differ}")
for s in shown:
    print("  ", s)
