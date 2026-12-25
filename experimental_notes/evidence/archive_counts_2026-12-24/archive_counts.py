# MATERIAL-IMPACT: DIRECTED
"""6 counts over the records of earlier runs, for the repairs made on 2026-12-24.

usage: archive_counts.py {reader,seal,rounds,ends,routes,silent}      from the project folder

reader   every archived answer read twice: with the reader of findings as it was committed
         before the repair (91debdb8), and with the one that stands in the project now
seal     which runs since 2026-09-07 have a sealed record: reviews of programs against texts
rounds   how long earlier runs took and how they ended, for the choice of rounds and time limit
ends     how every run with stand-in reviewers ended, how it would have ended with 4 and with 6
         rounds, and whether the pause rule for a stall (bench/hil_review_trigger.py) would have
         paused it
routes   by which of the runner's 2 routes the answers came, and how many of them the check for an
         empty or evasive answer (verdict_is_substantive) refuses today
silent   how often a reviewer was asked in a round and gave no answer

The records lie in bench/logs, which is not in the repository, so a copy from GitHub counts
nothing. Every interval is worked out by SciPy and by statsmodels, and the 2 must agree.
"""
import argparse
import collections
import contextlib
import io
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
LOGS = ROOT / "bench" / "logs"
BEFORE = "91debdb8"


def interval(k: int, n: int) -> str:
    from scipy.stats import binomtest
    from statsmodels.stats.proportion import proportion_confint
    out = []
    for name, a, b in (("Wilson", "wilson", "wilson"), ("Clopper-Pearson", "exact", "beta")):
        x, y = binomtest(k, n).proportion_ci(method=a), proportion_confint(k, n, method=b)
        assert max(abs(x.low - y[0]), abs(x.high - y[1])) < 1e-9
        out.append(f"{name} [{x.low:.4f}, {x.high:.4f}]")
    return f"{k} of {n} = {k / n:.4f}, " + ", ".join(out)


def read_part(code: pathlib.Path, out: pathlib.Path, part: int, parts: int) -> None:
    """1 part of the archived answers through the reader in `code`; the findings of each."""
    for k in [k for k in os.environ if k.endswith(("_API_KEY", "_TOKEN"))]:
        del os.environ[k]
    sys.path[:0] = [str(code), str(code / "bench")]
    os.chdir(code)
    import runner_core
    rows = {}
    for f in sorted(LOGS.glob("*/r[0-9]*_*.json"))[part::parts]:
        try:
            j = json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if not isinstance(j, dict) or not isinstance(j.get("response"), str):
            continue
        seat = str(j.get("model_label", ""))
        phase = int(re.sub(r"\D", "", str(j.get("phase", "0"))) or 0)
        with contextlib.redirect_stdout(io.StringIO()):
            got = runner_core.parse_findings(seat, phase, j["response"])
        rows[str(f.relative_to(LOGS))] = [seat, [
            [g.finding_id, g.flaw_class, g.severity, g.description, g.proposed_fix,
             g.target_file, g.falsifier_code] for g in got]]
    out.write_text(json.dumps(rows), encoding="utf-8")


def reader() -> None:
    with tempfile.TemporaryDirectory(prefix="old_reader_") as tmp:
        old = pathlib.Path(tmp) / "old"
        old.mkdir()
        tar = subprocess.run(["git", "archive", BEFORE, "bench"], cwd=ROOT, capture_output=True, check=True)
        subprocess.run(["tar", "-x", "-C", str(old), "--exclude", "bench/logs"], input=tar.stdout, check=True)
        jobs = [(code, pathlib.Path(tmp) / f"{name}{part}.json", part)
                for name, code in (("a", old), ("b", ROOT)) for part in range(3)]
        env = {**os.environ, "PYTHONHASHSEED": "0"}
        ps = [subprocess.Popen([sys.executable, "-B", __file__, "--read", str(c), str(o), str(k), "3"],
                               env=env, stderr=subprocess.DEVNULL) for c, o, k in jobs]
        assert not any([p.wait() for p in ps])
        a, b = {}, {}
        for _c, o, _k in jobs:
            (a if o.name.startswith("a") else b).update(json.loads(o.read_text(encoding="utf-8")))
    assert a.keys() == b.keys()
    n = collections.Counter()
    runs = {"stand-in": [set(), set()], "real": [set(), set()]}
    for f, (seat, was) in a.items():
        now = b[f][1]
        kind = "stand-in" if seat.endswith("-SIM") else "real"
        n[kind, "answers"] += 1
        n[kind, "findings before"] += len(was)
        n[kind, "findings now"] += len(now)
        runs[kind][0].add(f.split("/")[0])
        old_ids, new_ids = {x[0]: x for x in was}, {x[0]: x for x in now}
        new = [i for i in new_ids if i not in old_ids]
        n[kind, "names that are new"] += len(new)
        n[kind, "names that are gone"] += sum(i not in new_ids for i in old_ids)
        n[kind, "same name, now with other content"] += sum(i in old_ids and old_ids[i] != x for i, x in new_ids.items())
        if new:
            n[kind, "answers with a new name"] += 1
            runs[kind][1].add(f.split("/")[0])
    for (kind, what), k in sorted(n.items()):
        print(f"{k:6d}  {kind}: {what}")
    for kind, (every, some) in runs.items():
        print(f"{kind}: answers that gained a finding {interval(n[kind, 'answers with a new name'], n[kind, 'answers'])}")
        print(f"{kind}: runs that gained a finding    {interval(len(some), len(every))}")


