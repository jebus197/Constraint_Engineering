# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_late_repairs_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 82e2c8074443f0545df37d4d264d38b29174b2f56f2233d9f4f70cfb42134f91
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question B(a): which value still stops the seal, through the REAL function and the REAL chain.

usage: python3 -B qb_which_value_still_stops_the_seal.py <REPO>

For each value: a record {"field": value, "other": 1} is converted by the real
`reference_runner_v3._floats_to_strings`, appended to a real `VerificationChain` as the runner
appends the report, sealed, saved, loaded and verified. Beside it the function as it stood
before 2026-12-24 (typed here from the diff, 6 lines) and what `_write_report_json`'s own
`json.dumps(..., default=str)` would write to the report file.

Printed per value: old seal, new seal, and whether the sealed text equals what the report
file would hold once its floats are made text (SAME) or not (OTHER).
"""
import collections
import dataclasses
import datetime
import decimal
import enum
import fractions
import json
import pathlib
import sys
import tempfile

REPO = pathlib.Path(sys.argv[1]).resolve()
sys.path[:0] = [str(REPO), str(REPO / "bench")]
import reference_runner_v3 as R                                    # noqa: E402
from bench.verification_chain import VerificationChain             # noqa: E402


def old(obj):
    if isinstance(obj, float):
        return f"{obj:.6g}"
    if isinstance(obj, dict):
        return {k: old(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [old(v) for v in obj]
    return obj


def seal(convert, record):
    try:
        payload = convert(record)
        chain = VerificationChain()
        chain.append_record(artifact_type="experiment_report", payload=payload,
                            recorded_by="probe", metadata={"experiment": "probe"})
        chain.seal_epoch()
        with tempfile.TemporaryDirectory() as tmp:
            chain.save_json(f"{tmp}/c.json")
            ok, said = VerificationChain.load_json(f"{tmp}/c.json").verify_chain()
        return ("SEALED" if ok else f"SEALED BUT NOT VERIFIED: {said}"[:90]), payload
    except BaseException as exc:                                   # noqa: BLE001
        return f"REFUSED {type(exc).__name__}: {exc}"[:90], None


def as_the_file_holds_it(record):
    """What json.loads gives back from the report file, with floats made text."""
    def text(x):
        if isinstance(x, float):
            return f"{x:.6g}"
        if isinstance(x, dict):
            return {k: text(v) for k, v in x.items()}
        if isinstance(x, list):
            return [text(v) for v in x]
        return x
    return text(json.loads(json.dumps(record, indent=2, ensure_ascii=False, default=str)))


@dataclasses.dataclass
class Pair:
    ok: bool
    score: float


class Colour(enum.Enum):
    RED = 1


class Bad:
    def __str__(self):
        raise RuntimeError("no words")


loop = {}
loop["me"] = loop
deep = cur = []
for _ in range(3000):
    cur.append([])
    cur = cur[0]

VALUES = [
    ("the pair of a scored repair (True, 0.0)", (True, 0.0)),
    ("a pair inside a list inside a pair", ([(1.5, (2.5,))], 3.5)),
    ("NaN", float("nan")), ("inf", float("inf")), ("-inf", float("-inf")),
    ("-0.0 and 0.0", [-0.0, 0.0]),
    ("0.1234567 and 0.1234568 (7 digits)", [0.1234567, 0.1234568]),
    ("keys that are int", {1: "a", 2: "b"}),
    ("keys 1 and '1' together", {1: "a", "1": "b"}),
    ("keys of int and str", {0: "a", "x": "b"}),
    ("a key that is a pair", {(0, 1): "a"}),
    ("a key that is a float", {0.5: "a"}),
    ("a key that is None", {None: "a"}),
    ("a key that is a Path", {pathlib.Path("a/b"): 1}),
    ("a key that is an Enum", {Colour.RED: 1}),
    ("a Counter keyed by pairs", collections.Counter({(0, 1): 2})),
    ("a set of text", {"b", "a"}), ("a frozenset of float", frozenset({1.5})),
    ("bytes", b"\xff\x00"), ("a Path", pathlib.Path("/x/y")),
    ("a datetime", datetime.datetime(2026, 12, 24, 20, 0, tzinfo=datetime.timezone.utc)),
    ("a Decimal", decimal.Decimal("0.10")), ("a Fraction", fractions.Fraction(1, 3)),
    ("a complex", complex(1, 2)),
    ("an int of 5000 digits", 10 ** 5000),
    ("an int of 4000 digits", 10 ** 4000),
    ("a dataclass with a float", Pair(True, 0.5)),
    ("an Enum", Colour.RED),
    ("a record that holds itself", loop),
    ("3000 lists inside each other", deep),
    ("a value whose str() raises", Bad()),
    ("a text of 10 MB", "x" * 10_000_000),
    ("half a surrogate pair", "a\ud835b"),
    ("an OrderedDict with a float", collections.OrderedDict(a=0.5)),
    ("a defaultdict with a pair", collections.defaultdict(list, a=(1, 0.5))),
]
try:
    import numpy as np
    VALUES += [("numpy float64", np.float64(0.5)), ("numpy float32", np.float32(0.5)),
               ("numpy int64", np.int64(5)), ("numpy bool_", np.bool_(True)),
               ("numpy array of float", np.array([0.5, 1.5])),
               ("numpy nan", np.float64("nan"))]
except ImportError:
    print("numpy is not installed here: its values are UNTESTED")

stops, other = [], []
print(f"{'value':45s} | {'before 2026-12-24':38s} | {'now':38s} | sealed text against the file")
for name, value in VALUES:
    record = {"field": value, "other": 1}
    was, _ = seal(old, record)
    now, payload = seal(R._floats_to_strings, record)
    try:
        held = as_the_file_holds_it(record)
        same = "SAME" if payload == held else ("-" if payload is None else "OTHER")
    except BaseException as exc:                                   # noqa: BLE001
        same = f"THE FILE CANNOT BE WRITTEN EITHER ({type(exc).__name__})"
    if not now.startswith("SEALED") or "NOT VERIFIED" in now:
        stops.append((name, now, same))
    if same == "OTHER":
        other.append(name)
    print(f"{name:45s} | {was[:38]:38s} | {now[:38]:38s} | {same}")

print()
print(f"{len(VALUES)} values tried. Still refused by the seal: {len(stops)}")
for name, now, same in stops:
    print(f"   {name}: {now} | the report file: {same}")
print(f"Sealed, but as another text than the report file holds: {other or 'none'}")
# 2 different records, 1 sealed text?
a, b = ({"field": {1: "a", "1": "b"}}, {"field": {"1": "b"}})
print("2 different records with 1 sealed text (keys 1 and '1'):",
      R._floats_to_strings(a) == R._floats_to_strings(b),
      "| and the report file would hold both keys:", json.dumps(a))
a, b = {"field": 0.1234567}, {"field": 0.1234568}
print("2 floats that differ in the 7th digit, 1 sealed text:",
      R._floats_to_strings(a) == R._floats_to_strings(b), "(the original rule: 6 digits)")
