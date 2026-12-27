# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9aa8343616442a47da455b33e61926278e245062bf22795e5b35c3a91de5b625
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B5(d): every CHALLENGE or REOPEN written as a line that `verdict_lines` reads now and the
pre-batch line pattern (`OLD` of b5_lines_read_as_verdicts.py) did not, in stored answers of runs
dated 2026-09-01 or later (each answer once, by `registers.answers`). Envelope verdicts are not
counted here. Prints each line, so that each can be read by eye, and the count by the line's form."""
import json, pathlib, re, sys, collections, os
ROOT = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26"), str(HERE), str(ROOT / "bench"), str(ROOT)]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow")
from registers import answers  # noqa: E402
from field_envelope import verdict_lines, VERDICT_LINE_RE, _NUMBER_FIRST_RE  # noqa: E402
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from b5_lines_read_as_verdicts import OLD  # noqa: E402
c = collections.Counter()
for f in answers():
    m = re.search(r"(2026\d{4})T", f)
    if not m or m.group(1) < "20260901":
        continue
    text = json.loads(pathlib.Path(f).read_text(errors="replace")).get("response") or ""
    old = {(a[1], a[2]) for a in OLD.finditer(text)}
    for rx, form in ((VERDICT_LINE_RE, "keyword first"), (_NUMBER_FIRST_RE, "number first")):
        for v in rx.finditer(text):
            kw, cids = (v[1], v[2]) if form == "keyword first" else (v[2], v[1])
            if kw not in ("CHALLENGE", "REOPEN"):
                continue
            for cid in re.findall(r"C\d{4,}", cids):
                if (kw, cid) in old:
                    continue
                c[form] += 1
                line = text[text.rfind("\n", 0, v.start()) + 1: text.find("\n", v.start()) if "\n" in text[v.start():] else None]
                print(f"[{form}] {pathlib.Path(f).parent.name[:34]:<34} | {line.strip()[:150]}")
print(dict(c))
