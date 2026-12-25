# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 439b12c7250a0be8008729b77de7a840e2b7d47281f6506d4a3c205e84b0dba7
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION E(c), the clock. Seat `fable`, 2026-12-24. Starts no pytest and changes no clock.

scripts/morning_report_build_2026-10-12.py:690         _DATED = re.compile(r"\\b(2026-\\d{2}-\\d{2})")
scripts/how_many_decisions_actually_need_him_2026-11-01.py:225, :358   the same, twice

`asks_newer_than_the_ruling` ends `any(d > ruled for d in _DATED.findall(body))`. A date that
does not open with 2026 is not found, so it cannot be newer than anything.

THE STATE is the project's own made-up list. Its entry B9001 reads "HE RULED on 2026-11-08 that
it does. Asked on 2026-11-20, the second half NEEDS YOUR RULING." Only the date he was asked
again is changed: 2026-12-30, then 2027-01-02, which is 9 days from today. The report
generator's own `main()` is run on each, and so is the classifier's own `classify()`.

Prints FALSIFIED if the entry reaches "Decisions that need you" when asked again in 2026 and
does not when asked again in 2027.
"""
from __future__ import annotations

import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qd_harness as H                                                    # noqa: E402

PROBE = H.REPO / "scripts" / "how_many_decisions_actually_need_him_2026-11-01.py"


def main() -> int:
    shown = {}
    for asked in ("2026-12-30", "2027-01-02"):
        tmp = pathlib.Path(tempfile.mkdtemp(prefix="qe1_"))
        tasklist, detail = H.made_up_project(tmp)
        text = tasklist.read_text(encoding="utf-8")
        assert text.count("Asked on 2026-11-20") == 1
        tasklist.write_text(text.replace("Asked on 2026-11-20", f"Asked on {asked}"), encoding="utf-8")
        rc, md, gen = H.generate(tasklist, detail)
        section = H.section_1(md)
        newer = gen.asks_newer_than_the_ruling("B9001", "2026-11-08")
        spent = gen.ruling_is_spent("B9001", "2026-11-08", "OPEN")
        probe = H.load(PROBE, "qe1_probe")
        kinds = {r["ident"]: r.get("kind") or r.get("class") or r for r in probe.classify()} \
            if hasattr(probe, "classify") else {}
        where = next((l for l in md.splitlines() if "B9001" in l and "ruled" in l.lower()), "")
        shown[asked] = "B9001" in section
        print(f"\nasked again on {asked}: generator exit {rc}; section 1 = {section}")
        print(f"  asks_newer_than_the_ruling = {newer} | ruling_is_spent = {spent} | "
              f"the classifier calls B9001: {kinds.get('B9001')}")
        if not shown[asked]:
            print(f"  where B9001 went: {where.strip()[:150]}")
    if shown["2026-12-30"] and not shown["2027-01-02"]:
        print("\nFALSIFIED: the same question, asked after the same ruling, reaches him when it is "
              "dated 2026 and does not when it is dated 2027")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
