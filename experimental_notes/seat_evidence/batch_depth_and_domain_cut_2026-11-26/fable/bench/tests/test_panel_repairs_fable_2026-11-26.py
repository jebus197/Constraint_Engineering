# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'batch_depth_and_domain_cut_2026-11-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: ee9eb650c7f90cac8105f78d48470e9260ce1d6b51d1b0f94631c826a1ee4df9
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Falsifiers for 3 repairs proposed by the fable seat, panel round 2026-11-26.

Each test fails on the tree as dispatched and passes on the repaired tree.
"""
from __future__ import annotations
import importlib.util, os, pathlib, subprocess, sys, time

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.skipif(not hasattr(time, "tzset"), reason="needs tzset")
@pytest.mark.parametrize("zone,day,want", [
    ("Europe/London", "2026-07-01", "+0100"),
    ("Europe/London", "2026-01-15", "+0000"),
    ("America/New_York", "2026-07-01", "-0400"),
    ("America/New_York", "2026-01-15", "-0500"),
])
def test_the_offset_is_the_named_days_not_todays(zone, day, want):
    """Run in a child so TZ is set before the interpreter reads it."""
    code = ("import sys; sys.path.insert(0, %r); import cdsfl_utils as u; "
            "print(u.git_window_bound(%r))" % (str(REPO / "scripts"), day))
    r = subprocess.run([sys.executable, "-c", code], capture_output=True,
                       text=True, env={**os.environ, "TZ": zone}, timeout=60)
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == f"{day} 00:00:00 {want}", r.stdout


@pytest.mark.skipif(not hasattr(time, "tzset"), reason="needs tzset")
def test_the_closing_bound_on_a_clock_change_day_carries_the_evening_offset():
    code = ("import sys; sys.path.insert(0, %r); import cdsfl_utils as u; "
            "print(u.git_until('2026-03-29')); print(u.git_since('2026-03-29'))"
            % str(REPO / "scripts"))
    r = subprocess.run([sys.executable, "-c", code], capture_output=True,
                       text=True, env={**os.environ, "TZ": "Europe/London"}, timeout=60)
    assert r.stdout.split("\n")[:2] == ["--until=2026-03-29 23:59:59 +0100",
                                        "--since=2026-03-29 00:00:00 +0000"], r.stdout


def test_a_wolfram_attribution_line_does_not_declare_the_convention():
    lint = _load("_nvl_fable", "scripts/note_vagueness_lint.py")
    assert not lint.declares_attribution(
        "SUMMARY\n\nAttribution: computed with Wolfram Language.\n")
    assert not lint.declares_attribution("attribution of the comment is his\n")
    assert lint.declares_attribution("ATTRIBUTION\n")
    assert lint.declares_attribution("* ATTRIBUTION. My prose opens with one.\n")


def test_the_reader_census_refuses_an_empty_population(tmp_path):
    """With git unable to list files the producer must not print a verdict and exit 0."""
    r = subprocess.run(
        [sys.executable, str(REPO / "scripts/audit_the_task_list_readers_2026-11-26.py")],
        capture_output=True, text=True, timeout=300,
        env={**os.environ, "GIT_DIR": str(tmp_path / "no_such_git_dir")})
    assert r.returncode != 0, r.stdout[-400:]
    assert "VERDICT" not in r.stdout
    assert "refusing to report a reader census" in (r.stdout + r.stderr)
