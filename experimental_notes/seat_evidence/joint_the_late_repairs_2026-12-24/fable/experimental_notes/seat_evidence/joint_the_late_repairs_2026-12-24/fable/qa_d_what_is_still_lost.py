# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 026c8a75d364434e47b91b9002019dd6d8aab7880dceaa3d86f05bc396117f36
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A(d): over the stand-in answers, every line that looks like the declaration of a finding
(a `#` heading with an F-number, a FINDING_ID label or envelope, a DESCRIPTION envelope, a bold or
"Finding N" opener) whose finding number the NEW reader does not return for that answer.
Clustered by form; 2 examples per form. Reading the clusters is the judgement; this only finds them."""
import collections, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]
E = pathlib.Path(__file__).resolve().parent
b = json.loads((E / (sys.argv[1] if len(sys.argv) > 1 else "qa_archive_new.json")).read_text())
FORMS = [
    ("envelope FINDING_ID/DESCRIPTION", re.compile(r"<<<CDSFL_FIELD\s+field=(?:FINDING_ID|DESCRIPTION)\s+id=([^>\s]+)>>>")),
    ("label FINDING_ID", re.compile(r"(?i)^[\s>*#\-]*finding[\s_-]*id\**\s*[:=\-]\s*\**`?([^\s`*(]+)")),
    ("heading with an F-number", re.compile(r"^\s{0,3}#{1,6}\s.*?((?:[A-Za-z0-9]+(?:-SIM)?[_:\-])?F-?\d{1,4})\b")),
    ("bold opener **F003**", re.compile(r"^\s*\*\*((?:[A-Za-z0-9]+(?:-SIM)?[_:\-])?F-?\d{2,4})\b")),
    ("'Finding N' opener", re.compile(r"(?i)^\s*(?:#{1,6}\s*|\*\*)?(?:new\s+)?finding\s+#?(\d{1,3})\b\s*[:—–.\-]")),
]
num = lambda s: (re.search(r"(\d{1,4})$", s) or [None, None])[1]
res = collections.defaultdict(list)
answers = runs = 0
lost_answers = collections.defaultdict(set); lost_runs = collections.defaultdict(set)
for f, (seat, _ph, got, _said) in sorted(b.items()):
    if not seat.endswith("-SIM"):
        continue
    answers += 1
    have = {int(num(x[0])) for x in got if num(x[0])}
    resp = json.loads((ROOT / "bench" / "logs" / f).read_text())["response"]
    fenced = False
    for line in resp.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        if fenced:
            continue
        for form, rx in FORMS:
            m = rx.search(line)
            if not m:
                continue
            tok = m.group(1)
            n = num(tok)
            if n is None or int(n) in have:
                break
            other = re.match(r"(?i)([A-Za-z0-9]+)(-SIM)?[_:\-]", tok)
            own = seat[:-4].lower()
            whose = ("own name" if other and other.group(1).lower() == own else
                     "ANOTHER seat's name" if other and other.group(1).lower() in
                     ("cc2", "codex", "gemini", "deepseek", "chatgpt", "fable") else "bare")
            key = f"{form} | {whose}"
            res[key].append((f, line.strip()[:150], [x[0][len(seat) + 1:] for x in got]))
            lost_answers[key].add(f); lost_runs[key].add(f.split("/")[0])
            break
print(f"{answers} stand-in answers")
for key, rows in sorted(res.items(), key=lambda kv: -len(kv[1])):
    print(f"\n== {key}: {len(rows)} line(s) in {len(lost_answers[key])} answer(s), {len(lost_runs[key])} run(s)")
    seen = set()
    for f, line, got in rows:
        k = re.sub(r"\d+", "N", line)[:40]
        if k in seen:
            continue
        seen.add(k)
        if len(seen) > int(sys.argv[2] if len(sys.argv) > 2 else 6):
            break
        print(f"   {f.split('/')[0][:30]}/{f.split('/')[1][:18]} | {line} | reader gave {got[:6]}")
