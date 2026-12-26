# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 24bd5344e354d87764f1752f8e6810d756a5378494163bbbc354ab6acd2282e7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Question A: the blocks whose owner by place has the shape of a finding id (F012, B20) and is
no finding of the reply. For each: the reply's own ids, the owner, and the line that named it."""
import sys, pathlib, json, hashlib, re
REPO = pathlib.Path(__file__).resolve().parents[3]
for p in (str(REPO), str(REPO / "bench")):
    sys.path.insert(0, p)
import runner_core as rc
rc._log = lambda *a, **k: None
LOGS = REPO / "bench" / "logs"
seen, n = set(), 0
for path in sorted(LOGS.rglob("*.json")):
    if {"sandbox_harvest", "seat_evidence"} & set(path.parts) or path.stat().st_size > 5_000_000:
        continue
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        continue
    if not isinstance(d, dict) or not isinstance(d.get("response"), str) or "FALSIFIER" not in d["response"].upper():
        continue
    seat, text = str(d.get("model_label") or d.get("model_id") or d.get("model") or "X"), d["response"]
    k = hashlib.sha256(text.encode()).hexdigest()
    if k in seen:
        continue
    seen.add(k)
    text = rc._normalise_field_labels(text)
    found = rc._apply_field_envelopes(seat, 0, text, rc._parse_findings_core(seat, 0, text))
    if not found:
        continue
    ids = [rc._strip_redundant_vendor_prefix(f.finding_id, seat).upper() for f in found]
    moved = rc._label_before_its_fence(text)
    for who, code, literal in rc._tests_by_place(ids, seat, moved):
        if who in ids or re.fullmatch(r"C\d{4}", who) or "C0" in who or who.startswith("V"):
            continue
        n += 1
        at = moved.find(code[:60])
        above = moved[:at]
        opener = [m.group(0)[:90] for m in rc._SECTION_OPENS_RE.finditer(above)][-1:]
        label = [m.group(0)[:90] for m in rc._TEST_LABEL_RE.finditer(above)][-1:]
        final = {rc._strip_redundant_vendor_prefix(f.finding_id, seat).upper(): bool(f.falsifier_code)
                 for f in rc.parse_findings(seat, 0, d["response"])}
        print(f"{path.relative_to(LOGS)}\n   seat={seat} ids={ids[:8]} owner={who}\n   opener={opener}\n   label={label}\n   with a test in the end: {final}")
print(n, "blocks")
