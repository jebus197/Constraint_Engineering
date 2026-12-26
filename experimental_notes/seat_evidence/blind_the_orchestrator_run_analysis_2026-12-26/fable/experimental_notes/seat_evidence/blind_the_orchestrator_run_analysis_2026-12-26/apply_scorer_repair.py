# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_analysis_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6abfdc0f038dba080cc42aeeb9edafec9fbfc388fddbb1ca0c7c610d6236feec
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Apply the repair of score_o2 and its test rows to this copy. Each replacement must match exactly once."""
import pathlib
REPO = pathlib.Path(__file__).resolve().parents[3]
def swap(rel, old, new):
    p = REPO / rel; t = p.read_text()
    if new in t: print("already applied:", rel); return
    assert t.count(old) == 1, (rel, t.count(old)); p.write_text(t.replace(old, new)); print("applied:", rel)
swap("scripts/score_the_orchestrator_arm_2026-11-03.py",
'''    out["verdict"] = ("HOLDS" if out["converged_at"] is not None
                      else "FALSIFIED" if spent else "OPEN")''',
'''    # `converged_at` IS WRITTEN FOR A STALL AS WELL (26 December 2026). The runner
    # sets it on every stop of its round loop (bench/reference_runner_v3.py,
    # "Set for EVERY stop"), with the reason STALL_CONVERGED, churn x.., or
    # EXTENSION_STALLED when no gate agreed. Read alone it scored 1 archived run
    # that had stalled in its extension as HOLDS. O2 is about the 2 stop rules.
    stalled = any(w in str(out["ended"] or "").upper() for w in ("STALL", "CHURN"))
    out["verdict"] = ("HOLDS" if out["converged_at"] is not None and not stalled
                      else "FALSIFIED" if spent else "OPEN")''')
swap("bench/tests/test_the_orchestrator_scorer_rule_2026-11-03.py",
'''        (None, "OPEN"),
    ])''',
'''        (None, "OPEN"),
        # ADDED 26 December 2026: the runner writes `converged_at` on a stall too.
        ({"converged_at": 5, "total_rounds": 6, "max_rounds": 16,
          "convergence_reason": "BOTH GATES AGREE: state gate [..]; gamma gate [..]"}, "HOLDS"),
        ({"converged_at": 7, "total_rounds": 8, "max_rounds": 16,
          "convergence_reason": "STALL_CONVERGED: open_ch=3 static 3r, gamma=0.5 >= 0.45"}, "OPEN"),
        ({"converged_at": 9, "total_rounds": 10, "max_rounds": 16,
          "convergence_reason": "churn x4, gamma=0.470"}, "OPEN"),
        ({"converged_at": 22, "total_rounds": 23, "max_rounds": 16,
          "convergence_reason": "EXTENSION_STALLED"}, "FALSIFIED"),
    ])''')
