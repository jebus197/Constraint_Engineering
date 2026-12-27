# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 396528a368005b0b507ebe0d67ed1dae44aaa96f47e52ddf468d7a7b58857127
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""H(d): archived findings that stand CONFIRMED (or CLOSED on it) on a test that can only say yes,
by the real `cannot_say_no`. Registers from experimental_notes/evidence/the_10_repairs_2026-12-26/
registers.py (each run once). Writes the per-run list to stdout as JSON (--json) or a summary."""
import importlib.util, json, pathlib, sys, collections
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from falsifier_verify import cannot_say_no
spec = importlib.util.spec_from_file_location("regs", ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26/registers.py")
regs = importlib.util.module_from_spec(spec); spec.loader.exec_module(regs)
out = collections.defaultdict(list)
for path, report, entries in regs.registers():
    for cid, e in (entries.items() if isinstance(entries, dict) else []):
        if not isinstance(e, dict) or e.get("falsifier_verdict") != "CONFIRMED":
            continue
        why = cannot_say_no(e.get("falsifier_code") or "")
        if why:
            out[path.parent.name].append({"finding": cid, "status": e.get("status"),
                                          "it_says": " ".join((e.get("description") or "").split())[:160]})
n = sum(map(len, out.values()))
if "--json" in sys.argv:
    print(json.dumps(dict(sorted(out.items())), ensure_ascii=False))
else:
    print(f"{n} findings in {len(out)} runs stand on a CONFIRMED test that can only say yes; "
          f"by status: {dict(collections.Counter(x['status'] for v in out.values() for x in v))}")
