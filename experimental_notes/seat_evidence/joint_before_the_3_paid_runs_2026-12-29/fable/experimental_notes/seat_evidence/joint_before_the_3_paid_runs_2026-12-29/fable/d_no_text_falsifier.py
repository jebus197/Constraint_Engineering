# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_before_the_3_paid_runs_2026-12-29', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ae47ece6477e70a4b25c8e35eb34578ae0eb53c3fda9584f91bcb7001303ba88
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""FALSIFIER: an answer that says in the passive that the text could not be opened must not count as a reviewer with nothing to file.
Imports the real orchestrator. `--dispatched PATH` puts the dispatched _NO_TEXT in its place. Then every stored answer: which change."""
import json, os, pathlib, re, sys
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_joint_shadow")
ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "bench"), str(ROOT), str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26")]
import experiment_11_orchestrator as O
from registers import answers
now = O._NO_TEXT
if "--dispatched" in sys.argv:
    text = pathlib.Path(sys.argv[sys.argv.index("--dispatched") + 1]).read_text()
    ns = {"_re": re}
    exec(text[text.index('_THE_TEXT = r"'):text.index("#: A sentence that names a claim or a finding")], ns)
    O._NO_TEXT = ns["_NO_TEXT"]
said = ["No findings: the file could not be opened (permission denied), so nothing was reviewed in this round.",
        "No findings to report. The document could not be read from the folder that I was given for this review.",
        "I have no findings, since nothing could be reviewed: the folder was empty."]
quiet = ["No defects found.", "I found no errors in the text. All 28 claims check out against my recomputation.",
         "No findings. I could read the whole file and every claim reproduces."]
wrong = [s for s in said if O.found_nothing(s, whole=True)] + [s for s in quiet if not O.found_nothing(s, whole=True)]
print("read wrongly:", len(wrong), "of", len(said) + len(quiet), wrong)
if "--archive" in sys.argv:
    before_re, moved, n, q = O._NO_TEXT, [], 0, 0
    for path in answers():
        r = json.loads(pathlib.Path(path).read_text(errors="replace")).get("response") or ""
        O._NO_TEXT = now; a = O.found_nothing(r, whole=True)
        ns = {"_re": re}; t = pathlib.Path("/tmp/fable_joint_shadow/before/experiment_11_orchestrator.py").read_text()
        exec(t[t.index('_THE_TEXT = r"'):t.index("#: A sentence that names a claim or a finding")], ns)
        O._NO_TEXT = ns["_NO_TEXT"]; b = O.found_nothing(r, whole=True)
        n += 1; q += b
        if a != b:
            moved.append((pathlib.Path(path).parent.name[:40], pathlib.Path(path).name, now.search(r).group(0) if now.search(r) else None, len(r)))
    print(f"stored answers: {n}; quiet as a whole by the dispatched rule: {q}; read otherwise by the repaired rule: {len(moved)}")
    for m in moved[:12]:
        print("   ", m)
assert not wrong, "FALSIFIED"
