#!/usr/bin/env python3
"""F10: the FFAFP gate's heredoc sentinel protects 1 of the 5 steps, not 5.

MATERIAL-IMPACT: DIRECTED -- fix list item F10, his instruction 2026-12-12:
"Continue with F10, then the rest in sequence."

WHAT THE FIX LIST HYPOTHESISED, and it is REFUTED in its literal form:
    "Its message names `<heredoc-write>` and `<in-place>` -- sentinels, not
     paths -- which never reach `classify_path`."
Driven here: BOTH sentinels reach `classify_path` and both return `other`.

WHAT IS ACTUALLY WRONG, and it follows from that `other`:
    `audit()` gates FIND, FOLLOW, FIX and P-PASS behind `code_touched`, which is
    `"code" in {classify_path(m) for m in muts}`. A sentinel classifies `other`,
    so a turn whose ONLY mutation evidence is the sentinel is demanded exactly 1
    step -- ANALYSE -- and ANALYSE is satisfied by the heredoc body itself
    importing a STEM tool or running a test.

    `bash_mutations`'s own comment says the opposite in as many words:
      "an empty mutation list makes `is_work` False, which silences FIND,
       FOLLOW, ANALYSE and P-PASS together. That is strictly worse than a
       phantom name"
    and
      "The sentinel keeps `is_work` True, which is the property the fallback
       exists to protect ... so `is_work` cannot be silenced by this change and
       no step is lost."
    `is_work` is indeed kept. 4 of the 5 steps are lost anyway, because they are
    not gated on `is_work`.

A SECOND, SMALLER ASYMMETRY, measured here too: `_bases_of` special-cases
`<in-place>` to the empty set -- which routes `followed` to the lenient
"any scan before the edit" branch -- and does NOT special-case
`<heredoc-write>`, whose base set is the literal token. So in a MIXED turn the
sentinel contributes a disjunct satisfiable only by a scan whose text contains
`<heredoc-write>`. `bash_mutations:749` declares the 2 sentinels equivalent --
"falling back to `<heredoc-write>` exactly as `sed -i` falls back to
`<in-place>`" -- so this is the module disagreeing with its own stated design.

DECISION RULE, FIXED BEFORE ANY NUMBER WAS KNOWN:
  * The hypothesis is FALSIFIED if `classify_path("<heredoc-write>")` returns
    "code", or if `code_touched` is True for a sentinel-only turn, or if a
    driven heredoc that really writes a `.py` file does NOT produce the
    sentinel.
  * The defect is WORTH REPAIRING only if BOTH hold: (a) the driven case shows a
    real code write reduced to the sentinel with `code_touched` False, and
    (b) the historical scan finds >= 1 real turn whose mutation set is
    sentinel-only. Otherwise it is recorded as LATENT and parked under C1.

Every proportion carries a Wilson and a Clopper-Pearson interval on 2
independent routes, per the 21 Apr 2026 two-tool rule.

Usage:  python3 scripts/the_sentinel_loses_4_of_5_ffafp_steps_2026-12-12.py [--max-mb N]
"""
from __future__ import annotations

import argparse
import importlib.util
import math
import pathlib
import sys
import time

REPO = pathlib.Path(__file__).resolve().parents[1]
HOOK = REPO / "hooks" / "ffafp_audit.py"
TRANSCRIPTS = pathlib.Path.home() / ".claude" / "projects" / "-Users-georgejackson-Developer-Projects"

SENTINELS = ("<heredoc-write>", "<in-place>")


def load_hook(hook_path=None):
    """Load a NAMED copy of the hook, so a before/after is measurable.

    A figure true only of the working tree may not be declared without naming
    its revision, so the copy under test is printed with every run.
    """
    spec = importlib.util.spec_from_file_location(
        "ffafp_audit", str(hook_path or HOOK))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# -- intervals, 2 routes each ------------------------------------------------
def wilson(k: int, n: int, z: float = 1.959963984540054):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1.0 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def wilson_scipy(k: int, n: int):
    try:
        from statsmodels.stats.proportion import proportion_confint
        lo, hi = proportion_confint(k, n, method="wilson")
        return float(lo), float(hi)
    except Exception:                                     # noqa: BLE001
        return None


