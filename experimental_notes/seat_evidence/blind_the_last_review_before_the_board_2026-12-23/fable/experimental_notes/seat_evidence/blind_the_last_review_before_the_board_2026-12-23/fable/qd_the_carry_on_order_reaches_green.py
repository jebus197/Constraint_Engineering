# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 7bd1cf8e613bfefb346d5affa9f6598a7844911403897ceabc81ff343a6084ac
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Seat `fable`. QUESTION D -- does the carry-on order reach a green board, and only a
true one? REAL `suite_record.chunks_to_run`, `coverage_gap` and `stitched_counts`, driven
over EVERY ledger of up to N rows (argument; default 4) for a 3-chunk board (rows: chunk 1..3 x digest OLD/NOW x
passed/failed/unknown = 18 kinds).

For each ledger, the carry-on order at digest NOW is asked for, every chunk in it is
"run" and passes at NOW (appended as a row), and then the checks the chunked runner makes
before it writes GREEN are applied: coverage_gap == "" and the stitched count covers every
chunk with 0 red.

  P1  a chunk LEFT OUT of the order has a PASSED row at NOW as its latest row at NOW.
  P2  after the order is run green, the record checks say GREEN-able.
  P3  with the order NOT run, the checks say GREEN-able ONLY IF every chunk's latest row
      at NOW is a pass (no green over a chunk that has not passed on these files).
FALSIFIED is printed iff any ledger breaks P1, P2 or P3.
"""
import importlib.util, itertools, json, pathlib, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parents[4]
spec = importlib.util.spec_from_file_location("sr_real", REPO / "scripts/suite_record.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
N, SIZE, POP, NOW, OLD = 3, 6, "board", "d-now", "d-old"
KW = dict(n_chunks=N, chunk_size=SIZE, population=POP)
def row(i, digest, how):
    r = {"index": i, "digest": digest, "population": POP, "chunk_size": SIZE, "n_chunks": N,
         "counts": {"passed": 5} if how == "p" else ({"passed": 4, "failed": 1} if how == "f" else {}),
         "elapsed": 1.0}
    if how == "u":
        r["unknown"] = True
    return r
KINDS = [(i, d, h) for i in (1, 2, 3) for d in (NOW, OLD) for h in "pfu"]
led = pathlib.Path(tempfile.mkdtemp()) / "coverage.jsonl"
def write(rows): led.write_text("".join(json.dumps(r) + "\n" for r in rows))
def greenable():
    if S.coverage_gap(digest=NOW, path=led, **KW):
        return False
    st, covered, _ = S.stitched_counts(digest=NOW, path=led, **KW)
    return bool(st) and covered == N and not any(st.get(k) for k in ("failed", "error", "errors"))
bad = {"P1": 0, "P2": 0, "P3": 0}; n = 0; first = {}
for L in range(0, int(sys.argv[1]) + 1 if len(sys.argv) > 1 else 5):
    for combo in itertools.product(KINDS, repeat=L):
        n += 1
        rows = [row(*k) for k in combo]
        write(rows)
        latest = {}
        for i, d, h in combo:
            if d == NOW:
                latest[i] = h
        order = S.chunks_to_run(start=1, digest=NOW, path=led, **KW)
        if any(latest.get(i) != "p" for i in set(range(1, N + 1)) - set(order)):
            bad["P1"] += 1; first.setdefault("P1", (combo, order))
        if greenable() and any(latest.get(i) != "p" for i in range(1, N + 1)):
            bad["P3"] += 1; first.setdefault("P3", (combo, order))
        write(rows + [row(i, NOW, "p") for i in order])
        if not greenable() or S.chunks_to_run(start=1, digest=NOW, path=led, **KW):
            bad["P2"] += 1; first.setdefault("P2", (combo, order))
print(f"ledgers tried: {n}")
print("broken:", bad)
for k, v in first.items():
    print(f"  first {k}: rows={v[0]} order={v[1]}")
if any(bad.values()):
    print("FALSIFIED")
else:
    print("the carry-on order reaches a green board, and no green is offered over a chunk "
          "that has not passed on these files")
