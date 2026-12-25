# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_last_review_before_the_board_2026-12-23', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 72ed7eefbee6b314b38820b5287390dabb4050a478e15228760ae716a4fdef85
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION A.1 -- every state of the 3 records, put to the REAL functions.

Seat `fable`, blind round `blind_the_last_review_before_the_board_2026-12-23`.

WHAT IT DOES. Builds a throwaway git project holding BYTE COPIES of
`scripts/suite_record.py` and `bench/board_budget.py` from the repository this
file sits in, a 2-file board, and the 13 lane files as empty tests. It then
writes each combination of the 3 records and asks the real
`suite_record.validity_refusal()`. Nothing is stubbed: `harness_digest`,
`board_record_state`, `lane_record_state`, `lane_check`, `launch_precondition`,
`validity_state` and `tested_files_changed_since_the_suite` all run as shipped.

THE ORACLE is the rule as the founder approved it on 2026-12-23, written out:
  ALLOW iff
    (suite GREEN, suite scope, at HEAD)                                [route 1]
    or (suite GREEN, suite scope, any age, and the lane passed here)   [7d]
    or (board passed HERE and lane passed HERE
        and not (suite RED on exactly these tested files)
        and suite readable)                                            [route 2]
  with one addition the docstring of `validity_refusal` states itself: evidence
  of FAILURE on these very files is never overruled by an older pass.

