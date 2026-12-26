# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_gate_on_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: f1471480ab0d798ffb07ea5853b0386377e8a5e9d61583b4f501414022162d84
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""After a run: every finding of its register, its stored test run once more on the file as it was given to the reviewers.

usage: recheck_findings.py RUN_FOLDER COPY [--json OUT]     COPY = a copy of the project; nothing is run in the project itself

For each entry of the register: what the run said about it (status, who settled it), what the test says now, the function of the
file it speaks of, and which entries of the 8 earlier runs on the same file speak of the same function. The gate's own checker runs
the test (bench.falsifier_verify.reverify_falsifier), so CONFIRMED here means the same as in the run."""
import ast, collections, json, os, pathlib, re, sys, time
os.environ["CDSFL_SHADOW_LOG_DIR"] = "/private/tmp/fable_gate_copy/scratch"
RUN, COPY = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
P = pathlib.Path("/Users/georgejackson/Developer_Projects/Constraint_Engineering")
assert COPY != P and P not in COPY.parents, "never in the project itself"
sys.path[:0] = [str(COPY), str(COPY / "bench")]
from bench import falsifier_verify as fv
TARGET = "bench/dm/_memory.py"
text = (COPY / TARGET).read_text()
ALONE = pathlib.Path("/private/tmp/fable_gate_copy/scratch/target_folder")       # a folder that holds the file alone, as the run's own working folder does
ALONE.mkdir(exist_ok=True); (ALONE / "_memory.py").write_text(text)
spans = []
for node in ast.walk(ast.parse(text)):
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        spans.append((node.lineno, node.end_lineno, node.name))
names = sorted({n for _, _, n in spans} , key=len, reverse=True)


def where(words):
    """The functions of the file a text names, by name or by line number."""
    out = [n for n in names if re.search(rf"\b{re.escape(n)}\b", words)]
    for a in re.findall(r"(?:_memory\.py:|\blines?\s+|\bL)(\d{1,3})\b", words):
        out += [n for s, e, n in spans if s <= int(a) <= e]
    return list(dict.fromkeys(out))


def here(code):
    code = re.sub(r"/Users/georgejackson/CDSFL_review_targets/[\w.-]+/(?:bench__dm__)?_memory\.py", str(COPY / TARGET), code)
    code = re.sub(r"/Users/georgejackson/CDSFL_review_targets/[\w.-]+", str(ALONE), code)     # a test that names only the folder and imports _memory from it
    code = re.sub(r"/(?:private/)?var/folders/[\w/]+/T/cdsfl_sim\.[\w.-]+(?=/)", str(COPY), code)
    return code.replace(str(P), str(COPY))


def entries(folder):
    f = sorted(folder.glob("*_report.json")); d = json.loads(f[0].read_text()) if f else {}
    e = (d.get("registry") or {}).get("entries") or {}
    if not e and (folder / "runner_state.json").is_file():
        r = json.loads((folder / "runner_state.json").read_text()).get("registry") or {}; e = r.get("entries", r)
    return list(e.values()) if isinstance(e, dict) else list(e)


if __name__ == "__main__":
    t0 = time.monotonic(); rows = []
    for e in entries(RUN):
        code = e.get("falsifier_code") or ""
        now = fv.reverify_falsifier(here(code), repo_root=str(COPY), cwd=str(COPY)) if code.strip() else "NO TEST"
        rows.append({"id": e.get("canonical_id"), "by": e.get("source_model"), "severity": e.get("severity"), "status": e.get("status"), "settled_by": e.get("status_adjudicator"),
                     "said_then": e.get("falsifier_verdict"), "says_now": now, "functions": where((e.get("description") or "") + "\n" + str(e.get("source_ref") or "")),
                     "claim": " ".join(str(e.get("description") or "").split())[:400]})
    earlier = collections.defaultdict(list)
    for f in sorted((P / "bench/logs").glob("sim45_*")):
        if f.resolve() == RUN or not list(f.glob("*_report.json")): continue
        for e in entries(f):
            if e.get("status") in ("REFUTED", "WITHHELD"): continue
            for n in where((e.get("description") or "")): earlier[n].append(f"{f.name[6:28]}:{e.get('canonical_id')}")
    for r in rows: r["earlier_same_function"] = sum(len(earlier[n]) for n in r["functions"])
    print(f"{RUN.name}: {len(rows)} entries, {time.monotonic() - t0:.0f} s")
    print("said then / says now:", dict(collections.Counter((str(r["said_then"]), r["says_now"]) for r in rows).most_common()))
    print("status / says now:", dict(collections.Counter((str(r["status"]), r["says_now"]) for r in rows).most_common()))
    print("by function:", dict(collections.Counter(n for r in rows for n in r["functions"][:1]).most_common()))
    if "--json" in sys.argv: pathlib.Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(rows, indent=1))
    else:
        for r in rows: print(f"{r['id']} {r['severity']} {r['status']:12s} {r['says_now']:10s} {','.join(r['functions'][:3])[:60]:60s} {r['claim'][:150]}")
