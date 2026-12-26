# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1810a452bc7809b10376eca9ef6012f84ad0551e3fb31f52c421cd7a10511070
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A(a), A(b): every archived answer read by the reader of findings before the repair and after.

This copy is not a git repository, so `archive_counts.py reader` (which takes the old reader
from `git archive 91debdb8`) cannot run here. The old reader is rebuilt instead by applying the
`bench/runner_core.py` hunk of the round's change diff IN REVERSE to today's file, in a scratch
folder whose other entries are links to this project. The reading itself is archive_counts.py's
own `read_part`, unchanged. Writes the per-answer differences to OUT (json).

    python3 -B <this> OUT.json
"""
import json, os, pathlib, subprocess, sys, tempfile, collections

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
#: the reader as dispatched, kept before this seat repaired it; the diff is reversed on it
DISPATCHED = HERE / "runner_core.py.orig" if (HERE / "runner_core.py.orig").exists() else REPO / "bench/runner_core.py"
DIFF = REPO / "experimental_notes/evidence/changed_since_your_last_answers_2026-12-24.diff"
AC = REPO / "experimental_notes/evidence/archive_counts_2026-12-24/archive_counts.py"


def hunk(path: str) -> str:
    out, on = [], False
    for ln in DIFF.read_text(encoding="utf-8").splitlines(keepends=True):
        if ln.startswith("diff --git "):
            on = ln.split()[2] == f"a/{path}"
        if on:
            out.append(ln)
    return "".join(out)


def old_tree(tmp: pathlib.Path) -> pathlib.Path:
    old = tmp / "old"
    (old / "bench").mkdir(parents=True)
    for e in REPO.iterdir():
        if e.name != "bench":
            (old / e.name).symlink_to(e)
    for e in (REPO / "bench").iterdir():
        if e.name != "runner_core.py":
            (old / "bench" / e.name).symlink_to(e)
    dst = old / "bench" / "runner_core.py"
    dst.write_bytes(DISPATCHED.read_bytes())
    p = subprocess.run(["patch", "-R", "-p1", "-d", str(old)],
                       input=hunk("bench/runner_core.py"), text=True, capture_output=True)
    assert p.returncode == 0, p.stdout + p.stderr
    assert "_json_or_labelled" not in dst.read_text(encoding="utf-8")
    return old


def main(out: pathlib.Path) -> None:
    with tempfile.TemporaryDirectory(prefix="cc2_old_reader_") as t:
        tmp = pathlib.Path(t)
        old = old_tree(tmp)
        env = {**os.environ, "PYTHONHASHSEED": "0"}
        jobs = [(c, tmp / f"{n}{k}.json", k) for n, c in (("a", old), ("b", REPO)) for k in range(2)]
        ps = [subprocess.Popen([sys.executable, "-B", str(AC), "--read", str(c), str(o), str(k), "2"],
                               env=env, stderr=subprocess.DEVNULL) for c, o, k in jobs]
        assert not any([p.wait() for p in ps])
        a, b = {}, {}
        for _c, o, _k in jobs:
            (a if o.name.startswith("a") else b).update(json.loads(o.read_text(encoding="utf-8")))
    assert a.keys() == b.keys()
    n = collections.Counter()
    rows = []
    for f, (seat, was) in sorted(a.items()):
        now = b[f][1]
        kind = "stand-in" if seat.endswith("-SIM") else "real"
        old_ids, new_ids = {x[0]: x for x in was}, {x[0]: x for x in now}
        n[kind, "answers"] += 1
        n[kind, "before"] += len(was)
        n[kind, "now"] += len(now)
        new = [i for i in new_ids if i not in old_ids]
        gone = [i for i in old_ids if i not in new_ids]
        n[kind, "new"] += len(new)
        n[kind, "gone"] += len(gone)
        n[kind, "dup now"] += len(now) - len(new_ids)
        n[kind, "dup before"] += len(was) - len(old_ids)
        if new or gone:
            rows.append({"file": f, "seat": seat, "kind": kind, "new": [new_ids[i] for i in new],
                         "gone": [old_ids[i] for i in gone], "before": [x[0] for x in was],
                         "now": [x[0] for x in now]})
    for k, v in sorted(n.items()):
        print(f"{v:6d}  {k[0]}: {k[1]}")
    out.write_text(json.dumps(rows, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
