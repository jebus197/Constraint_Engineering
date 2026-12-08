# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_board_ceiling_tier_gate_b215_2026-12-08', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9c705599db77be6dd864d525b7405e4bdd5af8a83cb46119b1023ef404f63915
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""B215's remaining item: 1 producer that DERIVES every ablation arm from the live gate.

DESTINATION `scripts/`. Written 2026-12-08 on the panel round (seat fable, Q3).

WHAT IT IS. `hooks/cy_monitor_gate.py` ships 3 mechanisms in its refusal budget:
the disjoint-set epoch advance inside `refusal_key` (OVERLAP), the observed-idle
epoch advance `note_idle` (IDLE) and `MAX_REFUSALS_PER_SESSION` (CEILING). This
file scores the FULL 2^3 lattice of those 3 -- 8 arms -- plus the RETIRED key of
entry B209, `session_id + "|" + str(pids)`. Every arm is the live module loaded
fresh, with named attributes replaced at run time. There is no variant file.

WHY THE FULL LATTICE AND NOT 5 ARMS. `which_cy_refusal_key_survives_2026-11-23.py`
selects mechanisms with `"c" not in candidate`, and the word `ceiling` contains
`c`, so OVERLAP+CEILING without IDLE cannot be expressed there and was never
scored. The composability standard asks whether a SMALLER composition performs
as well as the shipped one; that question needs the arm that was inexpressible.

THE ARMS CANNOT DRIFT SILENTLY. A run-time patch of a name the gate no longer
reads would leave the arm equal to the shipped gate while the table still
called it an ablation -- the defect B215's own amendment records under item 4,
2 arms that were HEAD under 2 labels. So before any arm runs, `bind()` requires
that each patched name exists AND that the deciding path reads it
(`decide.__code__.co_names`, `main.__code__.co_names`), and after the table is
built `differential()` requires every single-mechanism ablation to DISAGREE with
the shipped arm on at least 1 scenario. An ablation that agrees everywhere is
reported VACUOUS and the exit code is 1.

THE 2 SHAPES ARE GENERATED, NOT WAITED FOR. Shape B (a stable primary plus
churning sub-second children) does not occur during a plain commit board, so
observing whatever is running yields shape A only. `generate()` spawns real
processes whose command lines match the gate's own `_RUNNER_PATTERNS`, polls the
gate's own `runner_processes()`, and keeps only the pids this file spawned, so
another seat's pytest on the same host cannot enter the observation. The same
recorded sequence is then replayed through every arm.

THE STATE FILE IS A FRESH TEMPORARY DIRECTORY PER ARM PER SCENARIO, asserted
before any call, so no verdict depends on a session's accumulated refusals and
the live session's budget is never spent.

S6, S6T AND S7. S6 is 2 activities whose pid sets overlap through pid reuse. It
is kept and expected to fail for every arm. S6T is the same 2 activities
observed as (pid, start time) pairs: a reused pid has a later start time, so the
pairs are disjoint. It is fed to the UNMODIFIED gate, whose `observed_set`
treats a pid as an opaque token. S7 is 2 activities sharing 1 genuinely live
process, which (pid, start time) cannot separate either. This file measures
those 3; it changes nothing in the gate.

