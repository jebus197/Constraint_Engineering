# Recounts the novelty series from a saved registry with the runner's own rule
# (reference_runner_v3.py :11658-11826, copied in logic, not imported).
import json, sys
NT={"MERGED","DUPLICATE","UNCONFIRMED","REFUTED"}
def discounts(entries):
    edges=[]
    for tid,t in entries.items():
        tr=t.get("open_since_round")
        for occ in t.get("occasions") or []:
            if not isinstance(occ,dict) or occ.get("via")!="codiscovery": continue
            dup=occ.get("from_canonical")
            if not dup or dup==tid or dup not in entries: continue
            if tr is None or entries[dup].get("open_since_round") is None: continue
            edges.append((dup,tid))
    parent={}
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for a,b in edges:
        parent.setdefault(a,a); parent.setdefault(b,b)
        ra,rb=find(a),find(b)
        if ra!=rb: parent[ra]=rb
    comps={}
    for n in parent: comps.setdefault(find(n),[]).append(n)
    out={}
    for mem in comps.values():
        c=[m for m in mem if entries[m].get("status") not in NT]
        pool=c or mem
        rep=min(pool,key=lambda m:(entries[m].get("open_since_round"),m))
        for m in mem:
            if m!=rep: out[m]=rep
    return out,edges
def series(entries,maxr,thr=0.7):
    disc,edges=discounts(entries)
    s=[0]*(maxr+1); c=[0]*(maxr+1); st=[0]*(maxr+1)
    for e in entries.values():
        r=e.get("open_since_round")
        if r is None or r<0 or r>maxr: continue
        if e.get("status") in NT: continue
        st[r]+=1
        if e.get("canonical_id") in disc: continue
        s[r]+=1
        if (e.get("severity") or 0)>=thr: c[r]+=1
    return s,c,st,disc,edges
if __name__=="__main__":
    d=json.load(open(sys.argv[1]))
    for key in ("registry_before_the_close","registry"):
        ent=d[key]["entries"]
        s,c,st,disc,edges=series(ent,5)
        print(key,"corroborated all",s,"crit",c,"settled-only",st)
        print("  discounts",dict(sorted(disc.items())))
    print("saved novelty_counts",d["novelty_counts"],"rho_history",d["rho_history"],"gate_history",d["gate_history"])
    print("report rounds novel_this_round",[r["novel_this_round"] for r in d["report_so_far"]["rounds"]],"rho",[r["rho"] for r in d["report_so_far"]["rounds"]])
