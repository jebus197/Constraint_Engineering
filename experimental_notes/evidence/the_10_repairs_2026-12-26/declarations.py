"""Every stored answer, read by the parser before and after the rule for declarations of convergence was changed (repair 5).

A reviewer that finds nothing more says so in an envelope of its own. Before, such an answer was no finding only when its description began with the word
CONVERGED; now it is none when it names convergence in its first 3 words and brings neither a severity nor a test nor a repair. Printed: each finding that is
made by 1 of the 2 readings only, with its first words. The older reading is the present parser with only this 1 rule as it was at commit 13831b8f, so that
no other repair of the parser shows here. Run from the project folder; nothing is written."""
import contextlib
import io
import json
import pathlib
import sys
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from registers import ROOT  # noqa: E402
from registers import answers as stored  # noqa: E402

sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]


def load(name, text):
    m = types.ModuleType(name)
    m.__file__ = str(ROOT / "bench/runner_core.py")
    sys.modules[name] = m
    exec(compile(text, m.__file__, "exec"), m.__dict__)
    return m


RULE = r"""        if (re.search(r"\bCONVERG", " ".join(changes["description"].split()[:3]), re.I)
                and "SEVERITY" not in fields and not has_falsif
                and not (fields.get("PROPOSED_FIX") or "").strip()):
"""
AS_IT_WAS = r"""        if re.match(r"\W{0,4}CONVERGED\b", changes["description"]):
"""
text = (ROOT / "bench/runner_core.py").read_text()
assert text.count(RULE) == 1
before, now = load("before", text.replace(RULE, AS_IT_WAS)), load("now", text)


def made(m, seat, rnd, reply):
    with contextlib.redirect_stderr(io.StringIO()):
        return {f.finding_id: f for f in m.parse_findings(seat, rnd, reply)}


answers = looked = 0
gone, new = {}, {}
for p in map(pathlib.Path, stored()):
    d = json.loads(p.read_text(errors="replace"))
    reply, seat = d.get("response"), d.get("model_label") or "X"
    answers += 1
    if not isinstance(reply, str) or "CONVERG" not in reply.upper() or "CDSFL_FIELD" not in reply:
        continue            # the changed rule is reached only by an envelope that names convergence
    looked += 1
    a, b = made(before, seat, 0, reply), made(now, seat, 0, reply)
    for ids, x, into in ((a.keys() - b.keys(), a, gone), (b.keys() - a.keys(), b, new)):
        for i in ids:
            into[p.parent.name, p.name, i] = " ".join(x[i].description.split())[:110]
print(f"{answers} stored answers, {looked} with an envelope and the word; no longer a finding: {len(gone)}, newly a finding: {len(new)}")
for title, rows in (("no longer", gone), ("newly", new)):
    for (run, file, i), words in sorted(rows.items()):
        print(f"  {title}: {run} {file} {i}: {words}")
