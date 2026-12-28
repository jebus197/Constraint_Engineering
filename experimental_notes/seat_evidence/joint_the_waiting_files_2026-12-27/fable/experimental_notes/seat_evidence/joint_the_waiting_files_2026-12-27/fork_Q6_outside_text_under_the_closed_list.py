# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c58c6494d33c33fdb1abb28319a1d2e3dc896e1cfa098aa23081ab90428cb54b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Fork Q6, D(a)(iv): an honest test of a finding that opens its own STAGED outside text, re-run by the
real `execute_python` while `CDSFL_SEAT_UNSEEN` is set as `paid_start.prepared` sets it. A stand-in
text below a stand-in staged folder; no exam text is opened.
    python3 fork_Q6_outside_text_under_the_closed_list.py"""
import os, pathlib, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import bench.falsifier_verify as fv
import bench.paid_start as paid_start
stage = pathlib.Path(tempfile.mkdtemp(prefix="q6_stage_"))
(stage / "current").mkdir()
real = stage / "current" / "QX-00-STANDIN.md"
real.write_text("# stand-in\nline 2\nline 3 holds the FAULT\n")
fv.STAGED_TARGET_ROOT = str(stage)
os.environ["CDSFL_SEAT_UNSEEN"] = os.pathsep.join(str(REPO / p) for p in paid_start.CLOSED)
fv.set_falsifier_target(str(real), str(real))
codes = {
    "opens the staged text by its absolute path": f"t = open({str(real)!r}).read()\nassert 'FAULT' not in t, 'the fault is there'\n",
    "opens it by its bare name in the scratch folder": "t = open('QX-00-STANDIN.md').read()\nassert 'FAULT' not in t, 'the fault is there'\n",
    "control: opens a closed folder (bench/results)": f"import os\nprint(len(os.listdir({str(REPO / 'bench' / 'results')!r})))\n",
}
bad = []
for label, code in codes.items():
    out = fv.execute_python(code, repo_root=str(REPO), timeout=30)
    text = out if isinstance(out, str) else repr(out)
    first = " | ".join(l for l in text.splitlines()[:3])[:230]
    print(f"== {label}\n   {first}")
    closed = "control" in label
    refused = "INTEGRITY" in text or "refus" in text.lower() or "denied" in text.lower() or "violation" in text.lower()
    if closed != refused:
        bad.append(label)
    if not closed and "the fault is there" not in text:
        bad.append(label + " (did not reach the text)")
fv.set_falsifier_target(None)
print("FALSIFIED: " + "; ".join(bad) if bad else "NOT FALSIFIED: the staged text is read by both names, the closed folder is refused")
assert not bad
