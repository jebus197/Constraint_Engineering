#!/usr/bin/env python3
"""HOW MANY OF HIS BURNDOWN ITEMS ARE DONE, AND HAS THE MASTER LIST GROWN SINCE.

★ HIS QUESTION, 2026-11-27, verbatim: *"Of the original items that were on the
drill down list we made, how many issues exactly were there and how many have now
been fixed?"*

★ WHY A PRODUCER AND NOT A READ OF THE DELIVERED FILE. The delivered markdown
`experimental_notes/His_Verdicts_Drilldown_2026-11-26.md` carries its own counts,
but those are a SNAPSHOT taken when its generator last ran. The lesson
`an_open_entrys_measurement_is_a_snapshot` says a count written into prose stops
being true the moment the store moves. So the HASHES are read from the delivered
table -- they are store-derived identifiers, not retyped prose -- and every
STATE is resolved against the LIVE ticket store.

★ THE SECOND QUESTION IS HIS CHURN QUESTION, and it is measured rather than
conceded or denied: he instructed the drill-down list on 2026-11-26 and told me
to focus on it exclusively. If the master task list has kept growing since, that
is the churn he warned about and it should be visible as a number. The entry
count per commit is derived with the project's OWN parser, per
`do_not_re_derive_a_population_a_helper_defines`, by writing each historical blob
to a temp path and passing that path -- the seam, not the module global, because
`parse_entries(path=LIST)` binds its default at definition time.

HYPOTHESIS: the burndown list has a fixed denominator that has not grown, while
the master task list HAS grown since the instruction.
FALSIFIED BY: a burndown denominator above 27, or a master-list count that is
flat or falling across the window.
"""
from __future__ import annotations
import pathlib, re, subprocess, sys, tempfile, importlib.util



