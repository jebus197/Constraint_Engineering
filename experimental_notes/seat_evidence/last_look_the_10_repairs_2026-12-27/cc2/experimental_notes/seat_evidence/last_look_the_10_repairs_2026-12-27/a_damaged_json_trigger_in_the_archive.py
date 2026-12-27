# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c6294dfeae1a13e667d2833e35ae06b7a5a88ce77a6a8386b1f4079a23692070
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A: what the widened trigger of step 4c (JSON that Python cannot read) reads in the archive.

Until this batch it fired only where "severity" stood on the line after "finding_id"; now on
`"finding_id": ... , "severity":` anywhere, Python code too. Every stored answer on which the 2
triggers differ is read by the reader I had and the present one; prints each answer and the
named findings the present reader files that the 1 I had did not, with their words.
    python3 <this file>
"""
import contextlib, io, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from readers import HAD, NOW, ROOT  # noqa: E402
sys.path.insert(0, str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26"))
from registers import answers  # noqa: E402

OLD = re.compile(r'(?i)"finding_id"\s*:.*\n\s*"severity"\s*:')
NEW = re.compile(r'(?i)"finding_id"\s*:[^{}]*,\s*"severity"\s*:')
n = gained = 0
for path in answers():
    d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    text = d.get("response") or ""
    if not NEW.search(text) or OLD.search(text):
        continue
    n += 1
    out = {}
    for name, reader in (("had", HAD), ("now", NOW)):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            out[name] = {f.finding_id: f for f in reader.parse_findings(d.get("model_label") or "S", 0, text)}
    new = [f for k, f in out["now"].items() if k not in out["had"] and not k.endswith("UNSTRUCTURED")]
    gained += len(new)
    print(f"{path.split('/logs/')[-1][:66]}  had {sorted(out['had'])[:4]}  now {sorted(out['now'])[:4]}")
    for f in new[:3]:
        print(f"      + {f.finding_id} sev {f.severity}: {f.description[:70]!r}")
print(n, "stored answers on which only the new trigger fires;", gained, "named findings gained")
