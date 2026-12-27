# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'joint_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: de69d9d42511f9dba76feb1a88789e652c05b4037096150e880ef9822653df4a
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""B1(a): a bounded widening of where a name begins a finding, measured before it is offered.

NOW: the head rule of `_parse_findings_core` (bench/runner_core.py) as dispatched.
WIDER: NOW, plus a name that stands after words on its line when (0) the line begins with a
mark of a heading, of bold, of a tag or of a table (`#`, `*`, `<`, `|`, `>`), (1) that line is not itself a
field (`DESCRIPTION: FINDING_ID: ...` is a value), (2) no quotation mark or bracket stands before it
on the line, and (3) the next line is a field of a finding (SEVERITY / FLAW_CLASS). Parts:
 1. 4 realistic replies (/tmp/cc2_replies/r1-r3.txt and a quotation that must stay 1 finding).
 2. Every stored answer (each once, by `registers.answers`): answers whose findings differ.
Prints FALSIFIED if NOW loses a finding of part 1 that WIDER reads."""
import collections, contextlib, io, json, os, pathlib, re, sys, types
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26"), str(ROOT / "bench"), str(ROOT)]
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", "/tmp/cc2_shadow")
from registers import answers  # noqa: E402
OLD_HEADS = '''    heads = [m.start(1) for m in re.finditer(
        rf'(?m)(?:^|[|\\uff5c]>)[^\\w\\n]*(?:\\d+[^\\w\\n]+)?({finding_id_pattern})(.*)', response)
        if _name_given(m.group(2), model_id)]
'''
WIDE_HEADS = OLD_HEADS + '''    heads = sorted({*heads, *(m.start(1) for m in re.finditer(
        rf'(?m)^(?![^\\w\\n]*{_FIELD_HEAD})[#*<|>][^"\\'\\u201c(\\n]*?\\w[^\\w\\n]*({finding_id_pattern})(.*)'
        rf'\\n(?=[^\\w\\n]*(?:SEVERITY|FLAW_CLASS)\\b)', response)
        if _name_given(m.group(2), model_id))})
'''
FIELD = "_FIELD_HEAD = r'(?:SEVERITY|FLAW_CLASS|DESCRIPTION|FIND|FALSIFICATION|CORROBORATION|PROPOSED_FIX|ABSTRACTION\\w*|VERIFIED|TARGET_FILE)\\b[^\\w\\n]*[:=]'\n"
src = (ROOT / "bench/runner_core.py").read_text()
assert src.count(OLD_HEADS) == 1
wide = src.replace(OLD_HEADS, WIDE_HEADS).replace("def _name_given(", FIELD + "\n\ndef _name_given(", 1)

def load(name, text):
    m = types.ModuleType(name); m.__file__ = str(ROOT / "bench/runner_core.py"); sys.modules[name] = m
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        exec(compile(text, m.__file__, "exec"), m.__dict__)
    return m
NOW, WIDER = load("reader_now", src), load("reader_wide", wide)

def ids(m, seat, reply):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return [f.finding_id for f in m.parse_findings(seat, 0, reply)]

QUOTE = ("FINDING_ID: F004\nSEVERITY: 0.5\nDESCRIPTION: C0018 is a malformed entry "
         '("FINDING_ID: F003, sev 0.50" with no description)\nSEVERITY: 0.5\n')
lost = 0
for name in ("r1.txt", "r2.txt", "r3.txt", "QUOTE", "NUMBERED", "THINKING"):
    reply = {"QUOTE": QUOTE, "NUMBERED": "1. FINDING_ID: F004\nSEVERITY: 0.7\nDESCRIPTION: a\n",
             "THINKING": "I am done.<\uff5cend\u2581of\u2581thinking\uff5c>FINDING_ID: F004\nSEVERITY: 0.7\nDESCRIPTION: a\n"}.get(name)
    reply = reply or pathlib.Path("/tmp/cc2_replies", name).read_text()
    a, b = ids(NOW, "CC2", reply), ids(WIDER, "CC2", reply)
    lost += len(set(b) - set(a))
    print(f"  {name:<7} now={a}  wider={b}")
diff, n = collections.Counter(), 0
for f in answers():
    d = json.loads(pathlib.Path(f).read_text(errors="replace"))
    reply, seat = d.get("response") or "", str(d.get("model_label") or "X")
    if not isinstance(reply, str):
        continue
    n += 1
    a, b = ids(NOW, seat, reply), ids(WIDER, seat, reply)
    if a != b:
        diff["answers read differently"] += 1
        print("  DIFFERS:", pathlib.Path(f).parent.name[:40], a[:6], b[:6])
print(f"stored answers: {n}; {dict(diff) or 'none read differently'}")
if lost:
    print(f"FALSIFIED: the present rule loses {lost} finding(s) of realistic replies that a bounded rule reads")