def cp_scipy(k: int, n: int):
    try:
        from scipy.stats import beta
        lo = 0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1))
        hi = 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
        return lo, hi
    except Exception:                                     # noqa: BLE001
        return None


def cp_exact(k: int, n: int):
    """Clopper-Pearson from the EXACT binomial tails, bisected -- a 2nd route."""
    from math import comb

    import mpmath as mp
    mp.mp.dps = 60                     # comb(1459, i) is a 400-digit int:
    #                                    `int ** float` raises OverflowError, so
    #                                    the tails are summed in mpf, which also
    #                                    makes this route genuinely independent of
    #                                    scipy's beta quantile.

    def tail_ge(p, k_, n_):
        q = mp.mpf(p)
        return sum(mp.mpf(comb(n_, i)) * q ** i * (1 - q) ** (n_ - i)
                   for i in range(k_, n_ + 1))

    def tail_le(p, k_, n_):
        q = mp.mpf(p)
        return sum(mp.mpf(comb(n_, i)) * q ** i * (1 - q) ** (n_ - i)
                   for i in range(0, k_ + 1))

    def solve(f, target):
        lo, hi = 0.0, 1.0
        for _ in range(200):
            mid = (lo + hi) / 2
            if f(mid) < target:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    low = 0.0 if k == 0 else solve(lambda p: tail_ge(p, k, n), 0.025)
    high = 1.0 if k == n else 1.0 - solve(lambda p: tail_le(1 - p, k, n), 0.025)
    return float(low), float(high)


def report(label: str, k: int, n: int) -> None:
    p = k / n if n else float("nan")
    w1 = wilson(k, n)
    w2 = wilson_scipy(k, n)
    c1 = cp_scipy(k, n)
    c2 = cp_exact(k, n)
    print(f"  {label}: {k} of {n} = {p:.6f}")
    print(f"      Wilson           [{w1[0]:.6f}, {w1[1]:.6f}]"
          + (f"   2nd route agrees to {max(abs(w1[0]-w2[0]), abs(w1[1]-w2[1])):.3e}"
             if w2 else "   (statsmodels unavailable)"))
    if c1:                              # `c2` is there on every machine
        print(f"      Clopper-Pearson  [{c1[0]:.6f}, {c1[1]:.6f}]"
              f"   2nd route agrees to {max(abs(c1[0]-c2[0]), abs(c1[1]-c2[1])):.3e}")
    else:
        print(f"      Clopper-Pearson  [{c2[0]:.6f}, {c2[1]:.6f}]   (exact-tail route only)")


# -- part 1: the hypothesis, driven -----------------------------------------
def part1(m) -> dict:
    print("=" * 78)
    print("PART 1 -- THE LITERAL HYPOTHESIS, DRIVEN")
    print("=" * 78)
    got = {s: m.classify_path(s) for s in SENTINELS}
    for s, v in got.items():
        print(f"  classify_path({s!r}) = {v!r}")
    reached = all(v in ("code", "doc", "transient", "unresolved", "other") for v in got.values())
    print(f"  -> both sentinels REACH classify_path: {reached}")
    print(f"  -> literal hypothesis ('never reach classify_path'): "
          f"{'REFUTED' if reached else 'SUPPORTED'}")
    print(f"  -> control: classify_path('hooks/ffafp_audit.py') = "
          f"{m.classify_path('hooks/ffafp_audit.py')!r}")
    return got


def part2(m) -> dict:
    print()
    print("=" * 78)
    print("PART 2 -- WHICH OF THE 5 STEPS A SENTINEL-ONLY TURN IS DEMANDED")
    print("=" * 78)
    out = {}
    for s in SENTINELS:
        turn = {"mutations": [s], "searches": [], "scans": [], "reads": {},
                "first_mut": 0, "last_mut": 0, "mut_first": {s: 0}}
        v = m.audit(turn)
        out[s] = v
        print(f"  mutation={s!r}")
        print(f"      is_work={v['is_work']}  code={v['code']}  doc_only={v['doc_only']}")
        print(f"      missing={v['missing']}")
    ctl = {"mutations": ["bench/board_budget.py"], "searches": [], "scans": [],
           "reads": {}, "first_mut": 0, "last_mut": 0,
           "mut_first": {"bench/board_budget.py": 0}}
    cv = m.audit(ctl)
    print("  CONTROL, a real code path, same empty turn:")
    print(f"      is_work={cv['is_work']}  code={cv['code']}  missing={cv['missing']}")
    out["__control__"] = cv
    return out


