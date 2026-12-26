"""Every stored test run again exactly as the register holds it: the run's tree has the reviewed file, the staged folder now holds the corrected one.

usage: as_stored.py RUN_FOLDER COPY [--json OUT]. Which file a test opens is asked with a marker, not read from its text."""
import collections, hashlib, json, os, pathlib, sys
os.nice(10); RUN, COPY = (pathlib.Path(a).resolve() for a in sys.argv[1:3]); sys.path.insert(0, str(COPY)); os.chdir(COPY)
from bench import falsifier_verify as fv
E = json.loads((RUN / "runner_state.json").read_text())["registry"]["entries"]; said = {}; opens = {}
tree = COPY / "bench/dm/_memory.py"; staged = pathlib.Path("/Users/georgejackson/CDSFL_review_targets") / RUN.name / "_memory.py"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()[:12]; print("tree", sha(tree), "| staged", sha(staged)); was = tree.read_text()
for i, e in sorted(E.items()): said[i] = fv.reverify_falsifier(e["falsifier_code"], repo_root=str(COPY), cwd=str(COPY))
try:                                                             # the marker: a tree file that cannot be loaded at all; a test that opens it changes its answer
    tree.write_text("raise RuntimeError('MARKER: the file of the run tree was opened')\n")
    for i, e in sorted(E.items()): opens[i] = "tree" if fv.reverify_falsifier(e["falsifier_code"], repo_root=str(COPY), cwd=str(COPY)) != said[i] else "staged"
finally: tree.write_text(was)
print("as stored:", dict(collections.Counter(said.values()))); print("fire:", " ".join(i for i, v in said.items() if v == "CONFIRMED")); print("no verdict:", " ".join(i for i, v in said.items() if v == "ERROR"))
print("the answer changes when the tree file is broken:", sum(v == "tree" for v in opens.values()), " ".join(i for i, v in opens.items() if v == "tree")); print("tree file as it was:", sha(tree))
if "--json" in sys.argv: pathlib.Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps({"said": said, "opens": opens}, indent=1))
