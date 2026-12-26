# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6e25268d350b54595227a41228c4f18d685f9835f0bb74098ab199d3df1d81ea
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A. How the archived stand-in runs ENDED, by reading every *_report.json under
bench/logs and bench/logs_quarantine. A run that halted on the irreducible-queue alarm or that
converged closes by asking the panel again: those are the runs a cut in the close can reach."""
import json, pathlib, math, sys
REPO = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[4])
def wilson(k,n,z=1.959964):
    if n==0: return (0,0)
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return (round(c-h,4), round(c+h,4))
rows=[]
for base in ("bench/logs","bench/logs_quarantine"):
    for rp in (REPO/base).glob("*/*_report.json"):
        try: r=json.loads(rp.read_text())
        except Exception: continue
        if not isinstance(r,dict) or not isinstance(r.get("rounds"),list): continue
        models=r.get("models") or []
        sim=any(str(m).endswith("-SIM") for m in models)
        rows.append(dict(run=rp.parent.name, tgt=str(r.get("target_file","")), sim=sim, halted=bool(r.get("halted")),
                         reason=r.get("convergence_reason"), conv=r.get("converged_at"), n=len(r["rounds"]), cap=r.get("max_rounds")))
sim=[x for x in rows if x["sim"]]
mem=[x for x in sim if x["tgt"].endswith("dm/_memory.py")]
print("archived reports:",len(rows)," with stand-in seats:",len(sim)," of those on bench/dm/_memory.py:",len(mem))
for name,pop in (("stand-in runs on _memory.py",mem),("all stand-in runs",sim)):
    h=[x for x in pop if x["halted"]]; c=[x for x in pop if x["conv"] is not None and not x["halted"]]
    cap=[x for x in pop if not x["halted"] and x["conv"] is None]
    print(f"{name}: halted on the alarm {len(h)} of {len(pop)} Wilson {wilson(len(h),len(pop))}; "
          f"converged {len(c)} of {len(pop)} Wilson {wilson(len(c),len(pop))}; neither {len(cap)}")
for x in [x for x in mem if x["halted"]]: print("   halted:",x["run"],"after",x["n"],"round(s) of",x["cap"])
