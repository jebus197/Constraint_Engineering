# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: e3685eb13c6897de4e39f9132d9fd296158d9f71a37e335491b3f6baab70caf3
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""The few archived replies of A_archive_layouts.py: what the dispatched reader gives each finding."""
import pathlib, re, sys, importlib.util
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
spec = importlib.util.spec_from_file_location("w", REPO / "scripts/where_each_test_went_2026-12-25.py")
W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
rc = W.reader(); rc._log = lambda *a, **k: None
for name in sys.argv[1:]:
    seat, text = W.reply_of(W.LOGS / name)
    print("===", name)
    resp = rc._label_before_its_fence(rc._normalise_field_labels(text))
    for m in re.finditer(r"(?m)^[^a-z\n]*FALSIFIER\b[^\n]*$", resp):
        ops = [o for o in rc._SECTION_OPENS_RE.finditer(resp) if o.start() <= m.start()]
        print(f"   label {m.group(0)[:70]!r:74s} last opening line above: {ops[-1].group(0)[:60]!r}" if ops else m.group(0)[:70])
    for fid, before, since in W.both_ways(seat, text):
        first = lambda c: (W.bare(c).splitlines() or ["-"])[0][:60] if c else "-"
        print(f"   {fid:8s} before: {first(before):62s} since: {first(since)}")
