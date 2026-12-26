"""Replay the 36 saved replies of run b20_memory through 3 copies of the parser.
Read-only on the run; the copies live in this folder."""
import sys, json, glob, importlib.util, io, contextlib, time
RUN="/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_sim.B5jgP1fO/run"
LOGS=RUN+"/bench/logs/orchestrator_sim_20261225T234012Z"
sys.path[:0]=[RUN+"/bench", RUN]
sys.dont_write_bytecode=True
def load(name, path):
    spec=importlib.util.spec_from_file_location(name, path)
    m=importlib.util.module_from_spec(spec); sys.modules[name]=m; spec.loader.exec_module(m); return m
t=time.time()
mods={k:load("rc_"+k, f"rc_{k}.py") for k in ("orig","p3","p1")}
print("imports took %.1fs"%(time.time()-t))
replies=[]
for f in sorted(glob.glob(LOGS+"/r[0-9]_*-sim_*.json")):
    x=json.load(open(f)); replies.append((x["metadata"]["round"], x["model_label"], x["response"]))
res={}
for k,m in mods.items():
    per_round=[0]*6; ids=set(); logs=io.StringIO()
    with contextlib.redirect_stdout(logs), contextlib.redirect_stderr(logs):
        for rnd,model,text in replies:
            fs=m.parse_findings(model, rnd, text)
            per_round[rnd]+=len(fs)
            ids|={(rnd,f.finding_id) for f in fs}
    res[k]=(per_round,ids,logs.getvalue())
    print(f"{k:5s} per-round findings {per_round} total {sum(per_round)}")
    for line in logs.getvalue().splitlines():
        if "not read as a finding" in line: print("        ", line.strip())
print("harness recorded     [18, 12, 12, 2, 3, 5] total 52")
for k in ("p3","p1"):
    print(k,"removes:",sorted(res["orig"][1]-res[k][1]),"adds:",sorted(res[k][1]-res["orig"][1]))

# ---- try to break the repair: synthetic envelopes ----
def env(id_, desc, sev=None, fals=None, fix=None):
    s=f"<<<CDSFL_FIELD field=DESCRIPTION id={id_}>>>\n{desc}\n<<<CDSFL_FIELD_END>>>\n"
    if sev is not None: s+=f"<<<CDSFL_FIELD field=SEVERITY id={id_}>>>{sev}<<<CDSFL_FIELD_END>>>\n"
    if fals: s+=f"<<<CDSFL_FIELD field=FALSIFICATION id={id_}>>>\n{fals}\n<<<CDSFL_FIELD_END>>>\n"
    if fix: s+=f"<<<CDSFL_FIELD field=PROPOSED_FIX id={id_}>>>\n{fix}\n<<<CDSFL_FIELD_END>>>\n"
    return s
cases=[
 ("declaration, as Codex-SIM wrote it", env("R9_CONVERGENCE","CONVERGENCE DECLARATION (seat, Round 9).\nJustification: nothing material remains."), False),
 ("declaration, as CC2-SIM wrote it",   env("CONVERGENCE_R9","CONVERGENCE DECLARED for this reviewer, with evidence."), False),
 ("declaration in bold markdown",        env("R9_CONV","**CONVERGENCE REACHED** for my seat; no new material finding."), False),
 ("declaration, the old word",           env("R9_CONVERGED","CONVERGED. No material defect remains."), False),
 ("REAL finding about a convergence gate, with severity + falsification",
        env("F901","CONVERGENCE gate `_evaluate_gate_conditions` passes with an open critical when the history is short.", sev=0.8, fals="FALSIFIER: ran it, it fires"), True),
 ("REAL finding 'CONVERGENCE DECLARED at round 5 while...', severity only",
        env("F902","CONVERGENCE DECLARED at round 5 while C0031 was still CONFIRMED and unclosed: the settle step never ran.", sev=0.6), True),
 ("REAL finding about convergence, fix only",
        env("F903","CONVERGENCE of the decay series is assumed; with decay_rate<0 it diverges.", fix="<<<< SEARCH f.py\na\n====\nb\n>>>> REPLACE"), True),
 ("REAL finding, bare prose, begins with CONVERGENCE (the case P3 gives up)",
        env("F904","CONVERGENCE check uses <= where the appendix says <."), True),
 ("REAL finding, bare prose, ordinary first word",
        env("F905","`load` raises AttributeError on a JSON list."), True),
 ("declaration in lower case (neither arm reads it)",
        env("R9_conv","Convergence declared for this seat."), False),
 ("declaration not at the start (neither arm reads it)",
        env("R9_decl","I declare CONVERGENCE for this seat: no new finding."), False),
]
print("\n%-78s %-8s %-6s %-6s %-6s"%("case","want","orig","p3","p1"))
for name,text,want_minted in cases:
    row=[]
    for k in ("orig","p3","p1"):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            fs=mods[k].parse_findings("Seat-SIM", 9, text)
        row.append(len(fs))
    w="finding" if want_minted else "none"
    def mark(n): return ("ok " if (n>=1)==want_minted else "BAD")+f"({n})"
    print("%-78s %-8s %-6s %-6s %-6s"%(name[:78],w,mark(row[0]),mark(row[1]),mark(row[2])))