def reports():
    for p in sorted(LOGS.glob("*/*report*.json")):
        if p.parent.is_symlink():
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if isinstance(d, dict):
            yield p, d


def seal() -> None:
    from scipy.stats import fisher_exact
    seen = {}
    for p, d in reports():
        if d.get("merkle_chain") is None or str(d.get("start_time") or d.get("end_time")) < "2026-09-07":
            continue
        key = (d.get("start_time"), d.get("total_findings"), d.get("end_time"))
        seen.setdefault(key, (p.parent.name, bool(d["merkle_chain"].get("merkle_root")),
                              str(d.get("target_file")).endswith(".py")))
    c = collections.Counter((sealed, program) for _n, sealed, program in seen.values())
    for name, sealed, program in sorted(seen.values(), key=lambda r: (r[2], r[0])):
        print(f"{'program' if program else 'text':8s} {'sealed' if sealed else 'NOT SEALED':10s} {name}")
    print("programs not sealed:", interval(c[False, True], c[False, True] + c[True, True]))
    print("texts not sealed:   ", interval(c[False, False], c[False, False] + c[True, False]))
    p = fisher_exact([[c[False, True], c[True, True]], [c[False, False], c[True, False]]]).pvalue
    print(f"Fisher's exact test, 2 sides: p = {p:.8g}")


def rounds() -> None:
    seen = {}
    for p, d in reports():
        day = re.search(r"(20\d{2})-?(\d{2})-?(\d{2})", p.parent.name)
        rows = d.get("rounds") if isinstance(d.get("rounds"), list) else []
        took = [r.get("elapsed_s") for r in rows if isinstance(r, dict)]
        if not day or "".join(day.groups()) < "20260830" or len(took) < 3 or None in took:
            continue
        seen.setdefault(tuple(round(s) for s in took), (p.parent.name, took, d.get("converged_at")))
    rows = sorted(seen.values())
    print(f"{len(rows)} runs since 2026-08-30 with 3 rounds or more, each counted once")
    for name, took, at in rows:
        print(f"  {name[:50]:52s}{len(took):3d} rounds  {sum(took) / 3600:5.2f} h  "
              f"{'converged after round ' + str(at + 1) if at is not None else 'did not converge'}")
    for limit in (4, 5, 6, 8):
        print(f"converged within {limit} rounds:", interval(sum(at is not None and at < limit for _n, _t, at in rows), len(rows)))
    for extra in (0, 300):
        late = sum(any(sum(t[:i]) + extra * i >= 10800 for i in range(1, min(len(t), 6))) for _n, t, _a in rows)
        print(f"cut to 6 rounds, with {extra} s added to each: would lose a round to a limit of 10800 s:", interval(late, len(rows)))


