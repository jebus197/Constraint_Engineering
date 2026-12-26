"""Is `experiment_count is loaded without a type check` (C0022, C0025 of the run) the same fault as K10 of the sealed list (provenance_complete trusts an unchecked count)?

2 faults are the same when 1 repair cures both. Run on private copies of the reviewed file; usage: new_fault.py REVIEWED_FILE"""
import importlib.util, json, pathlib, sys, tempfile
SRC = pathlib.Path(sys.argv[1]).read_text(); W = pathlib.Path(tempfile.mkdtemp(prefix="cdsfl_new_fault_"))
def load_module(text, name):
    p = W / f"{name}.py"; p.write_text(text); s = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(s); sys.modules[name] = m; s.loader.exec_module(m); return m
def case(m, count, ids, confirmed=50.0):
    """A memory file with this count; what load, the completeness property and the next experiment make of it."""
    f = W / f"{m.__name__}.json"; good = m.ImmuneMemory(decay_rate=0.0); good.record_experiment("exp47", {1: (10, 2)}); good.save(f); d = json.loads(f.read_text())
    d["experiment_count"] = count; d["experiment_ids"] = ids
    if count == "ABSENT": d.pop("experiment_count")
    f.write_text(json.dumps(d))
    try: mem = m.ImmuneMemory.load(f)
    except Exception as e: return f"refused at load ({type(e).__name__})"
    out = [f"complete={mem.provenance_complete}"]; before = mem._records[1].confirmed
    try: mem.record_experiment("exp48", {1: (10, 2)}); out.append("next experiment taken")
    except Exception as e: out.append(f"next experiment stops with {type(e).__name__} after confirmed had gone from {before:g} to {mem._records[1].confirmed:g}")
    return ", ".join(out)
line = next(l for l in SRC.splitlines() if "experiment_count" in l and ".get(" in l); print("the line in load:", line.strip())
var = line.split("=")[0].strip(); ind = line[: len(line) - len(line.lstrip())]
typed = SRC.replace(line, line + f"\n{ind}if type({var}) is not int:\n{ind}    raise ValueError('experiment_count is no whole number')")
prop = SRC[SRC.index("def provenance_complete"):]; ret = next(l for l in prop.splitlines() if l.strip().startswith("return")); print("the line of the property:", ret.strip())
guarded = SRC.replace(ret, ret.replace("return ", "return (bool(self._experiment_ids) or not any(r.confirmed or r.false_positives for r in self._records.values())) and ") if "self._records" in SRC else ret)
for name, text in (("reviewed", SRC), ("with_type_check", typed), ("with_repair_of_K10", guarded)):
    try: m = load_module(text, name)
    except Exception as e: print(name, "cannot be loaded:", type(e).__name__, e); continue
    print(f"{name:20} K10 (count 0, no names): {case(m, 0, [])} | new (count '1' as text): {case(m, '1', ['exp47'])}")
