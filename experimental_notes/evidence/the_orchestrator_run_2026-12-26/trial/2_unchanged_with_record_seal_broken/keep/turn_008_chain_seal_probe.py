"""Turn 8 (Orchestrator-SIM). Does the sealed verification chain of the run still verify, and if not, why?
Read-only on the run: works on COPIES of experiment_chain.json under ./scratch.
A = the chain file as it stands in the run folder now.
B = the same bytes with the run root put back to the place the run was sealed in
    (.../T/cdsfl_sim.<run name>/run; the tree I am shown stands in .../T/cdsfl_sim.<8 chars>/run and
    every text file of the run folder that named the old place was rewritten to the new one).
C = control: B with 1 unrelated character changed in the last record (must FAIL, else the verifier is blind).
usage: python3 -B keep/turn_008_chain_seal_probe.py <run_root> <logs_dir>
"""
import sys, os, re, json, pathlib
R, L = sys.argv[1], sys.argv[2]
sys.path.insert(0, R + "/bench"); sys.path.insert(0, R)
from evidence import EvidenceStore
here = pathlib.Path("scratch"); here.mkdir(exist_ok=True)
raw = open(L + "/experiment_chain.json", encoding="utf-8").read()
name = pathlib.Path(L).name
now_place = re.search(r"/T/(cdsfl_sim\.[A-Za-z0-9]+)/run", R).group(1)
old_place = "cdsfl_sim." + name
def verdict(tag, text):
    p = here / f"chain_{tag}.json"; p.write_text(text, encoding="utf-8")
    ok, msg = EvidenceStore.from_chain_file(str(p)).verify()
    print(f"{tag}: verify -> {ok}  {msg[:150]}")
    return ok
print("now:", now_place, "| sealed in:", old_place, "| occurrences of the present place in the chain file:", raw.count(now_place))
a = verdict("A_as_it_stands", raw)
b_text = raw.replace(now_place, old_place)
b = verdict("B_run_root_put_back", b_text)
i = b_text.rfind("total_findings")
c = verdict("C_control_1_char", b_text[:i] + "Total_findings" + b_text[i + 14:])
ep = json.loads(b_text)["epochs"][-1]
print("sealed root in file:", ep["merkle_root"][:31], "sealed_at", ep["sealed_at"])
print("RESULT:", "the seal is sound on the bytes it was made on; the relocation rewrite broke it" if (not a and b and not c)
      else "NOT explained by the relocation" if not b else "chain verifies as it stands" if a else "control did not fail: verifier blind")

# ---- part 2: do the 42 reply and round files ON DISK still hash to what the chain sealed (records 6..47, hash_only)?
import bench.verification_chain as VC
def text(x):
    if isinstance(x, float): return f"{x:.6g}"
    if isinstance(x, dict): return {k: text(v) for k, v in x.items()}
    if isinstance(x, list): return [text(v) for v in x]
    return x
ok = bad = 0
for r in json.loads(raw)["records"]:
    b = r["sealed_body"]; src = (b.get("metadata") or {}).get("source_file")
    if not src: continue
    obj = text(json.loads(json.dumps(json.load(open(L + "/" + src, encoding="utf-8")), default=str)))
    h = VC.sha256_digest(VC.canonical_json(obj).encode("utf-8"))
    if h == b["payload_hash"]: ok += 1
    else: bad += 1; print("  MISMATCH", src)
print(f"reply and round files on disk matching their sealed hash: {ok} of {ok + bad}")
