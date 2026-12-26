"""Measure: withdrawals the seats WROTE in the 36 saved replies of b20_memory,
against what the harness's listener (reference_runner_v3.py:17947) SAW, and
against a candidate listener that also resolves the seat's own alias ids.
Read-only on the run."""
import json, glob, re, collections
RUN="/private/var/folders/cc/scptwd_s4cgclnjn5937fyjw0000gn/T/cdsfl_sim.B5jgP1fO/run"
LOGS=RUN+"/bench/logs/orchestrator_sim_20261225T234012Z"
S=json.load(open(LOGS+"/runner_state.json")); E=S["registry"]["entries"]
# (model, alias, round registered) -> canonical, from the registry's own occasions
occ={}
for cid,e in E.items():
    for o in e.get("occasions") or []:
        if o.get("via")=="register":
            occ[(o["model"], o["alias"], o["round"])]=cid
def resolve(model, token, rnd):
    """A seat's own id -> canonical: the LATEST registration by that seat before round rnd."""
    if re.fullmatch(r"C\d{4}", token): return token if token in E else None
    alias = token if token.startswith(model+"_") else f"{model}_{token}"
    cands=[(r,c) for (m,a,r),c in occ.items() if m==model and a==alias and r<rnd]
    return max(cands)[1] if cands else None
CURRENT = re.compile(r"WITHDRAW\s+(C\d{4})\s*:\s*(.{3,300})")                      # the shipped listener, verbatim
ID = r"((?:[A-Za-z0-9]+-SIM_)?(?:[A-Z][A-Z0-9]*_)?F\d{2,4}|C\d{4})"
CAND = [re.compile(r"WITHDRAWN?\W{0,6}"+ID),                                       # WITHDRAW <id> / **WITHDRAW <id>:**
        re.compile(ID+r"\W{0,6}(?:\([^)\n]{0,120}\)\W{0,4})?(?:—|-|:)?\s*\**WITHDRAWN?\b")]  # <id> (..): WITHDRAWN / <id> — WITHDRAW
ENV  = re.compile(r"<<<CDSFL_FIELD field=VERDICT id=([\w.-]+)>>>\s*WITHDRAW")
seen_cur=0; cand=collections.OrderedDict(); unresolved=[]
for f in sorted(glob.glob(LOGS+"/r[0-9]_*-sim_*.json")):
    x=json.load(open(f)); model=x["model_label"]; rnd=x["metadata"]["round"]; t=x["response"]
    seen_cur += len(CURRENT.findall(t))
    toks=set()
    for line in t.splitlines():
        if not re.search(r"WITHDRAW", line): continue
        for rx in CAND:
            for m in rx.finditer(line): toks.add(m.group(1))
        # "Withdrawn: A, F003, F004" -- a list on one line that opens with the word
        if re.match(r"\W{0,6}WITHDRAWN?\b|\W{0,6}Withdrawn:", line):
            toks |= set(re.findall(ID, line))
    for m in ENV.finditer(t):
        k=re.search(r"F\d{2,4}|C\d{4}", m.group(1))
        if k: toks.add(k.group(0))
    for tok in sorted(toks):
        cid=resolve(model, tok, rnd)
        if cid: cand.setdefault(cid, []).append((model, rnd, tok))
        else: unresolved.append((model, rnd, tok))
print("shipped listener  r\"WITHDRAW\\s+(C\\d{4})\\s*:\"  matches in the 36 replies:", seen_cur)
print("harness recorded  :", [(w["seen"], w["recorded"]) for w in S["round_withdrawals"]], "(seen, recorded) per round")
own=[c for c,v in cand.items() if any(m==E[c]["source_model"] for m,_,_ in v)]
print("candidate listener: %d distinct registry entries withdrawn, %d of them by the seat that filed them" % (len(cand), len(own)))
print("  ids:", " ".join(sorted(cand)))
print("  not resolvable to an entry (left alone, listed):", unresolved)
st=collections.Counter((E[c]["status"], E[c]["verified"]) for c in cand)
print("  their status in the final registry:", dict(st))
print("  entries carrying a `reasoned_withdrawal` evidence row in the final registry:",
      sum(any((r.get("kind")=="reasoned_withdrawal") for r in (e.get("computed_evidence") or [])) for e in E.values()))