def part3(m) -> dict:
    """A REAL repo code write reduced to the sentinel.

    ★ THE FIRST VERSION OF THIS FUNCTION WAS VACUOUS AND SAID SO LOUDLY.
    It wrote to a `tempfile.mkdtemp()` path and spelled that path as a quoted
    literal in the body, so (a) `heredoc_write_targets` read the literal and
    named the real file, and (b) `classify_path` called the temp path
    `transient`, which made `is_work` False. BOTH fixture choices removed the
    very condition under test -- `the passing input cannot test a defence`.

    The faithful shape is the one `bash_mutations`'s own RESIDUAL LIMIT comment
    names: a body that READS an existing file (so a stale quoted path survives
    the existence filter and then fails the freshness filter) and WRITES through
    a COMPUTED path (so no literal reaches the resolver). The list empties and
    falls back to the sentinel while a real `.py` file lands in the repository.
    """
    import subprocess
    rel = "bench/_f10_sentinel_probe.py"
    target = REPO / rel
    assert not target.exists(), f"probe target already exists: {target}"
    # A STALE existing file, read only. Its quoted name survives the existence
    # filter and fails the 900 s freshness filter, which is what empties the list.
    stale = "docs/GLOSSARY.md"
    assert (REPO / stale).exists(), f"fixture missing: {stale}"
    stale_age = time.time() - (REPO / stale).stat().st_mtime
    parts_expr = '["bench", "_f10_sentinel_probe", "py"]'
    cmd = (
        "python3 - <<'PY'\n"
        "import pathlib\n"
        f"cfg = pathlib.Path({stale!r})\n"
        "_ = cfg.read_text(encoding='utf-8')[:10]\n"
        f"parts = {parts_expr}\n"
        "tgt = pathlib.Path(parts[0]) / (parts[1] + chr(46) + parts[2])\n"
        "tgt.write_text(chr(100)+chr(101)+chr(102)+' f():' + chr(10) + '    return 1' + chr(10))\n"
        "PY\n"
    )
    rc = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True,
                        cwd=str(REPO))
    sig = m.bash_signals(cmd)
    muts = sig["mutations"]
    turn = {"mutations": [], "searches": [], "scans": [], "reads": {},
            "first_mut": None, "last_mut": None, "mut_first": {}}
    for q in muts:
        if m.classify_path(q) not in ("transient", "unresolved"):
            turn["mutations"].append(q)
            turn["first_mut"] = 0 if turn["first_mut"] is None else turn["first_mut"]
            turn["last_mut"] = 0
            turn["mut_first"].setdefault(q, 0)
    v = m.audit(turn)
    existed = target.exists()
    body_ok = existed and "return 1" in target.read_text(encoding="utf-8")
    print(f"  bash exit code                 : {rc.returncode}  {rc.stderr.strip()[:120]}")
    print(f"  stale fixture age              : {stale_age / 3600.0:.1f} h "
          f"(window is {m.HEREDOC_WRITE_WINDOW_S / 3600.0:.2f} h)")
    print(f"  a real repo .py file now exists: {existed}  ({rel})")
    print(f"  its body is what we wrote      : {body_ok}")
    print(f"  classify_path of the REAL target: "
          f"{m.classify_path(rel)!r}   <- what the gate SHOULD have seen")
    print(f"  bash_mutations returned        : {muts}")
    print(f"  audit: is_work={v['is_work']}  code={v['code']}  missing={v['missing']}")
    holds = (body_ok and muts == ["<heredoc-write>"] and not v["code"]
             and m.classify_path(rel) == "code")
    print(f"  -> a REAL code write, demanded {len(v['missing'])} of 5 steps: "
          f"{'HOLE CONFIRMED' if holds else 'NOT CONFIRMED'}")
    # CLEAN UP AND ASSERT IT, so the probe cannot leave the tree dirty.
    if target.exists():
        target.unlink()
    assert not target.exists(), f"probe failed to remove {target}"
    porc = subprocess.run(["git", "status", "--porcelain", "--", rel],
                          capture_output=True, text=True, cwd=str(REPO)).stdout.strip()
    print(f"  cleanup asserted; git says of {rel}: {porc!r}")
    assert porc == "", f"probe left the tree dirty: {porc}"
    return {"muts": muts, "verdict": v, "confirmed": holds}


