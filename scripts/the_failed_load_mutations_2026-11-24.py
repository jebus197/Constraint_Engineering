#!/usr/bin/env python3
"""Does the new guard actually catch the defect it was written for?

Mutation 1 is the EXACT pre-repair code, so this is a true reversion rather than
an invented break. Every subject restored byte-identically and verified.
"""
import hashlib
import pathlib
import subprocess
import sys


def main() -> int:
    """The body, moved here 2026-11-30 so IMPORTING this file does
    nothing. It ran at module level, so an import sweep executed a
    mutation harness -- writing to its own subject and launching pytest.
    """
    ROOT = pathlib.Path("/Users/georgejackson/Developer_Projects/Constraint_Engineering")
    SUBJ = ROOT / "scripts" / "build_decisions_file_2026-11-07.py"
    GUARD = "bench/tests/test_a_failed_load_leaves_no_shell_2026-11-24.py"

    FIXED = '''    previous = sys.modules.get(name)
        sys.modules[name] = mod
        try:
            spec.loader.exec_module(mod)
        except BaseException:
            if previous is not None:
                sys.modules[name] = previous
            else:
                sys.modules.pop(name, None)
            raise
        return mod'''

    MUTATIONS = [
        (FIXED,
         '''    sys.modules[name] = mod
        spec.loader.exec_module(mod)
        return mod''',
         "the EXACT pre-repair code restored (no cleanup at all)"),
        (FIXED,
         '''    previous = sys.modules.get(name)
        sys.modules[name] = mod
        try:
            spec.loader.exec_module(mod)
        except BaseException:
            sys.modules.pop(name, None)
            raise
        return mod''',
         "a bare pop that does not RESTORE a previous module"),
        (FIXED,
         '''    previous = sys.modules.get(name)
        sys.modules[name] = mod
        try:
            spec.loader.exec_module(mod)
        except Exception:
            if previous is not None:
                sys.modules[name] = previous
            else:
                sys.modules.pop(name, None)
            raise
        return mod''',
         "Exception instead of BaseException (misses KeyboardInterrupt/SystemExit)"),
    ]

    src = SUBJ.read_text(encoding="utf-8")
    before = hashlib.sha256(src.encode()).hexdigest()
    red = 0
    unresolved = 0
    try:
        for old, new, what in MUTATIONS:
            if src.count(old) != 1:
                #: ★ AN UNRESOLVED ANCHOR IS A REFUSAL, NOT A SKIP.
                #: Corrected 2026-12-08. All 3 anchors here resolved 0
                #: times after the subject was re-indented on
                #: 2026-11-30, so this harness printed "0 of 3 mutations
                #: turned the guard red" and EXITED 0 -- a clean verdict
                #: from an instrument that tested nothing, for 8 days. A
                #: skipped mutation is not a passed mutation, and the
                #: sibling harness
                #: scripts/the_board_ceiling_mutations_2026-12-08.py
                #: already counts `unresolved` and returns non-zero. The
                #: anchors themselves are still stale and that is a
                #: SEPARATE job: re-indenting the string literals is what
                #: broke them, so they must be re-derived from the current
                #: subject rather than reformatted.
                print(f"UNRESOLVED  anchor appears {src.count(old)} "
                      f"time(s), expected 1 -- this mutation tested "
                      f"NOTHING: {what}")
                unresolved += 1
                continue
            SUBJ.write_text(src.replace(old, new, 1), encoding="utf-8")
            r = subprocess.run([sys.executable, "-m", "pytest", "-q", "--no-header",
                                "-p", "no:cacheprovider", GUARD],
                               cwd=str(ROOT), capture_output=True, text=True, timeout=600)
            ok = r.returncode != 0
            red += ok
            tail = [ln for ln in (r.stdout or "").splitlines()
                    if "passed" in ln or "failed" in ln]
            print(f"{'RED' if ok else '★ STILL GREEN':14} {what}")
            print(f"               {tail[-1] if tail else '<no summary>'}")
            SUBJ.write_text(src, encoding="utf-8")
    finally:
        SUBJ.write_text(src, encoding="utf-8")
        after = hashlib.sha256(SUBJ.read_text(encoding='utf-8').encode()).hexdigest()
        print(f"\nsubject restored byte-identically: {after == before}")
    print(f"{red} of {len(MUTATIONS)} mutations turned the guard red, "
          f"{unresolved} unresolved")
    if unresolved:
        print(f"\n\u2605 REFUSING: {unresolved} anchor(s) did not resolve, so "
              f"this harness tested {len(MUTATIONS) - unresolved} of "
              f"{len(MUTATIONS)} mutations. Reporting that as a clean "
              f"result is what this exit code now prevents.")

    return 0 if (red == len(MUTATIONS) and not unresolved) else 1


if __name__ == "__main__":
    # ★ THE CANONICAL HELP BLOCK, answered before main() runs. The sys.path
    # insert built from __file__ precedes the import in the same try, which is
    # what makes the call reachable under `python3 -m`.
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
