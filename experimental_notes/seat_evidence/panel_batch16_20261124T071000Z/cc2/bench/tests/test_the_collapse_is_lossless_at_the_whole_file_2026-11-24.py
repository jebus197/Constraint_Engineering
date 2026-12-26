# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'panel_batch16_20261124T071000Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: dbb309f7349641354aaf2a5e594bf0de915b8568265080f4d56cb2a599c429bb
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""The collapse repair's losslessness check is PER-LINE, and that is insufficient.

DESTINATION `bench/tests/`. Written 2026-11-24 by the batch-16 review seat.

WHAT IS BEING FALSIFIED. `scripts/collapse_the_duplicated_amendments_2026-11-24.py`
claims, in its own docstring, "IT IS LOSSLESS BY CONSTRUCTION", and evidences that
with 2 per-line assertions:

    assert len(rebuilt) == len(lines[i]) - (n - 1) * len(amend)
    assert rebuilt.count(amend) == 1

THE FIRST ASSERTION IS A PROVABLE IDENTITY OF `str.split`, SO IT CARRIES 0
EVIDENCE. For any `line` and any non-empty `amend`, with `parts = line.split(amend)`
and `n = line.count(amend)`: `len(parts) == n + 1` and
`sum(len(p) for p in parts) == len(line) - n*len(amend)`, hence

    len(parts[0] + amend + "".join(parts[1:]))
      == (len(line) - n*len(amend)) + len(amend)
      == len(line) - (n-1)*len(amend)

identically. `test_the_length_assertion_is_vacuous` exhausts a small alphabet to
show no input can make it fail, so it cannot witness a loss.

THE SECOND ASSERTION *CAN* FAIL -- rejoining can manufacture a fresh occurrence of
`amend` at a seam -- but it fails as a REFUSAL, which is safe. Neither assertion
says anything about bytes OUTSIDE the sliced line.

AND THE WHOLE-FILE LOSS IS REACHABLE. `target.read_text(encoding="utf-8")` opens
with `newline=None`, i.e. UNIVERSAL NEWLINES, so every CRLF becomes LF in memory
before any line is examined; `target.write_text(...)` then writes LF on POSIX.
A task list with CRLF endings therefore loses 1 CR byte PER LINE while both
per-line assertions pass and the script prints a per-line byte saving that is
arithmetically correct and globally wrong.

Measured on the dispatched artefact: the live task list currently holds 0 CR
bytes, so this is LATENT, not realised. It is reported because the claim under
review is "lossless by construction", and the construction does not deliver it.

THE FIX, in `whole_file_invariant` below and exercised by
`test_the_whole_file_invariant_catches_what_the_per_line_check_misses`, is 1
whole-file statement rather than 13 per-line ones:

  * read and write BYTES, so no newline translation happens at all; and
  * assert the whole file shrank by exactly the removed copies AND that both
    versions are byte-identical once every amendment is stripped out.

