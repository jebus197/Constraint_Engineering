# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: d1661574b4991cab0cf4e5e0cbb192c7ad7cc39aec9ea9289a9f53ed0dc3e382
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QF7. THE 2 READERS THAT WERE "MADE FASTER": IS THE NEW ANSWER THE OLD ANSWER?

1. `scripts/task_list_markers.py:body_bounds`. The old body is rebuilt from the minus line
   of the diff -- `return start, min(nxt, next_section_start(lines, start))` -- and compared
   with the new one for EVERY entry of the real task list, then on made-up lists.
2. `scripts/note_vagueness_lint.py:_collapse_ws`, now behind `functools.lru_cache`. The old
   function is the new one's own `__wrapped__`. Compared directly on every note, and
   through the only caller chain that uses it, `split_reported_terms`, with the cache in
   place and with it taken out.
Reads only. Exit 1 on any difference.
"""
import pathlib
import random
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qf_common as Q
import task_list_markers as tlm

before = Q.real_digests()
bad = 0


def old_body_bounds(lines, starts, n):
    start = starts[n]
    nxt = starts[n + 1] if n + 1 < len(starts) else len(lines)
    return start, min(nxt, tlm.next_section_start(lines, start))


lines = Q.REAL_LIST.read_text().splitlines()
entries = tlm.parse_entries(Q.REAL_LIST)
starts = [e.line_no - 1 for e in entries]
t0 = time.perf_counter(); old = [old_body_bounds(lines, starts, n) for n in range(len(starts))]
t1 = time.perf_counter(); new = [tlm.body_bounds(lines, starts, n) for n in range(len(starts))]
t2 = time.perf_counter()
diff = [(entries[n].ident, o, w) for n, (o, w) in enumerate(zip(old, new)) if o != w]
sup = [i for i, l in enumerate(lines) if l.startswith(tlm.SUPPLEMENTARY)]
print(f"1. body_bounds on the real list: {len(starts)} entries compared, {len(diff)} differ {diff[:3]}")
print(f"   the list has {len(lines)} lines; `{tlm.SUPPLEMENTARY}` opens line(s) {sup}; entries "
      f"whose body is cut there and not at the next heading: "
      f"{sum(1 for n, (s, e) in enumerate(new) if e != (starts[n + 1] if n + 1 < len(starts) else len(lines)))}")
print(f"   old {1000 * (t1 - t0):.1f} ms, new {1000 * (t2 - t1):.1f} ms for all {len(starts)}")
bad += bool(diff)
rng = random.Random(20261224)
trials = differ = 0
for _ in range(20000):
    n_lines = rng.randint(0, 40)
    ls = [tlm.SUPPLEMENTARY + " x" if rng.random() < 0.12 else "**B1. t** text" if rng.random() < 0.3
          else "text" for _ in range(n_lines)]
    st = sorted(rng.sample(range(n_lines), rng.randint(0, min(6, n_lines)))) if n_lines else []
    for n in range(len(st)):
        trials += 1
        differ += old_body_bounds(ls, st, n) != tlm.body_bounds(ls, st, n)
print(f"   made-up lists: {trials} (list, entry) pairs compared, {differ} differ")
bad += bool(differ)

import note_vagueness_lint as nvl

assert hasattr(nvl._collapse_ws, "__wrapped__"), "the function is not behind a cache in this copy"
plain = nvl._collapse_ws.__wrapped__
notes = sorted((Q.REPO / "experimental_notes").glob("*.md"))
n = d = 0
for p in notes:
    text = p.read_text(encoding="utf-8", errors="ignore")
    n += 1
    d += nvl._collapse_ws(text) != plain(text)
print(f"2. _collapse_ws, cached against its own uncached body: {n} notes compared, {d} differ")
bad += bool(d)
a = nvl._collapse_ws("a  b")
b = nvl._collapse_ws("a  b")
print(f"   the index list handed to 2 callers of the same text is 1 object: {a[1] is b[1]} "
      f"(a caller that changed it would change it for the next; its 1 caller only reads it)")

budget, t0, m, dd, slow = 150.0, time.perf_counter(), 0, 0, []
cached = nvl._collapse_ws
for p in notes[::7]:
    if time.perf_counter() - t0 > budget:
        break
    try:
        nvl._collapse_ws = cached
        ta = time.perf_counter(); with_cache = nvl.split_reported_terms(p)
        tb = time.perf_counter()
        nvl._collapse_ws = plain
        without = nvl.split_reported_terms(p)
        tc = time.perf_counter()
    finally:
        nvl._collapse_ws = cached
    m += 1
    dd += with_cache != without
    slow.append((tc - tb, tb - ta, p.name))
slow.sort(reverse=True)
print(f"   split_reported_terms, cache in place against cache taken out: {m} notes compared "
      f"(every 7th of {len(notes)}, {time.perf_counter() - t0:.0f} s), {dd} differ")
if slow:
    print(f"   slowest without the cache: {slow[0][0]:.2f} s, the same note with it: {slow[0][1]:.2f} s ({slow[0][2][:60]})")
bad += bool(dd)
Q.guard(before)
if bad:
    print("FALSIFIED")
    raise SystemExit(1)
print("NOT FALSIFIED: old equals new everywhere it was compared")
