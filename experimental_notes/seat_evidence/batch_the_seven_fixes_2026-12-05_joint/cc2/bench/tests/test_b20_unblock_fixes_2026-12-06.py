# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'batch_the_seven_fixes_2026-12-05_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ba2634450bc33b9e129dd285cbf2ac684ab1c3676acd6648f9054c730073fa3b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Falsifiers for 4 B20-path fixes, joint round 2026-12-06 (seat cc-opus).

frx:5869d6f5e92e / frx:809e22a76aca  resume by index skips files; CLI bypassed the fix
frx:9bd1603ededd                     CDSFL_SWEEP_OK=0 authorised an unpaused sweep
frx:7eeae8effc55                     spend gate read 6 proxy names, client reads getproxies()

Each test imports or executes the REAL module. Each fails iff its defect is present.
"""
from __future__ import annotations
import contextlib
import importlib.util
import io
import os
import pathlib
import socket
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[2]


def _load(rel, name):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---- resume ---------------------------------------------------------------
def _log(tmp_path, rec, failing):
    p = tmp_path / "suite_chunked_failures.log"
    rows = [f"=== RUN 2026-12-06T00:00:00+0000 chunk={rec} start=1 ==="]
    rows += [f"chunk {c} FAILED bench/tests/test_x.py::t{c}" for c in failing]
    p.write_text("\n".join(rows) + "\n")
    return p


def test_resume_point_never_starts_past_the_first_failing_file(tmp_path):
    cy = _load("scripts/cy_resume_2026-12-01.py", "_cy")
    ledger = tmp_path / "none.jsonl"
    bad = []
    for rec in range(1, 13):
        for new in range(1, 13):
            for c in range(1, 13):
                idx, _ = cy.resume_point(chunk=new, faillog=_log(tmp_path, rec, [c]),
                                         ledger=ledger)
                first_bad = (c - 1) * rec          # 0-based file index
                start = (idx - 1) * new
                if start > first_bad:              # skips unverified files
                    bad.append((rec, new, c, idx, first_bad - start))
    assert not bad, f"{len(bad)} of 1728 skip files; worst {min(b[4] for b in bad)}"


def test_cli_prints_the_translated_index(tmp_path):
    cy = _load("scripts/cy_resume_2026-12-01.py", "_cy2")
    log = _log(tmp_path, 6, [9])                    # file 48 is the first bad one
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        cy.main(["--faillog", str(log), "--chunk", "12"])
    out = buf.getvalue()
    assert "CDSFL_CHUNK_START=5 " in out, out      # chunk 5 at size 12 holds file 48
    assert "CDSFL_CHUNK_ONLY=5 " in out, out       # files 48..53 all in chunk 5


def test_unsized_log_is_read_as_before(tmp_path):
    cy = _load("scripts/cy_resume_2026-12-01.py", "_cy3")
    p = tmp_path / "f.log"
    p.write_text("chunk 9 FAILED bench/tests/test_x.py::t\n")
    assert cy.resume_point(chunk=12, faillog=p, ledger=tmp_path / "n")[0] == 9


# ---- CDSFL_SWEEP_OK ---------------------------------------------------------
def _runner(tmp_path, sweep_ok):
    lst = tmp_path / "list.txt"
    lst.write_text("bench/tests/test_cy_is_mechanical_2026-12-01.py\n")
    env = dict(os.environ, CDSFL_CHUNK_STOP_ON_FAIL="0", CDSFL_SWEEP_OK=sweep_ok,
               CDSFL_CHUNK_FILES=str(lst), CDSFL_CHUNK_LOGDIR=str(tmp_path),
               CDSFL_CHUNK_LIMIT="0", CDSFL_CHUNK="1",
               # if the refusal is bypassed, the inner pytest selects 0 tests
               PYTEST_ADDOPTS="-k cdsfl_selects_nothing_xyz")
    env.pop("CDSFL_CHUNK_ONLY", None)
    env.pop("CDSFL_CHUNK_START", None)
    return subprocess.run([sys.executable, str(REPO / "scripts/chunked_suite_2026-11-30.py")],
                          cwd=REPO, env=env, capture_output=True, text=True, timeout=300)


def test_falsy_sweep_ok_does_not_authorise_a_sweep(tmp_path):
    for v in ("0", "false", "no"):
        r = _runner(tmp_path, v)
        assert "this would sweep every chunk" in r.stderr, (v, r.returncode, r.stderr[-400:])
        assert r.returncode == 2


# ---- proxy ------------------------------------------------------------------
def test_mixed_case_proxy_defeats_impossible(monkeypatch):
    sr = _load("scripts/suite_record.py", "_sr")
    import urllib.request

    def tripwire(host, *a, **k):
        raise RuntimeError("PAID DISPATCH refused: " + str(host))
    tripwire._cdsfl_paid_tripwire = True
    monkeypatch.setattr(socket, "getaddrinfo", tripwire)
    for k in list(os.environ):
        if k.lower().endswith("_proxy"):
            monkeypatch.delenv(k)
    if not urllib.request.getproxies():            # control, where the OS has no proxy
        assert sr.paid_dispatch_is_impossible()[0] is True
    monkeypatch.setenv("Https_Proxy", "http://127.0.0.1:9")
    assert urllib.request.getproxies().get("https"), "the client would use the proxy"
    ok, why = sr.paid_dispatch_is_impossible()
    assert ok is False, why