def ends() -> None:
    """Runs are told apart by the times of their rounds: 2 runs can have the same curve."""
    sys.path.insert(0, str(ROOT / "bench"))
    import hil_review_trigger as trigger
    seen = {}
    for p, d in reports():
        rows = [r for r in (d.get("rounds") if isinstance(d.get("rounds"), list) else []) if isinstance(r, dict)]
        if rows and any(str(m).endswith("-SIM") for m in d.get("models") or []):
            took = tuple(round(r.get("elapsed_s") or 0) for r in rows)
            curve = [r.get("gamma_critical", r.get("gamma_alt")) for r in rows]
            seen.setdefault((took, d.get("start_time")), (p.parent.name, curve, d.get("converged_at") is not None, bool(d.get("halted"))))
    runs = sorted(seen.values())
    print(f"{len(runs)} runs with stand-in reviewers, each counted once")
    print("  did not converge, as they really ended", interval(sum(not v for _n, _c, v, _h in runs), len(runs)))
    print("no curve on record, so the pause rule cannot be asked:", [n for n, c, _v, _h in runs if None in c] or "none")
    for limit in (4, 6):
        end = collections.Counter()
        paused = []
        for name, curve, converged, halted in runs:
            by_itself = len(curve) <= limit and (converged or halted)
            end["out of rounds" if not by_itself else "converged" if converged else "halted by the alarm"] += 1
            for i in range(min(len(curve), limit) - by_itself):     # the round that ends a run is not asked
                if None not in curve and trigger.assess(trigger.RunEvidence(
                        round_idx=i, max_rounds=limit, gamma_critical=curve[i], gamma_critical_threshold=0.41,
                        gamma_critical_history=tuple(curve[:i + 1]))).should_pause:
                    paused.append(f"{name[:40]} in round {i + 1}")
                    break
        print(f"with {limit} rounds:")
        for what in ("converged", "halted by the alarm", "out of rounds"):
            print(f"  {what:20s}", interval(end[what], len(runs)))
        print("  ended by itself     ", interval(len(runs) - end["out of rounds"], len(runs)))
        print("  halted, or out of rounds", interval(len(runs) - end["converged"], len(runs)))
        print("  never paused for a stall", interval(len(runs) - len(paused), len(runs)), "| paused:", paused)


def routes() -> None:
    """The backup route asks again, in several turns, and marks its answers as `decomposed`."""
    sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
    from experiment_11_orchestrator import verdict_is_substantive
    n, unread = collections.Counter(), 0
    for f in sorted(LOGS.glob("*/r[0-9]*_*.json")):
        try:
            j = json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            unread += 1
            continue
        if not isinstance(j, dict) or not isinstance(j.get("response"), str):
            continue
        who = "stand-in" if str(j.get("model_label", "")).endswith("-SIM") else "real"
        again = j.get("decomposed") or (j.get("metadata") or {}).get("decomposed")
        kind = who, "backup route" if again else "first route"
        n[kind] += 1
        if verdict_is_substantive(j["response"]):               # it gives the reason for refusing
            n[(*kind, "refused")] += 1
            n[(*kind, "refused, not empty")] += bool(j["response"].strip())
    print(f"files that are no JSON, left out: {unread}")
    for who in ("stand-in", "real"):
        every = n[who, "first route"] + n[who, "backup route"]
        print(f"{who}: came by the backup route  {interval(n[who, 'backup route'], every)}")
        for route in ("first route", "backup route"):
            print(f"{who}, {route}: refused  {interval(n[who, route, 'refused'], n[who, route])}, "
                  f"{n[who, route, 'refused, not empty']} of them not empty")


def silent() -> None:
    """A run is told apart by the times of its rounds, as in `ends`."""
    seen = {}
    for p, d in reports():
        rows = [r for r in (d.get("rounds") if isinstance(d.get("rounds"), list) else []) if isinstance(r, dict)]
        asked = d.get("models")
        if rows and isinstance(asked, list) and all(isinstance(r.get("models_responded"), list) for r in rows):
            took = tuple(round(r.get("elapsed_s") or 0) for r in rows)
            seen.setdefault((took, d.get("start_time")),
                            ([str(m) for m in asked], [len(set(asked) - set(r["models_responded"])) for r in rows]))
    for who in ("stand-in", "real"):
        runs = [(m, gone) for m, gone in seen.values() if any(x.endswith("-SIM") for x in m) == (who == "stand-in")]
        print(f"{who}: a reviewer asked in a round gave no answer",
              interval(sum(sum(g) for _m, g in runs), sum(len(m) * len(g) for m, g in runs)))
        print(f"{who}: runs in which that happened", interval(sum(any(g) for _m, g in runs), len(runs)))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--read"]:
        read_part(pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]))
        raise SystemExit(0)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["reader", "seal", "rounds", "ends", "routes", "silent"])
    globals()[ap.parse_args().what]()
