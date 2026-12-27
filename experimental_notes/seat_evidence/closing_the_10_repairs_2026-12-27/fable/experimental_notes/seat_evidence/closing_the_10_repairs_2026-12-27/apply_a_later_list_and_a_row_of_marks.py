# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'closing_the_10_repairs_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: feda9e7f0c47bcf579bec7195deec9de3398fb5085efa6970c6796717158fb2d
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat `fable`, closing round 2026-12-27: the 2 changes of question A in bench/runner_core.py, each an exact replacement of a
text that must stand there exactly once. Run once; a 2nd run stops, because the old text is gone."""
import pathlib
REPO = pathlib.Path(__file__).resolve().parents[3]
path = REPO / "bench/runner_core.py"
src = path.read_text(encoding="utf-8")
PAIRS = [(
'''    for rows in _json_groups(_reply) if json_arms else ():
        for row in rows:
            finding = _finding_from_json(row, len(findings) + 1, model_id, round_idx)
            findings += [finding] if finding else []
        if findings:
            return _json_or_labelled(findings, model_id, round_idx, _reply)
''',
'''    #
    # A LATER LIST IS READ TOO (seat `fable`, closing round of 2026-12-27). The 1st list that
    # held a finding ended the reading, so `## Critical` with its list and then `## Other` with
    # its list, or 2 lists under 2 keys of 1 object, lost every finding of the 2nd without a
    # word. From a later list only a row is taken that states a name of its own which is not
    # filed yet, and words: the 1 archived reply with 2 such lists quotes them as test data,
    # `[{"FINDING_ID": "F1", "SEVERITY": 0.9}]`, and a list inside a finding states no names
    # (experimental_notes/seat_evidence/closing_the_10_repairs_2026-12-27/a_json_in_the_archive.py).
    if json_arms:
        for rows in _json_groups(_reply):
            filed = {f.finding_id for f in findings}
            for row in rows:
                finding = _finding_from_json(row, len(findings) + 1, model_id, round_idx)
                if finding and (not filed or (row.get("FINDING_ID") and finding.description.strip()
                                              and finding.finding_id not in filed)):
                    findings.append(finding)
        if findings:
            return _json_or_labelled(findings, model_id, round_idx, _reply)
'''), (
'''    for marks in (r'\\*{2,}', r'^\\s*```\\w*\\s*\\n?', r'^\\s*```\\s*$'):
        reply = re.sub(rf'(?ms)({block})|{marks}', lambda m: m.group(1) or '', reply)
''',
'''    # A block is looked for only where a row of `<` begins (seat `fable`, 2026-12-27): looked
    # for at each `<` of a long row that no `>>>>` closes, a reply of 121,000 characters with 12
    # rows of 80 took 24 seconds to read. What is found is the same; no archived reply has such
    # a row (experimental_notes/seat_evidence/closing_the_10_repairs_2026-12-27/a_replies_2.py).
    for marks in (r'\\*{2,}', r'^\\s*```\\w*\\s*\\n?', r'^\\s*```\\s*$'):
        reply = re.sub(rf'(?ms)((?<!<){block})|{marks}', lambda m: m.group(1) or '', reply)
''')]
for old, new in PAIRS:
    assert src.count(old) == 1, (src.count(old), old[:70])
    src = src.replace(old, new)
path.write_text(src, encoding="utf-8")
print("2 replacements written to", path.relative_to(REPO))
