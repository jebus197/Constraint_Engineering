# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 2d7106db9b1457fa8ee455faf8a6d08ab761506037d808ff0e0fb23db80e4e8f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# FALSIFIER (cc2, Question D): a seat that quotes the registry's empty entry `FINDING_ID: F003, sev
# 0.50` in prose, while it declines to verdict it or withdraws it, is read as a NEW finding of its own.
# usage: python3 -B <this file> [path of the runner_core.py to test]   (default: the real one)
import contextlib, importlib.machinery, importlib.util, io, json, pathlib, re, sys
REPO = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
            if (p / "bench/runner_core.py").is_file())
CORE = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO / "bench/runner_core.py"
sys.path[:0] = [str(REPO), str(REPO / "bench")]
loader = importlib.machinery.SourceFileLoader("runner_core_under_test", str(CORE))
R = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
sys.modules[loader.name] = R
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    loader.exec_module(R)                      # the REAL reader, nothing retyped

def read(seat, text):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return [(f.finding_id, f.severity) for f in R.parse_findings(seat, 3, text)]

# 1. The archived answer: ChatGPT-SIM in round 3 of leg3_final_shakedown declines to verdict C0018,
#    whose registry text is only the header, and files nothing under the name F003.
path = sorted((REPO / "bench/logs").glob(
    "leg3_final_shakedown_20261015T220118Z/r3_chatgpt-sim_20261015T223804Z.json"))[0]
answer = json.loads(path.read_text(encoding="utf-8"))["response"]
assert '("FINDING_ID: F003, sev 0.50" only)' in answer, "not the answer this was written for"
assert not re.search(r"(?m)^[\s#>*|\-]*\**FINDING_ID\**\s*:\s*\**\s*F003\b", answer), "it does file F003"
archived = [x for x in read("ChatGPT-SIM", answer) if x[0] == "ChatGPT-SIM_F003"]
# 2. The same in 2 lines.
made_up = read("CC2-SIM", "CHALLENGE C0018 | I cannot verdict it: the registry renders it only as "
                          "\"FINDING_ID: F003, sev 0.50\", with no description, mechanism or location.\n")
assert not archived and not made_up, (
    f"FALSIFIED: a quoted FINDING_ID is read as a new finding of the quoting seat: "
    f"archived {archived}, made up {made_up}")
print("clean: a quoted FINDING_ID mints nothing")
