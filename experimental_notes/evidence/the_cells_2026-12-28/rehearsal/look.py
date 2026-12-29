"""What a rehearsal has shown. usage: look.py OUT"""
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

OUT = Path(sys.argv[1]).resolve()
STATE, LOGS = OUT / "person" / ".local" / "state", OUT / "project" / "bench" / "logs"


def lines(p):
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


asked = lines(STATE / "service.jsonl")
print("REQUESTS AT THE SERVICE:", Counter((a["seat"], a["kind"]) for a in asked).most_common())
print("  level and room by seat:", sorted({(a["seat"], a["level"], a["room"], a["tools"], a["stream"]) for a in asked if a["kind"] == "review"}, key=str))
print("  what went wrong on purpose:", Counter((a["leg"], a["seat"], a["round"], a["how"]) for a in asked if a["how"] not in ("stop", "wants a tool")))
free = lines(STATE / "claude_calls.jsonl")
print("CLAUDE PROGRAM:", Counter((a["seat"], a["kind"], a["effort"], a["format"]) for a in free).most_common(20))
print("  keys it saw:", {k for a in free for k in a["keys"]} or "none", "| names of the record it saw:", {k for a in free for k in a["cdsfl"]} or "none")
print("  its folders in a review:", Counter(re.sub(r".*/(home|tmp|project)", r"\1", a["cwd"]) for a in free if a["kind"] == "review").most_common(4))
print("ADDRESSES REFUSED:", Counter((STATE / "refused_addresses").read_text().splitlines()).most_common(6) if (STATE / "refused_addresses").exists() else "none asked for")
print("UNKNOWN QUESTIONS:", len(list((STATE / "questions").glob("UNKNOWN*"))))
for run in sorted(p for p in LOGS.iterdir() if p.is_dir() and re.match(r"exp5[013]_.*_2026122[89]T|exp5[013]_.*_2027", p.name)):
    print("\n====", run.name)
    end = json.loads((run / "completion_signal.json").read_text()) if (run / "completion_signal.json").exists() else {}
    print("  end:", end.get("status"), "|", str(end.get("reason"))[:150], "| round", end.get("round", end.get("rounds")))
    report = next(iter(run.glob("*_report.json")), None)
    r = json.loads(report.read_text()) if report and report.stat().st_size else {}
    print("  report keys:", len(r), "| rounds:", len(r.get("rounds") or []), "| failed seats:", r.get("persistent_empty_flags"))
    print("  converged at", r.get("converged_at"), "|", str(r.get("convergence_reason"))[:160], "| severities worked out:", r.get("severities_worked_out"))
    for cid, e in ((r.get("registry") or {}).get("entries") or {}).items():
        print("   ", cid, e.get("source_model"), e.get("status"), e.get("severity"), (e.get("severity_worked_out") or {}).get("state"),
              e.get("falsifier_verdict"), "verified" if e.get("verified") else "", (e.get("description") or "")[:70].replace("\n", " "))
    calls = lines(run / "calls" / "calls.jsonl")
    print("  record of calls:", Counter(c["what"] for c in calls))
    # A sign of life names no leg: it belongs to the one whose record was being written.
    begun, over = (datetime.fromisoformat(calls[i]["utc"]).timestamp() for i in (0, -1))
    named = round(sum(a.get("cost", 0) for a in asked if a["leg"] == {"3": "53", "0": "50", "1": "51"}[run.name[4]]
                      or a["leg"] == "?" and begun - 1 <= a["at"] <= over + 1), 6)
    kept = round(sum((c.get("usage") or {}).get("cost") or 0 for c in calls), 6)
    print("  price named by the service (this leg and its signs of life):", named, "| in the record:", kept)
    opened = {c["call"] for c in calls if c["what"] == "asked"} - {c["call"] for c in calls if c["what"] in ("answered", "failed")}
    print("  questions without an end:", len(opened))
    told = (run / "console.log").read_text(encoding="utf-8", errors="replace").splitlines() if (run / "console.log").exists() else []
    print("  what the log says of answers without a finding:")
    for line, times in Counter(m.strip()[:190] for x in told for m in re.split(r"\[\d\d:\d\d:\d\d\] ", x)
                               if re.search("files nothing|no new finding|NOT CALCULATED|near-empty|DEGRADED: [45] of", m)).items():
        print(f"      {times} times: {line}")
    twice = list((STATE / "questions").glob(f"calculation_*_{ {'3': '53', '0': '50', '1': '51'}[run.name[4]] }_*.txt"))
    print("  questions of the specialist:", len(twice), "| of them a 2nd look:", sum("NEEDS A 2ND LOOK" in q.read_text(encoding="utf-8") for q in twice))
    secret = subprocess.run(["grep", "-rl", "REHEARSAL", str(run)], capture_output=True, text=True).stdout.split()
    print("  files that hold the key:", [Path(s).name for s in secret][:5] or "none")
print("\nSTATUS FILE:\n" + (OUT / "logs" / "arc_sequencer_status.txt").read_text()[-3500:])
