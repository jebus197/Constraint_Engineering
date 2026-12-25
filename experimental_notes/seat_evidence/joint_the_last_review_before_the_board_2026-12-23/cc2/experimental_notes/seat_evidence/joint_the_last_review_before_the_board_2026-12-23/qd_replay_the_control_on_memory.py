# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f72ab7891d9c5e9c6cb8620b26df67c91060f4c3219d5491b306b7da0143e33f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""D: put the falsifiers of an archived simulated run on bench/dm/_memory.py through the
REPAIRED falsifier control, and count how many it would stamp as mechanical faults.

The run `sim45_memory_20260908T033012Z` reviewed the file byte for byte as it is now (its
target hash b468f3e0... equals today's), so its seats' falsifiers and corrected copies are
replayed against the real current target with the real `run_discrimination_control`.
Usage: python3 -B qd_replay_the_control_on_memory.py RUN_STATE REPO_COPY [N]
Reads no key and no answer file; writes only the control's own temporary overlays.
"""
import collections, json, math, pathlib, sys, time
state, repo = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]).resolve()
limit = int(sys.argv[3]) if sys.argv[3:] else None
sys.path[:0] = [str(repo), str(repo / "bench")]
import os; os.chdir(repo)
import reference_runner_v3 as R  # noqa: E402

def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (0.0, 1.0)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 6), round(c + h, 6))

ents = json.loads(state.read_text())["registry"]["entries"]
rows, t0 = [], time.time()
for cid, e in sorted(ents.items()):
    if not ((e.get("falsifier_code") or "").strip() and (e.get("corrected_copy") or "").strip()):
        continue
    if limit is not None and len(rows) >= limit:
        break
    rec = R.run_discrimination_control(dict(e), repo_root=str(repo), target_rel="bench/dm/_memory.py")
    rows.append((cid, e.get("open_since_round"), e.get("corrected_copy_source"), rec["outcome"],
                 rec.get("baseline_verdict"), rec.get("corrected_verdict")))
    print(cid, rows[-1][1:], f"{time.time() - t0:.0f}s", flush=True)
out = collections.Counter(r[3] for r in rows)
print("outcomes:", dict(out))
n_all = len(ents)
stamped = [r for r in rows if r[3] == R.DISC_FAILED]
print(f"stamped {len(stamped)} of {n_all} findings in the registry, Wilson {wilson(len(stamped), n_all)}")
for upto in (0, 1):
    seen = [c for c, e in ents.items() if (e.get("open_since_round") or 0) <= upto]
    st = [r for r in stamped if (r[1] or 0) <= upto]
    print(f"by the end of round {upto}: {len(st)} stamped of {len(seen)} findings "
          f"-> MECHANICALLY_BROKEN fires: {len(seen) >= 6 and len(st) / max(1, len(seen)) >= 0.5}")