def part3b(m, max_mb: float) -> dict:
    """The REAL historical commands that produced a sentinel -- did any write code?

    Part 3 shows the hole is CONSTRUCTIBLE. This asks whether it was ever ENTERED:
    of the real Bash commands in the transcripts whose `bash_mutations` returns a
    sentinel, how many have a heredoc body that writes a path this project would
    call CODE? That is the reach of the permissive verdict with a real code write.
    """
    print()
    print("=" * 78)
    print("PART 3b -- DID THE REAL RECORD EVER ENTER THE HOLE?")
    print("=" * 78)
    files = sorted(TRANSCRIPTS.glob("*.jsonl"), key=lambda q: q.stat().st_mtime,
                   reverse=True)
    budget = max_mb * 1e6
    used = 0.0
    n_bash = 0
    n_sent = 0
    n_sent_codeish = 0
    examples = []
    import json as _json
    for q in files:
        size = q.stat().st_size
        if used + size > budget:
            continue
        used += size
        with q.open("r", errors="ignore") as fh:
            for line in fh:
                if '"Bash"' not in line:
                    continue
                try:
                    e = _json.loads(line)
                except Exception:                            # noqa: BLE001
                    continue
                msg = e.get("message") or {}
                content = msg.get("content")
                if not isinstance(content, list):
                    continue
                for blk in content:
                    if not isinstance(blk, dict) or blk.get("name") != "Bash":
                        continue
                    cmd = str((blk.get("input") or {}).get("command") or "")
                    if not cmd:
                        continue
                    n_bash += 1
                    try:
                        muts = m.bash_mutations(cmd)
                    except Exception:                        # noqa: BLE001
                        continue
                    if not any(s in muts for s in SENTINELS):
                        continue
                    n_sent += 1
                    # Does any heredoc body in it write something CODE-shaped?
                    codeish = False
                    for a, b in m.heredoc_spans(cmd):
                        body = cmd[a:b]
                        if not m._PY_WRITE.search(body):
                            continue
                        for cand in m._PY_WRITE_PATH.findall(body):
                            if m.classify_path(cand) == "code":
                                codeish = True
                                break
                        if codeish:
                            break
                    if codeish:
                        n_sent_codeish += 1
                        if len(examples) < 3:
                            examples.append(cmd[:200].replace(chr(10), " | "))
    print(f"  bash calls scanned                       : {n_bash}")
    print(f"  of those, bash_mutations -> a sentinel   : {n_sent}")
    print(f"  of those, a body NAMES a CODE-shaped path     : {n_sent_codeish}"
          "   <- an UPPER bound on entry: the sentinel ERASES the\n              distinction, which is the defect itself")
    if n_bash:
        report("bash calls reduced to a sentinel", n_sent, n_bash)
    if n_sent:
        report("sentinel calls whose body NAMES code (upper bound)",
               n_sent_codeish, n_sent)
    for ex in examples:
        print(f"      e.g. {ex}")
    return {"bash": n_bash, "sentinel": n_sent, "code": n_sent_codeish}


def part4(m) -> dict:
    print()
    print("=" * 78)
    print("PART 4 -- THE `_bases_of` ASYMMETRY (the 2nd, smaller finding)")
    print("=" * 78)
    rows = {}
    for s in SENTINELS:
        sat = []
        cands = ["grep -rn ffafp_audit hooks/", "grep -rn heredoc hooks/",
                 "rg write_text hooks/", f"grep -rn '{s}' hooks/"]
        for c in cands:
            turn = {"mutations": [s], "searches": [[-1, c]],
                    "scans": [[-1, c]], "reads": {}, "first_mut": 0, "last_mut": 0,
                    "mut_first": {s: 0}}
            if m.audit(turn)["followed"]:
                sat.append(c)
        rows[s] = (len(sat), len(cands), sat)
        print(f"  {s!r} alone: `followed` reachable by {len(sat)} of {len(cands)} plausible scans")
        for c in sat:
            print(f"      satisfied by: {c}")
    return rows


