# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 3b12527fd7672820624640ee317cf6503d68eb24bbf5dd4f10cf75d9c3ec3041
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A, attack 3, over the whole archive: every stored answer read by the reader of the closing round (the diff
reversed, /tmp/fable_last_prev; or `--base PATH`, for instance the reader as it was dispatched) and by another reader
(default: this copy's; or a path given as the 1st argument).

Counted per kind of difference; for each kind up to 6 places are printed.  A finding is matched by its name.  3 processes.
Nothing is written into the project."""
import collections
import json
import multiprocessing
import pathlib
import sys

import reader

sys.path.insert(0, str(reader.REPO / "experimental_notes/evidence/the_10_repairs_2026-12-26"))
from registers import answers  # noqa: E402

OTHER = next((a for n, a in enumerate(sys.argv) if n and not a.startswith("-") and sys.argv[n - 1] != "--base"), str(reader.REPO / "bench/runner_core.py"))
BASE = sys.argv[sys.argv.index("--base") + 1] if "--base" in sys.argv else "/tmp/fable_last_prev/bench/runner_core.py"
PREV = reader.load("prev", BASE)
NOW = reader.load("now", OTHER)
PREV.hash = lambda key: 0                       # the class of an unknown word: counted apart, not by chance


def one(path):
    d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    reply, seat = d.get("response") or "", d.get("model_label") or d.get("model") or "X"
    out = []
    if not isinstance(reply, str) or not reply:
        return out
    a, b = (reader.quiet(m, seat, reply)[0] for m in (PREV, NOW))
    where = f"{pathlib.Path(path).parent.name[:48]}/{pathlib.Path(path).name[:22]}"
    was = {f.finding_id: f for f in reversed(a)}
    now = {f.finding_id: f for f in reversed(b)}
    for name in was.keys() - now.keys():
        out.append(("a finding of the closing round's reader is gone" + (" (it had words)" if (was[name].description or "").strip() else " (empty)"), where, name, ""))
    for name in now.keys() - was.keys():
        out.append(("a finding is new", where, name, (now[name].description or "")[:90]))
    if len(a) != len(b) and len(was) == len(now):
        out.append(("the same names, another number of entries", where, f"{len(a)} -> {len(b)}", ""))
    for name in was.keys() & now.keys():
        f, g = was[name], now[name]
        for kind, x, y in (("severity", f.severity, g.severity), ("class", f.flaw_class, g.flaw_class), ("abstraction", f.abstraction_index, g.abstraction_index),
                           ("words", f.description, g.description), ("repair", f.proposed_fix or "", g.proposed_fix or ""),
                           ("test", (f.falsifier_code or "").strip(), (g.falsifier_code or "").strip()), ("verified", f.verified, g.verified),
                           ("file", f.target_file, g.target_file)):
            if x != y:
                if kind in ("words", "repair", "test"):
                    i = next((i for i, (p, q) in enumerate(zip(x, y)) if p != q), min(len(x), len(y)))
                    shown = f"at {i}: {x[max(0, i - 30):i + 40]!r} -> {y[max(0, i - 30):i + 40]!r}"
                    if kind == "words" and y.replace("**", "") == x.replace("**", ""):
                        kind = "words, only in their stars"
                    elif kind == "repair" and not y:
                        kind = "repair, gone"
                    elif kind == "repair" and not x:
                        kind = "repair, new"
                else:
                    shown = f"{x!r} -> {y!r}"
                out.append((kind, where, name, shown))
    return out


if __name__ == "__main__":
    paths = answers()
    kinds, shown = collections.Counter(), collections.defaultdict(list)
    with multiprocessing.get_context("fork").Pool(3) as pool:
        for part in pool.imap_unordered(one, paths, chunksize=16):
            for kind, where, name, what in part:
                kinds[kind] += 1
                if len(shown[kind]) < (40 if "-v" in sys.argv else 6):
                    shown[kind].append(f"{where} {name} {what}")
    print(len(paths), "stored answers, each once; read by", BASE, "and by", OTHER)
    print(sum(kinds.values()), "difference(s) in all")
    for kind, n in kinds.most_common():
        print(f"{n:6d}  {kind}")
        for line in shown[kind]:
            print("          ", line[:260])
