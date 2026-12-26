# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 0ac2cf826fb7d531971b1dc7f10962a7952f8bc7dd73f93c58a90dfc1b5ecd5f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# MATERIAL-IMPACT: DIRECTED
"""Question D: each deliberate break of the reader near the repair, applied to the real file, the
named test called through last round's harness (no pytest runner), and the file put back.

usage: python3 -B qd_break_the_repair_without_pytest.py      from the project folder
A break is NOTICED when the named test fails with it and passes without it.
"""
import pathlib, subprocess, sys
REPO = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
            if (p / "bench/runner_core.py").is_file())
CORE = REPO / "bench/runner_core.py"
TEST = "bench/tests/test_the_vendor_prefix_is_stripped_going_forward_2026-10-16.py"
CALL = sorted(REPO.glob("experimental_notes/seat_evidence/joint_the_late_repairs_2026-12-24/fable/**/call_tests.py"))[0]
ROWS = [
    # the row that stands in deliberate_breaks_2026-12-23.json, unchanged
    ("the seat's name is taken off any owner of a field",
     " and re.search(r\"F\\d{2,4}\\b\", _bare))):\n", ")):\n",
     "test_the_seats_name_is_taken_off_an_envelope_only_before_a_finding_number"),
    # the 4 new rows
    ("a declared convergence is a finding again",
     "            declared += 1\n            continue\n", "",
     "test_a_declared_convergence_under_a_name_of_the_seats_own_making_is_no_finding"),
    ("a declared convergence is passed over in silence",
     "            _log(f\"  not read as a finding [{model_id}]: {owner}, a declaration \"\n"
     "                 f\"that begins CONVERGED\")\n", "",
     "test_a_declared_convergence_under_a_name_of_the_seats_own_making_is_no_finding"),
    ("a declaration with nothing beside it comes back as 1 unstructured finding",
     "    if minted or declared or verdicts_from_fields(by_owner):\n",
     "    if minted or verdicts_from_fields(by_owner):\n",
     "test_a_declared_convergence_under_a_name_of_the_seats_own_making_is_no_finding"),
    ("a finding that only speaks of convergence is refused",
     "        if re.match(r\"\\W{0,4}CONVERGED\\b\", changes[\"description\"]):\n",
     "        if re.search(r\"CONVERGED\\b\", changes[\"description\"]):\n",
     "test_a_declared_convergence_under_a_name_of_the_seats_own_making_is_no_finding"),
]


def call(test):
    out = subprocess.run([sys.executable, "-B", str(CALL), str(REPO), "-k", test, TEST],
                         capture_output=True, text=True, timeout=300).stdout.strip().splitlines()
    return out[-1] if out else "(nothing)"


whole = CORE.read_text(encoding="utf-8")
lost = 0
try:
    for what, old, new, test in ROWS:
        assert whole.count(old) == 1, f"the anchor of {what!r} stands {whole.count(old)} times"
        clean = call(test)
        CORE.write_text(whole.replace(old, new), encoding="utf-8")
        broken = call(test)
        CORE.write_text(whole, encoding="utf-8")
        noticed = "'FAILED': 0" in clean and "'PASSED': 1" in clean and "'FAILED': 1" in broken
        lost += not noticed
        print(f"{'NOTICED' if noticed else 'LOST   '}  {what}\n           without: {clean}\n           with:    {broken}")
finally:
    CORE.write_text(whole, encoding="utf-8")
print(f"{len(ROWS)} breaks, {lost} lost")
raise SystemExit(1 if lost else 0)