Run:  python3 -m pytest -q bench/tests/test_the_collapse_is_lossless_at_the_whole_file_2026-11-24.py
"""
from __future__ import annotations

import importlib.util
import itertools
import pathlib
import sys

import pytest

REPO = next(c for c in [pathlib.Path(__file__).resolve(),
                        *pathlib.Path(__file__).resolve().parents]
            if (c / "hooks" / "pre-commit").is_file() and (c / "bench").is_dir())
COLLAPSE_SRC = REPO / "scripts" / "collapse_the_duplicated_amendments_2026-11-24.py"
AMEND_SRC = REPO / "scripts" / "amend_the_split_originals_2026-11-24.py"


def _load(path: pathlib.Path, name: str):
    """Import the REAL target module. A retyped copy would prove nothing."""
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


# --------------------------------------------------------------------------- #
# 1. The length assertion is vacuous: no input can make it fire.
# --------------------------------------------------------------------------- #
def test_the_length_assertion_is_vacuous():
    """Exhaustive over a 2-letter alphabet: the arithmetic identity always holds.

    This is the executable form of the derivation in the module docstring. If the
    repair's first assertion could EVER fail, some string here would fail it.
    """
    amend = "ab"
    checked = 0
    for length in range(0, 13):
        for tup in itertools.product("ab", repeat=length):
            line = "".join(tup)
            n = line.count(amend)
            if n < 2:
                continue
            parts = line.split(amend)
            rebuilt = parts[0] + amend + "".join(parts[1:])
            assert len(rebuilt) == len(line) - (n - 1) * len(amend), line
            checked += 1
    assert checked > 100, checked
    # It held on every one of them, which is the point: it is an identity of
    # str.split, not a property of the data, so it witnesses nothing.


def test_the_count_assertion_can_fail_so_the_test_above_is_not_trivial():
    """A seam-manufactured occurrence makes assertion 2 fire. Capability check."""
    amend = "ab"
    line = "abXaabb"                          # 2 copies, at index 0 and index 4
    n = line.count(amend)
    assert n == 2, n
    parts = line.split(amend)
    assert parts == ["", "Xa", "b"]
    rebuilt = parts[0] + amend + "".join(parts[1:])
    #: Rejoining "Xa" to "b" MANUFACTURES a fresh "ab" at the seam.
    assert rebuilt == "abXab", rebuilt
    assert rebuilt.count(amend) == 2          # NOT 1 -- the repair would refuse
    with pytest.raises(AssertionError):
        assert rebuilt.count(amend) == 1


# --------------------------------------------------------------------------- #
# 2. The concrete input where both per-line checks pass and bytes are lost.
# --------------------------------------------------------------------------- #
def _build_tree(root: pathlib.Path, copies: int, newline: str) -> pathlib.Path:
    """A repository-shaped tree whose task list carries `copies` amendments each."""
    for d in ("bench", "hooks", "scripts", "experimental_notes"):
        (root / d).mkdir(parents=True, exist_ok=True)
    amend_mod = _load(AMEND_SRC, "_amend_for_lossless_test")
    out = []
    for orig, (split, tid) in amend_mod.SPLITS.items():
        body = amend_mod.AMEND.format(orig=orig, split=split, tid=tid)
        out.append(f"**{orig}. A STANDING ENTRY WITH ITS OWN PROSE**" + body * copies)
        out.append(f"<!-- task: {orig} state=OPEN -->")
    text = newline.join(out) + newline
    p = root / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md"
    p.write_bytes(text.encode("utf-8"))
    return p


def _expected_removal() -> int:
    m = sys.modules["_amend_for_lossless_test"]
    return sum(21 * len(m.AMEND.format(orig=o, split=s, tid=t).encode("utf-8"))
               for o, (s, t) in m.SPLITS.items())


def _run_collapse(tree: pathlib.Path, monkeypatch) -> None:
    mod = _load(COLLAPSE_SRC, "_collapse_under_test")
    monkeypatch.chdir(tree)
    monkeypatch.setattr(sys, "argv", ["collapse", "--apply"])
    assert mod.main() == 0


def test_lf_task_list_really_is_lossless(tmp_path, monkeypatch):
    """CONTROL. With LF endings the repair is exactly as advertised."""
    p = _build_tree(tmp_path, copies=22, newline="\n")
    before = p.read_bytes()
    expected = _expected_removal()
    _run_collapse(tmp_path, monkeypatch)
    after = p.read_bytes()
    assert len(before) - len(after) == expected, (len(before) - len(after), expected)


def test_crlf_task_list_passes_every_per_line_check_and_still_loses_bytes(
        tmp_path, monkeypatch):
    """* THE FALSIFIER. Both per-line assertions pass; CR bytes are gone."""
    p = _build_tree(tmp_path, copies=22, newline="\r\n")
    before = p.read_bytes()
    n_lines = before.count(b"\r\n")
    accounted = _expected_removal()

    _run_collapse(tmp_path, monkeypatch)        # no AssertionError: checks passed
    after = p.read_bytes()
    lost = (len(before) - len(after)) - accounted

    print(f"\n  lines {n_lines}; accounted {accounted} B; "
          f"UNACCOUNTED LOSS {lost} B; CR before {before.count(bytes([13]))} "
          f"after {after.count(bytes([13]))}")
    if lost != 0:
        print("FALSIFIED")
    assert lost == n_lines, (lost, n_lines)
    assert after.count(bytes([13])) == 0 and before.count(bytes([13])) == n_lines
    raise AssertionError(
        f"FALSIFIED: the per-line length arithmetic and the per-line count check "
        f"both PASSED, and {lost} byte(s) outside the amendments were still "
        f"removed -- 1 CR per line, from universal-newline translation in "
        f"read_text/write_text. The per-line check cannot see it.")


# --------------------------------------------------------------------------- #
# 3. THE FIX: 1 whole-file invariant, which does see it.
# --------------------------------------------------------------------------- #
def whole_file_invariant(old: bytes, new: bytes, amendments: "list[str]") -> None:
    """Refuse unless `new` is `old` with ONLY surplus amendment copies removed.

    THE SIMPLEST SUFFICIENT FORM, and it is whole-file rather than per-line:

      (1) every amendment occurs exactly once in `new`;
      (2) `new` is shorter than `old` by exactly the copies removed; and
      (3) `old` and `new` are byte-identical once every amendment is stripped
          from both -- so nothing but amendment bytes changed anywhere in the
          file, including in lines the repair never touched and in the line
          terminators, which (2) alone cannot distinguish from a short copy.

    (2) and (3) are both needed: (3) alone would accept a file that lost a whole
    amendment, and (2) alone is the per-line arithmetic's global twin and is
    satisfied by any coincidental compensating loss.
    """
    removed = 0
    for a in amendments:
        ab = a.encode("utf-8")
        n_old, n_new = old.count(ab), new.count(ab)
        if n_new != 1:
            raise AssertionError(f"amendment occurs {n_new} time(s) in the "
                                 f"rewritten file, expected 1")
        removed += (n_old - 1) * len(ab)
    if len(new) != len(old) - removed:
        raise AssertionError(
            f"whole-file length mismatch: old {len(old)} B, new {len(new)} B, "
            f"accounted removal {removed} B, "
            f"UNACCOUNTED {len(old)-len(new)-removed} B")
    so, sn = old, new
    for a in amendments:
        ab = a.encode("utf-8")
        so, sn = so.replace(ab, b""), sn.replace(ab, b"")
    if so != sn:
        raise AssertionError("amendment-stripped files differ: bytes other than "
                             "the amendments changed")


def _amendments() -> "list[str]":
    m = _load(AMEND_SRC, "_amend_for_invariant")
    return [m.AMEND.format(orig=o, split=s, tid=t) for o, (s, t) in m.SPLITS.items()]


def test_the_whole_file_invariant_catches_what_the_per_line_check_misses(
        tmp_path, monkeypatch):
    """The fix FIRES on the CRLF input the per-line check waves through."""
    p = _build_tree(tmp_path, copies=22, newline="\r\n")
    before = p.read_bytes()
    _run_collapse(tmp_path, monkeypatch)
    with pytest.raises(AssertionError, match="UNACCOUNTED"):
        whole_file_invariant(before, p.read_bytes(), _amendments())


def test_the_whole_file_invariant_passes_on_the_lossless_case(tmp_path, monkeypatch):
    """CAPABILITY, INVERTED. The fix must not cry wolf on the LF case."""
    p = _build_tree(tmp_path, copies=22, newline="\n")
    before = p.read_bytes()
    _run_collapse(tmp_path, monkeypatch)
    whole_file_invariant(before, p.read_bytes(), _amendments())   # no raise


def test_the_byte_route_is_lossless_where_the_text_route_is_not(tmp_path):
    """The 2-line repair: read/write BYTES, and keepends round-trips exactly.

    This is the mechanism the fix proposes for the producer itself, shown to
    hold on the same CRLF input that defeats `read_text`/`write_text`.
    """
    p = _build_tree(tmp_path, copies=3, newline="\r\n")
    raw = p.read_bytes()
    text = raw.decode("utf-8")                              # NO translation
    assert "".join(text.splitlines(keepends=True)) == text
    assert text.encode("utf-8") == raw
    translated = p.read_text(encoding="utf-8")              # universal newlines
    assert translated.encode("utf-8") != raw
    assert len(raw) - len(translated.encode("utf-8")) == raw.count(b"\r\n")


def test_the_live_task_list_is_currently_free_of_the_trigger():
    """SCOPE. The defect is latent on the dispatched artefact, and that is stated."""
    live = (REPO / "experimental_notes" / "CDSFL_MASTER_TASK_LIST.md").read_bytes()
    assert live.count(bytes([13])) == 0, (
        "the live task list now holds CR bytes, so the latent loss above is "
        "REALISED and the producer must be switched to the byte route")
    # The other 7 characters Python's splitlines() treats as line boundaries.
    t = live.decode("utf-8")
    for ch in ("\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x85",
               " ", " "):
        assert ch not in t, f"U+{ord(ch):04X} present in the live task list"


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q", "-p", "no:cacheprovider"]))
