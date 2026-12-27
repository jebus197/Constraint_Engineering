"""Did B20, the orchestrator run, converge? George's question of 27 December 2026, 15:23 GMT, answered from the sealed run.

    python3 -B did_it_converge.py            from any folder; it finds the project above itself

1. What the sealed record says, how many other archived runs ended in the same way, and the earliest end that the 2
   stop rules allow.
2. Which real faults stand in the reviewers' answers without having been filed as findings. did_it_converge.json names
   each with the reviewers' own words, and each is looked up again in the sealed answer. It is counted in the round
   that names it first, and not at all when a repair filed in the same run cures it: every repair that the run stored
   is tried here on a copy of the reviewed file.
3. Where the run would have ended with them, asked of the program's own stop rules and of 5 lines written for this.

What the 4 readers of 27 December wrote, 2 of them blind to each other and 1 set to refute the rest, stands whole in
readers_did_it_converge.json.
"""
import dataclasses
import importlib.util
import itertools
import json
import logging
import os
import pathlib
import re
import sys
import tempfile
import types

HERE = pathlib.Path(__file__).resolve().parent
NAME = "orchestrator_sim_20261225T234012Z"
ROOT = next(p for p in HERE.parents if (p / "bench/logs" / NAME).is_dir())
RUN = ROOT / "bench/logs" / NAME
OWN = pathlib.Path(tempfile.mkdtemp())
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", str(OWN))                    # not into the tracked log
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import bench.reference_runner_v3 as R  # noqa: E402

R._log = lambda *a, **k: None
logging.disable(logging.CRITICAL)
report = json.loads((RUN / "b20_memory_report.json").read_text())
cfg = types.SimpleNamespace(**{f.name: report["_declared_config"].get(
    f.name, None if f.default is dataclasses.MISSING else f.default) for f in dataclasses.fields(R.RunnerConfig)})


class NothingOpen:
    """A register with nothing open, disputed or unproven, as the run's own log gives it for its last 3 rounds."""
    entries = dict.fromkeys(range(50), {})
    def open_crit_high_count(self): return 0                               # noqa: E704
    def contested_count(self, *a, **k): return 0                           # noqa: E704
    def undemonstrated_subcritical_ids(self): return []                    # noqa: E704
    def unverified_critical_count(self): return 0                          # noqa: E704


def end(new):
    """The round, counted from 1, after which both stop rules of the program agree; None if they never do."""
    hist, opened, critical = [], [], [2] + [0] * (len(new) - 1)
    for r in range(len(new)):
        state, why = R._check_state_convergence(r, NothingOpen(), new[r], R._estimate_gamma(new[:r + 1]), hist, cfg, opened)
        R._settled_novelty_series = lambda reg, i: (new[:i + 1], critical[:i + 1])
        gamma, whyg, _ = R._check_hardened_convergence(r, NothingOpen(), cfg, None)
        if R.both_gates_agree(state, why, gamma, whyg)[0]:
            return r + 1


def by_hand(new):
    row = 0
    for r, n in enumerate(new):
        row = row + 1 if r >= 3 and n <= 2 else 0
        if row == 3:
            return r + 1


# The reviewed file, as it is and with 1 repair of the run in it; and what each fault does there.
SOURCE = (ROOT / "bench/dm/_memory.py").read_text()
ENTRIES = report["registry"]["entries"]


def blocks(entry):
    """The repair that the run stored for an entry, as pairs of old and new text; empty when it stored none."""
    return re.findall(r"<<<< SEARCH [^\n]*\n(.*?)\n====[^\n]*\n(.*?)\n?>>>>", entry.get("proposed_fix") or "", re.S)


def memory(repair=None):
    text = SOURCE
    for old, new in blocks(ENTRIES[repair]) if repair else []:
        if text.count(old) != 1:                                           # some were stored without their indent
            old, new = old.strip(), new.strip()
        assert text.count(old) == 1, repair
        text = text.replace(old, new)
    f = OWN / f"memory_{repair}.py"
    f.write_text(text)
    spec = importlib.util.spec_from_file_location(f.stem, f)
    sys.modules[f.stem] = m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


