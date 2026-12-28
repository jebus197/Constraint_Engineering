#!/usr/bin/env python3
"""P-PASS ON THE SUSPENSION: do the 2 park files actually make the gates permit?

★ A FILE EXISTING IS NOT EVIDENCE THE GATE HONOURS IT. `execute-do-not-grep`:
the predicate must be CALLED and `main()` DRIVEN, because the park check could
be behind a condition that never runs, or read a different path than the
constant declares (cy_monitor_gate has a `parked_path()` indirection honouring
CDSFL_CY_PARKED, so the constant alone does not settle it).

HYPOTHESIS: with both files present, each hook's park predicate returns True and
each hook's main() exits 0 on a payload that would otherwise refuse.

FALSIFIED BY: a predicate returning False with the file present, a main() exiting
non-zero, or the park check sitting after the refusal in the control flow.

SINCE 2026-12-28 cy_monitor_gate IS IN USE AGAIN, on the founder's yes of that day,
with its count repaired, so its live park file is gone. Its half is driven here with
a park file, a state file and a log folder of this program's own: what is proved is
that a park file would still bind, should he want 1 again.
"""
from __future__ import annotations
import importlib.util, io, json, os, pathlib, sys, contextlib, tempfile

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m



def main() -> int:
    """The body, moved here 2026-11-30 so IMPORTING this file does
    nothing -- an import sweep used to execute it. Entry B293.
    """
    with tempfile.TemporaryDirectory() as own:
        mine = {"CDSFL_CY_PARKED": f"{own}/parked", "CDSFL_CY_STATE": f"{own}/state.json",
                "CDSFL_CY_LOGS": f"{own}/logs"}
        pathlib.Path(mine["CDSFL_CY_PARKED"]).write_text("parked by this program\n")
        old = {k: os.environ.get(k) for k in mine}
        os.environ.update(mine)
        try:
            return _checks(pathlib.Path(mine["CDSFL_CY_STATE"]))
        finally:
            for k, v in old.items():
                os.environ.pop(k, None) if v is None else os.environ.update({k: v})


