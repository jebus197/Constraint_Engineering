# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 7278be3215dc4d690313a11c33f1708370575ddbbda927f13548c4cc496334ec
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question C(b): archived texts on which the number check fell silent although the old reading
refuted them rightly: the 2 numbers it compared stand in the text as `a >= b` / `a <= b` written
out, and that written comparison is false. Reading `old` and `verdict` from the batch's own
producer (comparisons.py), `new` from bench/immune_agents.py. Prints each and FALSIFIED if any."""
import importlib.util, json, pathlib, re, sys, os, tempfile
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
spec = importlib.util.spec_from_file_location("cmp", ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26/comparisons.py")
cmp = importlib.util.module_from_spec(spec); spec.loader.exec_module(cmp)
from bench.immune_agents import _stated_comparison as new
seen, hits, silent = set(), [], 0
for f in sorted({f.resolve() for f in (ROOT / "bench/logs").glob("*/*_report.json")}):
    try:
        entries = json.loads(f.read_text(errors="replace"))["registry"]["entries"]
    except (ValueError, KeyError, TypeError):
        continue
    for cid, e in entries.items() if isinstance(entries, dict) else ():
        text = e.get("description") if isinstance(e, dict) else None
        if not isinstance(text, str) or text in seen:
            continue
        seen.add(text)
        was, now = cmp.verdict(cmp.old, text), cmp.verdict(new, text)
        if was == "nothing" or now != "nothing":
            continue
        silent += 1
        a, sign, b = cmp.old(text)
        written = re.search(rf"(?<![\w.]){re.escape(str(a)).replace('0', '0?')}\d*\s*{re.escape(sign)}\s*0?{re.escape(str(b))}", text) \
            or re.search(rf"\b\S*\s*{re.escape(sign)}\s*\S*", text) and \
               any(re.search(rf"{x}\s*{re.escape(sign)}\s*{y}", text)
                   for x in re.findall(cmp._NUMBER, text) for y in re.findall(cmp._NUMBER, text)
                   if float(x) == a and float(y) == b)
        if written and was == "does not hold":
            hits.append((f.parent.name[:40], cid, text))
print(f"texts on which the check fell silent: {silent}; of them written out as the compared pair "
      f"and false, i.e. rightly refuted before: {len(hits)}")
for run, cid, text in hits[:4]:
    m = re.search(r".{0,70}(>=|<=).{0,40}", text, re.S)
    print(f"  {run} {cid}: ...{' '.join(m.group(0).split()) if m else text[:110]}...")
if hits:
    print("FALSIFIED: the number check is now silent on a comparison that it rightly refuted")
