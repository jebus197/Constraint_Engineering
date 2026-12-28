# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: c72a5d2507a4360c77a42b54abe9362c90361440d7e51decdff664ec1b9403e4
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Q1, fork Q1 of seat `fable`. Counted over every archived runner_state.json (a complete list):
in the last 3 judged rounds of a run, what arrived that the close's READ line could not name?
  (a) EXTEND verdicts given in those rounds on a critical entry that stands (status not MERGED/DUPLICATE/
      UNCONFIRMED/REFUTED) -- a new consequence recorded on an old entry, no new entry;
  (b) critical entries FILED in those rounds whose status is MERGED or DUPLICATE.
Pure JSON, no runner import, no exam text, no key.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[3]
NON_NOVEL = {"MERGED", "DUPLICATE", "UNCONFIRMED", "REFUTED"}
W, THR = 3, 0.7
runs = ext_runs = folded_runs = 0
ext_total = folded_total = 0
ext_new_place_words = 0
rows = []
for f in sorted((ROOT / "bench/logs").glob("*/runner_state.json")):
    try:
        d = json.loads(f.read_text())
    except Exception:
        continue
    reg = d.get("registry_before_the_close") or d.get("registry") or {}
    entries = reg.get("entries") or {}
    if not isinstance(entries, dict) or not entries:
        continue
    last = d.get("completed_round")
    if last is None:
        last = len(d.get("novel_critical_history") or []) - 1
    if last is None or last < W:
        continue
    runs += 1
    window = range(last - W + 1, last + 1)
    ext = []
    for cid, e in entries.items():
        if (e.get("severity") or 0) < THR or e.get("status") in NON_NOVEL:
            continue
        for v in e.get("verdicts") or []:
            if v.get("verdict") == "EXTEND" and v.get("round") in window and (v.get("evidence") or "").strip():
                ext.append((cid, v.get("round"), v.get("model")))
    folded = [cid for cid, e in entries.items() if e.get("open_since_round") in window
              and (e.get("severity") or 0) >= THR and e.get("status") in ("MERGED", "DUPLICATE")]
    ext_total += len(ext)
    folded_total += len(folded)
    ext_runs += bool(ext)
    folded_runs += bool(folded)
    if ext or folded:
        rows.append((f.parent.name, last, len(ext), sorted({c for c, _, _ in ext})[:6], folded[:6]))
for r in rows:
    print(f"  {r[0]}: last judged round {r[1]}; EXTEND on standing criticals in the last {W} rounds: {r[2]} "
          f"(parents {r[3]}); critical entries filed there and MERGED/DUPLICATE: {r[4]}")
print(f"archived states with at least {W + 1} judged rounds: {runs} (complete list)")
print(f"(a) states with an EXTEND on a standing critical in the last {W} rounds: {ext_runs} of {runs}; such verdicts: {ext_total}")
print(f"(b) states with a critical filed in the last {W} rounds and MERGED/DUPLICATE: {folded_runs} of {runs}; such entries: {folded_total}")
