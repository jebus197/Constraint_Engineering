# For every registry entry: the earlier-opened entry whose description shares most
# backticked code tokens with it (Jaccard), next to the entry the runner discounted it against.
# A reading aid for the HIL, not a verdict: it shows whether a late-round "re-sighting" has an
# earlier twin at all, and how often the runner's named twin is not the nearest one.
import json, re, sys
sys.path.insert(0,'keep')
from recount import discounts
d=json.load(open(sys.argv[1]))
E=d['registry']['entries']
disc,edges=discounts(E)
def toks(e):
    t=set(x.strip().lower() for x in re.findall(r'`([^`\n]{2,60})`',e.get('description') or ''))
    return t
T={c:toks(e) for c,e in E.items()}
def jac(a,b):
    return len(a&b)/len(a|b) if a|b else 0.0
comp={}
for c in E: 
    comp.setdefault(disc.get(c,c),[]).append(c)
print("components (survivor: members):")
for rep,m in comp.items():
    if len(m)>1: print("  ",rep,len(m),m)
print()
print("id    rnd  runner-twin  nearest-earlier (jaccard)  same?")
for c,e in E.items():
    r=e['open_since_round']
    if r==0: continue
    earlier=[(jac(T[c],T[o]),o) for o,x in E.items() if x['open_since_round']<r]
    best=max(earlier) if earlier else (0,'-')
    print(f"{c}  r{r}   {disc.get(c,'(kept)'):7}      {best[1]} ({best[0]:.2f})   {'' if disc.get(c)==best[1] else 'differs'}")
