# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'chunked_recordability_2026-12-06_joint', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 321452378e8a9f193a1cf06142b1bb9c46b1779551689c66923887a293e64a6e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""`pytest.exit(returncode=0)` ends a session early with rc 0 and a green tail.

The rc/red rule in `chunk_outcome_is_unknown` alone calls that a KNOWN green, so
the chunk joins a stitched COMPLETE record although its later tests never ran.
"""
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[2]
PRODUCER = REPO / "scripts" / "a_chosen_exit_code_cannot_certify_a_chunk_2026-12-06.py"
RUNNER = REPO / "scripts" / "chunked_suite_2026-11-30.py"


def test_an_early_ended_session_is_never_a_known_outcome():
    p = subprocess.run([sys.executable, str(PRODUCER)], capture_output=True,
                       text=True, timeout=120)
    assert p.returncode == 0 and "FALSIFIED" not in p.stdout, p.stdout + p.stderr


def test_the_call_site_hands_the_output_to_the_predicate():
    src = RUNNER.read_text(encoding="utf-8")
    assert 'chunk_outcome_is_unknown(res["rc"], _red_here,\n' in src
    assert 'res["out"])):' in src


def test_a_harvested_seat_file_moves_the_suite_digest():
    """`seat_evidence/` is walked by a guard and seen by git; the digest must see it."""
    prod = REPO / "scripts" / "the_suite_digest_is_blind_to_harvested_seat_files_2026-12-06.py"
    p = subprocess.run([sys.executable, str(prod)], capture_output=True,
                       text=True, timeout=120)
    assert p.returncode == 0 and "FALSIFIED" not in p.stdout, p.stdout + p.stderr
