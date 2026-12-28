# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ee78db771fdfe8e8074604a0ccd2ad5e3c265905f34e0f92eb52b333e2f7b5f0
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION B (b), (c), (d), seat `fable` (fork B). Real functions of the runner, the archive's registers
(reports only, no exam text, no key), and z3 for the implications. Reads only."""
import contextlib
import importlib.util
import io
import json
import os
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "bench"))
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp())
spec = importlib.util.spec_from_file_location(
    "archive", ROOT / "experimental_notes/evidence/the_lessons_2026-12-27/stop_rules_on_the_archive.py")
A = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(A)
R, CFG = A.rr, A.ruled
from bench.convergence_location import hierarchical_novelty_series          # noqa: E402
from statsmodels.stats.proportion import proportion_confint                  # noqa: E402


def wilson(k, n):
    lo, hi = proportion_confint(k, n, method="wilson")
    return f"{k} of {n}, Wilson [{lo:.4f}, {hi:.4f}]"


def quiet(fn, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **k)


def part_1_places_never_exceed_entries():
    """The premise of 'V1 only ever adds closes': in every round, new places <= new critical entries."""
    runs = rounds = bad_place = bad_finer = no_symbols = 0
    added = []
    for f, report, _ in A.load("reg", "experimental_notes/evidence/the_10_repairs_2026-12-26/registers.py").registers():
        n, name = len(report.get("rounds") or []), f.parent.name
        if n < 4:
            continue
        runs += 1
        reg, sym = R.FindingRegistry.from_dict(report["registry"]), A.places(name, report)
        no_symbols += not sym
        entry = R._settled_novelty_series(reg, n - 1)[1]
        place = R._location_keyed_critical_series(reg, n - 1, sym)
        finer = hierarchical_novelty_series(reg.entries, n - 1, sym or [], within_threshold=0.20)
        rounds += n
        bad_place += sum(p > e for p, e in zip(place, entry))
        bad_finer += sum(h > e for h, e in zip(finer, entry))
        # (d) and (a) on the archive: what V1 with both rules closes that V0 does not, and over which entries
        rows = report["rounds"]
        ok = [i >= CFG.earliest_stop_round and r["novel_this_round"] <= CFG.max_novel_findings
              and (r.get("open_crit_high") or 0) <= CFG.max_open_crit_high for i, r in enumerate(rows)]
        k = CFG.consecutive_rounds_required
        state = [i + 1 >= k and all(ok[i + 1 - k:i + 1]) for i in range(n)]
        for i in range(n):
            if not state[i]:
                continue
            v0 = quiet(R._check_hardened_convergence, i, reg, CFG, None)[0]
            v1 = quiet(R._check_hardened_convergence, i, reg, CFG, None, R._location_keyed_critical_series(reg, i, sym))[0]
            if v0:
                break
            if v1:
                W = CFG.gamma_alt_consecutive_zero_crit
                inside = [(c, e.get("status"), e.get("open_since_round"), (e.get("description") or "")[:70].replace("\n", " "))
                          for c, e in reg.entries.items()
                          if e.get("open_since_round") is not None and i - W < e["open_since_round"] <= i
                          and e.get("status") not in R._NON_NOVEL_TERMINAL_STATUSES
                          and (e.get("severity") or 0) >= R.CRITICAL_SEVERITY_THRESHOLD]
                added.append((name, i + 1, len(sym), inside))
                break
    print(f"1. {runs} runs of 4 rounds or more, {rounds} rounds; runs whose target gives no place here (no git history "
          f"in this copy, or no file): {no_symbols}")
    print(f"   rounds where new places exceed new critical entries: {bad_place}; where the finer form exceeds them: {bad_finer}")
    print(f"   runs that V1 with both rules closes and V0 does not, in this copy: {len(added)}")
    for name, at, nsym, inside in added:
        print(f"     {name[:44]} closes at round {at} ({nsym} places known); critical entries opened in its 3 closing rounds, counted as 0: {len(inside)}")
        for row in inside:
            print(f"        {row}")


def part_2_the_series_is_as_long_as_the_run():
    """(b) after a resume: V1 reads novel_critical_history[-W:], so that list must hold 1 number per judged round."""
    seen = short = long_ = with_place = place_differs = 0
    for f in sorted((ROOT / "bench/logs").glob("*/runner_state.json")):
        try:
            d = json.loads(f.read_text(errors="replace"))
        except (OSError, ValueError):
            continue
        nch = d.get("novel_critical_history")
        if not isinstance(nch, list) or "completed_round" not in d:
            continue
        seen += 1
        short += len(nch) < d["completed_round"] + 1
        long_ += len(nch) > d["completed_round"] + 1
        loc = d.get("location_crit_history") or []
        if loc:
            with_place += 1
            place_differs += len(loc) != len(nch)
    print(f"2. runner_state.json with completed_round and the series: {seen}; series shorter than the rounds: {short}; "
          f"longer: {long_}; with a series by place: {with_place}, of another length than the gating series: {place_differs}")


def reg_of(series, severity=0.9, text="a fault in alpha()"):
    reg = R.FindingRegistry()
    reg.entries = {f"C{n:04d}": {"canonical_id": f"C{n:04d}", "id": f"C{n:04d}", "description": f"{text} {n}",
                                 "severity": severity, "open_since_round": rnd, "status": "CONFIRMED"}
                   for n, rnd in enumerate(r for r, c in enumerate(series) for _ in range(c))}
    return reg


def part_3_vacuous_and_sparse():
    """(c) The vacuous branch: no critical in the whole run. The sparse branch: fewer than 8."""
    differ = asked = 0
    for series in ([1, 0, 0, 0, 0, 0], [2, 1, 1, 0, 0, 0, 0], [3, 3, 3, 3], [1, 1, 1, 1, 1, 1, 1]):
        reg = reg_of(series, severity=0.5)                          # findings, none critical
        for i in range(len(series)):
            place = R._location_keyed_critical_series(reg, i, frozenset({"alpha"}))
            v0, _, t0 = quiet(R._check_hardened_convergence, i, reg, CFG, None)
            v1, _, t1 = quiet(R._check_hardened_convergence, i, reg, CFG, None, place)
            asked += 1
            differ += (v0, t0.get("mode")) != (v1, t1.get("mode"))
    dead = quiet(R._check_hardened_convergence, 5, R.FindingRegistry(), CFG, None, [0] * 6)
    print(f"3. vacuous branch: {asked} rounds asked with and without the series by place, verdict or mode differs in {differ}; "
          f"a panel that found nothing, with a quiet series by place: closes={dead[0]} mode={dead[2].get('mode')}")
    hits = []
    for series in ([3, 1, 0, 1, 1, 1], [2, 1, 0, 1, 1, 1], [4, 0, 0, 1, 1, 1], [3, 0, 0, 0, 1, 1, 1], [2, 0, 0, 1, 1, 1],
                   [1, 0, 0, 1, 1, 1], [5, 0, 0, 1, 1], [3, 2, 0, 1, 1]):
        reg = reg_of(series)                                        # every critical names the same place: alpha
        i = len(series) - 1
        place = R._location_keyed_critical_series(reg, i, frozenset({"alpha"}))
        v0, _, t0 = quiet(R._check_hardened_convergence, i, reg, CFG, None)
        v1, _, t1 = quiet(R._check_hardened_convergence, i, reg, CFG, None, place)
        hits.append((series, place, t1.get("mode"), t1.get("gamma_crit_settled"), v0, v1))
    print("   sparse branch, 1 new confirmed critical entry in each closing round, all at 1 place "
          "(entries, places, mode, gamma, V0 closes, V1 closes):")
    for h in hits:
        print(f"     {h}")


def part_4_z3():
    import z3
    W = 3
    e, p, n = z3.Ints("e0 e1 e2"), z3.Ints("p0 p1 p2"), z3.Ints("n0 n1 n2")
    M, G, O = z3.Int("M"), z3.Bool("curve_ok"), z3.Bool("rest_of_state_rule")
    order = z3.And(*[z3.And(0 <= p[i], p[i] <= e[i], e[i] <= n[i]) for i in range(W)])
    state = z3.And(O, *[n[i] <= M for i in range(W)])
    v0 = z3.And(state, G, *[e[i] == 0 for i in range(W)])
    v1 = z3.And(state, G, *[p[i] == 0 for i in range(W)])

    def ask(title, *more):
        s = z3.Solver()
        s.add(order, *more)
        r = s.check()
        m = s.model() if r == z3.sat else None
        print(f"   {title}: {r}" + (f"  e.g. entries {[m.eval(x, True) for x in e]}, places {[m.eval(x, True) for x in p]}, "
                                      f"all new findings {[m.eval(x, True) for x in n]}" if m is not None else ""))
    print("4. z3", z3.get_version_string(), "(3 closing rounds; new places <= new critical entries <= all new findings, part 1):")
    ask("V0 with both rules closes and V1 does not", M >= 0, v0, z3.Not(v1))
    ask("V1 closes, V0 does not, max_novel_findings = 2 (the waiting files)", M == 2, v1, z3.Not(v0))
    ask("the same with a new critical entry in EACH closing round", M == 2, v1, z3.Not(v0), *[x >= 1 for x in e])
    ask("V1 closes, V0 does not, max_novel_findings = 0", M == 0, v1, z3.Not(v0))


if __name__ == "__main__":
    print(f"settings: theta={CFG.gamma_alt_threshold} quiet={CFG.gamma_alt_consecutive_zero_crit} "
          f"state rounds={CFG.consecutive_rounds_required} max_novel_findings={CFG.max_novel_findings} "
          f"min cumulative for the full check={CFG.gamma_crit_min_cumulative}")
    part_1_places_never_exceed_entries()
    part_2_the_series_is_as_long_as_the_run()
    part_3_vacuous_and_sparse()
    part_4_z3()