Exit 0 when the arms are bound, every ablation is non-vacuous and the retired
key disagrees with the shipped form on a generated shape B. Exit 1 otherwise.
"""
from __future__ import annotations

import argparse
import importlib.util
import itertools
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import threading
import time

REPO = pathlib.Path(__file__).resolve().parents[1]
GATE = pathlib.Path(os.environ.get("CDSFL_CY_GATE_PATH")
                    or REPO / "hooks" / "cy_monitor_gate.py")
IDLE = "IDLE"
MECHANISMS = ("overlap", "idle", "ceiling")
RETIRED = "RETIRED (B209 key)"

#: name patched -> the function whose code must READ it, for the arm to be real
_READ_BY = {"refusal_key": "decide",
            "MAX_REFUSALS_PER_SESSION": "decide",
            "note_idle": "main",
            "decide": "main"}


def load_gate(state: pathlib.Path):
    os.environ["CDSFL_CY_STATE"] = str(state)
    spec = importlib.util.spec_from_file_location("cy_gate_ablated", GATE)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert str(m.state_path()) == str(state), (
        f"CDSFL_CY_STATE is not in force ({m.state_path()}); refusing to run, "
        f"because the arms would spend the live session's refusal budget")
    return m


def bind(m) -> list[str]:
    """Refuse an arm whose patch the deciding path would not read."""
    problems = []
    for name, reader in _READ_BY.items():
        if not hasattr(m, name):
            problems.append(f"the gate defines no `{name}`")
            continue
        fn = getattr(m, reader, None)
        if fn is None or name not in fn.__code__.co_names:
            problems.append(f"`{reader}` does not read `{name}`")
    for name in ("observed_set", "spend", "session_spent", "_read_state",
                 "_write_state", "runner_processes", "_RUNNER_PATTERNS",
                 "MAX_REFUSALS"):
        if not hasattr(m, name):
            problems.append(f"the gate defines no `{name}`")
    return problems


def configure(m, arm) -> None:
    """`arm` is a frozenset of MECHANISMS kept, or RETIRED."""
    if arm == RETIRED:
        def _retired(payload, live, unwatched, pids):
            sess = str((payload or {}).get("session_id") or "")
            return sess + "|" + str(m.observed_set(live, unwatched, pids))
        m.refusal_key = _retired
        m.note_idle = lambda: None
        m.MAX_REFUSALS_PER_SESSION = 10 ** 9
        return
    if "ceiling" not in arm:
        m.MAX_REFUSALS_PER_SESSION = 10 ** 9
    if "overlap" not in arm:
        _orig = m.refusal_key

        def _no_overlap(payload, live, unwatched, pids, _o=_orig):
            before = int(m._read_state().get("epoch") or 0)
            k = _o(payload, live, unwatched, pids)
            st = m._read_state()
            if int(st.get("epoch") or 0) != before:
                st["epoch"] = before
                m._write_state(st)
                k = f"{str((payload or {}).get('session_id') or '')}|e{before}"
            return k
        m.refusal_key = _no_overlap
    if "idle" not in arm:
        m.note_idle = lambda: None


def run(arm, observations) -> list[dict]:
    with tempfile.TemporaryDirectory() as td:
        m = load_gate(pathlib.Path(td) / "state.json")
        problems = bind(m)
        assert not problems, "ARMS NOT DERIVABLE FROM THIS GATE: " + "; ".join(problems)
        configure(m, arm)
        trace = []
        for obs in observations:
            if obs == IDLE:
                m.note_idle()
                trace.append({"obs": IDLE, "refuse": False})
                continue
            refuse, used, total = m.decide({"session_id": "s"}, [], [], list(obs))
            trace.append({"obs": list(obs), "refuse": refuse, "n": used,
                          "total": total})
        return trace


# ------------------------------------------------------------ generated shapes

_SLEEPER = "import sys,time; time.sleep(float(sys.argv[1]))"


def _spawn(seconds: float) -> subprocess.Popen:
    #: The trailing words exist only so `pgrep -f` matches the gate's own
    #: pattern `pytest.*bench/tests`. Nothing under bench/tests is executed.
    return subprocess.Popen([sys.executable, "-c", _SLEEPER, str(seconds),
                             "pytest", "bench/tests/cdsfl_generated_shape"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def generate(shape: str, polls: int, spacing: float) -> dict:
    """Spawn shape A or B for real and poll the gate's own detector."""
    with tempfile.TemporaryDirectory() as td:
        m = load_gate(pathlib.Path(td) / "state.json")
        problems = bind(m)
        assert not problems, "; ".join(problems)
        mine: set[str] = set()
        procs: list[subprocess.Popen] = []
        stop = threading.Event()
        primary = _spawn(3600)
        procs.append(primary)
        mine.add(str(primary.pid))

        def churn():
            while not stop.is_set():
                c = _spawn(0.30)                 # a SUB-SECOND child
                procs.append(c)
                mine.add(str(c.pid))
                c.wait()
                stop.wait(0.20)

        t = threading.Thread(target=churn, daemon=True)
        if shape == "B":
            t.start()
        time.sleep(0.4)
        seq, foreign = [], set()
        t0 = time.time()
        try:
            for _ in range(polls):
                seen = m.runner_processes()
                foreign |= {p for p in seen if p not in mine}
                seq.append(sorted(p for p in seen if p in mine))
                time.sleep(spacing)
        finally:
            stop.set()
            if shape == "B":
                t.join(timeout=5)
            for p in procs:
                if p.poll() is None:
                    p.kill()
                p.wait()
        keys = [str(s) for s in seq]
        return {"shape": shape, "spacing": spacing, "polls": polls,
                "seconds": round(time.time() - t0, 1),
                "primary_in_every_poll": all(str(primary.pid) in s for s in seq),
                "distinct_keys": len(set(keys)),
                "key_changes": sum(a != b for a, b in zip(keys, keys[1:])),
                "foreign_pids_excluded": len(foreign),
                "children_spawned": len(procs) - 1,
                "seq": seq}


