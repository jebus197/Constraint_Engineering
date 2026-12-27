"""The orchestrator run of 25 December 2026 and the same run played again by the repaired program (the_run_again.py), finding by finding.

With the FOLDER of a replay it keeps what is needed of it beside this file: the_run_again_record.json (each finding's state at the end) and
the_run_again_log.txt (what the program said). Without 1 it reads these 2. The replay has no test suite of the experiment (test_cmd), so at the
end no repair is folded into the reviewed copy, as it was in the run. Run from the project folder; some seconds."""
import collections
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
NAME = "orchestrator_sim_20261225T234012Z"
RUN = HERE.parents[2] / "bench/logs" / NAME
RECORD, LOG = HERE / "the_run_again_record.json", HERE / "the_run_again_log.txt"
SERIES = ("start_time", "rho_raw_counts", "rho_novelty_counts", "gamma_all_history", "gamma_critical_history", "converged_at", "convergence_reason",
          "post_convergence_settled", "post_convergence_sweep", "post_sweep_reconciliation", "hil_flags")
FIELDS = ("canonical_id", "source_model", "source_aliases", "severity", "flaw_class", "status", "falsifier_verdict", "open_since_round",
          "last_status_change_round", "status_mechanism", "status_evidence", "hil_reason", "sk_judged", "occasions", "status_log")


def small(report):
    out = {k: report.get(k) for k in SERIES}
    out["entries"] = {}
    for c, e in report["registry"]["entries"].items():
        d, s = e.get("discrimination") or {}, e.get("sk_result") or {}
        out["entries"][c] = {k: e.get(k) for k in FIELDS} | {
            "description": e["description"][:300], "repair": len(e.get("proposed_fix") or ""), "test": len(e.get("falsifier_code") or ""),
            "trial": (e.get("fix_efficacy") or {}).get("outcome"), "control": d.get("outcome"),
            "gate": {k: s.get(k) for k in ("tristate", "sk", "s_star_effective", "R_new")},
            "writers": [(h.get("model"), h.get("verdict") or h.get("outcome")) for h in e.get("routing_history") or []]}
        if e.get("resolved_by_routing"):                            # read by tests_by_another_writer.py
            out["entries"][c] |= {"code": e["falsifier_code"], "corrected_copy": e.get("corrected_copy") or ""}
    return out


def judged(text):
    """(finding, how, risk of its class behind it) for each judgement of the gate on repairs, in the order of the run."""
    return re.findall(r"S_k \[(C\d+)\]: (\w+)(?:.*? R: [\d.]+ -> ([\d.]+))?", text)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        folder = pathlib.Path(sys.argv[1])
        kept = json.dumps(small(json.loads((folder / "run" / NAME / "b20_memory_report.json").read_text())), indent=1, ensure_ascii=False)
        RECORD.write_text(kept.replace(str(folder), "FOLDER") + "\n")
        said = pathlib.Path(sys.argv[2]).read_text()
        LOG.write_text("".join(ln + "\n" for ln in said.splitlines() if not re.match(r"INFO|.*(Saved:|payload|apply-back REJECT)", ln)).replace(str(folder), "FOLDER"))
    then, now = small(json.loads((RUN / "b20_memory_report.json").read_text())), json.loads(RECORD.read_text())
    a, b, pair = then["entries"], now["entries"], {}
    for c, e in a.items():
        pair[c] = next((d for d, f in b.items() if d not in pair.values() and f["description"][:200] == e["description"][:200]
                        and f["source_model"] == e["source_model"]), None)
    print("findings per round:", then["rho_raw_counts"], "->", now["rho_raw_counts"], "| new faults per round:", then["rho_novelty_counts"], "->", now["rho_novelty_counts"])
    print("end at round", then["converged_at"], "->", now["converged_at"], "|", str(now["convergence_reason"])[:140])
    print("not entered now:", [(c, a[c]["description"][:44]) for c, d in pair.items() if d is None], "| entered now only:", sorted(set(b) - set(pair.values())))
    print("another number now:", {c: d for c, d in pair.items() if d not in (None, c)})
    for field in ("status", "falsifier_verdict", "trial", "control"):
        print(field, dict(collections.Counter(str(e[field]) for e in a.values())), "->", dict(collections.Counter(str(e[field]) for e in b.values())))
        for c, d in pair.items():
            if d and a[c][field] != b[d][field]:
                print("    ", c, a[c][field], "->", b[d][field])
    whole = [(c, a[c]["repair"], b[d]["repair"]) for c, d in pair.items() if d and b[d]["repair"] > a[c]["repair"] + 60]
    print("repairs stored longer now:", whole)
    print("another writer's tests:", {c: e["writers"] for c, e in a.items() if e["writers"]}, "->", {c: e["writers"] for c, e in b.items() if e["writers"]})
    tried = [o["tried"]["outcome"] for e in b.values() for o in e["occasions"] or [] if "tried" in o]
    print("pairs filed as 1 fault for their wording, tried:", dict(collections.Counter(tried)))
    print("list for a person:", len(then["hil_flags"] or []), "->", len(now["hil_flags"] or []))
    for name, reg, text in (("then", a, (RUN / "console.log").read_text()), ("now", b, LOG.read_text())):
        rows, risk = judged(text), {}
        for c, how, r in rows:
            if r:
                risk[reg[c]["flaw_class"]] = float(r)
        print(name, "judgements of repairs:", dict(collections.Counter(h for _, h, _ in rows)), "| repairs judged more than 1 time:",
              {c: n for c, n in collections.Counter(c for c, h, _ in rows if h != "NO_SCORE").items() if n > 1}, "| risk per class of fault:", dict(sorted(risk.items())))
