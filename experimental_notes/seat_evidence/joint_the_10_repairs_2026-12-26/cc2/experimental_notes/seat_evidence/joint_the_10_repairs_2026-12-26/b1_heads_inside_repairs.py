# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: cba7fc794cd5f53ed922eaded1010ef85ff4a12f65c20dff7748f8eb21787e9b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B1: heads that the present rule (`_parse_findings_core`, head of line + `_name_given`) still takes
INSIDE a repair block, between a `<<<<` line and the next `>>>>` line, over every stored answer (each
once, by `registers.answers`). Each such head cuts the repair it stands in. Prints counts, the names
taken and up to 10 examples. Complete list of answers, so no interval."""
import contextlib, io, json, os, pathlib, re, sys, collections
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26"), str(ROOT / "bench"), str(ROOT)]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow")
from registers import answers  # noqa: E402
with contextlib.redirect_stdout(io.StringIO()):
    import runner_core as rc
PAT = r'\*{0,2}[Ff][Ii][Nn][Dd][Ii][Nn][Gg][\s_-]*[Ii][Dd]\*{0,2}\s*[:=\-]\s*'
HEAD = re.compile(rf'(?m)(?:^|[|｜]>)[^\w\n]*(?:\d+[^\w\n]+)?({PAT})(.*)')
SPAN = re.compile(r'(?ms)^<{4,}.*?^>{4,}')
c, names, ex = collections.Counter(), collections.Counter(), []
for f in answers():
    d = json.loads(pathlib.Path(f).read_text(errors="replace"))
    text, model = d.get("response") or "", str(d.get("model_label") or "X")
    c["answers"] += 1
    spans = [(m.start(), m.end()) for m in SPAN.finditer(text)]
    hit = False
    for m in HEAD.finditer(text):
        name = rc._name_given(m.group(2), model)
        if name and any(a < m.start(1) < b for a, b in spans):
            c["heads inside a repair block"] += 1
            names[name[:30]] += 1
            hit = True
            if len(ex) < 10:
                ex.append((pathlib.Path(f).parent.name[:40], m.group(0)[:80]))
    c["answers with such a head"] += hit
for k, v in c.items():
    print(f"{v:6d}  {k}")
print("names taken:", names.most_common(12))
for run, line in ex:
    print(f"  {run:<40} | {line!r}")
