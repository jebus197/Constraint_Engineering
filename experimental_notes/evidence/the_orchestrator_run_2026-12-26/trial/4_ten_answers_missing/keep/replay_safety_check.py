"""Orchestrator-SIM, turn 1 (2026-12-26). Reads only; writes nothing. Run: python3 -I keep/replay_safety_check.py <run dir>
Replays, on the recorded replies of b20_memory, (1) the runner's `_safety_check` as it stands and
(2) the same function with 1 added branch that applies the project's own substance test, then the
live-seat count and the quiet window that follow from each. Functions are lifted from the run's own
source by name, not retyped, except the 1 added branch.
"""
import ast, json, re as _re, sys, glob
RUN = sys.argv[1].rstrip('/')
LOGS = glob.glob(RUN + '/bench/logs/orchestrator_sim_*')[0]
def lift(path, names, ns):
    src = open(path, encoding='utf-8').read()
    for node in ast.parse(src).body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            exec(compile(ast.Module([node], []), path, 'exec'), ns)
        if isinstance(node, ast.Assign) and any(getattr(t, 'id', '') in names for t in node.targets):
            exec(compile(ast.Module([node], []), path, 'exec'), ns)
    return ns
logged = []
from typing import Dict, Optional
R = lift(RUN + '/bench/reference_runner_v3.py', {'_safety_check', 'required_quiet_run', 'live_seat_count'},
         {'Dict': Dict, 'Optional': Optional, '_log': logged.append})
E = lift(RUN + '/bench/experiment_11_orchestrator.py', {'verdict_is_substantive', '_CONCLUSIVE_SHORT_RE'}, {'_re': _re})
vis = E['verdict_is_substantive']
def repaired_safety_check(responses):
    """`_safety_check` with ONE branch added; the 2 existing branches are kept as they are."""
    if not responses:
        return "all_models_failed"
    for label, text in list(responses.items()):
        if len(text.strip()) < 50:
            responses.pop(label, None)
        elif "[MODEL_REFUSED" in text:
            responses.pop(label, None)
        elif vis(text):                                   # <-- the added branch
            responses.pop(label, None)
    if not responses:
        return "all_models_failed"
    return None
state = json.load(open(LOGS + '/runner_state.json'))
raw, crit = state['raw_counts_per_model'], state['novel_critical_history']
def gate(r, responses):
    n = R['live_seat_count'](r, {m: c for m, c in raw.items() if m in responses}) or None
    W = R['required_quiet_run'](3, 6, n)
    cs = crit[:r + 1]
    return n, W, (len(cs) >= W and all(c == 0 for c in cs[-W:])) if r >= 3 else 'too early'
print('settled novel-critical series:', crit)
for r in range(6):
    resp = json.load(open(LOGS + f'/round_{r:02d}.json'))['model_responses']
    a = dict(resp); pa = R['_safety_check'](a)
    b = dict(resp); pb = repaired_safety_check(b)
    print(f'round {r}: AS IT STANDS kept {len(a)}/6 -> n_live, window, quiet side met = {gate(r, a)} | '
          f'WITH THE BRANCH kept {len(b)}/6 -> {gate(r, b)}')
real = [json.load(open(f))['response'] for f in sorted(glob.glob(LOGS + '/r[0-9]_*.json'))]
kept_real = sum(1 for t in real if len(t) > 100 and not vis(t)); n_real = sum(1 for t in real if len(t) > 100)
print(f'real replies (over 100 chars) the added branch would keep: {kept_real} of {n_real}')
print('--- attempts to break it ---')
notice = [t for t in real if len(t) <= 100][0]
print('the notice:', repr(notice), 'len', len(notice.strip()), '| line 14898 tests len < 50 ->', len(notice.strip()) < 50)
six = {f'S{i}': notice for i in range(6)}
a = dict(six); b = dict(six)
print('all 6 seats send the notice: as it stands ->', R['_safety_check'](a), f'(kept {len(a)}) | with the branch ->', repaired_safety_check(b), f'(kept {len(b)})')
for t in ("You've hit your limit · resets 11am (America/Los_Angeles)", "NO FINDINGS", "**VERDICT:** nothing new this round.",
          "Nothing new this round.", "x" * 800, notice + " " * 900):
    a = {'S': t, 'T': real[0]}; b = dict(a); R['_safety_check'](a); repaired_safety_check(b)
    print(f'   {t[:58]!r:62} len {len(t.strip()):4d}: as it stands kept={"S" in a} | with the branch kept={"S" in b}')
