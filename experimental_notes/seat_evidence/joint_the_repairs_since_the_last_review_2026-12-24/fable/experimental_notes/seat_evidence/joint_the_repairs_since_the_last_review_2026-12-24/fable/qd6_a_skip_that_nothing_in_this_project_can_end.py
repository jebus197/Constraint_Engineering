# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 55bd987912ebe46268116a1cc15e8c740e675c7cd275222cffaaf852d48de0c8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION D, the skip that can never end. Seat `fable`, 2026-12-24. Starts no pytest.

bench/tests/test_the_runway_is_measured_against_its_own_refusal_2026-11-08.py
    ::test_the_constants_still_match_the_installed_binary      (skip added 2026-12-23)

    if not found and b"MEMORY.md" in data and not re.search(rb"=\\s*[\\"'`]MEMORY\\.md[\\"'`]", data):
        pytest.skip(f"{BINARY} is compiled, so its limits cannot be read from it")

The 3 parts of that condition are evaluated here on the installed program, read through `mmap`
(the file is some 380 MB) with the test's own 2 patterns. The test is the only one that reads
the loader's 2 limits, 200 lines and 25000 characters, from the program that enforces them.
"""
from __future__ import annotations

import json
import mmap
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qd_harness as H                                                    # noqa: E402


def main() -> int:
    test = H.test_module("test_the_runway_is_measured_against_its_own_refusal_2026-11-08.py")
    binary = test.BINARY
    print("the program:", binary, "| is a file:", binary.is_file())
    if not binary.is_file():
        print("the FIRST skip of the test is taken here: no program at that path")
        return 0
    pkg = binary.parents[1] / "package.json"
    if pkg.is_file():
        print("its release:", json.loads(pkg.read_text(encoding="utf-8")).get("version"))
    anchored = re.compile(rb'"MEMORY\.md",\s*[A-Za-z_$][\w$]*=(\d+),\s*[A-Za-z_$][\w$]*=(\d+)')
    with open(binary, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data:
        found = anchored.findall(data)
        names = len(re.findall(rb"MEMORY\.md", data))
        set_to_it = re.search(rb"=\s*[\"'`]MEMORY\.md[\"'`]", data)
        size = len(data)
    skips = (not found) and names > 0 and not set_to_it
    print(f"size {size} bytes | `found` = {found} | the name occurs {names} times | "
          f"something is set to it: {bool(set_to_it)}")
    print("THE CONDITION IS", skips, "-- the test", "SKIPS" if skips else "runs its assertions")
    if skips:
        print("FALSIFIED: on this machine the only test that reads the 2 limits from the program "
              "that enforces them does not run, and no change to this project can make it run")
    return 1 if skips else 0


if __name__ == "__main__":
    sys.exit(main())
