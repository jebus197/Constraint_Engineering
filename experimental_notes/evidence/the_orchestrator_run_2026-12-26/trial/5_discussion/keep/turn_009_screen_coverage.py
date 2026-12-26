"""How much of what the reviewers wrote was ever on the orchestrator's screen?
usage: python3 -I -B keep/turn_009_screen_coverage.py $LOGS
Screen = every tool_result in orchestrator/turn_00[1-8]_stream.jsonl. A reply is cut into
40-character pieces (whitespace collapsed); a piece counts as seen if it stands on the screen.
Reads only; writes nothing."""
import json, sys, glob, os, re
L = sys.argv[1]
def norm(t): return re.sub(r'\s+', ' ', t.replace('⏎', ' ').replace('\\n', ' '))
screen = {}
for p in sorted(glob.glob(L + '/orchestrator/turn_00[1-8]_stream.jsonl')):
    turn = int(os.path.basename(p)[5:8]); buf = []
    for line in open(p, errors='replace'):
        try: o = json.loads(line)
        except Exception: continue
        m = o.get('message')
        if o.get('type') == 'user' and isinstance(m, dict) and isinstance(m.get('content'), list):
            for b in m['content']:
                if b.get('type') == 'tool_result':
                    c = b.get('content')
                    if isinstance(c, list): c = ' '.join(x.get('text', '') for x in c if isinstance(x, dict))
                    buf.append(str(c))
    screen[turn] = norm(' '.join(buf))
allscreen = ' '.join(screen.values())
N = 40
tot = seen = 0; per_round = {}
rows = []
for f in sorted(glob.glob(L + '/r[0-9]_*.json')):
    d = json.load(open(f)); t = norm(d['response']); rnd = d['metadata']['round']
    pieces = [t[i:i + N] for i in range(0, len(t) - N + 1, N)]
    s = sum(1 for p in pieces if p in allscreen)
    tot += len(pieces); seen += s
    a = per_round.setdefault(rnd, [0, 0]); a[0] += s; a[1] += len(pieces)
    rows.append((os.path.basename(f)[:18], len(d['response']), round(100 * s / max(1, len(pieces)), 1)))
for r in rows: print(r)
for k, v in sorted(per_round.items()): print('round', k, 'seen %.1f%%' % (100 * v[0] / v[1]), v)
print('ALL: pieces %d, seen %d = %.1f%%' % (tot, seen, 100 * seen / tot))
# what the round files hold (10000-char cap)
cap = full = 0
for f in sorted(glob.glob(L + '/round_0[0-9].json')):
    d = json.load(open(f))
    cap += sum(len(v) for v in d['model_responses'].values())
print('round files hold %d chars of reply text; reply files hold %d' % (cap, sum(r[1] for r in rows)))
