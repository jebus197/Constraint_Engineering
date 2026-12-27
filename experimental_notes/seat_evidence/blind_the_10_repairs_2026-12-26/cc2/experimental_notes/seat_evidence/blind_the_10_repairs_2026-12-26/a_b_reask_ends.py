# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b4c8406986d75741885c2231075eb4ca4b604c44b8c6674da0028a33d34e6716
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A(b): an author whose every new test has the only-yes form. Does the re-ask end?
Real `_apply_routing`, real `reverify_falsifier`; only the model dispatch is replaced.
Prints FALSIFIED if after 4 rounds the finding still neither stopped being routed nor
reached a state a person is shown (irreducible/deferred/hil)."""
import os, sys, types, tempfile, pathlib, importlib.util
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="cc2_shadow_"))
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import reference_runner_v3 as rr
ONLY_YES = "x = 1\nassert x == 1, 'the defect'\nprint('FALSIFIED: the defect')\n"
asked = []
def fake(_mc, prompt, *_a, **_k):
    asked.append(prompt)
    return ("FALSIFIER:\n```python\n" + ONLY_YES + "```\n", 0.0)
rr.dispatch_to_model = fake
for sev in (0.9, 0.5):
    asked.clear()
    reg = rr.FindingRegistry()
    reg.entries["C0001"] = {"canonical_id": "C0001", "status": "UNCONFIRMED", "verdicts": [],
        "severity": sev, "description": "d", "proposed_fix": "", "falsifier_code": ONLY_YES,
        "falsifier_verdict": "ERROR", "verified": False, "escalated": True, "origin_type": "model",
        "open_since_round": 0, "last_status_change_round": 0, "source_model": "SIM-A",
        "flaw_class": 1, "source_aliases": [], "occasions": []}
    seats = types.SimpleNamespace(models=[types.SimpleNamespace(label="SIM-B", timeout=1),
                                          types.SimpleNamespace(label="SIM-A", timeout=1)])
    cfg = types.SimpleNamespace(routing_enabled=True, test_article="", models=["SIM-A", "SIM-B"])
    for r in range(1, 5):
        rr._apply_routing(reg, r, seats, repo_root=str(ROOT), cfg=cfg)
    e = reg.entries["C0001"]
    flags = {k: e.get(k) for k in ("status", "falsifier_verdict", "escalated", "error_routed",
             "routing_deferred", "irreducible_escalation", "hil_escalated")}
    print(f"severity {sev}: dispatches over 4 rounds = {len(asked)}; "
          f"rounds routed = {len(e.get('routing_history') or [])}; {flags}")
    told = sum("Yours must be able to say no" in p for p in asked)
    print(f"   prompts that said why the earlier test was sent back: {told} of {len(asked)}")
    shown = e.get("irreducible_escalation") or e.get("routing_deferred") or e.get("hil_escalated")
    if not shown and not e.get("error_routed"):
        print("FALSIFIED: the re-ask neither stops nor reaches a person")