# -- part 5: historical reach ----------------------------------------------
def part5(m, max_mb: float) -> dict:
    print()
    print("=" * 78)
    print(f"PART 5 -- HISTORICAL REACH over the real transcripts (budget {max_mb:.0f} MB)")
    print("=" * 78)
    files = sorted(TRANSCRIPTS.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
    budget = max_mb * 1e6
    used, scanned = 0.0, []
    st = {"turns": 0, "work": 0, "sentinel_any": 0, "sentinel_only": 0,
          "sentinel_only_no_code": 0, "code": 0}
    t0 = time.time()
    for p in files:
        size = p.stat().st_size
        if used + size > budget:
            continue
        used += size
        scanned.append((p.name, size))
        state = {"offset": 0, "open": None, "seq": 0, "reads": {}}
        hist = []
        with p.open("r", errors="ignore") as fh:
            m.scan(fh, state, on_close=hist.append)
        if state.get("open"):
            hist.append(m.audit(state["open"], m.prior_read_paths(state)))
        for v in hist:
            if not v:
                continue
            st["turns"] += 1
            if not v["is_work"]:
                continue
            st["work"] += 1
            st["code"] += 1 if v["code"] else 0
            fl = v.get("files") or []
            has = [f for f in fl if f in SENTINELS]
            if has:
                st["sentinel_any"] += 1
                if all(f in SENTINELS for f in fl):
                    st["sentinel_only"] += 1
                    if not v["code"]:
                        st["sentinel_only_no_code"] += 1
    print(f"  files scanned: {len(scanned)}  ({used / 1e6:.1f} MB in {time.time() - t0:.1f} s)")
    for n, s in scanned:
        print(f"      {n}  {s / 1e6:.1f} MB")
    print(f"  turns={st['turns']}  work turns={st['work']}  code-touching={st['code']}")
    print()
    if st["work"]:
        report("work turns naming a sentinel", st["sentinel_any"], st["work"])
        report("work turns whose mutation set is SENTINEL-ONLY", st["sentinel_only"], st["work"])
    if st["sentinel_any"]:
        report("of sentinel turns, those with code_touched FALSE",
               st["sentinel_only_no_code"], st["sentinel_any"])
    return st


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hook", default=None,
                    help="path to the ffafp_audit.py copy under test; "
                         "defaults to the live hooks/ copy")
    ap.add_argument("--max-mb", type=float, default=260.0,
                    help="transcript byte budget; the newest files are taken first")
    a = ap.parse_args(argv)
    m = load_hook(a.hook)
    print(f"hook under test: {a.hook or HOOK}")
    print(f"HEREDOC_WRITE_WINDOW_S = {getattr(m, 'HEREDOC_WRITE_WINDOW_S', 'ABSENT')}")
    print()
    part1(m)
    p2 = part2(m)
    p3 = part3(m)
    p3b = part3b(m, a.max_mb)
    part4(m)
    p5 = part5(m, a.max_mb)

    print()
    print("=" * 78)
    print("DECISION, against the rule fixed before the numbers")
    print("=" * 78)
    driven = p3["confirmed"]
    reach = p5["sentinel_only"] >= 1
    print(f"  (a) driven case shows a real code write with code_touched False : {driven}")
    print(f"  (b) >= 1 historical sentinel-only work turn                     : {reach}"
          f"  ({p5['sentinel_only']} found)")
    print(f"  steps demanded of a sentinel-only turn: "
          f"{len(p2['<heredoc-write>']['missing'])} of 5 "
          f"-> {p2['<heredoc-write>']['missing']}")
    print(f"  steps demanded of the real-path control: "
          f"{len(p2['__control__']['missing'])} of 5 -> {p2['__control__']['missing']}")
    entered = p3b["code"] >= 1
    print("  (c) the real record entered the hole with a code write        : "
          f"{entered}  ({p3b['code']} of {p3b['sentinel']} sentinel calls)")
    verdict = "REPAIR" if (driven and reach) else "LATENT -- record and park under C1"
    print(f"  VERDICT: {verdict}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
