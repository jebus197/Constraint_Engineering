# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 2b148964b1a3b87b214a271a7de400d6e5b70cc12b0c046332dba1a6a713a052
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B1: every stored answer (each once, by `registers.answers`) parsed by bench/runner_core.py as it
stands in this copy and by the same file with the cc2 heading rule taken out again. Prints every
answer whose findings (name, description, repair) differ, and the count. Complete list: no interval."""
import contextlib, io, json, os, pathlib, re, sys, types
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26"), str(ROOT / "bench"), str(ROOT)]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow")
from registers import answers  # noqa: E402
src = (ROOT / "bench/runner_core.py").read_text()
a = src.index("    # AND BEHIND A HEADING THAT NAMES IT")
b = src.index("    blocks = [response[a:b] for a, b in zip([0, *heads]")
without = src[:a] + src[b:]
def load(name, text):
    m = types.ModuleType(name); m.__file__ = str(ROOT / "bench/runner_core.py"); sys.modules[name] = m
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        exec(compile(text, m.__file__, "exec"), m.__dict__)
    return m
NOW, WITHOUT = load("with_heading_rule", src), load("without_heading_rule", without)
def read(m, seat, reply):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return [(f.finding_id, f.description, f.proposed_fix) for f in m.parse_findings(seat, 0, reply)]
n = differ = 0
for f in answers():
    d = json.loads(pathlib.Path(f).read_text(errors="replace"))
    reply, seat = d.get("response") or "", str(d.get("model_label") or "X")
    if not isinstance(reply, str):
        continue
    n += 1
    x, y = read(NOW, seat, reply), read(WITHOUT, seat, reply)
    if x != y:
        differ += 1
        print("DIFFERS:", f, [i for i, _, _ in x][:6], [i for i, _, _ in y][:6], flush=True)
print(f"stored answers: {n}; read differently: {differ}", flush=True)
