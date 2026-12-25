# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9a47f0e1d01769b4f3f60f73a8144a8dbcd520cc0f41eea6e60f4633c222af1e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A: show a finding name in its archived answer, and what each reader made of it.

usage: qa_show_a_name_in_its_answer.py <first> <last>      indexes into qa_sample_25_of_145.json
       qa_show_a_name_in_its_answer.py --item '<file>::<name>' [context lines]
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]
E = pathlib.Path(__file__).resolve().parent
a = json.loads((E / "qa_archive_old.json").read_text())
b = json.loads((E / "qa_archive_new.json").read_text())

def show(item, ctx=2, most=4):
    f, name = item.split("::")
    resp = json.loads((ROOT / "bench" / "logs" / f).read_text())["response"]
    seat = a[f][0]
    num = re.search(r"F\d{2,4}$", name)
    tok = num.group(0) if num else name
    lines = resp.splitlines()
    hits = [i for i, l in enumerate(lines) if re.search(rf"(?<![A-Za-z0-9]){tok}(?![0-9])", l)]
    print("=" * 110)
    print(f"{item}\n  seat {seat}; {len(resp)} chars; old reader {[x[0].split('_', 1)[-1] for x in a[f][2]]}")
    print(f"  new reader {[x[0].split('_', 1)[-1] for x in b[f][2]]}")
    print(f"  said: {b[f][3]}")
    got = [x for x in b[f][2] if x[0] == name]
    for x in got:
        print(f"  NEW READS: sev={x[2]} class={x[1]} desc={x[3][:230]!r}")
    print(f"  {len(hits)} line(s) hold {tok}: {hits[:12]}")
    last = -10
    for i in hits[:most]:
        for k in range(max(i - ctx, last + 1), min(i + ctx + 4, len(lines))):
            print(f"   {k:4d}| {lines[k][:170]}")
            last = k
        print("       ...")

if sys.argv[1] == "--item":
    show(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 2, 8)
else:
    S = json.loads((E / "qa_sample_25_of_145.json").read_text())
    for item in S[int(sys.argv[1]):int(sys.argv[2])]:
        show(item)
