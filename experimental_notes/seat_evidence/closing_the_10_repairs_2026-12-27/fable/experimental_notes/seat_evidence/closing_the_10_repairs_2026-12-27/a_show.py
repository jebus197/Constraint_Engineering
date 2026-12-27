# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: bce37e73369ac446f3c199c5755132dc2144c55503488b5f869a697305ecd3c8
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat `fable`, closing round 2026-12-27. Helper: read 1 reply with the present reader and print what is stored.
Usage: python3 a_show.py <seat> <file> ; or import show()."""
import contextlib, io, os, pathlib, sys, time
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_closing_shadow")
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / "bench"), str(REPO)]
sys.dont_write_bytecode = True
import bench.runner_core as rc  # noqa: E402


def read(seat, reply, reader=None):
    err = io.StringIO()
    t = time.time()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(err):
        out = (reader or rc.parse_findings)(seat, 1, reply)
    return out, err.getvalue(), time.time() - t


def show(title, seat, reply, full=False):
    out, log, secs = read(seat, reply)
    print(f"=== {title}  [{seat}]  {len(out)} finding(s), {secs:.3f}s")
    for f in out:
        d = (f.description or "")
        print(f"  {f.finding_id} sev={f.severity} cls={f.flaw_class} ai={f.abstraction_index} "
              f"tf={f.target_file!r} test={len(getattr(f, 'falsifier_code', '') or '')}ch")
        print(f"     words: {d if full else d[:110]!r}")
        print(f"     fix:   {(f.proposed_fix or '') if full else (f.proposed_fix or '')[:160]!r}")
    for ln in log.splitlines():
        if ln.strip():
            print("  LOG", ln[:200])
    return out


if __name__ == "__main__":
    show(sys.argv[2], sys.argv[1], pathlib.Path(sys.argv[2]).read_text(), full=True)
