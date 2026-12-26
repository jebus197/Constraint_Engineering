# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_repairs_since_the_last_review_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: cfb61234becf6f001b89d30fb252d6b737d352361e0e5092d9540ae576f342bf
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""QUESTION E(c), the repair of qe1, TRIED IN MEMORY: no program file is written.

The same made-up entry, asked again on 2027-01-02 after a ruling of 2026-11-08, under 3 texts
of the 2 programs: as they are; with the generator's pattern alone reading any year
(`20\\d{2}` for `2026`); and with the classifier's patterns reading any year as well.
Exit 0 only if the last one puts B9001 back under "Decisions that need you" and the planted
entries dated 2026 are shown as before.
"""
from __future__ import annotations

import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qd_harness as H                                                    # noqa: E402

PROBE = H.REPO / "scripts" / "how_many_decisions_actually_need_him_2026-11-01.py"
ANY_YEAR = lambda s: s.replace(r"\b(2026-\d{2}-\d{2})", r"\b(20\d{2}-\d{2}-\d{2})")


def section(asked: str, gen_edit, probe_edit) -> list[str]:
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="qe1b_"))
    tasklist, detail = H.made_up_project(tmp)
    text = tasklist.read_text(encoding="utf-8")
    tasklist.write_text(text.replace("Asked on 2026-11-20", f"Asked on {asked}"), encoding="utf-8")

    def patch(gen):
        real = gen._load

        def load(path, name, *a, **k):
            if pathlib.Path(path).name == PROBE.name and probe_edit:
                return H.load(PROBE, name, probe_edit)
            return real(path, name, *a, **k)
        gen._load = load
    rc, md, _gen = H.generate(tasklist, detail, gen_edit, patch)
    assert rc == 0, md[-400:]
    return H.section_1(md)


def main() -> int:
    n = PROBE.read_text(encoding="utf-8").count(r"\b(2026-\d{2}-\d{2})")
    print(f"patterns pinned to 2026: generator 1, classifier {n}")
    as_is = section("2027-01-02", None, None)
    gen_only = section("2027-01-02", ANY_YEAR, None)
    both = section("2027-01-02", ANY_YEAR, ANY_YEAR)
    before = section("2026-11-20", ANY_YEAR, ANY_YEAR)
    print("asked 2027-01-02, programs as they are          :", as_is)
    print("asked 2027-01-02, generator reads any year      :", gen_only)
    print("asked 2027-01-02, classifier reads any year too :", both)
    print("asked 2026-11-20, both repaired (as planted)    :", before)
    ok = "B9001" in both and before == ["B9001", "B9002", "B9003"] and "B9001" not in as_is
    print("THE REPAIR HOLDS" if ok else "FALSIFIED: the repair does not put the entry back")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
