# Re-verifies experiment_chain.json by hand (rules read from bench/verification_chain.py
# :151-161, :377-391, :266-285, :425 and reference_runner_v3.py :10501, :23866-23899),
# then compares what was SEALED with what the files on disk say now.
import json, hashlib, sys, pathlib
d=pathlib.Path(sys.argv[1])
cj=lambda o: json.dumps(o,sort_keys=True,separators=(",",":"))
dg=lambda b: "sha256:"+hashlib.sha256(b).hexdigest()
def f2s(obj):
    def t(x):
        if isinstance(x,float): return f"{x:.6g}"
        if isinstance(x,dict): return {k:t(v) for k,v in x.items()}
        if isinstance(x,list): return [t(v) for v in x]
        return x
    return t(json.loads(json.dumps(obj,default=str)))
c=json.load(open(d/'experiment_chain.json'))
recs=c['records']
GEN="sha256:"+hashlib.sha256(b"CDSFL_GENESIS").hexdigest()
bad=0; prev=GEN
for r in recs:
    b=r['sealed_body']
    eh=dg(cj(b).encode())
    ok_e = eh==r['entry_hash']
    ok_p = r['prev_hash']==prev
    ch="sha256:"+hashlib.sha256(bytes.fromhex(r['prev_hash'][7:])+bytes.fromhex(r['entry_hash'][7:])).hexdigest()
    ok_c = ch==r['chain_hash']
    ok_pl = True
    if b['storage_mode']=='full_payload':
        ok_pl = dg(cj(b['payload']).encode())==b['payload_hash']
    if not (ok_e and ok_p and ok_c and ok_pl):
        bad+=1; print("BROKEN seq",b['seq'],b['artifact_type'],"entry",ok_e,"prev",ok_p,"chain",ok_c,"payload",ok_pl)
    prev=r['chain_hash']
def root(l):
    n=len(l)
    if n==1: return hashlib.sha256(b"\x00"+l[0]).digest()
    k=1
    while k*2<n: k*=2
    return hashlib.sha256(b"\x01"+root(l[:k])+root(l[k:])).digest()
rt="sha256:"+root([bytes.fromhex(r['chain_hash'][7:]) for r in recs]).hex()
print("records",len(recs),"internally broken",bad,"| merkle root recomputed == stored:",rt==c['epochs'][0]['merkle_root'], "| stored root",c['epochs'][0]['merkle_root'][:31])
# files on disk against their hash_only seals
mism=[]
for r in recs:
    b=r['sealed_body']
    if b['storage_mode']=='hash_only':
        fn=b['metadata']['source_file']
        h=dg(cj(f2s(json.loads((d/fn).read_text(encoding='utf-8')))).encode())
        if h!=b['payload_hash']: mism.append(fn)
print("reply/round files on disk that no longer match their seal:",mism or "none")
# sealed report against the report on disk
sealed=recs[-1]['sealed_body']['payload']
disk=f2s(json.load(open(d/'b20_memory_report.json')))
keys=sorted(set(sealed)|set(disk))
for k in keys:
    if sealed.get(k)!=disk.get(k):
        a=json.dumps(sealed.get(k));b_=json.dumps(disk.get(k))
        if len(a)<300 and len(b_)<300: print("REPORT DIFFERS",k,"sealed:",a,"| disk:",b_)
        else: print("REPORT DIFFERS",k,"(long; sealed",len(a),"chars, disk",len(b_),"chars)")
for k in ("rho_history","rho_novelty_counts","rho_raw_counts","converged_at"):
    print("sealed report",k,sealed.get(k))
print("sealed report rounds novel_this_round",[x.get("novel_this_round") for x in sealed["rounds"]])
print("sealed round records  novel_this_round",[r['sealed_body']['payload'].get("novel_this_round") for r in recs[:6]], "rho",[r['sealed_body']['payload'].get("rho") for r in recs[:6]])
