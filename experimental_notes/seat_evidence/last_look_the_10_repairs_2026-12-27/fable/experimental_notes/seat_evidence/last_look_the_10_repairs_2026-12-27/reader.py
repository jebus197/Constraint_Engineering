# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9e3da9445649bb14de52bb968b685e13ab49ed6ad177e7be71109a285bfbf7b7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Loads the reader as it stands in this copy (NOW) and, on request, the one dispatched (`/tmp/fable_last_orig`) or the
one of the closing round (the diff reversed).  Used by the other scripts of this folder; it writes nothing into the project."""
import contextlib
import io
import os
import pathlib
import sys
import types

os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_last_shadow")
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
sys.dont_write_bytecode = True


def load(name, path):
    m = types.ModuleType(name)
    m.__file__ = str(REPO / "bench/runner_core.py")
    sys.modules[name] = m
    exec(compile(pathlib.Path(path).read_text(), m.__file__, "exec"), m.__dict__)
    return m


def quiet(module, seat, reply):
    out = io.StringIO()
    with contextlib.redirect_stderr(out), contextlib.redirect_stdout(out):
        found = module.parse_findings(seat, 0, reply)
    return found, out.getvalue()


def show(found):
    for f in found:
        print(f"   {f.finding_id} sev={f.severity} class={f.flaw_class} ai={f.abstraction_index} verified={f.verified}")
        print(f"      words: {f.description!r}"[:400])
        print(f"      repair: {f.proposed_fix!r}"[:400])
        print(f"      test: {(f.falsifier_code or '')!r}"[:300])
