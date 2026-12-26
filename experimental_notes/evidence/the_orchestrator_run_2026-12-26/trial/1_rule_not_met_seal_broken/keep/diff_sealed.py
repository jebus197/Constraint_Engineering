# Walks the sealed report (chain record 48) against runner_state.json and names every leaf that differs.
import json, sys, pathlib
d=pathlib.Path(sys.argv[1])
def f2s(obj):
    def t(x):
        if isinstance(x,float): return f"{x:.6g}"
        if isinstance(x,dict): return {k:t(v) for k,v in x.items()}
        if isinstance(x,list): return [t(v) for v in x]
        return x
    return t(json.loads(json.dumps(obj,default=str)))
def diff(a,b,path,out,limit=60):
    if len(out)>=limit: return
    if type(a)!=type(b): out.append((path,repr(a)[:90],repr(b)[:90])); return
    if isinstance(a,dict):
        for k in sorted(set(a)|set(b)):
            if k not in a: out.append((path+'/'+k,'<absent>',repr(b[k])[:90]))
            elif k not in b: out.append((path+'/'+k,repr(a[k])[:90],'<absent>'))
            else: diff(a[k],b[k],path+'/'+k,out,limit)
    elif isinstance(a,list):
        if len(a)!=len(b): out.append((path,f'len {len(a)}',f'len {len(b)}')); return
        for i,(x,y) in enumerate(zip(a,b)): diff(x,y,f'{path}[{i}]',out,limit)
    elif a!=b: out.append((path,repr(a)[:90],repr(b)[:90]))
c=json.load(open(d/'experiment_chain.json'))
sealed=c['records'][-1]['sealed_body']['payload']
st=f2s(json.load(open(d/'runner_state.json')))
out=[]; diff(sealed['registry'],st['registry'],'registry',out)
print("sealed report registry vs runner_state registry:",len(out),"differences")
for o in out[:40]: print("  ",o)
out=[]; diff(sealed['rounds'],st['report_so_far']['rounds'],'rounds',out)
print("sealed report rounds vs runner_state report_so_far rounds:",len(out),"differences")
for o in out[:20]: print("  ",o)
rep=f2s(json.load(open(d/'b20_memory_report.json')))
out=[]; diff(sealed,{k:rep[k] for k in sealed},'report',out)
print("sealed report vs report on disk (keys the seal has):",len(out),"differences")
for o in out[:20]: print("  ",o)
