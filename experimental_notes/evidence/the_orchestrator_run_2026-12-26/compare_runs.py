"""The same figures for the orchestrator run and for the earlier simulated runs on the same file.

`python3 -B compare_runs.py FOLDER ...` prints 1 table (a column per run) and, for a run with an orchestrator, what it
decided, when it asked for the human in the loop and what that human said. Without a folder: the earlier runs.
Everything is read from the run's own files; a complete count, so no intervals."""
import collections, datetime, json, pathlib, sys
LOGS = pathlib.Path("/Users/georgejackson/Developer_Projects/Constraint_Engineering/bench/logs")
TARGET = "bench/dm/_memory.py"


def report(folder):
    found = sorted(folder.glob("*_report.json"))
    return json.loads(found[0].read_text()) if found else None


def rows(path):
    return [json.loads(x) for x in path.read_text().split("\n") if x.strip()] if path.is_file() else []


def earlier():
    """Every earlier simulated run on the same file, once: 2 folders of 1 run differ by a few seconds."""
    out = {}
    for f in sorted(LOGS.glob("*/*_report.json")):
        if "exp36_evidence_latest" in str(f) or "orchestrator_sim" in str(f):
            continue
        try:
            d = json.loads(f.read_text())
        except (OSError, ValueError):
            continue
        if d.get("target_file") == TARGET and all("SIM" in str(m) for m in d.get("models") or ["-"]):
            key = (d.get("start_time"), d.get("total_findings"))
            out.setdefault(key, f.parent)
    return list(out.values())


def figures(folder):
    d = report(folder)
    if d is None:
        return None
    entries = list((d.get("registry") or {}).get("entries", {}).values())
    tested = [e for e in entries if e.get("falsifier_code")]
    said = [f for r in d["rounds"] for f in r.get("findings") or []]
    start = datetime.datetime.fromisoformat(d["start_time"]); end = datetime.datetime.fromisoformat(d["end_time"])
    calls = d.get("_sim_dispatches") or []
    legs = rows(folder / "legs.jsonl")    # the report of a run that was carried on knows only its last leg
    first = datetime.datetime.fromisoformat(legs[0]["at"].replace("Z", "+00:00")) if legs else start
    threshold = d.get("convergence_config", {}).get("gamma_alt_threshold")
    return {
        "folder": folder.name, "start": d["start_time"][:16], "pattern": d.get("pattern"), "domain": d.get("domain"),
        "seats": len(d.get("models") or []), "rounds": d.get("total_rounds"),
        "hours in the run": round((d.get("total_elapsed_s") or 0) / 3600, 2), "hours by the clock": round((end - first).total_seconds() / 3600, 2), "legs": len(legs) or "not recorded",
        "minutes per round": " ".join(str(round((r.get("elapsed_s") or 0) / 60)) for r in d["rounds"]),
        "how it ended": d.get("convergence_reason") or ("converged" if d.get("converged") else "?"),
        "threshold of gamma": threshold, "gamma, critical": " ".join(str(round(x, 2)) for x in d.get("gamma_critical_history") or []),
        "findings as sent": len(said),
        "new per round": " ".join(str(x) for x in d.get("rho_novelty_counts") or []),
        "new critical places per round": " ".join(str(x) for x in d.get("location_crit_series") or []),
        "entries of the register": len(entries), "entries with a test": len(tested),
        "verdicts of the tests": dict(collections.Counter(str(e.get("falsifier_verdict") or "none") for e in entries).most_common()),
        "status at the end": dict(collections.Counter(e.get("status") for e in entries).most_common()),
        "settled by": dict(collections.Counter(str(e.get("status_adjudicator") or "none") for e in entries).most_common()),
        "calls of a stand-in, last leg": len(calls), "of them failed": sum(not c.get("ok", True) for c in calls),
        "file under review changed": len(d.get("target_integrity_events") or []),
    }


def orchestrator(folder):
    own = folder / "orchestrator"; turns = rows(own / "decisions.jsonl"); words = rows(own / "hil.jsonl")
    if not turns:
        return
    print(f"\n## {folder.name}: the orchestrator\n")
    print(f"- turns {len(turns)}, decisions {dict(collections.Counter(t.get('decision') or 'unreadable' for t in turns))}, "
          f"minutes of its own work {sum(t.get('seconds') or 0 for t in turns) / 60:.1f}, commands it ran "
          f"{sum(len(t.get('commands_it_ran') or []) if isinstance(t.get('commands_it_ran'), list) else (t.get('commands_it_ran') or 0) for t in turns)}, "
          f"turns that failed {sum(bool(t.get('failure')) for t in turns)}")
    print(f"- turns in which it wrote something for the human: {sum(bool((t.get('for_the_hil') or '').strip(' .-') and (t.get('for_the_hil') or '').strip().lower() not in ('nothing', 'none')) for t in turns)}")
    print(f"- words of the human: {len(words)}, among them orders to end the run {sum(bool(w.get('stop')) for w in words)}")
    for i, x in enumerate(rows(folder / "legs.jsonl"), 1):
        print(f"- leg {i}: {x.get('at')}, commit {str(x.get('commit'))[:8]}, rounds already done {x.get('rounds_before')}")
    print("\n| when | turn | what had happened | decision | for the human |\n|---|---|---|---|---|")
    for t in turns:
        cell = lambda s, n: " ".join(str(s or "").split()).replace("|", "/")[:n]
        print(f"| {str(t.get('at'))[11:16]} | {t.get('turn')} | {cell(t.get('happened'), 90)} | {t.get('decision')} | {cell(t.get('for_the_hil'), 160)} |")
    for w in words:
        print(f"- the human at {str(w.get('at'))[11:16]}: {' '.join(str(w.get('text') or w.get('said') or w).split())[:200]}")


def main(argv):
    folders = [pathlib.Path(a) for a in argv] or earlier()
    table = [x for x in map(figures, folders) if x]
    if not table:
        return print("no report found")
    for name in table[0]:
        print(f"{name:31s}|", " | ".join(str(x[name]) for x in table))
    for f in folders:
        orchestrator(f)


if __name__ == "__main__":
    main(sys.argv[1:])
