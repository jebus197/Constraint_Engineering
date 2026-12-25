# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 4979cd7fe875fab3b03b77a454748bca9c52593a3bfc9026c582d6f7fa0f1a9c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A(a), sizing the residual: over every different archived reply with a finding, how many tests
does `_tests_by_place` hand to a finding BY PLACE (label names nobody) although a markdown heading
that names no id stands between that finding's opening line and the label? Such a heading is
either the finding's own sub-heading ('### Falsifier') or the start of an appendix, so this bounds
from above the layout of attack cases 2-5. Reimplements nothing: it records the reader's own
`opens`/`labels` by wrapping `re.Pattern.finditer` results is not possible, so it recomputes them
with the module's own regular expressions and filters exactly as the function does."""
import hashlib, json, pathlib, re, sys
REPO = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
import runner_core as rc
rc._log = lambda *a, **k: None
HEAD = re.compile(r"(?m)^#{1,6}[ \t][^\n]*$")
ID = re.compile(rc._ID_TOKEN)
seen, replies, by_place, across, replies_across = set(), 0, 0, 0, 0
for path in sorted((REPO / "bench/logs").rglob("*.json")):
    if {"sandbox_harvest", "seat_evidence"} & set(path.parts) or path.stat().st_size > 5_000_000:
        continue
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        continue
    if not isinstance(d, dict) or not isinstance(d.get("response"), str) or "FALSIFIER" not in d["response"].upper():
        continue
    k = hashlib.sha256(d["response"].encode()).hexdigest()
    if k in seen:
        continue
    seen.add(k)
    seat = str(d.get("model_label") or d.get("model_id") or "X")
    found = rc.parse_findings(seat, 0, d["response"])
    if not found:
        continue
    replies += 1
    text = rc._label_before_its_fence(rc._normalise_field_labels(d["response"]))
    fences = list(rc._FENCED_RE.finditer(text))
    code_at = [f.span() for f in fences if f.group(1).strip().lower() in rc._PYTHON_TAGS]
    every = [f.span() for f in fences]
    counts = lambda m: not any(a <= m.start() < b for a, b in (every if m.group(0).startswith("#") else code_at))
    opens = [m for m in rc._SECTION_OPENS_RE.finditer(text) if counts(m)]
    labels = [m for m in rc._TEST_LABEL_RE.finditer(text) if counts(m)]
    hit = 0
    for f in fences:
        label = next((m for m in reversed(labels) if m.end() <= f.start()), None)
        if label is None or rc._LABEL_NAMES_RE.match(label.group(1)):
            continue
        above = [m for m in opens if m.start() <= label.start()]
        if not above:
            continue
        by_place += 1
        between = text[above[-1].end():label.start()]
        if any(not ID.search(h.group(0)) and counts(h) for h in HEAD.finditer(between)):
            across += 1; hit = 1
    replies_across += hit
print(f"replies with a finding {replies}; tests handed by place {by_place}; of them across an "
      f"id-less heading {across}, in {replies_across} replies")
