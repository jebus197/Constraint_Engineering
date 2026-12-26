# Record 48 of the chain (the whole report) no longer hashes to its own seal.
# The run's files were moved: paths read .../T/cdsfl_sim.CMgiyJHT now, and 7 stale strings
# still read .../T/cdsfl_sim.orchestrator_sim_20261225T234012Z.  Put the old root back and
# see which round-4 values the seal was actually taken over.
import json, hashlib, sys, pathlib
d=pathlib.Path(sys.argv[1])
NEW=sys.argv[2]; OLD=sys.argv[3]
cj=lambda o: json.dumps(o,sort_keys=True,separators=(",",":"))
dg=lambda b: "sha256:"+hashlib.sha256(b).hexdigest()
c=json.load(open(d/'experiment_chain.json'))
rec=c['records'][-1]; b=rec['sealed_body']; want=b['payload_hash']
def reloc(x):
    if isinstance(x,str): return x.replace(NEW,OLD)
    if isinstance(x,dict): return {reloc(k):reloc(v) for k,v in x.items()}
    if isinstance(x,list): return [reloc(v) for v in x]
    return x
def trial(name,p,meta=None):
    ok=dg(cj(p).encode())==want
    bb=dict(b); bb['payload']=p
    if meta is not None: bb['metadata']=meta
    ok2=dg(cj(bb).encode())==rec['entry_hash']
    print(f"{name}: payload hash == seal: {ok}; entry hash == seal: {ok2}")
p0=b['payload']
trial("as the chain file holds it now (round 4: novel 0, rho 0; new root)",p0)
p1=reloc(p0)
trial("old root restored, round 4 left at novel 0 / rho 0",p1,reloc(b['metadata']))
import copy
p2=copy.deepcopy(p1); p2['rho_history'][4]="1"; p2['rho_novelty_counts'][4]=3
trial("old root restored, round 4 set to novel 3 / rho 1 (as the report on disk says)",p2,reloc(b['metadata']))
