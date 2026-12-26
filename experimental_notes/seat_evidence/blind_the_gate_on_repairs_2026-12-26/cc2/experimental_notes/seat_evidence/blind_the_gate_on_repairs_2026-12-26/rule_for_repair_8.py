# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: af0d03925cbe02a8e6c125b5583d6186a62b840ffad8c464a82420524cb903b9
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The rule proposed for repair 8, tried on the stored decisions: only a repair whose own trial cured (e1 = 1) may
lower the remaining risk; untried (e1 None) -> held, R unmoved, as for text files; tried and not cured (e1 = 0) ->
refused. Uses gate_on_repairs.py's own walk and risk model. Run from the repository root; changes nothing."""
import collections, contextlib, io, json, pathlib, sys
sys.path.insert(0, "experimental_notes/evidence/the_orchestrator_run_2026-12-26")
with contextlib.redirect_stdout(io.StringIO()):
    import gate_on_repairs as G
def rule(x):
    e1 = G.effect(x)
    return "held" if e1 is None else "refused" if e1 == 0 else ("passes" if x["passes_threshold"] else "refused")
print("this run, 45 decisions:", dict(collections.Counter(rule(x) for _, _, x in G.judged)),
      "| as stored:", dict(collections.Counter("passes" if x["passes_threshold"] else "refused" for _, _, x in G.judged)))
print("September, 592 decisions:", dict(collections.Counter(rule(x) for x in G.late)),
      "| as stored:", dict(collections.Counter("passes" if x["passes_threshold"] else "refused" for x in G.late)))
print("the model on a failed repair, first of its class: R 0.5 ->", round(G.risk_after(0.5, 0.6), 4), "(lowered)")
