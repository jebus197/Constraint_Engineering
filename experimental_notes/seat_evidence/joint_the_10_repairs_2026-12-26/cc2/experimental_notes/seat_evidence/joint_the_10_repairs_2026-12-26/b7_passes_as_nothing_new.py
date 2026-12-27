# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ce7ac37cae0f47ab42e6a4246dc60c66d4e05263482b3d0d3427a4099315f2a7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B7(f): stored answers of runs dated 2026-09-01 or later (each once) from which the present parser
reads 0 findings and 0 verdicts, and which `_itc_detect` now lets pass as "nothing new"
(`_NOTHING_NEW_RE` matches and `_SEVERITY_LABEL_RE` does not). Prints each with the words that
matched and the first 300 characters, so that each can be read by eye for a finding nobody read."""
import contextlib, io, json, os, pathlib, re, sys, collections
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26"), str(ROOT / "bench"), str(ROOT)]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow")
from registers import answers  # noqa: E402
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    import runner_core as rc
    from field_envelope import verdict_lines, envelope_verdicts
    from bench.reference_runner_v3 import _NOTHING_NEW_RE, _SEVERITY_LABEL_RE
c = collections.Counter()
for f in answers():
    m = re.search(r"(2026\d{4})T", f)
    if not m or m.group(1) < "20260901":
        continue
    d = json.loads(pathlib.Path(f).read_text(errors="replace"))
    text, model = d.get("response") or "", str(d.get("model_label") or "X")
    if len(text) <= 200:
        continue
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        try:
            n = len(rc.parse_findings(model, 1, text))
        except Exception:
            n = -1
    v = len(verdict_lines(text)) + len(envelope_verdicts(text))
    c["answers since September, over 200 chars"] += 1
    if n == 0 and v == 0:
        c["0 findings and 0 verdicts read"] += 1
        hit = _NOTHING_NEW_RE.search(text)
        if hit and not _SEVERITY_LABEL_RE.search(text):
            c["... of these, passed as nothing new"] += 1
            print(f"--- {pathlib.Path(f).parent.name[:40]} {model} | matched {hit.group(0)!r}")
            print("    " + " ".join(text[:300].split()))
print(dict(c))