GOOD = {"version": 1, "experiment_count": 1, "decay_rate": 0.1, "drift_threshold": 2.0, "source_hash": "old",
        "experiment_ids": ["e1"], "records": {}}
CASES = {"K39": ({**GOOD, "decay_rate": 5.0, "drift_threshold": 99.0}, "new"), "K41": ({**GOOD, "source_hash": 123}, "new"),
         "K42": ([1, 2], None), "K43": (b'\xff\xfe{"x":1}', None), "NO_OBJECT": ({**GOOD, "records": []}, None)}


def wrong(m, key):
    """True while the fault is there: load neither starts fresh nor refuses the file, the 2 ways its text promises."""
    data, expected = CASES[key]
    f = OWN / "a.json"
    f.write_bytes(data if isinstance(data, bytes) else json.dumps(data).encode())
    try:
        x = m.ImmuneMemory.load(str(f), expected_hash=expected)
    except m.MemoryIntegrityError:
        return False
    except Exception:
        return True
    return (x.decay_rate, x.drift_threshold) != (0.1, 2.0)


print("1. THE SEALED RECORD")
d = json.loads((RUN / "completion_signal.json").read_text())
print(f"   status {d['status']} after {d['total_rounds']} rounds of {cfg.max_rounds} allowed | {d['reason'][:16]}")
records = {p.read_bytes() for p in (ROOT / "bench/logs").rglob("completion_signal*.json")}      # some stand there twice
agreed = sum("BOTH GATES AGREE" in str(json.loads(b).get("reason")) for b in records)
print(f"   separate completion records in the archive {len(records)} | both rules agreed in {agreed}")
print(f"   the earliest end these rules allow, when nothing new comes after the 1st round: after round {end([9] + [0] * 11)}")

print("2. REAL FAULTS THAT STAND IN THE ANSWERS AND WERE NOT FILED")
data = json.loads((HERE / "did_it_converge.json").read_text())
answer = {p.name.rsplit("_", 1)[0]: json.loads(p.read_text())["response"] for p in RUN.glob("r[0-5]_*.json")}
plain, repaired = memory(), {c: memory(c) for c, e in ENTRIES.items() if blocks(e)}
named = {}
for f in data["real"]:
    for who, quote in f["words"] + f.get("seen_before", []):
        assert quote in answer[who], (f["key"], who, quote)
    cures = [c for c, m in repaired.items() if f["key"] in CASES and wrong(plain, f["key"]) and not wrong(m, f["key"])]
    rounds = sorted({int(w[1]) + 1 for w, _ in f["words"]})
    if f["words"] and not cures:
        named[f["key"]] = rounds[0]
    print(f"   {f['key']:9s} {f['title'][:62]:62s} " + (f"named in round {', '.join(map(str, rounds))}" if rounds else "named in no answer")
          + (f" | cured by the repairs filed for {' and '.join(cures)}" if cures else ""))
assert all(wrong(plain, k) for k in CASES), "a fault no longer shows on the reviewed file"
print(f"   tried with the {len(repaired)} stored repairs; {len(ENTRIES) - len(repaired)} of the {len(ENTRIES)} entries store none")

print("3. WHERE THE RUN ENDS")
filed = [9, 5, 3, 1, 0, 1]                                                 # new faults per round as filed: figures.py, by the tests
clear = [n + sum(r == i for r in named.values()) for i, n in enumerate(filed, 1)]
doubtful = [n + sum(f["first_round"] == i for f in data["debatable"]) for i, n in enumerate(clear, 1)]
seen = list(clear)                                                         # K39 where it was seen and taken for sound
seen[3], seen[5] = seen[3] + 1, seen[5] - 1
for text, new in (("as filed", filed), ("with every real fault that an answer names", clear),
                  ("the same, K39 already in round 4", seen), ("with the debatable points as well", doubtful)):
    e = end(new)
    more = next((q for q in range(1, 9) if end(new + [0] * q)), None)
    print(f"   {text:43s} {new} " + (f"ends after round {e}" if e else f"goes on, at least to round {len(new) + more}"))
every = [filed[:3] + list(x) for x in itertools.product(range(4), repeat=3)] + [clear, seen, doubtful]
assert all(end(s) == by_hand(s) for s in every)
print(f"   the 5 lines of this check agree with the program on all {len(every)} series tried")
