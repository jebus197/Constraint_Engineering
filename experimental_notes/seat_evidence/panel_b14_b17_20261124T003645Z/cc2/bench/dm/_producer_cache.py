# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'panel_b14_b17_20261124T003645Z', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 1b91a078323567b75ec9518f0e90a5e57c83c5bbcf116a7094515ac47ea05463
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""A producer-execution cache keyed on the producer's bytes AND its INPUT SET.

WRITTEN 2026-11-24 by the free panel, answering entry B218 / brief Q4.

WHY NOT THE PROPOSED SHAPE. Q4 proposes keying a producer's cached execution on
``sha256`` of the producer's own bytes alone. Measured on this tree, that key is
UNSOUND for 69 of 159 dated producers, 0.433962 -- 58 walk or glob the tree and
20 invoke ``git``, so their output is a function of state their own bytes do not
capture. The clearest case is also the cache's single biggest prize: the board's
SLOWEST row, 97.83 s in ``board_durations_20261124T002834Z.log``, executes
``a_rule_excluded_from_blocking_still_blocks_2026-11-08.py``, which globs
``bench/tests``. Add a test and that producer's correct output changes while its
bytes do not, so a bytes-only cache serves the previous answer. The regime where
the cache pays -- repeated commit attempts, where attempt N+1 exists BECAUSE the
tree changed -- is exactly the regime where a bytes-only key is wrong.

THE KEY IS THEREFORE THE CLOSURE, NOT THE SCRIPT. A cache entry is valid when
the producer's bytes are unchanged AND every input it actually read is unchanged.
The input set is not declared by hand -- a hand-declared input list is a 2nd
definition of 1 truth with no comparator, which is the failure shape this
project has recorded repeatedly. It is OBSERVED, by running the producer under a
``sys.addaudithook`` that records what it opens and which directories it lists.

A DIRECTORY LISTING IS AN INPUT. ``open`` alone is not sufficient: a producer
that globs a directory reads the SET OF NAMES in it without opening the
directory. So ``os.listdir``/``os.scandir``/``glob.glob`` are recorded too, and
the digest of a listed directory is the digest of its sorted entry names.

AN OPAQUE SUBPROCESS MAKES A PRODUCER UNCACHEABLE, and that is a fail-safe and
not a limitation concealed. If a producer shells out -- ``git log``, say -- this
module cannot bound what the child read, so the closure is incomplete and the
entry is REFUSED rather than stored. 20 of 159 producers are in this class.
Refusing to cache costs the producer's runtime; caching it wrongly costs a false
green board. The asymmetry decides it.

