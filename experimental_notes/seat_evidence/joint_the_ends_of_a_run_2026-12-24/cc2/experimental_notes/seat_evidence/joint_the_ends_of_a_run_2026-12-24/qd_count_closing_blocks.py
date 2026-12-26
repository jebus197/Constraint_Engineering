# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: de61c22cb9e7730add7fa0dc64343585865cbd808dae772ab54c6ecd9aad5b9d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# Question D (cc2 fork): full count of findings the reader mints from a block in which the seat
# WITHDRAWS its claim or DECLARES that nothing new was found / that the review converged.
# Reads qd_scan_current.jsonl (made by qd_scan_closing_forms.py) and the archived answers.
# usage: python3 -B <this file> [scan.jsonl]      from the project folder
import collections, json, pathlib, re, sys
E = pathlib.Path(__file__).resolve().parent
rows = [json.loads(l) for l in open(sys.argv[1] if len(sys.argv) > 1 else E / "qd_scan_current.jsonl")]
# The id line: the line that opens the block of the finding (a FINDING_ID marker or a heading).
ID_LINE = r"(?:^|\n)[ \t]*(?:#{{1,6}}[ \t]*)?\**(?:FINDING_ID\**[ \t]*:?\**[ \t]*)?\**[ \t]*(?:{label}_)?{local}\b[^\n]*"
WITHDRAW = re.compile(r"WITHDRAW|RETRACT", re.I)
CLOSING = re.compile(r"NO\s+NEW\s+(?:MATERIAL\s+)?(?:DEFECT|DISCOVERY|FINDING)|CONVERGENCE\s+DECLARATION|"
                     r"\bDECLARE\s+CONVERGENCE|meta:\s*no\s+new|not\s+a\s+new\s+defect", re.I)
kinds = collections.Counter()
examples = collections.defaultdict(list)
cache = {}
for r in rows:
    path = r["file"]
    if path not in cache:
        cache.clear()
        cache[path] = json.load(open(path))["response"]
    text = cache[path]
    local = r["fid"][len(r["label"]) + 1:] if r["fid"].startswith(r["label"] + "_") else r["fid"]
    m = re.search(ID_LINE.format(label=re.escape(r["label"]), local=re.escape(local)), text)
    if not m:
        continue
    block = text[m.start():m.start() + 700]
    head = m.group(0)
    sev0 = re.search(r"SEVERITY\**[ \t]*:?\**[ \t]*0(?:\.0+)?\b(?![.\d])", block) is not None
    kind = None
    if WITHDRAW.search(head) or (sev0 and WITHDRAW.search(block[:300])):
        kind = "withdrawal"
    elif CLOSING.search(head) or CLOSING.search(block[:400]):
        kind = "no new finding / convergence declaration"
    if kind:
        kinds[r["who"], kind] += 1
        examples[r["who"], kind].append((path, r["fid"], r["sev"], head.strip()[:110]))
for k in sorted(examples):
    sevs = collections.Counter(e[2] for e in examples[k])
    print(f"{k[0]}: {k[1]}: {len(examples[k])} findings in {len({e[0] for e in examples[k]})} answers; severities {dict(sevs)}")
    for e in examples[k]:
        print("    ", e[0].split("/")[2][:48], "|", e[0].split("/")[3][:24], "|", e[1], "|", e[2], "|", e[3])
