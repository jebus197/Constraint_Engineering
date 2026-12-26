"""After the end of a run: does the file with the run's own repairs folded in still show the faults?

usage: folded.py RUN_FOLDER COPY FOLDED_FILE     COPY = a copy of the project; nothing is run in the project or in the run itself

Each entry's test is run on the file as given and on the folded file, with the gate's own checker. An ERROR means that the test
stopped before it could say anything, for example on the folded file's own refusal; it is no verdict in either direction."""
import collections, hashlib, json, os, pathlib, sys
os.nice(10)
RUN, COPY, FOLDED = (pathlib.Path(a).resolve() for a in sys.argv[1:4])
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from recheck_findings import ALONE, TARGET, entries, fv, here  # noqa: E402  (reads the first 2 arguments)

file = COPY / TARGET; given, folded = file.read_text(), FOLDED.read_text(); said = {}
try:
    for name, text in (("given", given), ("folded", folded)):
        file.write_text(text); (ALONE / "_memory.py").write_text(text)
        for e in entries(RUN):
            code = here(e.get("falsifier_code") or "")
            said[name, e["canonical_id"]] = fv.reverify_falsifier(code, repo_root=str(COPY), cwd=str(COPY)) if code.strip() else "NO TEST"
finally:
    file.write_text(given); (ALONE / "_memory.py").write_text(given)
sha = lambda s: hashlib.sha256(s.encode()).hexdigest()[:16]
print("given", sha(given), len(given), "bytes | folded", sha(folded), len(folded), "bytes | my copy as it was:", file.read_text() == given)
ids = sorted({i for _, i in said})
print("given / folded:", dict(collections.Counter((said["given", i], said["folded", i]) for i in ids).most_common()))
for v in ("CONFIRMED", "ERROR"): print(f"on the folded file {v}:", " ".join(i for i in ids if said["folded", i] == v))
if "--json" in sys.argv: pathlib.Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps({f"{a}|{b}": v for (a, b), v in said.items()}, indent=1))
