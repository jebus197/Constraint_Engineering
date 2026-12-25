#!/usr/bin/env python3
"""Falsify the rewritten loader probe on 8 arms, by pointing it at crafted bytes.

The 381,464,176-byte binary cannot be mutated, so the SUBJECT swapped is the
path the probe reads. Each arm states what the probe MUST say.
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys
import tempfile

import pytest

REPO = pathlib.Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

T = (REPO / "bench" / "tests"
     / "test_the_runway_is_measured_against_its_own_refusal_2026-11-08.py")

ARMS = [
    # A program that is compiled cannot be read, which is a skip and not a pass.
    ("1 LIVE BINARY (control)", None, "PASS or SKIP"),
    ("2 anchor absent, bundle restructured",
     b'var somethingElse="OTHER.md",a=1,b=2;', "FAIL: LOST ITS SUBJECT"),
    ("3 character limit genuinely raised",
     b'var F_="MEMORY.md",l6=200,u_e=50000,$0s=4;', "FAIL: character limit moved"),
    ("4 line limit genuinely raised",
     b'var F_="MEMORY.md",l6=500,u_e=25000,$0s=4;', "FAIL: line limit moved"),
    ("5 two declarations, ambiguous",
     b'var F_="MEMORY.md",l6=200,u_e=25000;var G="MEMORY.md",x=9,y=8;',
     "FAIL: matched 2 distinct pairs"),
    ("6 legacy route DISAGREES with the anchor",
     b'var F_="MEMORY.md",l6=200,u_e=25000;var PRe=9999,fie=200;',
     "FAIL: 2 routes disagree"),
    ("7 compiled: the name is there, its source is not",
     b'its MEMORY.md is not read\x00\x01 200 \x0225000', "SKIP: is compiled"),
    ("8 source is there in another quoting, the declaration is not",
     b"var F_='MEMORY.md';var l6=200,u_e=25000;", "FAIL: LOST ITS SUBJECT"),
]


def run_arm(label: str, payload: bytes | None, expect: str) -> bool:
    spec = importlib.util.spec_from_file_location(f"probe_{abs(hash(label))}", T)
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    tmp = None
    if payload is not None:
        fd, name = tempfile.mkstemp(suffix=".exe")
        tmp = pathlib.Path(name)
        tmp.write_bytes(payload)
        m.BINARY = tmp
    cls = m.TestTheLoaderLimitsAreNotOursToRaise()
    try:
        cls.test_the_constants_still_match_the_installed_binary()
        got, msg = "PASS", ""
    except AssertionError as e:
        got, msg = "FAIL", str(e).splitlines()[0][:150]
    except pytest.skip.Exception as e:
        got, msg = "SKIP", str(e)[:150]
    except BaseException as e:                              # noqa: BLE001
        got, msg = f"{type(e).__name__}", str(e)[:150]
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)
    ok = got in expect.split(":")[0].split(" or ")
    if ok and got == "SKIP":
        ok = "is compiled" in msg
    if ok and got == "FAIL":
        key = expect.split(":", 1)[1].strip().lower()
        hay = msg.lower()
        probe = {"lost its subject": "lost its subject",
                 "character limit moved": "character limit moved",
                 "line limit moved": "line limit moved",
                 "matched 2 distinct pairs": "distinct constant",
                 "2 routes disagree": "disagree"}[key]
        ok = probe in hay
    print(f"  {'OK  ' if ok else 'MISS'} arm {label}")
    print(f"        expected {expect}")
    print(f"        got      {got}  {msg}")
    return ok


def main() -> int:
    print("FALSIFYING THE REWRITTEN LOADER PROBE")
    print()
    results = [run_arm(*a) for a in ARMS]
    print()
    print(f"  {sum(results)} of {len(results)} arms behaved as specified")
    return 0 if all(results) else 1


if __name__ == "__main__":
    # ★ THE CANONICAL HELP BLOCK, first inside `__main__` so the flag is
    # answered before any work. The `sys.path` insert built from `__file__`
    # precedes the import in the same `try`, which is what makes the call
    # reachable under `python3 -m`.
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
    sys.exit(main())
