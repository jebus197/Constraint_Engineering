#!/usr/bin/env python3
"""DRIVE THE PAID TRIPWIRE. 13 paid hosts must be refused; localhost must pass.

★ WHY A CONTROL IS MANDATORY HERE. A tripwire that refuses EVERYTHING is
indistinguishable from a working one by looking only at refusals, and it would
break the run for a different reason. localhost is the control: it must still
resolve. `the passing input cannot test a defence` -- and its mirror, a defence
that refuses the control is not a defence, it is an outage.

HYPOTHESIS: with the tripwire installed, all 13 declared paid hosts raise, and
127.0.0.1/localhost still resolve.

FALSIFIED BY: any paid host resolving, or the control failing.
"""
from __future__ import annotations
import importlib.util, os, pathlib, socket, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
os.chdir(ROOT); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT/"bench"))

spec = importlib.util.spec_from_file_location(
    "simrun", ROOT/"bench/tools/run_simulated_experiment.py")
sim = importlib.util.module_from_spec(spec); sys.modules["simrun"] = sim
spec.loader.exec_module(sim)
import live_dispatch_policy as LDP

PAID = sorted(LDP.PAID_HOSTS)
print(f"declared paid hosts: {len(PAID)}")
print(f"installer present  : {hasattr(sim, 'install_paid_tripwire')}")
print()

orig = sim.install_paid_tripwire()
print("tripwire INSTALLED. probing every declared paid host plus 3 controls.")
print()
refused, allowed = [], []
for h in PAID:
    try:
        socket.getaddrinfo(h, 443)
        allowed.append(h)
        print(f"  {h:40s} RESOLVED  <-- NOT REFUSED")
    except Exception as e:
        refused.append(h)
        print(f"  {h:40s} refused ({type(e).__name__})")
print()
ctl_ok, ctl_bad = [], []
for c in ("127.0.0.1", "localhost", "::1"):
    try:
        socket.getaddrinfo(c, 80); ctl_ok.append(c)
        print(f"  CONTROL {c:32s} resolves (correct)")
    except Exception as e:
        ctl_bad.append(c)
        print(f"  CONTROL {c:32s} REFUSED ({type(e).__name__}) <-- the tripwire is too broad")

#: restore, and prove the restore worked -- the recorded near-miss was a restore
#: that put the real resolver back while an outer frame still ran.
socket.getaddrinfo = orig
print()
try:
    socket.getaddrinfo(PAID[0], 443)
    print(f"  after restore, {PAID[0]} resolves again -> restore WORKED")
    restored = True
except Exception as e:
    print(f"  after restore, {PAID[0]} still refused ({type(e).__name__}) -> restore did NOT work")
    restored = False
print()

from statsmodels.stats.proportion import proportion_confint
from scipy.stats import beta as sbeta

# `_cli_help` lives in scripts/. Locate it rather than assume a depth.
for _cand in (pathlib.Path(__file__).resolve().parent,
              *pathlib.Path(__file__).resolve().parents):
    if (_cand / "_cli_help.py").is_file():
        sys.path.insert(0, str(_cand))
        break
from _cli_help import answer_help  # noqa: E402

#: ★ ANSWERED BEFORE ANY SIDE EFFECT, which is the whole point for this family.
#: `bench/tests/test_help_is_answered_2026-09-11.py` RUNS every measurement
#: script in scripts/ with `--help` and requires a usage line, and it refused
#: a 56.9 min board on 2026-11-25 because 3 of these ran their full
#: measurement instead. In 1 case that meant monkeypatching socket.getaddrinfo
#: on a help flag. answer_help() returns immediately when argv is empty, so an
#: ordinary run reaches exactly the code it reached before.
answer_help(__doc__, __file__)
k, n = len(refused), len(PAID)
lw, hw = proportion_confint(k, n, 0.05, "wilson")
lc, hc = proportion_confint(k, n, 0.05, "beta")
ls = 0.0 if k == 0 else float(sbeta.ppf(0.025, k, n-k+1))
hs = 1.0 if k == n else float(sbeta.ppf(0.975, k+1, n-k))
print(f"PAID HOSTS REFUSED : {k} of {n} = {k/n:.6f}")
print(f"  Wilson 95%       [{lw:.6f}, {hw:.6f}]")
print(f"  Clopper-Pearson  [{lc:.6f}, {hc:.6f}]  2nd route agrees "
      f"{max(abs(lc-ls),abs(hc-hs)):.2e}")
print(f"CONTROLS PASSING   : {len(ctl_ok)} of 3  ({', '.join(ctl_ok) or 'none'})")
print()
ok = (k == n) and (len(ctl_bad) == 0) and restored
print("VERDICT:", "TRIPWIRE SOUND -- the dry run cannot reach a paid host."
      if ok else "TRIPWIRE NOT SOUND -- do not launch.")
if allowed:
    print(f"  hosts NOT refused: {allowed}")
if ctl_bad:
    print(f"  controls wrongly refused: {ctl_bad}")
sys.exit(0 if ok else 3)
