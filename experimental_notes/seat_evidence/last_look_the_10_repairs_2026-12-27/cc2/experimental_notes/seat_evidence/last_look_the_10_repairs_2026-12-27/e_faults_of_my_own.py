# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 041d75aa13e55dad4a3a9b1f8cbc3b6bb8275cd79ad9d0e34b516976e282e97a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question E(a): 1 fault of my own per question, put into a copy in /tmp/opus_last/faults and run
against the test file that covers the subject (call_tests.py --source). A line "N passed, 0
failed" means no test of that file notices the fault.
    python3 <this file> [A|B|C ...]
"""
import os, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
W = pathlib.Path("/tmp/opus_last/faults"); W.mkdir(parents=True, exist_ok=True)
FAULTS = {
    "A": ("runner_core", "bench/runner_core.py",
          r"^\W*(?:DESCRIPTION|FIND)\W*[:=.\u2013\u2014-].*)$", r"^\W*(?:DESCRIPTION|FIND)\W*[:=.-].*)$",
          "a recalled name behind `DESCRIPTION \u2014` is no longer kept out",
          ["bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py",
           "bench/tests/test_fix_application_contract.py", "bench/tests/test_deepseek_header_adapter.py"]),
    "B": ("reference_runner_v3", "bench/reference_runner_v3.py",
          'entry["sk_credited"] = [*entry.get("sk_credited", ()), _text]',
          'entry["sk_credited"] = [*entry.get("sk_credited", ())[-1:], _text]',
          "only the last 2 credited repairs are kept: A, B, C, A credits A twice",
          ["bench/tests/test_rk_carries_forward_across_rounds_2026-10-31.py"]),
    "C": ("reference_runner_v3", "bench/reference_runner_v3.py",
          "(grave(row) < CRITICAL_SEVERITY_THRESHOLD, row in proven,",
          "(grave(row) <= CRITICAL_SEVERITY_THRESHOLD, row in proven,",
          "a row at exactly the critical level falls into the lower part",
          ["bench/tests/test_status_vocabulary_catalogue.py"]),
}
for key in sys.argv[1:] or FAULTS:
    mod, path, old, new, what, tests = FAULTS[key]
    text = (ROOT / path).read_text()
    assert text.count(old) == 1, (key, text.count(old))
    copy = W / f"{key}_{pathlib.Path(path).name}"
    copy.write_text(text.replace(old, new))
    for t in tests:
        out = subprocess.run([sys.executable, str(HERE / "call_tests.py"), t, "", "--source", f"{mod}={copy}"],
                             capture_output=True, text=True, env={**os.environ, "CDSFL_SHADOW_LOG_DIR": "/tmp/opus_last/shadow"})
        last = [l for l in out.stdout.splitlines() if l.strip()][-1:] or [out.stderr[-200:]]
        fails = [l[:150] for l in out.stdout.splitlines() if l.startswith("FAIL") and "tmp_path" not in l]
        print(f"{key} | {what} | {t.split('/')[-1]}: {last[0]}", *(f"\n      {f}" for f in fails[:3]))
