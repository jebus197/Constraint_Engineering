# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9fc41841c8c518197f09cb64ed19733eb204bd8676838ae17ac04c54dbdb4baf
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A: repairs of the archive whose written blocks hold a line that `_normalise_field_labels`
rewrites (`**LABEL:**` at the head of a line, or `SEVERITY: <word>`), and what the present reader then
stores for them. Each stored answer once (registers.py). Run from the repository root."""
import contextlib, io, json, os, pathlib, re, sys
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/opus_shadow")
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26"), str(ROOT / "bench"), str(ROOT)]
from registers import answers  # noqa: E402
import bench.runner_core as rc  # noqa: E402

BLOCK = re.compile(r'(?ms)<{4,}(?:(?!^<{4,}).)*?^>{4,}[^\n]*$')
replies = blocks = touched = 0
stored_changed = []
for path in answers():
    try:
        d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    except ValueError:
        continue
    reply = d.get("response") or ""
    if not isinstance(reply, str) or "<<<<" not in reply:
        continue
    replies += 1
    hit = False
    for b in BLOCK.finditer(reply):
        blocks += 1
        if rc._MD_LABEL.search(b.group()) or rc._SEV_LINE.search(b.group()):
            touched += 1
            hit = True
    if hit:
        seat = d.get("model_label") or "X"
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            found = rc.parse_findings(seat, 0, reply)
        written = [m.group() for b in BLOCK.finditer(reply) for m in rc._MD_LABEL.finditer(b.group())]
        lost = [w for w in written if not any(w.strip() in f.proposed_fix for f in found)]
        if lost:
            stored_changed.append((path.split("bench/logs/")[-1][:70], lost[0].strip()[:40]))
print(f"stored answers with a written block: {replies}; blocks: {blocks}; blocks holding a line the label step rewrites: {touched}")
print(f"answers in which such a line is not in any stored repair: {len(stored_changed)}")
for p, w in stored_changed[:12]:
    print("   ", p, "|", repr(w))
