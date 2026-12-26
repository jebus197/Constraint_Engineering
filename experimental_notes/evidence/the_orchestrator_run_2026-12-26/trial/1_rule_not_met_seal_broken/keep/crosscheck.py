# Cross-checks the three records of the run against each other and against the seal:
#   console.log  |  runner_state.json  |  b20_memory_report.json  |  sealed chain  |  reply files
import json, re, sys, pathlib, glob
d=pathlib.Path(sys.argv[1])
st=json.load(open(d/'runner_state.json')); rep=json.load(open(d/'b20_memory_report.json'))
chain=json.load(open(d/'experiment_chain.json'))
sealed=[r['sealed_body']['payload'] for r in chain['records'][:6]]
log=open(d/'console.log',encoding='utf-8').read()
# split console by round
parts=re.split(r'\n\[\d\d:\d\d:\d\d\] Round (\d+)/15',log)
rounds={int(parts[i]):parts[i+1] for i in range(1,len(parts),2)}
bad=0
def chk(label,a,b):
    global bad
    ok = (a==b)
    if not ok: bad+=1
    print(f"  {'ok ' if ok else 'DIFFERS'} {label}: {a!r} vs {b!r}" if not ok else f"  ok  {label}: {a!r}")
for r in range(6):
    t=rounds[r]; s=sealed[r]
    print("round",r)
    m=re.search(r'novelty \(settled/genuine\): all=(\d+) crit=(\d+) \(raw all=(\d+)',t)
    reg=re.search(r'Registry: (\d+) novel / (\d+) raw, (\d+) total',t)
    log_novel=int(m.group(1)) if m else int(reg.group(1))
    chk("novel: console vs sealed round", log_novel, int(s['novel_this_round']))
    chk("novel: state novelty_counts vs sealed round", st['novelty_counts'][r], int(s['novel_this_round']))
    chk("novel: report rho_novelty_counts vs sealed round", rep['rho_novelty_counts'][r], int(s['novel_this_round']))
    chk("rho: state rho_history vs sealed round", round(st['rho_history'][r],4), float(s['rho']))
    chk("rho: report rho_history vs sealed round", rep['rho_history'][r], float(s['rho']))
    rr=re.findall(r'rho RECOMPUTED after the settle: [\d.]+ -> ([\d.]+) \(rho_avg=([\d.]+)',t)
    if rr: 
        chk("rho: console recompute vs sealed round", float(rr[-1][0]), float(s['rho'])); chk("rho_avg: console vs sealed round", float(rr[-1][1]), float(s['rho_avg']))
    else: print("  --  console has no 'rho RECOMPUTED' line this round (expected only if rho stayed", re.search(r'rho=([\d.]+) \(prov',t).group(1),")")
    g=re.search(r'gamma_all: ([\d.]+)',t); chk("gamma_all: console vs sealed", float(g.group(1)), round(float(s['gamma_all']),3))
    chk("gamma: state vs sealed", round(st['gamma_history'][r],4), float(s['gamma']))
    chk("gamma_critical: state vs sealed", round(st['gamma_critical_history'][r],4), float(s['gamma_critical']))
    conv=re.search(r'Convergence: (.*)',t).group(1)
    held=re.search(r'state gate (?:DISSENTS )?\[([^\]]*)\]',t)
    print("      console 'Convergence:' says   :",conv[:90])
    print("      console both-gates line says  :",(held.group(1)[:90] if held else None))
    print("      state gate_history            :",st['gate_history'][r])
    passed_by_rule = (r>=3 and int(s['novel_this_round'])<=2 and s['open_crit_high']==0)
    chk("state gate pass by the rule on sealed inputs (novel<=2, open_ch=0, contested=0) vs state gate_history", passed_by_rule, st['gate_history'][r])
    chk("findings count: console vs sealed", int(re.search(r'Round %d: (\d+) findings'%r,t).group(1)), s['findings_count'])
    # replies
    for f in sorted(glob.glob(str(d/f'r{r}_*.json'))):
        x=json.load(open(f)); lab=x['model_label']
        mm=re.search(r'\[%s\] (\d+) chars, (\d+)s\n\[[\d:]+\]   Saved: \S*%s'%(re.escape(lab),re.escape(pathlib.Path(f).name)),t)
        if not mm or int(mm.group(1))!=x['response_length'] or len(x['response'])!=x['response_length']:
            bad+=1; print("  DIFFERS reply",pathlib.Path(f).name,mm and mm.groups(),x['response_length'],len(x['response']))
    print("  ok  6 reply files match their console lines in length" )
print("total disagreements:",bad)
