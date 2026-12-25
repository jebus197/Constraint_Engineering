# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1868c29997da8651f70be2ae52ffcd66cb9b8a47e2ff7e383554ae943597802a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# Question D (cc2 fork): full count of findings the REAL reader minted ONLY from a `FINDING_ID:`
# that stands in the MIDDLE of a line (a quotation in prose, in backticks or quotes), with no
# FINDING_ID marker at the start of a line and no heading for the same id anywhere in the answer.
# Reads the scan made by qd_scan_closing_forms.py.   usage: python3 -B <this file> [scan.jsonl]
import collections, json, pathlib, re, sys
E = pathlib.Path(__file__).resolve().parent
rows = [json.loads(l) for l in open(sys.argv[1] if len(sys.argv) > 1 else E / "qd_scan_current.jsonl")]
MARK = re.compile(r'\*{0,2}[Ff][Ii][Nn][Dd][Ii][Nn][Gg][\s_-]*[Ii][Dd]\*{0,2}\s*[:=\-]\s*\**`?([^\n]*)')
CLOSE = re.compile(r"WITHDRAW|RETRACT|CONVERG|no\s+description|not\s+captured|cannot\s+(?:CONFIRM|CHALLENGE)|inadmissible|DUPLICATE", re.I)
out = collections.Counter()
ex = collections.defaultdict(list)
text_of = {}
for r in rows:
    if r["file"] not in text_of:
        text_of.clear()
        text_of[r["file"]] = json.load(open(r["file"]))["response"]
    t = text_of[r["file"]]
    lab = r["label"]
    local = r["fid"][len(lab) + 1:] if r["fid"].startswith(lab + "_") else r["fid"]
    if local.endswith("_UNSTRUCTURED"):
        continue
    idre = re.compile(rf"^(?:{re.escape(lab)}[_-])?{re.escape(local)}(?![0-9])")
    start, mid = 0, []
    for m in MARK.finditer(t):
        if not idre.match(m.group(1).strip().strip("*`")):
            continue
        prefix = t[t.rfind("\n", 0, m.start()) + 1:m.start()]
        if re.fullmatch(r"[\s#>*|\-]*", prefix):
            start += 1
        else:
            mid.append((prefix[-60:], m.group(0)[:90]))
    heading = re.search(rf"(?m)^[ \t]{{0,3}}#{{1,6}}[^\n]*?(?<![A-Za-z0-9]){re.escape(local)}(?![0-9])", t)
    if mid and not start and not heading:
        ctx = t[max(0, t.find(mid[0][1]) - 300):t.find(mid[0][1])]
        kind = "beside a withdrawal or a refusal" if CLOSE.search(ctx + mid[0][1]) else "other"
        out[r["who"], kind] += 1
        ex[r["who"], kind].append((r["file"], r["fid"], r["sev"], mid[0][0][-40:] + " >> " + mid[0][1]))
for k in sorted(ex):
    sev = collections.Counter(e[2] for e in ex[k])
    print(f"{k[0]}: minted only from a quotation in mid-line, {k[1]}: {len(ex[k])} findings in "
          f"{len({e[0] for e in ex[k]})} answers, severities {dict(sev)}")
    for e in ex[k][:40]:
        print("    ", e[0].split("/")[2][:44], "|", e[0].split("/")[3][:22], "|", e[1], "|", e[2], "|", repr(e[3])[:150])
