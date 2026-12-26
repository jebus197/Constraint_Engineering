"""What the PANEL METRICS block (reference_runner_v3.py:20893-20951) told the reviewers, against
the same block fed with the tool count of new defects. Also: who cited the told figure, and how many
findings each seat took back in the round after it filed them.
usage: python3 -I -B keep/turn_009_told_vs_tools.py $LOGS      (reads only)"""
import json, sys, glob, os, re, collections
L = sys.argv[1]
s = json.load(open(L + '/runner_state.json'))
raw = s['raw_counts'] if isinstance(s['raw_counts'], list) else None
rho_h = s['rho_history']; gam = s['gamma_history']
RAW = [18, 12, 12, 2, 3, 5]; TOOLS = [9, 5, 3, 1, 0, 1]          # turn 6 matrix, declarations taken out
rho_t = [t / r for t, r in zip(TOOLS, RAW)]
def block(rho, rnd):
    r = rho[rnd - 1]; b3 = sum(rho[max(0, rnd - 3):rnd]) / min(3, rnd)
    g = gam[rnd - 1]
    msg = []
    if r >= 0.5: msg.append('High semantic novelty ... Continue this trajectory')
    elif r > 0 and g >= 0.30: msg.append('Moderate novelty with depletion')
    if b3 < 0.25 and rnd >= 3: msg.append('HIGH REDUNDANCY warning')
    return r, b3, msg
print('state raw_counts', raw, '| rho_history', rho_h)
for rnd in range(1, 6):
    a = block(rho_h, rnd); b = block(rho_t, rnd)
    print(f'prompt of round {rnd}: TOLD rho={a[0]:.3f} rho3={a[1]:.3f} {a[2]} | BY TOOLS rho={b[0]:.3f} rho3={b[1]:.3f} {b[2]}')
print('(gamma kept as the harness had it in both columns; a tool-count gamma was not computed)')
cite = collections.defaultdict(list)
for f in sorted(glob.glob(L + '/r[1-5]_*.json')):
    d = json.load(open(f)); t = d['response']; rnd = d['metadata']['round']
    if re.search(r'ρ̄₃\s*=\s*0\.\d+|ρ\s*=\s*0\.0+\b|redundancy warning|anti-redundancy pressure', t):
        cite[rnd].append(d['model_label'])
for k in sorted(cite): print('round', k, 'replies citing the told rho figures:', len(cite[k]), cite[k])
# withdrawals: ids a seat says it takes back, per reply
ent = s['registry']['entries']
filed = collections.Counter((e['source_model'], e['open_since_round']) for e in ent.values())
tot_w = 0; tot_f = 0
for f in sorted(glob.glob(L + '/r[1-5]_*.json')):
    d = json.load(open(f)); t = d['response']; rnd = d['metadata']['round']; seat = d['model_label']
    ids = set()
    for m in re.finditer(r'withdr\w*', t, flags=re.I):
        w = t[max(0, m.start() - 160):m.end() + 120]
        # ids named as withdrawn stand before a "(" or "—"/":" near the word; take ids in the same sentence only
        sent = re.split(r'(?<=[.!?])\s|\n', t[max(0, m.start() - 160):m.start()])[-1] + t[m.start():m.end() + 90].split('\n')[0]
        for i in re.findall(r'\b(?:[A-Za-z0-9]+-SIM_)?(?:CC2R\d_)?(F\d{3}|C00\d\d)\b', sent):
            ids.add(i)
    prev = filed.get((seat, rnd - 1), 0)
    print(f'r{rnd} {seat:13s} filed in r{rnd-1}: {prev}  ids near "withdraw": {sorted(ids)}')
    tot_f += prev
print('entries filed in rounds 0-4:', sum(v for (m, r), v in filed.items() if r <= 4), '| round_withdrawals recorded by the harness:', [w['recorded'] for w in s['round_withdrawals']])
