# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: daebbbf6d86518167902bfcbe7c22ca25b4a2b627e82e8c1a8d58b549713a327
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat `fable`: every stored answer read by the reader in this copy; what is stored is written to a JSON file
(argument 1) so that 2 readers can be compared, and the forms attacked in question A are counted.
Nothing is written into the project but that file, which belongs in /tmp."""
import contextlib, io, json, os, pathlib, re, sys, time
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_closing_shadow")
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "experimental_notes/evidence/the_10_repairs_2026-12-26"))
from registers import answers  # noqa: E402
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
sys.dont_write_bytecode = True
if len(sys.argv) > 2:           # another reader: a file with the text of runner_core.py
    import types
    rc = types.ModuleType("other_reader")
    rc.__file__ = str(REPO / "bench/runner_core.py")
    sys.modules["other_reader"] = rc
    exec(compile(pathlib.Path(sys.argv[2]).read_text(), rc.__file__, "exec"), rc.__dict__)
else:
    import bench.runner_core as rc  # noqa: E402

out, slow = {}, []
t0 = time.time()
for path in answers():
    d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    reply, seat = d.get("response") or "", d.get("model_label") or "X"
    t = time.time()
    try:
        with contextlib.redirect_stderr(io.StringIO()) as err, contextlib.redirect_stdout(io.StringIO()):
            fs = rc.parse_findings(seat, 1, reply)
        log = err.getvalue()
    except Exception as exc:                # noqa: BLE001
        fs, log = [], f"ERROR {type(exc).__name__}: {exc}"
    secs = time.time() - t
    if secs > 1.0:
        slow.append((round(secs, 2), len(reply), path))
    out[path] = {"seat": seat, "secs": round(secs, 3), "log": log[-600:],
                 "findings": [[f.finding_id, f.severity, f.flaw_class, f.abstraction_index, f.description, f.proposed_fix,
                               getattr(f, "falsifier_code", "") or "", f.target_file] for f in fs]}
pathlib.Path(sys.argv[1]).write_text(json.dumps(out))
print(len(out), "answers,", sum(len(v["findings"]) for v in out.values()), "findings,", f"{time.time()-t0:.0f}s in all")
print("answers that took more than 1 second:", len(slow))
for row in sorted(slow, reverse=True)[:10]:
    print("  ", row)