# ------------------------------------------------------------------- scenarios

def _released(trace):
    return [i for i, r in enumerate(trace) if r["obs"] != IDLE and not r["refuse"]]


def _anti_trap(obs):
    def oracle(arm):
        rel = _released(run(arm, obs))
        return bool(rel), (f"released at event {rel[0]}" if rel
                           else f"NEVER released in {len(obs)} events")
    return oracle


def _protection(first, second):
    def oracle(arm):
        b = run(arm, first + second)[len(first):]
        return all(r["refuse"] for r in b), f"B refused={[r['refuse'] for r in b]}"
    return oracle


def synthetic() -> list[dict]:
    flap = []
    for i in range(200):
        flap.append(["70507", str(80000 + i)])
        if i % 5 == 4:
            flap.append(IDLE)
    return [
        {"key": "S3", "prop": "ANTI-TRAP", "why": "fully disjoint observations",
         "fn": _anti_trap([[str(100 + i)] for i in range(400)])},
        {"key": "S4", "prop": "ANTI-TRAP", "why": "detector flaps to idle mid-run",
         "fn": _anti_trap(flap)},
        {"key": "S5", "prop": "PROTECTION",
         "why": "2 back-to-back activities, no idle between",
         "fn": _protection([["500"]] * 61, [["900"]] * 3)},
        {"key": "S5I", "prop": "PROTECTION",
         "why": "2 activities with the SAME pid set and an observed idle between",
         "fn": _protection([["500"]] * 61 + [IDLE], [["500"]] * 3)},
        {"key": "S6", "prop": "PROTECTION",
         "why": "2 activities overlapping through PID REUSE, bare pids",
         "fn": _protection([["500"]] * 61, [["500", "900"]] * 3)},
        {"key": "S6T", "prop": "PROTECTION",
         "why": "the same 2 activities observed as (pid, start time)",
         "fn": _protection([["500@t1"]] * 61, [["500@t2", "900@t2"]] * 3)},
        {"key": "S7", "prop": "PROTECTION",
         "why": "2 activities SHARING 1 live process, as (pid, start time)",
         "fn": _protection([["500@t1"]] * 61, [["500@t1", "900@t2"]] * 3)},
    ]


def arms() -> list:
    out = []
    for k in range(len(MECHANISMS) + 1):
        for c in itertools.combinations(MECHANISMS, k):
            out.append(frozenset(c))
    return out + [RETIRED]


def label(arm) -> str:
    if arm == RETIRED:
        return RETIRED
    if arm == frozenset(MECHANISMS):
        return "overlap+idle+ceiling SHIPPED"
    return "+".join(x for x in MECHANISMS if x in arm) or "none (session-only)"


