# PRESERVED SEAT EVIDENCE. Written by seat 'cc2' during panel round 'blind_the_10_repairs_2026-12-26', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 96b00bbdd10b95671eb161bb63fdf779b47b00f7527f9b551752e6deae244d72
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Question E(b): a link tried and found DIFFERENT is left out by `_corroborated_discounts`, but the
2 findings can still be discounted as re-sightings of the same 3rd one. Part 1 shows it on the real
`_corroborated_discounts`; part 2 counts, over the archived registers (registers.py, each run once),
the codiscovery links whose 2 ends are also both linked to a 3rd finding."""
import importlib.util, os, sys, pathlib, tempfile, collections, itertools
os.environ.setdefault("CDSFL_SHADOW_LOG_DIR", tempfile.mkdtemp(prefix="cc2_shadow_"))
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "bench")]
import reference_runner_v3 as rr
from statsmodels.stats.proportion import proportion_confint
reg = rr.FindingRegistry()
def e(cid, rnd, occ):
    reg.entries[cid] = {"canonical_id": cid, "status": "CONFIRMED", "severity": 0.5, "round": rnd,
                        "first_round": rnd, "registered_round": rnd, "occasions": occ, "verdicts": []}
e("C0001", 0, [{"via": "codiscovery", "from_canonical": "C0002", "round": 1},
               {"via": "codiscovery", "from_canonical": "C0003", "round": 1}])
e("C0002", 1, [{"via": "codiscovery", "from_canonical": "C0003", "round": 1,
                "tried": {"outcome": "DIFFERENT"}}])
e("C0003", 1, [])
d = rr._corroborated_discounts(reg)
print("1. C0002~C0003 tried DIFFERENT; both also read like C0001 ->", d)
spec = importlib.util.spec_from_file_location("regs", ROOT / "experimental_notes/evidence/the_10_repairs_2026-12-26/registers.py")
regs = importlib.util.module_from_spec(spec); spec.loader.exec_module(regs)
links = in_triangle = 0
for path, _, entries in regs.registers():
    adj = collections.defaultdict(set)
    for cid, x in (entries.items() if isinstance(entries, dict) else []):
        for o in (x.get("occasions") or []) if isinstance(x, dict) else []:
            other = o.get("from_canonical") if isinstance(o, dict) else None
            if o.get("via") == "codiscovery" and other and other != cid and other in entries:
                adj[cid].add(other); adj[other].add(cid)
    pairs = {tuple(sorted((a, b))) for a in adj for b in adj[a]}
    links += len(pairs)
    in_triangle += sum(bool((adj[a] & adj[b]) - {a, b}) for a, b in pairs)
lo, hi = proportion_confint(in_triangle, links, method="wilson")
print(f"2. archived codiscovery links: {links}; whose 2 ends share a 3rd: {in_triangle} = "
      f"{in_triangle/links:.4f}, Wilson [{lo:.4f}, {hi:.4f}]")
if {"C0002", "C0003"} <= set(d):
    print("FALSIFIED: 2 findings the tests call 2 faults are both discounted through a 3rd")
