"""Orchestrator-SIM, 2026-12-26. Reads only. Does the run folder still hold what the run sealed?

Usage: python3 -I check_record_against_seal.py <run root> <logs dir>
For every file the run sealed into experiment_chain.json at its end (hash only), recompute the
hash the way reference_runner_v3.py does at its lines 23876-23887 and compare. Exit code 1 and
the word FALSIFIED when a file no longer matches. A restore is good when this prints 42 of 42.
"""
import ast, importlib.util, json, math, pathlib, re, sys, typing

root, logs = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
spec = importlib.util.spec_from_file_location("vc", root / "bench" / "verification_chain.py")
vc = importlib.util.module_from_spec(spec); sys.modules["vc"] = vc; spec.loader.exec_module(vc)
ns = {k: getattr(typing, k) for k in ("Any", "Dict", "List", "Optional", "Tuple", "Set")}
ns.update(json=json, math=math, re=re)
for node in ast.parse((root / "bench" / "reference_runner_v3.py").read_text()).body:
    if isinstance(node, ast.FunctionDef) and node.name == "_floats_to_strings":
        exec(compile(ast.Module([node], []), "runner", "exec"), ns)
chain = json.loads((logs / "experiment_chain.json").read_text())
sealed = {r["sealed_body"]["metadata"]["source_file"]: r["sealed_body"]["payload_hash"]
          for r in chain["records"] if r["sealed_body"]["artifact_type"] == "model_response"}
bad = []
for name, was in sorted(sealed.items()):
    now = vc.sha256_digest(vc.canonical_json(
        ns["_floats_to_strings"](json.loads((logs / name).read_text(encoding="utf-8")))).encode())
    if now != was:
        bad.append(name)
        print(f"NOT AS SEALED  {name}")
leaves = [vc._digest_bytes(r["chain_hash"]) for r in chain["records"]]
print("seal's own root still stands over its hash column:",
      "sha256:" + vc.rfc9162_merkle_root(leaves).hex() == chain["epochs"][0]["merkle_root"])
print("chain verifier:", vc.VerificationChain.load_json(str(logs / "experiment_chain.json")).verify_chain())
print(f"{len(sealed) - len(bad)} of {len(sealed)} sealed files are as sealed")
if bad:
    print("FALSIFIED: the folder is not the record the run sealed")
    raise SystemExit(1)
