"""For the analysis: every turn of the orchestrator as 1 readable text, with the commands it ran and what each gave back (shortened).
usage: orch_claims.py RUN_FOLDER > turns.md"""
import json, pathlib, sys
F = pathlib.Path(sys.argv[1]) / "orchestrator"
cut = lambda s, n: (s if len(s) <= n else s[:n] + f" ...[{len(s) - n} more]")
for row in (json.loads(x) for x in (F / "decisions.jsonl").read_text().split("\n") if x.strip()):
    n = int(row.get("turn") or 0)
    print(f"\n# TURN {n}, {row.get('at')}, {round((row.get('seconds') or 0) / 60, 1)} min, model {row.get('model')}\n\nWhat had happened: {row.get('happened')}\nWhat its answer means now: {row.get('meaning')}\n")
    print(f"DECISION: {row.get('decision')}\nWHY: {row.get('why')}\nNOTE TO SELF: {row.get('note')}\nFOR THE HIL: {row.get('for_the_hil')}\nFAILURE: {row.get('failure')}\n")
    for s in sorted(F.glob(f"turn_{n:03d}*stream.jsonl")):
        for line in s.read_text(errors="replace").splitlines():
            try: d = json.loads(line)
            except ValueError: continue
            for b in ((d.get("message") or {}).get("content") or []) if isinstance((d.get("message") or {}).get("content"), list) else []:
                if b.get("type") == "tool_use": print("- RAN:", cut(json.dumps(b.get("input"), ensure_ascii=False), 700))
                elif b.get("type") == "tool_result":
                    c = b.get("content"); c = c if isinstance(c, str) else " ".join(x.get("text", "") for x in c or [] if isinstance(x, dict))
                    print("  GAVE:", cut(" / ".join(c.split("\n")), 500))
