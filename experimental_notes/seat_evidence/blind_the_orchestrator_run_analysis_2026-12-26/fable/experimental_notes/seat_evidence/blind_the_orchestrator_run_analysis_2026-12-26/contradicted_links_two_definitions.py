# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: dfa6df24c3ab6e73e46ab7a8757ebb55efcf9f04766249a889528a9fb9b7f411
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""15 of 42 or 9 of 42? The session's own stored test matrix (pairs.json), read by 2 definitions of a contradicted link.

SESSION (pairs.py): a link is DIFFERENT when each entry's test still fires on the other's corrected copy.
HARNESS (bench/fix_efficacy.py, _one_direction): a direction counts only when the correction silences ITS OWN test first
("fix ineffective" is INCONCLUSIVE); DIFFERENT needs both directions. A correction that cures nothing leaves every test
firing, so it cannot say that 2 entries differ.
FALSIFIED is printed when some of the session's contradicted links rest on a correction that does not cure its own finding."""
import collections, json, pathlib
from scipy.stats import binomtest
H = pathlib.Path(__file__).resolve().parents[2] / "evidence/the_orchestrator_run_2026-12-26"
P = json.loads((H / "pairs.json").read_text()); said = P["said"]
key = next(iter(said)); print("matrix entries", len(said), "| key form", repr(key))
get = lambda i, j: said.get(f"{i}|{j}") or said.get(f"{i},{j}") or said.get(str((i, j)))
w = lambda k, n: "%d of %d = %.3f [%.3f, %.3f]" % ((k, n, k / n) + tuple(binomtest(k, n).proportion_ci(0.95, "wilson")))
rows = collections.Counter(); weak = []
for x in P["links"]:
    a, b = x["later"], x["earlier"]
    own = {i: get(i, i) for i in (a, b)}; cross = {(a, b): get(a, b), (b, a): get(b, a)}
    session = x["reading"].startswith("DIFFERENT")
    cures = all(own[i] == "REFUTED" for i in (a, b))
    harness = cures and cross[a, b] == "CONFIRMED" and cross[b, a] == "CONFIRMED"
    rows[session, harness] += 1
    if session and not harness: weak.append((a, b, x["round"], f"own corrections: {own[a]}, {own[b]}"))
print("session DIFFERENT", sum(n for (s, h), n in rows.items() if s), "| of them also DIFFERENT when each correction must cure its own test", rows[True, True], "| harness DIFFERENT but not session", rows[False, True])
print("  session:", w(sum(n for (s, h), n in rows.items() if s), 42)); print("  harness rule:", w(sum(n for (s, h), n in rows.items() if h), 42))
for r in weak: print("   rests on a correction that does not cure its own finding:", r)
if weak: print("FALSIFIED: 15 of 42 counts links that the tests cannot decide")