It reads NO key, NO answer file, writes only under its own temporary folder and
starts no test run.  Usage:  python3 qa1_enumerate_start_states.py
"""
from __future__ import annotations

import importlib.util
import itertools
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve()
SRC = pathlib.Path(os.environ.get("FABLE_SRC") or next(
    p for p in HERE.parents if (p / "scripts" / "suite_record.py").is_file()))


def git(root, *a, check=True):
    return subprocess.run(["git", *a], cwd=root, capture_output=True, text=True,
                          check=check).stdout.strip()


def build() -> pathlib.Path:
    root = pathlib.Path(tempfile.mkdtemp(prefix="fable_qa1_")).resolve()
    for rel in ("scripts/suite_record.py", "bench/board_budget.py"):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SRC / rel, root / rel)
    spec = importlib.util.spec_from_file_location("bb_src", SRC / "bench/board_budget.py")
    bb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bb)
    seed = bb.RATCHET_SEED_FILE
    board = [seed, "bench/tests/test_board_two.py"]
    (root / "bench/tests").mkdir(parents=True, exist_ok=True)
    for rel in board + list(bb.QUARANTINE):
        (root / rel).write_text("def test_ok():\n    assert True\n")
    (root / "hooks").mkdir()
    (root / "hooks/pre-commit").write_text(
        '#!/bin/bash\nGUARDS="' + "\n".join(board) + '"\n'
        'SMOKE_GUARDS="' + seed + '"\n')
    (root / "resources").mkdir()
    (root / "resources/keep.txt").write_text("x\n")
    (root / "bench/target.py").write_text("X = 1\n")
    (root / ".gitignore").write_text(".cdsfl_tmp/\n__pycache__/\n")
    git(root, "init", "-q")
    git(root, "config", "user.email", "seat@example.invalid")
    git(root, "config", "user.name", "seat")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "c1")
    return root


def load(root):
    for name in [m for m in sys.modules if m.startswith(("_bb_for", "_sr_for", "sr_scratch"))]:
        del sys.modules[name]
    spec = importlib.util.spec_from_file_location("sr_scratch", root / "scripts/suite_record.py")
    sr = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sr)
    return sr


def main() -> int:
    root = build()
    os.environ.pop("CDSFL_SANDBOX_ROOT", None)
    sr = load(root)
    bb = sr._board_budget()
    assert bb.BOARD_BUDGET_REPO == root, bb.BOARD_BUDGET_REPO
    c1 = git(root, "rev-parse", "--short", "HEAD")

    # A 2nd commit that changes a TESTED file, so "old" records exist.
    (root / "bench/target.py").write_text("X = 2\n")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "c2")
    c2 = git(root, "rev-parse", "--short", "HEAD")
    # A 3rd commit that changes ONLY an excluded path (resources/), so the
    # tested files at c2 and c3 are the same bytes.
    (root / "resources/keep.txt").write_text("y\n")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "c3")
    c3 = git(root, "rev-parse", "--short", "HEAD")
    now = bb.harness_digest()
    board_files = bb.board_files()
    lane_files = sorted(bb.QUARANTINE)
    full = "python3 -m pytest bench/tests/ -q --netguard-strict"

    def suite(commit, code, clean=True, command=full):
        return {"command": command, "commit": commit, "when": "2026-12-23T00:00:00+00:00",
                "exit_code": code, "tree_clean_at_record_time": clean,
                "passed": 10, "failed": 0 if code == 0 else 3, "skipped": 0,
                "xfailed": 0, "xpassed": 0, "errors": 0, "deselected": 0,
                "seconds": 1.0, "failed_tests": []}

    # name -> (payload, RED on exactly these tested files?, green suite-scope?,
    #          at HEAD?, readable?)
    S = {
        "S_missing":            (None,                     False, False, False, True),
        "S_unreadable":         ("{not json",              None,  False, False, False),
        "S_red_at_c1_changed":  (suite(c1, 1),             False, False, False, True),
        "S_red_at_c2_same":     (suite(c2, 1),             True,  False, False, True),
        "S_red_at_head":        (suite(c3, 1),             True,  False, True,  True),
        "S_green_head":         (suite(c3, 0),             False, True,  True,  True),
        "S_green_stale":        (suite(c1, 0),             False, True,  False, True),
        "S_green_boardscope":   (suite(c3, 0, command="x (2 chunk(s), NOT the full suite)"),
                                 False, False, True, True),
    }

    def board(harness, code=0, passed=5, files=None):
        return {"when": "t", "population": "board", "harness": harness,
                "exit_code": code, "passed": passed, "failed": 0 if code == 0 else 1,
                "seconds": 1.0, "files": board_files if files is None else files}

    # name -> (payload, passed HERE?, FAILED here?)
    B = {
        "B_missing":     (None,                       False, False),
        "B_unreadable":  ("[[[",                      False, False),
        "B_red_here":    (board(now, code=1),         False, True),
        "B_stale":       (board("0" * 64),            False, False),
        "B_zero_passed": (board(now, passed=0),       False, False),
        "B_short_files": (board(now, files=board_files[:1]), False, False),
        "B_green_here":  (board(now),                 True,  False),
    }

    def lane(harness=now, code=0, passed=7, files=None, **extra):
        d = {"when": "t", "commit": git(root, "rev-parse", "HEAD"), "tree_clean": True,
             "exit_code": code, "passed": passed,
             "files": lane_files if files is None else files}
        if harness is not None:
            d["harness"] = harness
        d.update(extra)
        return d

    L = {
        "L_missing":       (None,                               False, False),
        "L_unreadable":    ("{{",                               False, False),
        "L_red_here":      (lane(code=1),                       False, True),
        "L_stale":         (lane("f" * 64),                     False, False),
        "L_changed_midrun": (lane("CHANGED-WHILE-IT-RAN"),      False, False),
        "L_zero_passed":   (lane(passed=0),                     False, False),
        "L_short_files":   (lane(files=lane_files[:3]),         False, False),
        "L_green_here":    (lane(),                             True,  False),
        "L_old_style_head_clean": (lane(None),                  True,  False),
    }

    def put(path: pathlib.Path, payload):
        path.parent.mkdir(parents=True, exist_ok=True)
        if payload is None:
            path.unlink(missing_ok=True)
        elif isinstance(payload, str):
            path.write_text(payload)
        else:
            path.write_text(json.dumps(payload))

    wrong, rows = [], 0
    for (sn, sv), (bn, bv), (ln, lv) in itertools.product(S.items(), B.items(), L.items()):
        put(sr.RECORD, sv[0])
        put(bb.BOARD_RECORD, bv[0])
        put(bb.LANE_RECORD, lv[0])
        assert bb.harness_digest() == now, "a record moved the digest"
        got_allow = sr.validity_refusal() is None
        s_red_here, s_green, s_head, s_readable = sv[1], sv[2], sv[3], sv[4]
        b_ok, b_failed = bv[1], bv[2]
        l_ok, l_failed = lv[1], lv[2]
        route1 = s_green and (s_head or l_ok)
        route2 = b_ok and l_ok and s_readable and not s_red_here
        want_allow = (route1 or route2) and not (b_failed or l_failed)
        rows += 1
        if got_allow != want_allow:
            wrong.append((sn, bn, ln, "ALLOWED" if got_allow else "REFUSED",
                          "should ALLOW" if want_allow else "should REFUSE"))
    print(f"states enumerated: {rows}  (suite {len(S)} x board {len(B)} x lane {len(L)})")
    print(f"answered against the approved rule: {len(wrong)} wrong")
    by = {}
    for w in wrong:
        by.setdefault((w[0], w[3], w[4]), []).append((w[1], w[2]))
    for (sn, got, want), cells in sorted(by.items()):
        print(f"  {sn}: {got}, {want}, in {len(cells)} cell(s)")
        for b_, l_ in cells[:6]:
            print(f"      {b_} + {l_}")

    # THE DIRTY-TREE RED RECORD: the suite failed on EXACTLY the present files,
    # recorded at the commit BEFORE them because the tree was dirty when it ran.
    put(sr.RECORD, suite(c1, 1, clean=False))
    put(bb.BOARD_RECORD, board(now))
    put(bb.LANE_RECORD, lane())
    r = sr.validity_refusal()
    print("\ndirty-tree RED record (failed on these very bytes, stamped at the older "
          "commit):", "ALLOWED" if r is None else "REFUSED")
    print("  tested_files_changed_since_the_suite ->",
          sr.tested_files_changed_since_the_suite(bb.HARNESS_EXCLUDE))
    shutil.rmtree(root, ignore_errors=True)
    if wrong or r is None:
        print("FALSIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
