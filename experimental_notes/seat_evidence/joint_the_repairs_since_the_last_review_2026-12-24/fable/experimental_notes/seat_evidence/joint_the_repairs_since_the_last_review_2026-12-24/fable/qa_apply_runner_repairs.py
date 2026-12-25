# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1fab1fb3a0a9b273c289111694807dce3157deedbb03c6b92363938632b61379
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Applies the 4 repairs of seat `fable` to bench/reference_runner_v3.py (question A and B(e)).
Each `old` text must occur exactly once, or nothing is written. Kept so that the change can be
read, repeated on the pristine copy beside this file, and checked.

    python3 -B qa_apply_runner_repairs.py [path of the runner]
"""
import pathlib, sys
p = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else
                 pathlib.Path(__file__).resolve().parents[4] / "bench/reference_runner_v3.py")
s = p.read_text()
EDITS = [
# 1. A halt on the alarm ends the rounds as a verdict does: only the close is left.
('''    if "converged_at" in result:        # a verdict has ended its rounds: only the close is left
        loop_cap = start_round
''',
 '''    # A halt on the irreducible-queue alarm ends them too (seat `fable`, 2026-12-24): cut off in
    # its close and carried on, such a run played the next round as if it had never halted.
    if "converged_at" in result or result.get("halted"):    # only the close is left
        loop_cap = start_round
'''),
('''    if "converged_at" in result and round_idx >= start_round:
        _ckpt["report_so_far"] = {k: v for k, v in result.items() if k not in _report_header}
''',
 '''    if ("converged_at" in result or result.get("halted")) and round_idx >= start_round:
        _ckpt["converged"] = bool(converged)    # the alarm unsets it after the round has saved it
        _ckpt["report_so_far"] = {k: v for k, v in result.items() if k not in _report_header}
'''),
# 2. A leg that only closes the run closes it from the registry as the last ROUND left it.
('''            _saved = FindingRegistry.from_dict(ckpt_data.get("registry", {}))
''',
 '''            # As the last ROUND left it: once a close has swept, `registry` is the swept one, and
            # a 2nd close of that gave another report (seat `fable`, 2026-12-24, see the sweep).
            _saved = FindingRegistry.from_dict(
                ckpt_data.get("registry_before_the_close") or ckpt_data.get("registry", {}))
'''),
('''                _rs = json.loads(_rs_path.read_text(encoding="utf-8")) if _rs_path.exists() else {}
                _rs["registry"] = registry.to_dict()
                _rs["post_convergence_sweep"] = result["post_convergence_sweep"]
                _rs_path.write_text(json.dumps(_rs, indent=2, default=str), encoding="utf-8")
''',
 '''                _rs = json.loads(_rs_path.read_text(encoding="utf-8")) if _rs_path.exists() else {}
                # ★ THE REGISTRY THE CLOSE STARTED FROM IS KEPT BESIDE THE SWEPT ONE (seat
                # `fable`, 2026-12-24). A run cut off AFTER this line and carried on closed a 2nd
                # time from the swept registry: its report gave the 2nd sweep's counts (1 cleared
                # where the run had cleared 3), an empty list of what was settled, and the
                # figures taken before a sweep on a registry already swept; 54 places differed
                # from the run that was never stopped. From the kept registry the 2nd close is
                # the 1st over again. Written in 1 move, too: cut off inside `write_text`, the
                # file was half there and the run could not be carried on at all.
                _rs.setdefault("registry_before_the_close", _rs.get("registry", {}))
                _rs["registry"] = registry.to_dict()
                _rs["post_convergence_sweep"] = result["post_convergence_sweep"]
                _save_runner_state(_rs_path, _rs)
'''),
# 3. The report says whether the run ever stopped for a person, and what it can say of a pause.
('''    # Save report
    report_path = logs_dir / f"{cfg.experiment_name}_report.json"
''',
 '''    # ★ WHETHER THIS RUN EVER STOPPED FOR A PERSON (seat `fable`, 2026-12-24). The 5 `hil_*`
    # fields are the verdict of the LAST round the gate was asked in. A run that paused in an
    # earlier round and was carried on therefore closed saying "no pause", with only
    # `carried_on_at` to say otherwise, and a cut by a power failure fills that in the same way.
    # And a run that nothing stopped could be read as a test of the pause, which it is not.
    # Read from the records the pauses themselves left in the run's folder, not from a flag.
    try:
        _paused = [(_pf.name, json.loads(_pf.read_text(encoding="utf-8")))
                   for _pf in sorted(logs_dir.glob(f"{cfg.experiment_name}_hil_r*.json"))]
        _paused = [{"round": _pj.get("hil_paused_at_round"), "clause": _pj.get("hil_clause"),
                    "record": _pn} for _pn, _pj in _paused if isinstance(_pj, dict)]
        result["hil_paused_at"] = {
            "rounds": _paused,
            "reading": (
                "The review gate was OFF, so nothing could pause this run. It says nothing "
                "about a pause." if not cfg.hil_review else
                "NO PAUSE. The review gate was asked and never fired, so this run did not "
                "exercise a pause, the watch's decision at a pause, or the carrying on, and "
                "is NO TEST of them." if not _paused else
                f"PAUSED {len(_paused)} time(s) for review, at round(s) "
                f"{[_p['round'] for _p in _paused]} on {[_p['clause'] for _p in _paused]}. "
                f"Carried on at {carried_on_at}, pauses and cuts together.")}
    except Exception as _hp_exc:  # noqa: BLE001 -- never lose a report to bookkeeping
        result["hil_paused_at"] = {"error": f"{type(_hp_exc).__name__}: {_hp_exc}"}

    # Save report
    report_path = logs_dir / f"{cfg.experiment_name}_report.json"
'''),
]
for old, new in EDITS:
    assert s.count(old) == 1, f"found {s.count(old)} time(s), wanted 1:\n{old}"
for old, new in EDITS:
    s = s.replace(old, new)
p.write_text(s)
print(f"{len(EDITS)} edits written to {p}")
