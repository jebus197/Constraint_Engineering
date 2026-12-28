# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_waiting_files_2026-12-27', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 33aeb68fddbe40d20156f55629825199fa3b2c386dbb391da368b009758e068f
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable, joint round. Calls test FUNCTIONS directly: no pytest run, no collection, no board.
Usage: fable_call_tests.py <tree root> <test file> [name filter ...] [--skip name ...]
Fixtures of the module itself, tmp_path, monkeypatch and capsys-free tests are served; a test that
needs anything else is reported as NOT CALLED.  This seat stands inside a kernel fence, where a 2nd
cannot be applied, so `sandbox-exec` is reported as absent to the code under test."""
import importlib.util, inspect, itertools, os, pathlib, shutil, sys, tempfile
# A worker that multiprocessing starts afresh imports this file again as __mp_main__: nothing below may run there.
if __name__ == "__main__":
    root = pathlib.Path(sys.argv[1]).resolve(); rel = sys.argv[2]
    args = sys.argv[3:]
    skip = set(); want = []
    it = iter(args)
    for a in it:
        if a == "--skip":
            skip.update(it)
        else:
            want.append(a)
    os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="fable_shadow_"))
    os.environ["CDSFL_NO_CY_WATCHDOG"] = "1"
    os.chdir(root); sys.argv = [rel]
    sys.path.insert(0, str(root)); sys.path.insert(0, str(root / "bench")); sys.path.insert(0, str(root / "bench" / "tests"))
    import pytest
    _which = shutil.which
    shutil.which = lambda name, *a, **k: None if name == "sandbox-exec" else _which(name, *a, **k)
    spec = importlib.util.spec_from_file_location(pathlib.Path(rel).stem.replace("-", "_").replace(".", "_"), root / rel)
    mod = importlib.util.module_from_spec(spec); sys.modules[spec.name] = mod; spec.loader.exec_module(mod)

    def plain(fx):
        if hasattr(fx, "_get_wrapped_function"):
            return fx._get_wrapped_function()
        w = getattr(fx, "__wrapped__", None)
        if w is not None:
            return w
        pw = getattr(fx, "__pytest_wrapped__", None)
        return pw.obj if pw is not None else None

    def is_fixture(obj):
        return type(obj).__name__ == "FixtureFunctionDefinition" or hasattr(obj, "__pytest_wrapped__") or hasattr(obj, "_pytestfixturefunction")

    class Need(Exception):
        pass

    def serve(name, mp, owner, stack):
        if name == "monkeypatch":
            return mp
        if name == "tmp_path":
            return pathlib.Path(tempfile.mkdtemp(prefix="fable_tmp_path_"))
        fx = getattr(owner, name, None) if owner is not None else None
        if fx is None or not is_fixture(fx):
            fx = getattr(mod, name, None)
        if fx is None or not is_fixture(fx):
            raise Need(name)
        fn = plain(fx)
        kw = {p: serve(p, mp, owner, stack) for p in inspect.signature(fn).parameters if p != "self"}
        out = fn(owner, **kw) if "self" in inspect.signature(fn).parameters else fn(**kw)
        if inspect.isgenerator(out):
            stack.append(out); return next(out)
        return out

    def cases(fn):
        sets = []
        for m in getattr(fn, "pytestmark", []):
            if m.name == "parametrize":
                names = [n.strip() for n in m.args[0].split(",")] if isinstance(m.args[0], str) else list(m.args[0])
                vals = []
                for v in m.args[1]:
                    v = getattr(v, "values", v)
                    vals.append(dict(zip(names, v if len(names) > 1 else [v[0] if isinstance(v, tuple) and len(names) == 1 and hasattr(v, "__len__") and len(v) == 1 and not isinstance(m.args[1][0], str) and False else v])))
                sets.append(vals)
        if not sets:
            return [{}]
        return [dict(itertools.chain.from_iterable(d.items() for d in combo)) for combo in itertools.product(*sets)]

    results = []
    def call(label, fn, owner=None):
        for given in cases(fn):
            tag = label + (f"[{', '.join(str(v)[:40] for v in given.values())}]" if given else "")
            stack = []
            with pytest.MonkeyPatch.context() as mp:
                try:
                    params = [p for p in inspect.signature(fn).parameters if p != "self"]
                    kw = {p: (given[p] if p in given else serve(p, mp, owner, stack)) for p in params}
                    fn(**kw)
                    results.append((tag, "passed"))
                except Need as e:
                    results.append((tag, f"NOT CALLED: needs fixture {e}"))
                except pytest.skip.Exception as e:
                    results.append((tag, f"skipped: {str(e)[:120]}"))
                except BaseException as e:      # noqa: BLE001
                    results.append((tag, f"FAILED: {type(e).__name__}: {str(e)[:300]}"))
                finally:
                    for g in reversed(stack):
                        try:
                            next(g)
                        except StopIteration:
                            pass
                        except BaseException as e:  # noqa: BLE001
                            results.append((tag + " (teardown)", f"FAILED: {type(e).__name__}: {str(e)[:200]}"))

    def wanted(name):
        return name not in skip and not any(s in name for s in skip) and (not want or any(w in name for w in want))

    for name, obj in list(vars(mod).items()):
        if name.startswith("test_") and inspect.isfunction(obj) and obj.__module__ == mod.__name__ and wanted(name):
            call(name, obj)
        elif name.startswith("Test") and inspect.isclass(obj) and obj.__module__ == mod.__name__:
            for mname, _ in inspect.getmembers(obj, inspect.isfunction):
                if mname.startswith("test_") and wanted(f"{name}::{mname}"):
                    inst = obj()
                    call(f"{name}::{mname}", getattr(inst, mname), owner=inst)
    for n, r in results:
        if r != "passed":
            print(f"{r.split(':')[0][:10]:10} {n}\n           {r}")
    print(f"{pathlib.Path(rel).name}: {sum(r == 'passed' for _, r in results)} passed, "
          f"{sum(r.startswith('FAILED') for _, r in results)} failed, "
          f"{sum(r.startswith('skipped') for _, r in results)} skipped, "
          f"{sum(r.startswith('NOT CALLED') for _, r in results)} not called")
