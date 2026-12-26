# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 74e44e242f19b5e59aaeb60b3328d295dfdbe4dbe05c30b9a26d1a79f1a4b01e
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""The author's `test_whatever_the_loop_carries_is_taken_up_again`, run WITHOUT pytest.

The seat may not run pytest. The test is static (it reads the runner with `ast`), so its body
is lifted out of the test file as it stands and executed here against the runner given on the
command line, with the test file's own NOT_TAKEN_UP. Nothing in it is retyped.

    python3 -B qa1_the_authors_own_static_check_without_pytest.py [RUNNER]
"""
import ast
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[4]
TEST = REPO / "bench/tests/test_a_simulated_run_can_be_resumed_2026-11-08.py"
RUNNER = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "bench/reference_runner_v3.py"
tree = ast.parse(TEST.read_text())
not_taken_up = next(n for n in tree.body if isinstance(n, ast.Assign)
                    and getattr(n.targets[0], "id", "") == "NOT_TAKEN_UP")
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef)
           and n.name == "TestACarriedOnRunIsTheSameRun")
fn = next(n for n in cls.body if isinstance(n, ast.FunctionDef)
          and n.name == "test_whatever_the_loop_carries_is_taken_up_again")
ns = {"ast": ast, "RUNNER": RUNNER}
exec(compile(ast.Module([not_taken_up, fn], []), str(TEST), "exec"), ns)
try:
    ns[fn.name](None)
except AssertionError as e:
    print(f"FALSIFIED on {RUNNER.name}: the author's static check fails: {str(e)[:400]}")
    sys.exit(1)
print(f"NOT FALSIFIED on {RUNNER}: every name the loop carries is taken up again and saved, "
      f"or is 1 of the {len(ns['NOT_TAKEN_UP'])} the author lists as not carried")