def _checks(state: pathlib.Path) -> int:
    H = pathlib.Path.home()/".claude/hooks"
    wnn = load("wnn2", H/"work_not_narrate.py")
    cy  = load("cy2",  H/"cy_monitor_gate.py")

    print("1. THE PARK PREDICATES, CALLED")
    print(f"   work_not_narrate.PARKED      = {wnn.PARKED}")
    print(f"   work_not_narrate.PARKED.exists() = {wnn.PARKED.exists()}")
    print(f"   work_not_narrate.is_parked() = {wnn.is_parked()}")
    print(f"   cy_monitor_gate.parked_path()= {cy.parked_path()}")
    print(f"   cy_monitor_gate.parked()     = {cy.parked()}")
    assert wnn.is_parked() is True, "work_not_narrate does NOT see its park file"
    assert cy.parked()     is True, "cy_monitor_gate does NOT see its park file"
    print("   BOTH predicates return True.")
    print()

    print("2. IS THE CHECK BEFORE THE REFUSAL? (line order in main())")
    src_w = (H/"work_not_narrate.py").read_text().splitlines()
    src_c = (H/"cy_monitor_gate.py").read_text().splitlines()
    def find(src, needle, after=0):
        for i, l in enumerate(src[after:], start=after+1):
            if needle in l: return i
        return -1
    w_main  = find(src_w, "def main(")
    w_park  = find(src_w, "if is_parked():", w_main)
    w_block = find(src_w, "used = spend_refusal(", w_main)
    c_main  = find(src_c, "def main(")
    c_park  = find(src_c, "if parked():", c_main)
    c_ref   = find(src_c, "refuse = used <=", 0)
    print(f"   work_not_narrate: main() at {w_main}, park check at {w_park}, "
          f"refusal at {w_block}  -> park is {'BEFORE' if w_park < w_block else 'AFTER'}")
    print(f"   cy_monitor_gate : main() at {c_main}, park check at {c_park}, "
          f"refusal computed at {c_ref}")
    assert w_park < w_block, "park check comes AFTER the refusal -- it cannot help"
    print()

    print("3. DRIVING main() ON A PAYLOAD THAT WOULD OTHERWISE REFUSE")
    #: the shape work_not_narrate refuses on: open work, no `d`, no commit,
    #: few tool calls, lots of prose. The real transcript is the live one.
    tp = str(pathlib.Path.home()/".claude/projects/-Users-georgejackson-Developer-Projects"
             /"a07b3790-0a2a-4978-aedb-bd842c0493d3.jsonl")
    for name, mod in (("work_not_narrate", wnn), ("cy_monitor_gate", cy)):
        payload = json.dumps({"transcript_path": tp, "stop_hook_active": False,
                              "session_id": "a07b3790-0a2a-4978-aedb-bd842c0493d3"})
        old = sys.stdin
        sys.stdin = io.StringIO(payload)
        buf_o, buf_e = io.StringIO(), io.StringIO()
        try:
            with contextlib.redirect_stdout(buf_o), contextlib.redirect_stderr(buf_e):
                rc = mod.main()
        except SystemExit as e:
            rc = e.code
        finally:
            sys.stdin = old
        out = (buf_o.getvalue() + buf_e.getvalue()).strip()
        print(f"   {name:18s} main() -> exit {rc}   output: {out[:70] or '(silent)'}")
        assert rc == 0, f"{name} did NOT permit the stop: exit {rc}"
    print()

    print("4. FALSIFICATION: point the predicate at an ABSENT path and confirm it flips")
    #: ★ THIS USED TO MOVE THE LIVE PARK FILES AND THAT WAS A REAL HAZARD. Those 2
    #: files were what held the Stop loop open; a guard executing every producer in
    #: scripts/ would have briefly removed them, and a crash between the move and
    #: the move-back would have lost them outright -- `a guard can write to the live
    #: file it guards`, on a file whose absence restarts the thing it suppresses.
    #: The absent-path arm is tested by REDIRECTING each module's own path, so the
    #: live files are never touched. For cy_monitor_gate that is its documented
    #: CDSFL_CY_PARKED override; for work_not_narrate the module constant is
    #: rebound and restored in a finally block.
    # `_cli_help` lives in scripts/. Locate it rather than assume a depth.
    for _cand in (pathlib.Path(__file__).resolve().parent,
                  *pathlib.Path(__file__).resolve().parents):
        if (_cand / "_cli_help.py").is_file():
            sys.path.insert(0, str(_cand))
            break
    from _cli_help import answer_help  # noqa: E402

    #: ★ ANSWERED BEFORE ANY SIDE EFFECT, which is the whole point for this family.
    #: `bench/tests/test_help_is_answered_2026-09-11.py` RUNS every measurement
    #: script in scripts/ with `--help` and requires a usage line, and it refused
    #: a 56.9 min board on 2026-11-25 because 3 of these ran their full
    #: measurement instead. In 1 case that meant monkeypatching socket.getaddrinfo
    #: on a help flag. answer_help() returns immediately when argv is empty, so an
    #: ordinary run reaches exactly the code it reached before.
    answer_help(__doc__, __file__)
    absent = pathlib.Path(tempfile.gettempdir())/"cdsfl_definitely_not_parked_probe"
    if absent.exists():
        absent.unlink()
    assert not absent.exists()

    live_w = wnn.PARKED
    try:
        wnn.PARKED = absent
        pred_w = wnn.is_parked()
    finally:
        wnn.PARKED = live_w
    back_w = wnn.is_parked()
    print(f"   work_not_narrate   absent path -> predicate {pred_w};  live -> {back_w}")
    assert pred_w is False, "work_not_narrate park predicate is TRUE with no file -- vacuous"
    assert back_w is True,  "work_not_narrate live park file no longer seen"

    old_env = os.environ.get("CDSFL_CY_PARKED")
    try:
        os.environ["CDSFL_CY_PARKED"] = str(absent)
        pred_c = cy.parked()
    finally:
        if old_env is None:
            os.environ.pop("CDSFL_CY_PARKED", None)
        else:
            os.environ["CDSFL_CY_PARKED"] = old_env
    back_c = cy.parked()
    print(f"   cy_monitor_gate    absent path -> predicate {pred_c};  own park file -> {back_c}")
    assert pred_c is False, "cy_monitor_gate park predicate is TRUE with no file -- vacuous"
    assert back_c is True,  "cy_monitor_gate no longer sees its own park file"

    #: and the live file must still be on disk, untouched, after all of the above
    assert live_w.is_file(), f"LIVE PARK FILE MISSING: {live_w}"
    assert not state.exists(), "a parked cy_monitor_gate counted a refusal"
    print("   work_not_narrate's LIVE park file still present and untouched.")
    print()
    print("ALL 4 CHECKS PASS. A park file is honoured before the refusal in both")
    print("hooks, both main() calls exit 0, and the predicates are NOT vacuous --")
    print("each flips to False when its file is removed.")
    print()
    print("UNCHANGED, deliberately: no hook source, no settings.json, no permissions,")
    print("no trust flag, and the pre-commit board. work_not_narrate is parked until")
    print("its file is deleted; cy_monitor_gate has been in use again since 2026-12-28.")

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
