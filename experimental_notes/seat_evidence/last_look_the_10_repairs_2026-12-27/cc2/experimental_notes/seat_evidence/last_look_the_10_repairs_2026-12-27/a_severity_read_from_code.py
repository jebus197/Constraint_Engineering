# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ed564d0d22eb07809a05928925bc6b306194abf9e356607417347d70fae64180
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A: does the new severity rule read a severity out of CODE in the stored answers?

`severity = max(0.0, min(1.0, s))` stands in 18 stored answers (see
a_severity_behind_a_word_in_the_archive.py). The new pattern allows a word and `(` between the
label and the number, so `max(0.0` gives 0.0 and `min(1.0` gives 1.0. Every stored answer that
holds such a form is read by the reader I had and by the present one; every finding whose
severity differs is printed. FALSIFIED where the present reader takes its number from code.
    python3 <this file>
"""
import contextlib, io, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from readers import HAD, NOW, ROOT  # noqa: E402
sys.path.insert(0, str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26"))
from registers import answers  # noqa: E402

FORM = re.compile(r'(?i)severity\*{0,2}\s*[:=\-][\s*`]*[A-Za-z]+\s*\(\d')
n = differ = 0
for path in answers():
    d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    text = d.get("response") or ""
    if not FORM.search(text):
        continue
    n += 1
    out = {}
    for name, reader in (("had", HAD), ("now", NOW)):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            out[name] = {f.finding_id: f.severity for f in reader.parse_findings(d.get("model_label") or "S", 0, text)}
    for fid in sorted(set(out["had"]) | set(out["now"])):
        a, b = out["had"].get(fid), out["now"].get(fid)
        if a != b:
            differ += 1
            print(f"{path.split('/logs/')[-1][:70]}  {fid}: had {a}  now {b}")
print(n, "stored answers hold the form;", differ, "findings with another severity")
if differ:
    print("FALSIFIED: the present reader files another severity for a stored finding")