def differential(rows: dict, keys: list[str]) -> list[dict]:
    """cc2's Q5 rule: present and absent must DISAGREE, else vacuity."""
    shipped = label(frozenset(MECHANISMS))
    out = []
    for mech in MECHANISMS:
        abl = label(frozenset(MECHANISMS) - {mech})
        diff = [k for k in keys if rows[shipped][k]["pass"] != rows[abl][k]["pass"]]
        out.append({"pair": f"SHIPPED vs without {mech}", "disagree_on": diff,
                    "vacuous": not diff})
    diff = [k for k in keys if rows[shipped][k]["pass"] != rows[RETIRED][k]["pass"]]
    out.append({"pair": "SHIPPED vs RETIRED", "disagree_on": diff,
                "vacuous": not diff})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--polls", type=int, default=66,
                    help="polls per generated shape; must exceed MAX_REFUSALS")
    ap.add_argument("--no-generate", action="store_true",
                    help="synthetic scenarios only: spawns nothing, runs in seconds")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    scen = synthetic()
    gen = []
    if not a.no_generate:
        gen = [generate("A", a.polls, 0.05), generate("B", a.polls, 0.05),
               generate("B", a.polls, 0.5)]
        for i, g in enumerate(gen):
            g["key"] = f"G{g['shape']}@{g['spacing']}"
            scen.insert(i, {"key": g["key"], "prop": "ANTI-TRAP",
                            "why": f"GENERATED shape {g['shape']}, real processes, "
                                   f"{g['polls']} polls at {g['spacing']} s",
                            "fn": _anti_trap(g["seq"])})
    keys = [s["key"] for s in scen]
    rows = {label(arm): {s["key"]: dict(zip(("pass", "note"), s["fn"](arm)))
                         for s in scen} for arm in arms()}
    diffs = differential(rows, keys)
    shipped = label(frozenset(MECHANISMS))
    passed = {lab: {k for k in keys if rows[lab][k]["pass"]} for lab in rows}
    #: Pareto dominance on the SET of scenarios passed, never on a count.
    not_dominated = sorted(lab for lab in rows if lab != shipped
                           and not passed[lab] < passed[shipped])
    equal = sorted(lab for lab in rows if lab != shipped
                   and passed[lab] == passed[shipped])

    if a.json:
        print(json.dumps({"rows": rows, "differential": diffs,
                          "generated": [{k: v for k, v in g.items() if k != "seq"}
                                        for g in gen],
                          "not_strictly_dominated_by_shipped": not_dominated},
                         indent=2))
    else:
        print(f"gate under test: {GATE}")
        print("every arm is that module, loaded fresh, state in its own temp dir\n")
        for g in gen:
            print(f"  GENERATED shape {g['shape']} at {g['spacing']} s: "
                  f"{g['polls']} polls in {g['seconds']} s, "
                  f"{g['children_spawned']} children spawned, "
                  f"primary in every poll={g['primary_in_every_poll']}, "
                  f"distinct keys={g['distinct_keys']}, "
                  f"key changes={g['key_changes']}, "
                  f"foreign pids excluded={g['foreign_pids_excluded']}")
        print()
        for s in scen:
            print(f"  {s['key']:8s}[{s['prop']:10s}] {s['why']}")
        print("\n  " + "arm".ljust(30) + "".join(k.ljust(8) for k in keys))
        for lab in rows:
            print("  " + lab.ljust(30) + "".join(
                ("PASS" if rows[lab][k]["pass"] else "FAIL").ljust(8) for k in keys))
        print("\n  DIFFERENTIAL (present vs absent must DISAGREE):")
        for d in diffs:
            print(f"    {d['pair']:28s} disagree on {d['disagree_on'] or 'NOTHING'}"
                  f"{'   <-- VACUOUS' if d['vacuous'] else ''}")
        if gen:
            print("\n  RELEASE EVENT ON EACH GENERATED SHAPE:")
        for g in gen:
            for lab in rows:
                print(f"    {g['key']:8s} {lab:30s} {rows[lab][g['key']]['note']}")
        print(f"\n  arms passing the SAME scenario set as SHIPPED: {equal or 'none'}")
        print(f"  arms SHIPPED does not strictly dominate (set inclusion): "
              f"{not_dominated or 'none'}")
        print("  S6 passes for: "
              f"{sorted(l for l in rows if rows[l]['S6']['pass']) or 'NO ARM'}")
        print("  S7 passes for: "
              f"{sorted(l for l in rows if rows[l]['S7']['pass']) or 'NO ARM'}")

    bad = [d for d in diffs if d["vacuous"]]
    if gen:
        b_keys = [g["key"] for g in gen if g["shape"] == "B"]
        a_keys = [g["key"] for g in gen if g["shape"] == "A"]
        b_disc = any(rows[shipped][k]["pass"] != rows[RETIRED][k]["pass"]
                     for k in b_keys)
        a_disc = any(rows[shipped][k]["pass"] != rows[RETIRED][k]["pass"]
                     for k in a_keys)
        if not a.json:
            print(f"\n  shape A separates RETIRED from SHIPPED: {a_disc}")
            print(f"  shape B separates RETIRED from SHIPPED: {b_disc}")
        if not b_disc:
            print("FALSIFIED: generated shape B does not separate the retired key "
                  "from the shipped form, so the generated set is vacuous")
            return 1
    if bad:
        print("FALSIFIED: " + "; ".join(d["pair"] for d in bad)
              + " agree on every scenario, so that ablation is vacuous")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
