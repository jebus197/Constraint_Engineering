"""Where the reader of answers saw the beginning of a finding that is none (repairs 5 and 6, found on 26 December 2026 while a stored answer was read again).

A finding on labelled lines begins with a line `FINDING_ID: F001`. The reader took that label for a beginning wherever it stood: in a sentence that
quotes an earlier entry of the register, and in code (`finding_id: str`, `finding_id=fid,`). The quotation was filed as a new finding, and the finding
in whose repair the code stood was cut off there.
1. Every stored answer is read by the present parser, and by the same parser with the old rule put back: which findings are gone, which repairs are longer.
2. Which entries of the archived registers hold the words of a finding that is gone.
Run from the project folder; 4 processes, about 1 minute. Nothing is written into the project."""
import collections
import contextlib
import io
import json
import multiprocessing
import os
import pathlib
import re
import sys
import tempfile
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from registers import ROOT, answers, registers  # noqa: E402

sys.path[:0] = [str(ROOT / "bench"), str(ROOT)]
sys.dont_write_bytecode = True
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.gettempdir())
BACK = [
    (r"""    heads = [h.start() for h in numbered.finditer(response)]     # each ends the finding above
    for place, name, begins in _names_in(response, model_id):
        if begins:
            heads.append(place)
        elif re.search(r"F\d{2,4}", name):
            _log(f"  no new finding [{model_id}]: {name} is named inside a line")
    heads.sort()
    blocks = [response[a:b] for a, b in zip([0, *heads], [*heads, len(response)])]
""", r"""    blocks = re.split(rf'(?={_FINDING_ID})', response)
"""),
    ('"verified", "fid", "raw_fid", "str",', '"verified", "fid", "raw_fid",'),
]


def load(name, text):
    m = types.ModuleType(name)
    m.__file__ = str(ROOT / "bench/runner_core.py")
    sys.modules[name] = m
    exec(compile(text, m.__file__, "exec"), m.__dict__)
    return m


NOW_TEXT = (ROOT / "bench/runner_core.py").read_text()
was = NOW_TEXT
for new, old in BACK:
    assert was.count(new) == 1, new
    was = was.replace(new, old)
BEFORE, NOW = load("reader_before", was), load("reader_now", NOW_TEXT)


def compared(path):
    """1 answer: (run, round, findings before, [gone: name and words], [repair: length before, now], [new names])."""
    d = json.loads(pathlib.Path(path).read_text(errors="replace"))
    reply, seat = d.get("response") or "", d.get("model_label") or "X"
    if not isinstance(reply, str):
        return None
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        b, n = ([(f.finding_id, f.description, f.proposed_fix or "") for f in m.parse_findings(seat, 0, reply)] for m in (BEFORE, NOW))
    gone, new = list((collections.Counter(b) - collections.Counter(n)).elements()), list((collections.Counter(n) - collections.Counter(b)).elements())
    repairs, lost = [], []
    for name, words, repair in gone:
        k = next((x for x in new if x[0] == name), None)
        if k:
            new.remove(k)
            repairs.append((len(repair), len(k[2])))
        else:
            lost.append((name, words))
    p = pathlib.Path(path)
    rnd = re.match(r"r(\d+)_", p.name)
    return p.parent.name, int(rnd[1]) if rnd else -1, len(b), lost, repairs, new


if __name__ == "__main__":
    with multiprocessing.Pool(4) as pool:
        rows = [r for r in pool.imap_unordered(compared, answers(), chunksize=32) if r]
    lost = [(run, rnd, *f) for run, rnd, _, gone, _, _ in rows for f in gone]
    repairs = [p for r in rows for p in r[4]]
    print(f"{len(rows)} stored answers, {sum(r[2] for r in rows)} findings by the old rule")
    print(f"gone: {len(lost)}, of which {sum(bool(re.match(r'(?i)finding_id', w)) for *_, w in lost)} hold nothing in front of the label; new: {sum(len(r[5]) for r in rows)}")
    print(f"repairs longer now: {sum(b > a for a, b in repairs)}, of which {sum(a == 0 < b for a, b in repairs)} had been lost whole; shorter: {sum(b < a for a, b in repairs)}")
    def key(words):
        return re.sub(r"\W+", "", words)[:60]
    said = collections.defaultdict(set)
    for run, _, _, words in lost:
        if len(key(words)) > 20:                                   # a bare name says nothing about where it came from
            said[run].add(key(words))
    held = [(f.parent.name, len(entries), [e.get("status") for e in entries.values() if key(e.get("description") or "") in said.get(f.parent.name, ())])
            for f, _, entries in registers()]
    print(f"entries of the archived registers that hold the words of such a finding: {sum(len(h[2]) for h in held)} in {sum(bool(h[2]) for h in held)} runs")
    for run, n, states in held:
        if states:
            print(f"  {run[:50]:50s} {len(states):3d} of {n:3d}", dict(collections.Counter(states).most_common()))
