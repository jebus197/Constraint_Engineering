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
    try:
        for old, new, what in MUTATIONS:
            if src.count(old) != 1:
                print(f"SKIP   anchor appears {src.count(old)} time(s): {what}")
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
    print(f"{red} of {len(MUTATIONS)} mutations turned the guard red")

    return 0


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
