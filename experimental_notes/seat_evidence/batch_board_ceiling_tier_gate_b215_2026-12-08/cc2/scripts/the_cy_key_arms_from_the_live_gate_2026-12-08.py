# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'batch_board_ceiling_tier_gate_b215_2026-12-08', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b54e368b6934d77d730bba7a1513a03bf7b0536e1f907e22223542aec4510d10
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""B215's open item: every ablation arm DERIVED FROM THE LIVE GATE at run time.

DESTINATION `scripts/`. Written 2026-12-08 by a panel seat.

WHAT IS NEW AGAINST `scripts/which_cy_refusal_key_survives_2026-11-23.py`,
which already loads the live gate into a fresh temporary state file per run:
  1. ARMS AS EXPLICIT FLAGS {overlap, idle, ceiling}, all 8 subsets, plus the
     RETIRED pid-set key. The sibling's `configure()` tests `"c" not in
     candidate`, and the word "ceiling" contains a "c", so no arm of the form
     overlap+ceiling-without-idle can be expressed through it. That arm is
     the one the composability rule needs: the shipped form must beat it.
  2. S6b: pid reuse WITH an observed idle between the 2 activities. S6 (no
     idle) is unclosable by any key over observed pid sets; S6b is the part
     of that residual the idle signal DOES close, and it is the only scenario
     here on which the idle mechanism earns its place.
  3. --shape-b: SHAPE B GENERATED ON PURPOSE with real processes -- a stable
     parent plus sub-second children, every cmdline matching the gate's own
     `pytest.*bench/tests` pattern -- observed through the gate's real
     `runner_processes()`, restricted to this tree so a concurrent board on
     the machine cannot leak in. Then the cc2 Q5 differential: the RETIRED key
     and the SHIPPED key must DISAGREE on shape B and agree on shape A.
No static variant file exists: each arm is the loaded module with attributes
replaced, and the gate's state file is a fresh temporary path per arm.
"""
from __future__ import annotations

import argparse
import importlib.util
import itertools
import os
import pathlib
import subprocess
import sys
import tempfile
import time

REPO = pathlib.Path(__file__).resolve().parents[1]
GATE = pathlib.Path(os.environ.get("CDSFL_CY_GATE_PATH")
                    or REPO / "hooks" / "cy_monitor_gate.py")
_SIB = REPO / "scripts" / "which_cy_refusal_key_survives_2026-11-23.py"
IDLE = "IDLE"


def _load(path, name, state=None):
    if state is not None:
        os.environ["CDSFL_CY_STATE"] = str(state)
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    if state is not None:
        assert str(m.state_path()) == str(state), "state override not in force"
    return m


def arm(state, overlap=True, idle=True, ceiling=True, retired=False):
    """The LIVE gate with mechanisms removed. Never a copy of its rule."""
    m = _load(GATE, "cy_gate_arm", state)
    if not ceiling:
        m.MAX_REFUSALS_PER_SESSION = 10 ** 9
    if not idle:
        m.note_idle = lambda: None
    if retired:                 # the pre-B209 key: session + exact observed set
        m.refusal_key = (lambda p, l, u, pids, _m=m:
                         f"{(p or {}).get('session_id') or ''}|"
                         + ",".join(_m.observed_set(l, u, pids)))
    elif not overlap:
        orig = m.refusal_key

        def no_overlap(p, l, u, pids, _o=orig, _m=m):
            before = int(_m._read_state().get("epoch") or 0)
            k = _o(p, l, u, pids)
            st = _m._read_state()
            if int(st.get("epoch") or 0) != before:
                st["epoch"] = before
                _m._write_state(st)
                k = f"{(p or {}).get('session_id') or ''}|e{before}"
            return k
        m.refusal_key = no_overlap
    return m


def drive(flags, observations):
    with tempfile.TemporaryDirectory() as td:
        m = arm(pathlib.Path(td) / "state.json", **flags)
        out = []
        for obs in observations:
            if obs is IDLE:
                m.note_idle()
                out.append({"obs": "idle", "refuse": False})
                continue
            r, n, tot = m.decide({"session_id": "s"}, [], [], obs)
            out.append({"obs": obs, "refuse": r, "n": n, "total": tot,
                        "key": m._read_state().get("key")})
        return out


def s6b(flags):
    t = drive(flags, [["500"]] * 61 + [IDLE] + [["500", "900"]] * 3)
    b = t[62:]
    return all(r["refuse"] for r in b), f"B refused={[r['refuse'] for r in b]}"


def scored():
    sib = _load(_SIB, "_sib_scenarios")
    arms = {}
    for o, i, c in itertools.product((0, 1), repeat=3):
        lab = "+".join(x for x, f in (("overlap", o), ("idle", i),
                                      ("ceiling", c)) if f) or "session-only"
        arms[lab] = dict(overlap=bool(o), idle=bool(i), ceiling=bool(c))
    # The sibling's scenarios call ITS run(); route them through our arms.
    rows = {}
    for lab, fl in arms.items():
        sib.run = lambda cand, obs, _fl=fl: [
            {k: v for k, v in r.items()} | {"n": r.get("n", 0)}
            for r in drive(_fl, obs)]
        rows[lab] = {s["key"]: s["fn"]("")[0] for s in sib.SCENARIOS}
        rows[lab]["S6b"] = s6b(fl)[0]
    return rows


def _tree_pids(root_pid):
    out = subprocess.run(["pgrep", "-P", str(root_pid)], capture_output=True,
                         text=True).stdout.split()
    acc = {str(root_pid)}
    for p in out:
        acc |= _tree_pids(p)
    return acc


def observe_shape(kind, spacing, polls):
    """Real processes, observed through the gate's real runner_processes()."""
    g = _load(GATE, "cy_gate_probe")
    tag = "bench/tests/__shape_probe__"
    child = f"import time; time.sleep(0.12)  # pytest {tag}"
    parent_src = ("import subprocess,sys,time\n"
                  f"end=time.time()+{spacing*polls+3}\n"
                  "while time.time()<end:\n"
                  + ("    subprocess.run([sys.executable,'-c',%r])\n" % child
                     if kind == "B" else "    time.sleep(0.2)\n"))
    p = subprocess.Popen([sys.executable, "-c", parent_src,
                          "pytest", tag])
    time.sleep(0.4)
    seen = []
    try:
        for _ in range(polls):
            mine = _tree_pids(p.pid)
            seen.append(sorted(x for x in g.runner_processes() if x in mine))
            time.sleep(spacing)
    finally:
        p.kill()
        p.wait()
    return [s for s in seen if s]


def differential(seen):
    out = {}
    for lab, fl in (("RETIRED pid-set key", dict(retired=True)),
                    ("SHIPPED key", {})):
        t = drive(fl, seen)
        keys = [r["key"] for r in t]
        out[lab] = (sum(a != b for a, b in zip(keys, keys[1:])), t[-1]["n"])
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--shape-b", action="store_true")
    a = ap.parse_args(argv)
    rows = scored()
    keys = list(next(iter(rows.values())))
    print("arm".ljust(26) + "".join(k.ljust(5) for k in keys) + "score")
    for lab, r in rows.items():
        print(lab.ljust(26) + "".join(("P" if r[k] else "F").ljust(5)
                                      for k in keys) + f"{sum(r.values())}/{len(keys)}")
    shipped = rows["overlap+idle+ceiling"]
    dom = {lab: all(shipped[k] >= r[k] for k in keys) and shipped != r
           for lab, r in rows.items() if lab != "overlap+idle+ceiling"}
    print("shipped strictly dominates (Pareto, per scenario):",
          "ALL" if all(dom.values()) else
          "NOT " + ", ".join(k for k, v in dom.items() if not v))
    if a.shape_b:
        for kind in ("A", "B"):
            for sp in (0.05, 0.5):
                seen = observe_shape(kind, sp, 60 if sp < 0.1 else 20)
                d = differential(seen)
                distinct = len({tuple(s) for s in seen})
                agree = (d["RETIRED pid-set key"][0] > 0) == (d["SHIPPED key"][0] > 0)
                print(f"shape {kind} spacing {sp}s: {len(seen)} non-empty polls, "
                      f"{distinct} distinct sets | key changes retired="
                      f"{d['RETIRED pid-set key'][0]} shipped={d['SHIPPED key'][0]}"
                      f" | final n retired={d['RETIRED pid-set key'][1]} "
                      f"shipped={d['SHIPPED key'][1]} | "
                      + ("AGREE (vacuous on this shape)" if agree
                         else "DISAGREE (discriminates)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
