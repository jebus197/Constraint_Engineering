# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 6afef78a766e814f31733704ef438654efb21b4b6168b164832fb4c01422b15a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question F(a): 1 fault of this seat's own per change, put into a copy in /tmp, and the tests
that cover the change called on it (call_tests.py). A fault that leaves every called test green is
one no test notices. Run from the root: python3 <this file> [name]."""
import pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
FAULTS = {
    # (module, old, new, test file, words of the tests)
    "reader: broken JSON in small letters is not read line by line": (
        "runner_core", '''r'(?i)"finding_id"\\s*:.*\\n\\s*"severity"\\s*:', _reply)''',
        '''r'"FINDING_ID"\\s*:.*\\n\\s*"SEVERITY"\\s*:', _reply)''',
        "bench/tests/test_fix_application_contract.py", ""),
    "marks: a FIX between 2 turns of the reply is taken": (
        "runner_core", "_PLAIN_FIX.finditer(text, 0, min(turns, default=len(text)))",
        "_PLAIN_FIX.finditer(text, 0, max(turns, default=len(text)))",
        "bench/tests/test_fix_application_contract.py", ""),
    "credit: a refused repair is credited again when a later trial cures": (
        "reference_runner_v3", '''        elif sk_result.tristate == SK_REJECTED:
            stats["rejected"] += 1
''',
        '''        elif sk_result.tristate == SK_REJECTED:
            stats["rejected"] += 1
            entry.pop("sk_credited", None)
''',
        "bench/tests/test_rk_carries_forward_across_rounds_2026-10-31.py", ""),
    "list: a proven finding whose control says NO_DISCRIMINATION is dropped": (
        "reference_runner_v3", '''or (entry.get("discrimination") or {}).get("outcome") == DISC_PASSED):''',
        '''or (entry.get("discrimination") or {}).get("outcome") in (DISC_PASSED, DISC_FAILED)):''',
        "bench/tests/test_status_vocabulary_catalogue.py", ""),
    "list: a proven finding whose trial broke after the baseline is dropped": (
        "reference_runner_v3", '''if (verdict != "CONFIRMED" or trial.get("outcome") == _FIX_CURES_OUTCOME''',
        '''if (verdict != "CONFIRMED" or trial.get("outcome") in (_FIX_CURES_OUTCOME, "INDETERMINATE_PROBE_BROKEN_AFTER_BASELINE")''',
        "bench/tests/test_status_vocabulary_catalogue.py", ""),
}
for name, (mod, old, new, tests, words) in FAULTS.items():
    if sys.argv[1:] and not any(a in name for a in sys.argv[1:]):
        continue
    text = (ROOT / f"bench/{mod}.py").read_text()
    assert text.count(old) == 1, (name, text.count(old))
    copy = pathlib.Path(f"/tmp/opus_fault_{mod}.py")
    copy.write_text(text.replace(old, new))
    out = subprocess.run([sys.executable, str(HERE / "call_tests.py"), tests, words,
                          "--source", f"{mod}={copy}"], capture_output=True, text=True, cwd=ROOT)
    last = (out.stdout.strip().splitlines() or ["(no output) " + out.stderr[-300:]])[-1]
    print(f"{name}: {last}" + ("   <- NO TEST NOTICES IT" if last.endswith(" 0 failed") else ""))
