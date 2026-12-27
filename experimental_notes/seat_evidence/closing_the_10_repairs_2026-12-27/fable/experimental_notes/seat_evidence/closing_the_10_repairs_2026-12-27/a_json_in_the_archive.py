# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 933d77d8f0b318e9117917d939722f79b12931971b257debb14834844ea9b556
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat `fable`: over every stored answer (each once), 2 counts for question A.
 1. answers with 2 or more JSON groups that hold findings, where the reader stops at the 1st group: the names of
    the later groups that are not among the stored findings;
 2. answers that hold a JSON key "finding_id" at the head of a line, of which no finding with a name was read.
Reads /tmp/fable_closing_now.json (written by a_archive_scan.py). Writes nothing."""
import contextlib, io, json, os, pathlib, re, sys
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_closing_shadow")
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
sys.dont_write_bytecode = True
import bench.runner_core as rc  # noqa: E402

now = json.loads(pathlib.Path("/tmp/fable_closing_now.json").read_text())
later, unread = [], []
for path, rec in now.items():
    d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    reply, seat = d.get("response") or "", rec["seat"]
    stored = {f[0] for f in rec["findings"]}
    named = [f for f in stored if not f.endswith("_UNSTRUCTURED")]
    if '"' in reply and re.search(r'(?i)"finding[ _]?id"', reply):
        with contextlib.redirect_stderr(io.StringIO()):
            groups = list(rc._json_groups(reply))
            made = [[f for f in (rc._finding_from_json(row, i + 1, seat, 1) for i, row in enumerate(rows)) if f] for rows in groups]
        made = [g for g in made if g]
        if len(made) > 1:
            lost = [(f.finding_id, f.severity, (f.description or "")[:70]) for g in made[1:] for f in g if f.finding_id not in stored]
            if lost:
                later.append((path, len(made), lost))
        if not named and re.search(r'(?im)^[\s{\[,]*"finding[ _]?id"\s*:', reply):
            unread.append((path, len(reply), bool(re.search(r'(?i)"finding_id"\s*:.*\n\s*"severity"\s*:', reply)), sorted(stored)))
print("answers in which a later JSON group holds findings that are not stored:", len(later))
for path, n, lost in later[:40]:
    print("  ", pathlib.Path(path).parent.name[:44], pathlib.Path(path).name[:34], "groups", n, "not stored", len(lost))
    for row in lost[:4]:
        print("       ", row)
print("answers with a JSON key finding_id at the head of a line and no named finding read:", len(unread))
for row in unread[:30]:
    print("  ", pathlib.Path(row[0]).parent.name[:44], pathlib.Path(row[0]).name[:34], row[1:])
