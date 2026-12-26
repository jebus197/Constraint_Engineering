# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: aadfb462aff4f76d653ff5dba9590a9dc4535322f3926f8d3d1347675fdc887b
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
# Question D (cc2 fork): every finding the REAL reader mints from an archived answer, with the
# line(s) of the answer that carry its id, flagged where that line or the finding's description
# reads as a withdrawal or a closing declaration rather than a defect.
# usage: python3 -B <this file> [runner_core.py to load] [out.jsonl]   from the project folder
import contextlib, importlib.machinery, importlib.util, io, json, pathlib, re, sys

REPO = next(p for p in (pathlib.Path.cwd(), *pathlib.Path(__file__).resolve().parents)
            if (p / "bench/runner_core.py").is_file())
CORE = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 and sys.argv[1] != "-" else REPO / "bench/runner_core.py"
OUT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None
sys.path[:0] = [str(REPO), str(REPO / "bench")]
loader = importlib.machinery.SourceFileLoader("runner_core_under_test", str(CORE))
R = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
sys.modules[loader.name] = R
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    loader.exec_module(R)

CLOSING = re.compile(
    r"WITHDRAW|RETRACT|CONVERG|CONCEDE|SUPERSED|DUPLICATE|DROPP|NO\s+FINDINGS|NO\s+NEW|"
    r"NOT\s+A\s+(?:DEFECT|BUG|FINDING)|FALSE\s+POSITIVE|\bAGREE|\bACCEPT|MERGED|DECLINE|"
    r"NO\s+CHANGE|\bREJECT|\bINVALID|\bRESOLVED|\bCLOSED|\bREFUTED|\bNONE\b|\bNULL\b|"
    r"STANDS\s+DOWN|NOT\s+REPRODUC|COLLAPS|FOLDED|ABSORBED", re.I)

out = OUT.open("w") if OUT else None
n_files = n_sim = n_find = 0
flagged = []
for f in sorted((REPO / "bench/logs").glob("*/r[0-9]*_*.json")):
    try:
        j = json.loads(f.read_text(encoding="utf-8"))
    except (ValueError, UnicodeDecodeError):
        continue
    if not isinstance(j, dict) or not isinstance(j.get("response"), str):
        continue
    n_files += 1
    label = str(j.get("model_label", ""))
    who = "sim" if label.endswith("-SIM") else "real"
    n_sim += who == "sim"
    text = j["response"]
    m = re.match(r"r(\d+)_", f.name)
    rnd = int(m.group(1)) if m else 0
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        try:
            found = R.parse_findings(label, rnd, text)
        except Exception as e:      # noqa: BLE001
            found = None
            err = e
    if found is None:
        print("READER RAISED", f, err)
        continue
    for x in found:
        n_find += 1
        local = x.finding_id[len(label) + 1:] if x.finding_id.startswith(label + "_") else x.finding_id
        tok = re.escape(local)
        lines = [ln for ln in text.splitlines() if re.search(rf"(?<![A-Za-z0-9]){tok}(?![0-9])", ln)]
        heads = [ln for ln in lines if re.match(r"\s{0,3}(?:#{1,6}|\*\*|FINDING_ID|<<<CDSFL_FIELD|\{|\"id\"|\"finding_id\")", ln)]
        hit = [ln for ln in (heads or lines[:3]) if CLOSING.search(ln)] or (
            [f"[desc] {x.description[:160]}"] if CLOSING.search(x.description[:200] or "") else [])
        rec = {"file": str(f.relative_to(REPO)), "who": who, "label": label, "fid": x.finding_id,
               "sev": x.severity, "desc": x.description[:200], "heads": heads[:3], "closing": hit[:3]}
        if out:
            out.write(json.dumps(rec) + "\n")
        if hit:
            flagged.append(rec)
print(f"answers read {n_files}, stand-in {n_sim}, findings {n_find}, flagged {len(flagged)}")
for r in flagged:
    print(json.dumps({k: r[k] for k in ("file", "who", "fid", "sev", "closing")})[:600])
