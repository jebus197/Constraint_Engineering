# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 9ba3c69d11cc8c89de8c529f3066b34de55bc864cf11fce9775ddaa97b8f1f98
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
#!/usr/bin/env python3
"""QUESTION A: how often do the layouts occur in which the reader, as dispatched, can still hand a
test to a finding that is not its owner?  Complete count over every different archived reply under
bench/logs that writes FALSIFIER (the population of scripts/where_each_test_went_2026-12-25.py).
Nothing is executed and nothing is written.

 L1  a label that says in words whose test it is: "FALSIFIER for F001:", "FALSIFIER of F001"
 L2  a test without a name whose nearest opening line above is a HEADING naming finding X, while
     X has a FINDING_ID line or an envelope of its own elsewhere and the nearest such line above
     the test opens ANOTHER finding Y  (a cross-reference read as a section)
 L3  exactly 1 unnamed test below the reply's last finding, with a heading that names no id and
     says "falsifier" between that finding's opening line and the test, while another finding of
     the reply has no test  (the appendix of last round with 1 test instead of 2)
"""
import collections, hashlib, pathlib, re, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench"), str(REPO / "scripts")]
import importlib.util
spec = importlib.util.spec_from_file_location("w", REPO / "scripts/where_each_test_went_2026-12-25.py")
W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
rc = W.reader(); rc._log = lambda *a, **k: None

WORDS = re.compile(r"(?m)^[^a-z\n]*FALSIFIER\b\W{0,8}(?:for|of|to|against)\W{1,4}(" + rc._ID_TOKEN + ")")
HEAD_NO_ID = re.compile(r"(?mi)^#{1,6}[^\n]*falsifier[^\n]*$")
n = collections.Counter(); shown = collections.defaultdict(list); seen = set()
for path in sorted(W.LOGS.rglob("*.json")):
    if {"sandbox_harvest", "seat_evidence"} & set(path.parts) or path.stat().st_size > 5_000_000:
        continue
    got = W.reply_of(path)
    if got is None or "FALSIFIER" not in got[1].upper():
        continue
    key = hashlib.sha256(got[1].encode()).hexdigest()
    if key in seen:
        continue
    seen.add(key)
    seat, text = got
    sim = seat.endswith("-SIM")
    n["replies"] += 1; n["replies, simulated"] += sim
    found = rc.parse_findings(seat, 0, text)
    if not found:
        continue
    n["replies with a finding"] += 1
    ids = [rc._strip_redundant_vendor_prefix(f.finding_id, seat).upper() for f in found]
    resp = rc._label_before_its_fence(rc._normalise_field_labels(text))
    # L1
    hits = [m.group(1) for m in WORDS.finditer(resp)]
    if hits:
        n["L1 replies"] += 1; n["L1 labels"] += len(hits); shown["L1"].append(str(path.relative_to(W.LOGS)))
    # L2 and L3 need the opening lines
    opens = [m for m in rc._SECTION_OPENS_RE.finditer(resp)]
    kind = lambda m: "heading" if m.group(0).startswith("#") else "bold" if m.group(0).startswith("**") else "field"
    who = lambda m: rc._strip_redundant_vendor_prefix(next(filter(None, m.groups())), seat).upper()
    own_field = {who(m) for m in opens if kind(m) == "field"}
    placed = rc._tests_by_place(ids, seat, resp)
    labels = [m for m in rc._TEST_LABEL_RE.finditer(resp)]
    for lab in labels:
        if rc._LABEL_NAMES_RE.match(lab.group(1)):
            continue
        above = [m for m in opens if m.start() <= lab.start()]
        if not above or kind(above[-1]) != "heading":
            continue
        x = who(above[-1])
        fields = [m for m in above if kind(m) == "field"]
        if x in ids and x in own_field and fields and who(fields[-1]) != x and who(fields[-1]) in ids:
            n["L2 labels"] += 1; shown["L2"].append(f"{path.relative_to(W.LOGS)} heading names {x}, field above opens {who(fields[-1])}")
    last = [m for m in opens if who(m) in ids][-1:]
    if last:
        tail = [lab for lab in labels if not rc._LABEL_NAMES_RE.match(lab.group(1)) and lab.start() > last[0].start()
                and not any(m.start() > last[0].start() and m.start() <= lab.start() for m in opens)]
        between = [h for h in HEAD_NO_ID.finditer(resp) if tail and last[0].start() < h.start() < tail[0].start()
                   and not re.search(rc._ID_TOKEN, h.group(0))]
        have = {w for w, _, _ in placed}
        if len(tail) == 1 and between and set(ids) - have:
            n["L3 replies"] += 1; shown["L3"].append(str(path.relative_to(W.LOGS)))
for k, v in n.items():
    print(f"{k:28s} {v}")
for k, v in shown.items():
    print(k, "examples:", *v[:6], sep="\n   ")
