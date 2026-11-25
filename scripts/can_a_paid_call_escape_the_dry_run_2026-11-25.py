#!/usr/bin/env python3
"""THE ONE PRIORITY-2 QUESTION THAT IS ABOUT HIS MONEY: can the B20 dry run
issue an outbound PAID request?

★ WHY THIS IS CHECKED BY EXECUTION AND NOT BY READING THE ADOPTED ORDER.
`THE_PRIORITY_ORDER_TO_B20_2026-11-24.md` states Priority 2 has 0 known members,
on 3 grounds, the first being that the run cannot bill. But 2 OPEN tickets
contradict that ground in their own titles:
  ee787f54d237  "His paid-dispatch decline is enforced in 1 module and 10 live
                 modules can issue an outbound paid request without consulting
                 the ledger"
  1bf42b610ae7  B263 "EXPERIMENT 11 IS NOT BEHIND THE PANEL DISPATCHER'S LEDGER
                 GATE -- the check that refuses a paid seat without a committed
                 authorisation entry"
A document and a ticket disagree. `execute-do-not-grep`: call the gate.

HYPOTHESIS: the dry run cannot bill, because the seats it uses are local agents
and the paid routes are unreachable from the path it takes -- so the 2 tickets
describe a real surface that this particular run does not enter.

FALSIFIED BY: finding a paid host reachable from the run's own import closure
without passing a ledger check, or finding the run's seat roster containing a
paid route.
"""
from __future__ import annotations
import ast, os, pathlib, re, sys

# `_cli_help` lives in scripts/. Locate it rather than assume a depth.
for _cand in (pathlib.Path(__file__).resolve().parent,
              *pathlib.Path(__file__).resolve().parents):
    if (_cand / "_cli_help.py").is_file():
        sys.path.insert(0, str(_cand))
        break
from _cli_help import answer_help  # noqa: E402

#: ★ ANSWERED BEFORE ANY SIDE EFFECT, which is the whole point for this family.
#: `bench/tests/test_help_is_answered_2026-09-11.py` RUNS every measurement
#: script in scripts/ with `--help` and requires a usage line, and it refused
#: a 56.9 min board on 2026-11-25 because 3 of these ran their full
#: measurement instead. In 1 case that meant monkeypatching socket.getaddrinfo
#: on a help flag. answer_help() returns immediately when argv is empty, so an
#: ordinary run reaches exactly the code it reached before.
answer_help(__doc__, __file__)

ROOT = pathlib.Path(__file__).resolve().parents[1]
os.chdir(ROOT); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT/"bench"))

print("1. WHAT SEATS DOES THE DRY RUN ACTUALLY USE?")
sim = (ROOT/"bench/tools/run_simulated_experiment.py").read_text()
#: read the roster out of the module rather than assuming it
for pat in (r"SIM_SEATS\s*=\s*[^\n]+", r"def _seat_labels[^\n]*",
            r"-SIM", r"agent_seats|AGENT_SEATS"):
    for m in re.finditer(pat, sim):
        print(f"   {m.group(0)[:100]}")
        break
n_sim = len(re.findall(r"-SIM", sim))
print(f"   occurrences of the mandatory -SIM suffix in the runner: {n_sim}")
print()

print("2. THE PAID-HOST TRIPWIRE, CALLED")
try:
    import live_dispatch_policy as LDP
    paid = sorted(getattr(LDP, "PAID_HOSTS", []))
    print(f"   PAID_HOSTS declared: {len(paid)}")
    for h in paid: print(f"      {h}")
    for fn in ("is_paid_host", "refuse_paid", "check_host", "assert_free"):
        if hasattr(LDP, fn):
            f = getattr(LDP, fn)
            print(f"   {fn}() exists; probing it:")
            for h in (paid[0] if paid else "openrouter.ai", "127.0.0.1", "localhost"):
                try: print(f"      {h:28s} -> {f(h)}")
                except Exception as e: print(f"      {h:28s} -> raised {type(e).__name__}: {e}")
            break
except Exception as e:
    print(f"   could not import live_dispatch_policy: {type(e).__name__}: {e}")
print()

print("3. IS A PAID ROUTE REACHABLE FROM THE RUN'S OWN CLOSURE?")
#: the 74-file closure computed earlier; re-derive the paid-call surface in it
SEARCH = [ROOT, ROOT/"bench", ROOT/"bench/tools", ROOT/"scripts"]
def mod_paths(m):
    rel = m.replace(".", "/"); out=[]
    for b in SEARCH:
        for c in (b/f"{rel}.py", b/rel/"__init__.py"):
            if c.is_file(): out.append(c.resolve())
    return out
def imps(p):
    try: t = ast.parse(p.read_text(errors="replace"))
    except Exception: return set()
    s=set()
    for n in ast.walk(t):
        if isinstance(n, ast.Import):
            for a in n.names: s.add(a.name)
        elif isinstance(n, ast.ImportFrom) and n.module and not n.level:
            s.add(n.module)
            for a in n.names: s.add(f"{n.module}.{a.name}")
    return s
clo, q = set(), [(ROOT/"bench/tools/run_simulated_experiment.py").resolve()]
while q:
    p = q.pop()
    try: rp = p.relative_to(ROOT).as_posix()
    except ValueError: continue
    if rp in clo: continue
    clo.add(rp)
    for m in imps(p):
        for c in mod_paths(m):
            try: r = c.relative_to(ROOT).as_posix()
            except ValueError: continue
            if r not in clo: q.append(c)
print(f"   run import closure: {len(clo)} files")

NET = re.compile(r"requests\.(get|post)|urllib\.request|httpx\.|http\.client|"
                 r"openai\.|anthropic\.|socket\.(create_connection|socket)")
hits = []
for f in sorted(clo):
    src = (ROOT/f).read_text(errors="replace")
    for m in NET.finditer(src):
        ln = src[:m.start()].count("\n")+1
        hits.append((f, ln, m.group(0)))
print(f"   outbound-call sites inside the closure: {len(hits)}")
for f, ln, w in hits[:25]:
    print(f"      {f}:{ln}  {w}")
print()

print("4. THE DECISIVE TEST: does the run's own path set a PAID seat?")
#: the launch configuration is the sandboxed wrapper with --models 6 and no
#: PANEL_ONLY, so read what the runner does with that.
for pat in (r"PANEL_ONLY", r"FREE_SEATS", r"paid", r"allow_paid"):
    found = [(m.start(), sim[max(0,m.start()-70):m.start()+90].replace("\n"," "))
             for m in re.finditer(pat, sim)]
    print(f"   '{pat}' in the runner: {len(found)} occurrence(s)")
    for _, ctx in found[:3]:
        print(f"      ...{ctx.strip()[:140]}")