def main() -> int:
    """The body, moved here 2026-11-30 so IMPORTING this file does
    nothing -- an import sweep used to execute it. Entry B293.
    """
    REPO = pathlib.Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(REPO))

    MD = REPO / "experimental_notes" / "His_Verdicts_Drilldown_2026-11-26.md"
    LIST_REL = "experimental_notes/CDSFL_MASTER_TASK_LIST.md"

    # ── the 27 hashes, read from the delivered table ──────────────────────────────
    ROW = re.compile(r"^\|\s*(\d+)\s*\|.*?\|\s*`([a-z]{2,3}):([0-9a-f]{12})`\s*\|", re.M)
    text = MD.read_text(encoding="utf-8")
    first_start = text.index("## Summary")
    second_start = text.index("## His actions of 26 November")
    half1 = [(m.group(2), m.group(3)) for m in ROW.finditer(text[first_start:second_start])]
    half2 = [(m.group(2), m.group(3)) for m in ROW.finditer(text[second_start:])]
    print(f"ORIGINAL half (his 20 verdicts of 2026-11-25): {len(half1)} rows")
    print(f"SECOND half (the 7 he asked be added):        {len(half2)} rows")
    assert len(half1) == 20, f"original half parsed as {len(half1)}, expected 20"
    assert len(half2) == 7, f"second half parsed as {len(half2)}, expected 7"

    # ── live state from the store ─────────────────────────────────────────────────
    from bench.ticket_store import TicketStore  # noqa: E402
    st = TicketStore(); st.load()

    def resolve(pairs, label):
        rows, missing, wrongkind = [], [], []
        for kind, h in pairs:
            #: ★ THE STORED KEY IS THE BARE 12-HEX DIGEST. The `kind:` prefix is a
            #: DISPLAY form only, so `get("stm:51032bd6d521")` misses every row --
            #: which is exactly `a_store_key_is_not_an_identifier` and
            #: `a_prefix_is_not_an_identity`. The first run of this script reported
            #: 0 of 27 for that reason; the miss was the instrument, not the data.
            #: The kind is still CHECKED, so a digest collision across kinds cannot
            #: pass silently.
            t = st.get(h)
            if t is None:
                missing.append(f"{kind}:{h}"); continue
            if t.kind != kind:
                wrongkind.append((f"{kind}:{h}", t.kind))
            rows.append((f"{kind}:{h}", t.status, getattr(t, "severity", None),
                         getattr(t, "blocks", None), t.title[:58]))
        print(f"\n=== {label}: {len(rows)} resolved in store, {len(missing)} missing ===")
        for tid, status, sev, blocks, title in rows:
            print(f"  {status:12s} {sev or '-':12s} {blocks or '-':6s} {tid}  {title}")
        if missing:
            print("  MISSING:", missing)
        if wrongkind:
            print("  KIND MISMATCH:", wrongkind)
        assert not missing, f"{len(missing)} of {len(pairs)} hashes absent from the store"
        assert not wrongkind, f"kind mismatch: {wrongkind}"
        return rows

    r1 = resolve(half1, "ORIGINAL 20")
    r2 = resolve(half2, "SECOND HALF 7")

    #: ★ THE SETTLED SET IS THE STORE'S OWN, NOT A HAND-SPELLED COPY. Corrected
    #: 2026-11-29. The line here used to read
    #:     SETTLED = {"CLOSED", "WITHDRAWN", "INVALID", "DUPLICATE", "DEPRECATED"}
    #: and it disagreed with `bench/ticket_store.TERMINAL` in BOTH directions:
    #: `WITHDRAWN` is not a ticket status at all (`"WITHDRAWN" in STATUSES` is
    #: False, so that member could never match), and `CONFIRMED`, `MERGED` and
    #: `REFUTED` ARE terminal and were omitted. The answer it gave was RIGHT --
    #: all 27 of these tickets carry only CLOSED or OPEN, so the symmetric
    #: difference is empty on this population -- which is precisely
    #: `a_fail_safe_must_not_be_recorded_as_a_fact`: a correct number from a wrong
    #: predicate, latent until the first one of these is MERGED or REFUTED.
    #: `do_not_re_derive_a_population_a_helper_defines`.
    #:
    #: REJECTED IS ADDED DELIBERATELY AND IS NAMED HERE RATHER THAN FOLDED IN.
    #: The store keeps it outside TERMINAL on purpose, because a declined feature
    #: request is not a refuted finding. For a BURNDOWN the question is "is this
    #: item still owed", and only the founder may reject, so his rejection IS a
    #: resolution. The assertion below refuses any future store change that would
    #: make this set smaller than TERMINAL.
    from bench.ticket_store import TERMINAL, REJECTED, STATUSES  # noqa: E402
    SETTLED = set(TERMINAL) | {REJECTED}
    assert SETTLED >= set(TERMINAL), "the settled set no longer covers TERMINAL"
    assert SETTLED <= set(STATUSES), (
        f"settled names statuses the store does not have: "
        f"{sorted(SETTLED - set(STATUSES))}")


    def tally(rows):
        done = sum(1 for _, s, *_ in rows if s in SETTLED)
        return done, len(rows)

    d1, n1 = tally(r1)
    d2, n2 = tally(r2)
    dA, nA = d1 + d2, n1 + n2
    print(f"\nORIGINAL 20 : {d1} settled of {n1}")
    print(f"SECOND 7    : {d2} settled of {n2}")
    print(f"COMBINED 27 : {dA} settled of {nA}")

    #: ★ THE SELF-CHECK THE P-PASS SAID WAS MISSING, added 2026-11-29.
    #: Deleting `CLOSED` from the settled set used to yield a wrong headline and
    #: still exit 0, so the number printed above had NO FAILABLE ASSERTION behind
    #: it. The cross-check is against the DELIVERED document's own 3 stated
    #: tallies, which come from a different generator
    #: (`scripts/build_his_drilldown_list_2026-11-26.py`) reading the same store at
    #: an earlier moment -- 2 independent routes to 1 quantity.
    #:
    #: ★ IT IS A FLOOR, NOT AN EQUALITY, AND THAT IS THE WHOLE DESIGN.
    #: `an_open_entrys_measurement_is_a_snapshot`: the markdown is frozen at the
    #: hour it was generated, so a ticket closing afterwards MUST move the live
    #: count above it. An equality assertion would go red every time work
    #: progressed, which is `a_guard_can_pin_the_defect_as_current_behaviour` --
    #: and a guard that punishes progress gets switched off. A floor goes red only
    #: on the thing that is actually wrong: a count that has gone DOWN.
    #:
    #: A REOPENED ticket is the 1 legitimate way the floor can break. It is
    #: DETECTED AND NAMED rather than asserted away, because reporting a real
    #: reopening as a broken instrument is the error this block exists to avoid.
    doc_claims = {}
    for _key, _pat in (
            ("original", r"(\d+) of (\d+) are resolved"),
            ("second", r"(\d+) actions, (\d+) resolved"),
            ("combined", r"(\d+) of his actions across both halves: (\d+) resolved")):
        _m = re.search(_pat, text)
        assert _m, f"the document no longer states its {_key} tally: /{_pat}/"
        doc_claims[_key] = tuple(int(g) for g in _m.groups())

    reopened = [r[0] for r in r1 + r2 if r[1] == "REOPENED"]
    print("\n=== SELF-CHECK against the delivered document's own 3 tallies ===")
    print(f"  document says  original {doc_claims['original'][0]} of "
          f"{doc_claims['original'][1]}, second {doc_claims['second'][1]} of "
          f"{doc_claims['second'][0]}, combined {doc_claims['combined'][1]} of "
          f"{doc_claims['combined'][0]}")
    print(f"  live store says original {d1} of {n1}, second {d2} of {n2}, "
          f"combined {dA} of {nA}")
    print(f"  REOPENED among the 27 : {len(reopened)} {reopened}")

    #: Row COUNTS are exact: the document's table is the definition of the
    #: population, so a disagreement here is a parse fault, never progress.
    assert n1 == doc_claims["original"][1], f"{n1} rows, document says {doc_claims['original'][1]}"
    assert n2 == doc_claims["second"][0], f"{n2} rows, document says {doc_claims['second'][0]}"
    assert nA == doc_claims["combined"][0], f"{nA} rows, document says {doc_claims['combined'][0]}"

    if reopened:
        print(f"  FLOOR NOT APPLIED: {len(reopened)} ticket(s) were REOPENED, so a "
              f"fall in the settled count is the record, not a defect.")
    else:
        for _k, _live, _claimed in (("original", d1, doc_claims["original"][0]),
                                    ("second", d2, doc_claims["second"][1]),
                                    ("combined", dA, doc_claims["combined"][1])):
            assert _live >= _claimed, (
                f"the {_k} settled count FELL: live {_live} < document {_claimed}, "
                f"and no ticket is REOPENED. Either the settled predicate is wrong "
                f"or a ticket left a terminal status without being reopened.")
        print("  FLOOR HOLDS on all 3: no settled count has fallen.")

    # how many of the OPEN ones block the orchestrator run
    open1 = [r for r in r1 + r2 if r[1] not in SETTLED]
    blk = [r for r in open1 if (r[3] or "") == "B20"]
    crit = [r for r in open1 if (r[2] or "") == "CRITICAL"]
    print(f"\nOPEN across both halves: {len(open1)}")
    print(f"  of those, blocks=B20 : {len(blk)}  -> {[r[0] for r in blk]}")
    print(f"  of those, CRITICAL   : {len(crit)} -> {[r[0] for r in crit]}")

    # ── intervals, 2 tools each ───────────────────────────────────────────────────
    import numpy as np
    from scipy.stats import beta as sbeta
    from statsmodels.stats.proportion import proportion_confint
    from mpmath import mp, mpf
    mp.dps = 40

    def interval(k, n, label):
        p = k / n
        w_sm = proportion_confint(k, n, alpha=0.05, method="wilson")
        z = 1.959963984540054
        ph = k / n
        den = 1 + z * z / n
        centre = (ph + z * z / (2 * n)) / den
        half = z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
        w_np = (centre - half, centre + half)
        cp_sm = proportion_confint(k, n, alpha=0.05, method="beta")
        cp_sp = (0.0 if k == 0 else float(sbeta.ppf(0.025, k, n - k + 1)),
                 1.0 if k == n else float(sbeta.ppf(0.975, k + 1, n - k)))
        p_mp = float(mpf(k) / mpf(n))
        print(f"\n{label}: {k} of {n} = {p:.6f}  (mpmath {p_mp:.6f}, agree {abs(p-p_mp):.3e})")
        print(f"  Wilson  statsmodels [{w_sm[0]:.6f}, {w_sm[1]:.6f}]")
        print(f"  Wilson  numpy       [{w_np[0]:.6f}, {w_np[1]:.6f}]  agree {max(abs(w_sm[0]-w_np[0]),abs(w_sm[1]-w_np[1])):.3e}")
        print(f"  C-P     statsmodels [{cp_sm[0]:.6f}, {cp_sm[1]:.6f}]")
        print(f"  C-P     scipy       [{cp_sp[0]:.6f}, {cp_sp[1]:.6f}]  agree {max(abs(cp_sm[0]-cp_sp[0]),abs(cp_sm[1]-cp_sp[1])):.3e}")
        assert max(abs(w_sm[0]-w_np[0]), abs(w_sm[1]-w_np[1])) < 1e-12
        assert max(abs(cp_sm[0]-cp_sp[0]), abs(cp_sm[1]-cp_sp[1])) < 1e-12
        return p, w_sm, cp_sm

    interval(d1, n1, "ORIGINAL 20 settled")
    interval(dA, nA, "COMBINED 27 settled")

    # ── has the master task list grown since the instruction? ─────────────────────
    spec = importlib.util.spec_from_file_location("tlm", REPO / "scripts" / "task_list_markers.py")
    tlm = importlib.util.module_from_spec(spec)
    sys.modules["tlm"] = tlm
    argv, sys.argv = sys.argv, ["tlm"]
    try:
        spec.loader.exec_module(tlm)
    finally:
        sys.argv = argv

    #: ★ THE WINDOW BOUND GOES THROUGH THE HELPER, NOT AS A BARE DATE. A bare
    #: `--since=2026-11-20` means "that date at the CURRENT TIME OF DAY", so the
    #: window slides every time the script runs and a commit can silently leave it.
    #: `cdsfl_utils.git_since` pins it to the start of the day. Corrected 2026-11-29
    #: when `test_a_bare_date_is_not_a_window_bound_2026-11-26.py` refused the board
    #: on this exact line.
    WINDOW_OPENS = "2026-11-20"
    sys.path.insert(0, str(REPO / "scripts"))
    from cdsfl_utils import git_since  # noqa: E402

    log = subprocess.run(["git", "log", "--format=%H|%cI|%s", git_since(WINDOW_OPENS),
                          "--", LIST_REL], cwd=REPO, capture_output=True, text=True, check=True)
    commits = [l.split("|", 2) for l in log.stdout.strip().splitlines() if l.strip()]
    commits.reverse()
    print(f"\n=== master task list, entry count per commit since {WINDOW_OPENS} ({len(commits)} commits) ===")
    counts = []
    with tempfile.TemporaryDirectory() as td:
        for sha, when, subj in commits:
            blob = subprocess.run(["git", "show", f"{sha}:{LIST_REL}"], cwd=REPO,
                                  capture_output=True, text=True)
            if blob.returncode != 0:
                print(f"  {sha[:8]} {when[:16]}  (absent)"); continue
            tmp = pathlib.Path(td) / f"{sha[:8]}.md"
            tmp.write_text(blob.stdout, encoding="utf-8")
            n = len(tlm.parse_entries(tmp))     # the SEAM: pass the path, never the global
            counts.append((sha, when, n))
            print(f"  {sha[:8]} {when[:16]}  {n:4d} entries   {subj[:60]}")
    live = len(tlm.parse_entries(tlm.LIST))
    print(f"  WORKING TREE     {live:4d} entries (uncommitted)")
    if counts:
        print(f"\nGROWTH across the window: {counts[0][2]} -> {live} = +{live - counts[0][2]}")

    # ── the churn question, measured ──────────────────────────────────────────────
    #: ★ HIS FRAMING, 2026-11-27: he instructed the drill-down list because he had
    #: judged that I was CHURNING -- fixing ever more minor issues without getting
    #: closer to the orchestrator run. The decisive quantity is not the TOTAL entry
    #: count, which can grow for good reasons, but the OPEN count: a converging
    #: backlog falls, a churning one rises.
    import collections            # `re` comes from the module-level import;
    #: re-importing it here made it LOCAL to main(), so every earlier use in
    #: this function raised UnboundLocalError -- ruff F823, introduced by the
    #: 2026-11-30 body move and caught by the lint, not by reading.


    if __name__ == "__main__":
        # ★ THE CANONICAL HELP BLOCK. `answer_help` must be reachable under
        # `python3 -m`, so the `sys.path` insert built from `__file__` precedes the
        # import INSIDE the same `try`. Guarded by `__main__` because at module
        # level it would read the IMPORTING process's argv -- entry B212.
        try:
            import sys as _sys
            import pathlib as _pl
            _here = str(_pl.Path(__file__).resolve().parent)
            if _here not in _sys.path:
                _sys.path.insert(0, _here)
            from _cli_help import answer_help
        except ImportError:
            pass
        else:
            answer_help(__doc__, __file__)

    ADD = re.compile(r"Added (\d{4}-\d{2}-\d{2})")
    print("\n=== OPEN vs DONE per commit (the convergence test) ===")
    print("commit   when              total  OPEN  DONE  other")
    series = []
    with tempfile.TemporaryDirectory() as td:
        for sha, when, _subj in commits:
            b = subprocess.run(["git", "show", f"{sha}:{LIST_REL}"], cwd=REPO,
                               capture_output=True, text=True)
            if b.returncode:
                continue
            tmp = pathlib.Path(td) / f"o{sha[:8]}.md"
            tmp.write_text(b.stdout, encoding="utf-8")
            es = tlm.parse_entries(tmp)
            c = collections.Counter(e.state for e in es)
            series.append((sha, when, len(es), c["OPEN"], c["DONE"]))
            print(f"{sha[:8]} {when[:16]}  {len(es):5d} {c['OPEN']:5d} {c['DONE']:5d} "
                  f"{len(es)-c['OPEN']-c['DONE']:5d}")
    live_es = tlm.parse_entries(tlm.LIST)
    lc = collections.Counter(e.state for e in live_es)
    print(f"TREE     (uncommitted)    {len(live_es):5d} {lc['OPEN']:5d} {lc['DONE']:5d} "
          f"{len(live_es)-lc['OPEN']-lc['DONE']:5d}")

    #: the trough: the last commit before the 2026-11-24 bulk addition
    trough = min(series, key=lambda r: r[3])
    print(f"\nTROUGH: {trough[0][:8]} {trough[1][:16]}  OPEN={trough[3]} DONE={trough[4]}")
    print(f"NOW   : working tree              OPEN={lc['OPEN']} DONE={lc['DONE']}")
    print(f"  OPEN moved {trough[3]} -> {lc['OPEN']} = +{lc['OPEN']-trough[3]} "
          f"({lc['OPEN']/trough[3]:.4f}x)")
    print(f"  DONE moved {trough[4]} -> {lc['DONE']} = +{lc['DONE']-trough[4]} closed")

    hist = collections.Counter()
    for e in live_es:
        m = ADD.search(e.text or "")
        if m:
            hist[m.group(1)] += 1
    for cut, why in (("2026-11-21", "the standing-goal handover"),
                     ("2026-11-24", "the bulk addition"),
                     ("2026-11-26", "the drill-down instruction")):
        n = sum(v for k, v in hist.items() if k >= cut)
        stillopen = sum(1 for e in live_es
                        if (lambda m: bool(m) and m.group(1) >= cut)(ADD.search(e.text or ""))
                        and e.state == "OPEN")
        print(f"  added on/after {cut} ({why}): {n}, of which still OPEN: {stillopen}")

    print("\n=== what writes the derived task-list files ===")
    for rel in ("experimental_notes/CDSFL_TASK_LIST_ONE_LINE.md",
                "experimental_notes/CDSFL_TASK_LIST_SETTLED_ARCHIVE_2026-11-27.md",
                LIST_REL):
        d = subprocess.run(["git", "diff", "--numstat", "--", rel], cwd=REPO,
                           capture_output=True, text=True).stdout.strip()
        print(f"  {rel}: {d or 'clean'}")
    #: ★ THE MIRROR SYNC WRITES ONLY THE DESKTOP SIDE. Checked by reading its own
    #: writer, which assigns `dst = DESKTOP / desktop_name` and never writes `src`.
    mir = (REPO / "scripts" / "sync_desktop_mirrors.py").read_text()
    assert "dst, src" not in mir
    print("  sync_desktop_mirrors.py writes DESKTOP only (repo is the source)")

    return 0


if __name__ == "__main__":
    try:
        import sys as _sys
        import pathlib as _pl
        _here = str(_pl.Path(__file__).resolve().parent)
        if _here not in _sys.path:
            _sys.path.insert(0, _here)
        from _cli_help import answer_help
    except ImportError:
        pass
    else:
        answer_help(__doc__, __file__)
    raise SystemExit(main())
