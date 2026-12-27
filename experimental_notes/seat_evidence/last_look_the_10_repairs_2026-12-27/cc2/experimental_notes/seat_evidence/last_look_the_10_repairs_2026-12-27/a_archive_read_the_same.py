# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'last_look_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 812ce2fe61a879744dbf5e732025187e612f399d6865f1848f1b3b8351c70397
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question A: is any stored answer read differently by the dispatched reader of this round and by the
reader with my 2 repairs? Whole list: every stored answer once (registers.answers), 2 processes.

The dispatched copy is /tmp/opus_last/dispatched/runner_core.py (sha256 c8c36a6d90bcb343, the
stamp of the brief). Compared per answer: name, severity, class, abstraction, words, repair and
test of every finding. Prints each answer that differs and the count.
    python3 <this file>
"""
import contextlib, io, json, multiprocessing, os, pathlib, sys
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/opus_last/shadow")
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "bench"), str(ROOT), str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26")]


def setup():
    global A, B
    from readers import NOW, load
    A, B = load("dispatched_reader", "/tmp/opus_last/dispatched/runner_core.py"), NOW


def read(path):
    d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    text, who = d.get("response") or "", d.get("model_label") or "S"
    out = []
    for reader in (A, B):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            try:
                fs = reader.parse_findings(who, 0, text)
                out.append([(f.finding_id, f.severity, f.flaw_class, f.abstraction_index, f.description,
                             f.proposed_fix, f.falsifier_code) for f in fs])
            except Exception as exc:  # noqa: BLE001
                out.append(f"raised {exc!r}")
    return path, out[0] != out[1], out[0], out[1]


if __name__ == "__main__":
    from registers import answers
    paths = answers()
    with multiprocessing.Pool(2, initializer=setup) as pool:
        results = pool.map(read, paths, chunksize=40)
    bad = [r for r in results if r[1]]
    for path, _, a, b in bad[:20]:
        print(path.split("/logs/")[-1][:80])
        print("   dispatched:", str(a)[:200]); print("   repaired:  ", str(b)[:200])
    print(f"{len(bad)} of {len(paths)} stored answers read differently")
