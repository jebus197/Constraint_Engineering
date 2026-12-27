# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: b8d73a296bbea48d13d5d78e2f13b54ad8ed484c4b0a0944c1f1cd7176ba3505
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat `fable`, closing round 2026-12-27. FALSIFIER: the class that the reader gives a finding whose FLAW_CLASS is a word it does
not know is taken from Python's `hash()` of a string, which is another one in every process (PYTHONHASHSEED). The same
reply is read in 4 processes with 4 seeds; `FALSIFIED` is printed when they do not all give the same class.
With `archive`: counts, over every stored answer (each once), the findings whose class comes from that branch.
Imports the real bench/runner_core.py. Needs CDSFL_SHADOW_LOG_DIR."""
import json, os, pathlib, re, subprocess, sys
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/fable_closing_shadow")
REPO = pathlib.Path(__file__).resolve().parents[3]
REPLY = "FINDING_ID: F001\nSEVERITY: 0.8\nFLAW_CLASS: security\nABSTRACTION_INDEX: 0.4\nDESCRIPTION: the key is logged in clear.\n"
CHILD = ("import sys; sys.path[:0]=[%r, %r]; import bench.runner_core as rc; "
         "print(rc.parse_findings('ChatGPT', 0, %r)[0].flaw_class)" % (str(REPO / "bench"), str(REPO), REPLY))

if sys.argv[1:] == ["archive"]:
    sys.path.insert(0, str(REPO / "experimental_notes/evidence/the_10_repairs_2026-12-26"))
    from registers import answers
    sys.path[:0] = [str(REPO / "bench"), str(REPO)]
    import bench.runner_core as rc
    known = sorted(rc._FLAW_CLASS_MAP, key=len, reverse=True)
    hits, runs, since = [], set(), 0
    for path in answers():
        d = json.loads(pathlib.Path(path).read_text(errors="replace"))
        for m in re.finditer(r'(?im)^\W*flaw[\s_-]*class\W*[:=\-]\s*(.+?)$', rc._without_marks(d.get("response") or "")):
            text = m.group(1).strip().strip("*").strip()
            if re.match(r"\d+\s*$|\d+\s*[\(\[]", text) or any(k in text.lower() for k in known):
                continue
            hits.append((path, text[:50]))
            runs.add(pathlib.Path(path).parent.name)
            since += bool(re.search(r"2026(09|1[0-2])\d\dT", pathlib.Path(path).name))
    print(f"lines FLAW_CLASS whose class comes from hash(): {len(hits)} in {len({h[0] for h in hits})} answers of {len(runs)} runs; since September: {since}")
    for name in sorted(runs)[-6:]:
        print("   ", name, sorted({h[1] for h in hits if pathlib.Path(h[0]).parent.name == name})[:5])
else:
    got = [subprocess.run([sys.executable, "-c", CHILD], capture_output=True, text=True,
                          env={**os.environ, "PYTHONHASHSEED": str(seed)}).stdout.strip() for seed in (1, 2, 3, 4)]
    print("the class of `FLAW_CLASS: security`, read in 4 processes:", got)
    if len(set(got)) > 1:
        print("FALSIFIED: the same reply gets another class in another process")
