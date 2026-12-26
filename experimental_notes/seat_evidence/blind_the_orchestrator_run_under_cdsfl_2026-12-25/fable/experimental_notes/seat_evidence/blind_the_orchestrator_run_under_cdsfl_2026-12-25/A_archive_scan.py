# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 7c14ffb47a5040f047e3706ce0300d2efba928b1d806db7f733937d238c7824c
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""Question A, over the archive: replies in which 2 or more unnamed labelled blocks stand under the
LAST opening line while an earlier finding of the reply has none (the tests stand in an appendix),
and blocks whose owner by place is no finding of the reply. New reader only; nothing is executed."""
import sys, pathlib, json, hashlib, collections, re
REPO = pathlib.Path(__file__).resolve().parents[3]
for p in (str(REPO), str(REPO / "bench")):
    sys.path.insert(0, p)
import runner_core as rc
rc._log = lambda *a, **k: None
LOGS = REPO / "bench" / "logs"
seen, c, suspects, strangers = set(), collections.Counter(), [], collections.Counter()
for path in sorted(LOGS.rglob("*.json")):
    if {"sandbox_harvest", "seat_evidence"} & set(path.parts) or path.stat().st_size > 5_000_000:
        continue
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        continue
    if not isinstance(d, dict) or not isinstance(d.get("response"), str) or "FALSIFIER" not in d["response"].upper():
        continue
    seat, text = str(d.get("model_label") or d.get("model_id") or d.get("model") or "X"), d["response"]
    k = hashlib.sha256(text.encode()).hexdigest()
    if k in seen:
        continue
    seen.add(k)
    kind = "simulated" if seat.endswith("-SIM") else "live"
    text = rc._normalise_field_labels(text)
    found = rc._parse_findings_core(seat, 0, text)
    found = rc._apply_field_envelopes(seat, 0, text, found)
    if not found:
        continue
    ids = [rc._strip_redundant_vendor_prefix(f.finding_id, seat).upper() for f in found]
    placed = rc._tests_by_place(ids, seat, rc._label_before_its_fence(text))
    c[kind, "replies"] += 1
    c[kind, "placed blocks"] += len(placed)
    per = collections.defaultdict(list)
    for who, code, literal in placed:
        per[who].append(code)
        if who not in ids:
            c[kind, "blocks whose owner by place is no finding of the reply"] += 1
            strangers[re.sub(r"\d", "9", who)[:20]] += 1
    for i, me in enumerate(ids):
        if len(set(per.get(me, []))) >= 2:
            c[kind, "findings with 2 or more different placed blocks"] += 1
            earlier_without = [x for x in ids[:i] if not per.get(x)]
            if earlier_without and i == len(ids) - 1:
                c[kind, "of those: the LAST finding, while an earlier finding has none"] += 1
                suspects.append((str(path.relative_to(LOGS)), me, len(set(per[me])), len(earlier_without), len(ids)))
for key, n in sorted(c.items()):
    print(f"{key[0]:9s} {key[1]}: {n}")
print("owners by place that are no finding of the reply, by shape:", strangers.most_common(12))
print("SUSPECTS (reply, last finding, its blocks, earlier findings without a block, findings):")
for s in suspects[:40]:
    print("  ", s)
print(len(suspects), "suspect replies")
