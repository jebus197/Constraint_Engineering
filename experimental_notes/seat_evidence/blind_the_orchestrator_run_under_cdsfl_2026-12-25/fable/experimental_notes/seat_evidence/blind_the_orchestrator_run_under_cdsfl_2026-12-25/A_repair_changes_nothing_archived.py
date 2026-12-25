# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3bb05af3238f8f64911e2eaecaf42ff7a12ccb0cf185ab7b4e913247af7837be
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Question A: does the repair of 2026-12-25 (tests that stand together below the last finding go
to nobody) change the test of any ARCHIVED finding? Reads every different reply under bench/logs
with the reader as dispatched (argument 1) and with the repository's, and counts the differences.
   python3 A_repair_changes_nothing_archived.py /path/to/runner_core_as_dispatched.py"""
import importlib.util, json, hashlib, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "bench"))
import runner_core as new
s = importlib.util.spec_from_file_location("runner_core_as_dispatched", sys.argv[1])
old = importlib.util.module_from_spec(s); s.loader.exec_module(old)
new._log = old._log = lambda *a, **k: None
LOGS = REPO / "bench" / "logs"
seen, replies, findings, differ, with_test = set(), 0, 0, [], 0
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
    text = new._normalise_field_labels(text)
    base = new._apply_field_envelopes(seat, 0, text, new._parse_findings_core(seat, 0, text))
    if not base:
        continue
    replies += 1
    a, b = old._attach_falsifiers(base, text), new._attach_falsifiers(base, text)
    for x, y in zip(a, b):
        findings += 1
        with_test += bool(y.falsifier_code)
        if (x.falsifier_code or "") != (y.falsifier_code or ""):
            differ.append((str(path.relative_to(LOGS)), x.finding_id))
print(f"{replies} replies with a label and a finding, {findings} findings, {with_test} with a test since the repair")
print(f"findings whose test the repair changes: {len(differ)}")
for row in differ[:10]:
    print("  ", row)
if differ:
    print("FALSIFIED: the repair is not free in the archive")
    sys.exit(1)
