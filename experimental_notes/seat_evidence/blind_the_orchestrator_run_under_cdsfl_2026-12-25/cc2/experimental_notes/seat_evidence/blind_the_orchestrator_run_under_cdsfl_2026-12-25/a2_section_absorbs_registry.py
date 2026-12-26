# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_orchestrator_run_under_cdsfl_2026-12-25', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: bcebdd9ea65a86cb17ef64c1e84681dc11ade5afb58f73801b38e83382fe55bd
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Over the archive: blocks the new reader gives to a finding by 'last opening line above',
although between that opening line and the label there is a heading naming no id, or a line
that opens with a registry id (C0028). Complete count over the archive, no sample."""
import collections, hashlib, json, pathlib, re, sys
REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import runner_core as rc
rc._log = lambda *a, **k: None
LOGS = REPO / "bench" / "logs"
REG_LINE = re.compile(r"(?m)^[ \t>*_\-]*\**\s*(?:\[)?C\d{4}\b")
HEAD = re.compile(r"(?m)^#{1,6}\s.*$")
seen = set(); c = collections.Counter(); examples = []
for path in sorted(LOGS.rglob("*.json")):
    if {"sandbox_harvest", "seat_evidence"} & set(path.parts) or path.stat().st_size > 5_000_000:
        continue
    try: d = json.loads(path.read_text(encoding="utf-8"))
    except Exception: continue
    if not isinstance(d, dict) or not isinstance(d.get("response"), str): continue
    t = d["response"]
    if "FALSIFIER" not in t.upper(): continue
    k = hashlib.sha256(t.encode()).hexdigest()
    if k in seen: continue
    seen.add(k)
    seat = str(d.get("model_label") or d.get("model_id") or d.get("model") or "X")
    kind = "sim" if seat.endswith("-SIM") else "live"
    t2 = rc._label_before_its_fence(rc._normalise_field_labels(t))
    found = rc.parse_findings(seat, 0, t)
    ids = [rc._strip_redundant_vendor_prefix(f.finding_id, seat).upper() for f in found]
    # re-run the placement, recording for each block the span between its opening line and label
    fences = list(rc._FENCED_RE.finditer(t2))
    code_at = [f.span() for f in fences if f.group(1).strip().lower() in rc._PYTHON_TAGS]
    every = [f.span() for f in fences]
    def counts(m):
        spans = every if m.group(0).startswith("#") else code_at
        return not any(a <= m.start() < b for a, b in spans)
    opens = [m for m in rc._SECTION_OPENS_RE.finditer(t2) if counts(m)]
    labels = [m for m in rc._TEST_LABEL_RE.finditer(t2) if counts(m)]
    for f in fences:
        label = next((m for m in reversed(labels) if m.end() <= f.start()), None)
        tag, code = f.group(1).strip().lower(), f.group(2).strip()
        if label is None or not ("assert" in code.lower() or "FALSIFIED" in code): continue
        gap = t2[label.end():f.start()]
        if "```" in gap or len(gap.strip().splitlines()) > 3: continue
        if tag not in rc._PYTHON_TAGS and (tag or not rc._is_python(code)): continue
        if rc._LABEL_NAMES_RE.match(label.group(1)): continue
        above = [m for m in opens if m.start() <= label.start()]
        if not above: continue
        between = t2[above[-1].end():label.start()]
        # mask fenced regions inside 'between'
        masked = re.sub(r"(?s)```.*?```", "", between)
        reg = REG_LINE.search(masked)
        heads = [h.group(0) for h in HEAD.finditer(masked) if not re.search(rc._ID_TOKEN, h.group(0))]
        c[kind, "placed by place above"] += 1
        if reg: c[kind, "registry-id line between"] += 1
        if heads: c[kind, "id-less heading between"] += 1
        if reg or heads:
            c[kind, "either"] += 1
            if len(examples) < 400:
                examples.append((kind, str(path.relative_to(LOGS)), next(filter(None, above[-1].groups())), (reg.group(0).strip() if reg else ""), heads[-1][:70] if heads else ""))
print(dict(sorted(c.items())))
json.dump(examples, open(pathlib.Path(__file__).with_suffix(".examples.json"), "w"), indent=0)
for e in examples[:25]: print(e)
