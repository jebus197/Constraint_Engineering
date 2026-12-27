# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d26d21a24997e8b63e188b2e3a95440450ecd4f3c40b535f7214b2d0c796b398
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""D/C: the form the reformat request shows, sent back as it is shown, through the reader of
asked repairs (`repair_sent_for`); and how often archived replies indent a block (complete list).
Run: python3 <this file>"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
from runner_core import repair_sent_for
from bench.dm._sk_format import build_reformat_requests, check_sk_format_admissible
shown = re.search(r"( {4}<<<< SEARCH.*?>>>> REPLACE)", build_reformat_requests([("C0012", "x")]), re.S)[1]
as_shown = shown.replace("<file_path>", "bench/x.py").replace(
    "<exact verbatim source text to find>", "a = 1").replace("<replacement text>", "a = 2")
flush = "\n".join(line[4:] for line in as_shown.split("\n"))
for name, block in (("flush left", flush), ("indented as the request shows it", as_shown)):
    got = repair_sent_for("C0012", f"PROPOSED_FIX: C0012\n{block}\n")
    print(f"{name}: read={bool(got)} admissible={check_sk_format_admissible(got)[0] if got else None}")
ind = flat = files = 0
for f in sorted((ROOT / "bench/logs").glob("*/r[0-9]*_*_*.json")):
    try:
        text = json.loads(f.read_text(errors="replace")).get("response")
    except Exception:
        continue
    if isinstance(text, str) and "<<<<" in text:
        files += 1
        ind += len(re.findall(r"^[ \t]+<{4,} ?SEARCH", text, re.M))
        flat += len(re.findall(r"^<{4,} ?SEARCH", text, re.M))
print(f"archived replies with a block: {files}; block openers flush left: {flat}; indented: {ind}")