NOTHING IS REMOVED. ``store``/``lookup`` are additive: a miss, a refusal, or an
absent cache all fall through to a normal execution, so a caller that cannot use
this module behaves exactly as it did before.
"""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import subprocess
import sys

#: Sentinel stored in place of a key when the input closure is incomplete.
UNCACHEABLE = "UNCACHEABLE"


def _sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _digest_path(p: pathlib.Path) -> str:
    """A file's content digest, or a directory's sorted-entry-name digest.

    A MISSING PATH IS ITS OWN STATE, not an error: a producer whose behaviour
    depends on a file being absent must invalidate when that file appears, so
    absence is digested rather than skipped.
    """
    try:
        if p.is_dir():
            return "d:" + _sha_bytes("\n".join(sorted(os.listdir(p))).encode())
        if p.is_file():
            return "f:" + _sha_bytes(p.read_bytes())
    except OSError:
        return "e:unreadable"
    return "x:absent"


def tracer_bootstrap() -> str:
    """Python source that installs the audit hook, then runs the real target.

    The hook is installed BEFORE the target is imported, because an input read
    at import time is still an input. ``sys.addaudithook`` cannot be removed
    once installed, which is what makes this record non-bypassable by the
    target.
    """
    return r'''
import json, os, sys, runpy
_rec = {"opens": set(), "lists": set(), "opaque": []}
_out = os.environ["CDSFL_PRODUCER_TRACE"]
_root = os.environ["CDSFL_PRODUCER_ROOT"]
_LIST = ("os.listdir", "os.scandir", "glob.glob", "pathlib.Path.glob")
_OPAQUE = ("subprocess.Popen", "os.exec", "os.posix_spawn", "os.system")
def _hook(event, args):
    try:
        if event == "open":
            path, _mode, flags = args[0], args[1], args[2]
            if isinstance(path, (str, bytes, os.PathLike)):
                # Record READS only. A write is an output, not an input.
                if flags is None or not (flags & (os.O_WRONLY | os.O_RDWR | os.O_APPEND)):
                    _rec["opens"].add(os.fspath(path))
        elif event in _LIST:
            if args and isinstance(args[0], (str, bytes, os.PathLike)):
                _rec["lists"].add(os.fspath(args[0]))
        elif event in _OPAQUE:
            _rec["opaque"].append(event)
    except Exception:
        # A hook that raises would alter the target's behaviour. Never do that.
        pass
sys.addaudithook(_hook)
_target = sys.argv[1]
del sys.argv[1]
_code = 0
try:
    runpy.run_path(_target, run_name="__main__")
except SystemExit as e:
    _code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
except BaseException:
    _code = 1
    raise
finally:
    # The trace is written even when the target fails, because a FAILING run
    # must not be cached and the caller needs to know why.
    def _rel(s):
        try:
            return os.path.relpath(os.path.realpath(s), _root)
        except Exception:
            return s
    try:
        with open(_out, "w") as fh:
            json.dump({"opens": sorted(_rel(s) for s in _rec["opens"]),
                       "lists": sorted(_rel(s) for s in _rec["lists"]),
                       "opaque": sorted(set(_rec["opaque"])),
                       "exit": _code}, fh)
    except Exception:
        pass
raise SystemExit(_code)
'''


def trace_run(producer, root, argv=(), trace_path=None, timeout: float = 600.0) -> dict:
    """Execute a producer once, recording its input closure.

    Paths OUTSIDE the repository root are kept in the record but excluded from
    the key by :func:`closure_key`, because a read of ``/usr/lib`` is not
    repository state and including it would invalidate every entry on an
    interpreter upgrade.
    """
    producer = pathlib.Path(producer)
    root = pathlib.Path(root)
    trace_path = pathlib.Path(trace_path or (root / ".cdsfl_tmp" / f"_trace_{producer.stem}.json"))
    trace_path.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env["CDSFL_PRODUCER_TRACE"] = str(trace_path)
    env["CDSFL_PRODUCER_ROOT"] = str(root.resolve())
    cp = subprocess.run(
        [sys.executable, "-c", tracer_bootstrap(), str(producer), *map(str, argv)],
        cwd=str(root), env=env, capture_output=True, text=True, timeout=timeout)
    try:
        trace = json.loads(trace_path.read_text())
    except (OSError, json.JSONDecodeError):
        trace = {"opens": [], "lists": [], "opaque": ["trace-unavailable"]}
    trace["stdout"], trace["stderr"], trace["exit"] = cp.stdout, cp.stderr, cp.returncode
    return trace


def closure_key(producer, root, trace: dict) -> str:
    """The cache key: producer bytes + a digest of every repository input read.

    Returns :data:`UNCACHEABLE` when the closure is incomplete. The producer's
    OWN path and anything under ``.cdsfl_tmp`` are excluded from the input set:
    the former is already in the key via its bytes, and the latter is this
    mechanism's own scratch space, so including it would make every entry
    self-invalidating.
    """
    producer, root = pathlib.Path(producer), pathlib.Path(root).resolve()
    if trace.get("opaque"):
        return UNCACHEABLE
    parts = ["p:" + _sha_bytes(producer.read_bytes())]
    seen = set()
    for kind, field in (("o", "opens"), ("l", "lists")):
        for rel in sorted(trace.get(field) or []):
            if rel.startswith("..") or os.path.isabs(rel) or rel.startswith(".cdsfl_tmp"):
                continue
            try:
                if (root / rel).resolve() == producer.resolve():
                    continue
            except OSError:
                pass
            tag = f"{kind}:{rel}"
            if tag not in seen:
                seen.add(tag)
                parts.append(f"{tag}={_digest_path(root / rel)}")
    return _sha_bytes("\n".join(parts).encode())


def _cache_file(root) -> pathlib.Path:
    return pathlib.Path(root) / ".cdsfl_tmp" / "producer_cache_2026-11-24.json"


def _load(root) -> dict:
    try:
        return json.loads(_cache_file(root).read_text())
    except (OSError, json.JSONDecodeError):
        return {}


def lookup(root, producer):
    """A valid entry for this producer, or None.

    Validity is RE-DERIVED, never trusted: the stored input set is re-digested
    against the CURRENT tree, so an entry whose inputs moved does not match.
    """
    producer = pathlib.Path(producer)
    entry = _load(root).get(producer.name)
    if not entry or entry.get("key") == UNCACHEABLE:
        return None
    live = closure_key(producer, root, {"opens": entry.get("opens", []),
                                        "lists": entry.get("lists", []), "opaque": []})
    return entry if live == entry.get("key") else None


def store(root, producer, trace: dict) -> str:
    """Record a GREEN execution. A non-zero exit is never stored.

    Returns the key stored, or :data:`UNCACHEABLE` when the closure was
    incomplete -- in which case nothing is written and the caller re-runs next
    time, which is correct behaviour and not a failure.
    """
    producer = pathlib.Path(producer)
    if trace.get("exit") != 0:
        return UNCACHEABLE
    key = closure_key(producer, root, trace)
    if key == UNCACHEABLE:
        return UNCACHEABLE
    data = _load(root)
    data[producer.name] = {"key": key, "opens": trace.get("opens", []),
                           "lists": trace.get("lists", []), "exit": 0}
    f = _cache_file(root)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(data, indent=1, sort_keys=True))
    return key


def bytes_only_key(producer) -> str:
    """The key Q4 PROPOSED, kept so its unsoundness can be demonstrated.

    Not used by :func:`lookup` or :func:`store`. It exists so the guard can run
    both keys over the same mutation and show that this one fails to invalidate.
    """
    return _sha_bytes(pathlib.Path(producer).read_bytes())
