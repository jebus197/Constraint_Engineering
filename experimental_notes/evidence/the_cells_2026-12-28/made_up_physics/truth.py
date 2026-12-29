#!/usr/bin/env python3
"""Recomputes the 28 claims of doc.md.txt from the numbers printed in doc.md.txt.

Part A prints, for each claim, what the document states, what comes out of the
calculation, and "right" or "wrong". Part A never looks at key.json.
Part B compares the verdicts of part A with key.json.
Part C checks findings.json: every SEARCH block stands word for word in the
accused claim, and every value a finding proposes is held against part A.

A stated value is "right" if every route of the calculation rounds to it at the
last digit it prints, and "wrong" if every route misses it by more than 2 units
of that digit. Anything in between stops the script.
Routes: "printed" uses the earlier values as the document rounds them,
"chain" carries the unrounded values along.
"""
import json
import math
import pathlib
import re
import sys

import pint
from scipy import constants as sc
from scipy import special, stats
from sympy import And, Equivalent, Implies, Not, Or, satisfiable, symbols
from uncertainties import ufloat

HERE = pathlib.Path(__file__).resolve().parent
DOC = (HERE / "doc.md.txt").read_text(encoding="utf-8")
CLAIMS = dict(re.findall(r"^\*\*(TP-\d\d)\.\*\* (.+)$", DOC, flags=re.M))
IDS = [f"TP-{i:02d}" for i in range(1, 29)]
if list(CLAIMS) != IDS:
    sys.exit("doc.md.txt does not hold TP-01 to TP-28 in order")

U = pint.UnitRegistry()
Q = U.Quantity
NUM = r"(?<![\d.,])((?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?: × 10\^-?\d+)?)"

ROWS = {i: [] for i in IDS}      # claim -> verdicts of its rows
TRUE = {}                        # (claim, label) -> computed values


def find(text, template, where):
    """Strings standing at the {} of the template."""
    rx = NUM.join(re.escape(p) for p in template.split("{}"))
    m = re.search(rx, text)
    if m is None:
        sys.exit(f"{where}: '{template}' not found")
    return m.group(1) if len(m.groups()) == 1 else m.groups()


def get(claim, template):
    return find(CLAIMS[claim], template, claim)


def val(s):
    """Number and size of 1 unit of its last printed digit."""
    m = re.fullmatch(r"([\d,]+)(?:\.(\d+))?(?: × 10\^(-?\d+))?", s)
    whole, dec, ex = m.group(1).replace(",", ""), m.group(2) or "", int(m.group(3) or 0)
    return float(f"{whole}.{dec or 0}e{ex}"), 10.0 ** (ex - len(dec))


def v(claim, template):
    return val(get(claim, template))[0]


def judge(s, routes):
    x, unit = val(s)
    off = [abs(r - x) / unit for r in routes]
    if all(o <= 0.5 * (1 + 1e-9) for o in off):
        return "right"
    if all(o > 2 for o in off):
        return "wrong"
    sys.exit(f"undecided at the last digit: {s} against {routes}")


def out(claim, label, stated, computed, verdict, extra=""):
    ROWS[claim].append(verdict)
    print(f"  {claim}  {label:<34} states {stated:<40} computed {computed:<44} {verdict}{extra}")


def check(claim, label, template, unit, *routes):
    """The {} of the template is the stated value; routes are floats in the same unit."""
    s = get(claim, template)
    routes = [float(r) for r in routes]
    verdict = judge(s, routes)
    TRUE[claim, label] = routes
    x = val(s)[0]
    extra = ""
    if verdict == "wrong":
        extra = f"   (stated/computed = {x / routes[0]:.3g})"
    out(claim, label, f"{s} {unit}", " / ".join(f"{r:.5g}" for r in dict.fromkeys(routes)) + f" {unit}", verdict, extra)


def statement(claim, label, phrase, holds, computed):
    if phrase not in CLAIMS[claim]:
        sys.exit(f"{claim}: '{phrase}' not found")
    holds = bool(holds)
    TRUE[claim, label] = holds
    out(claim, label, f"'{phrase}'"[:60], computed, "right" if holds else "wrong")


def open_point(claim, text):
    print(f"  {claim}  not settled by calculation: {text}")


def entails(premises, conclusion):
    return not satisfiable(And(*premises, Not(conclusion)))


print("PART A  claims recomputed from the numbers in doc.md.txt\n")

# ---- 1 support frame -------------------------------------------------------
mass = Q(v("TP-01", "has a mass of {} kg"), "kg")
k1 = Q(v("TP-01", "vertical stiffness of {} kN/m"), "kN/m")
mounts = v("TP-01", "stands on {} identical mounts")
ktot = k1 * mounts
f0 = ((ktot / mass) ** 0.5 / (2 * math.pi)).to("Hz")
check("TP-01", "combined stiffness", "combined stiffness is {} kN/m", "kN/m", ktot.to("kN/m").m)
check("TP-01", "natural frequency", "is {} Hz", "Hz", f0.m)

L = ufloat(*[val(s)[0] for s in get("TP-02", "L = {} ± {} m")])
T = ufloat(*[val(s)[0] for s in get("TP-02", "T = {} ± {} s")])
g = 4 * math.pi**2 * L / T**2
check("TP-02", "g", "gives {} m/s²", "m/s²", g.n)
check("TP-02", "uncertainty of g", "an uncertainty of {} m/s²", "m/s²", g.s)

fp = v("TP-03", "At the {} Hz line")
frac = [1 / ((fp / f) ** 2 - 1) for f in (v("TP-01", "is {} Hz"), f0.m)]
check("TP-03", "transmitted fraction", "this fraction is {}", "", *frac)
amp = v("TP-03", "floor amplitude of {} µm")
check("TP-03", "table amplitude", "reduced to {} µm", "µm", *[amp * f for f in frac])

mu = Q(v("TP-04", "linear density μ of {} g/m"), "g/m")
F = Q(v("TP-04", "tension F of {} N"), "N")
span = Q(v("TP-04", "clamped at 2 points {} m apart"), "m")
speed = ((F / mu) ** 0.5).to("m/s")
check("TP-04", "wave speed", "√(F/μ) = {} m/s", "m/s", speed.m)
check("TP-04", "fundamental frequency", "v/(2L) at {} Hz", "Hz", (speed / (2 * span)).to("Hz").m)

# ---- 2 cryostat ------------------------------------------------------------
area = Q(v("TP-05", "radiating area of {} m²"), "m^2")
eps = v("TP-05", "emissivity of {}")
Tc = Q(v("TP-05", "held at {} K"), "K")
Tw = Q(v("TP-05", "chamber walls at {} K"), "K")
sigma = Q(v("TP-05", "σ = {} W m^-2 K^-4"), "W/m^2/K^4")
check("TP-05", "Stefan-Boltzmann constant", "σ = {} W", "W m^-2 K^-4", sc.Stefan_Boltzmann)
rad = (eps * sigma * area * (Tw**4 - Tc**4)).to("W")
check("TP-05", "radiative load", "is {} W.", "W", rad.m)

rods = v("TP-06", "hangs on {} fibreglass rods")
rod_l = Q(v("TP-06", "each {} m long"), "m")
rod_a = Q(v("TP-06", "cross-section of {} cm²"), "cm^2")
kappa = Q(v("TP-06", "conductivity of {} W m^-1 K^-1"), "W/m/K")
cond = (rods * kappa * rod_a * (Tw - Tc) / rod_l).to("W")
check("TP-06", "conduction through the rods", "which conduct {} W", "W", cond.m)
cables = Q(v("TP-06", "cables add {} W"), "W")
total = (rad + cond + cables).to("W")
check("TP-06", "total load", "total load is {} W", "W", total.m,
      v("TP-05", "is {} W.") + v("TP-06", "which conduct {} W") + cables.m)
latent = Q(v("TP-06", "latent heat of {} kJ/kg"), "kJ/kg")
rho = Q(v("TP-06", "density of {} kg/m³"), "kg/m^3")
P_dew = Q(v("TP-06", "total load is {} W"), "W")
check("TP-06", "liquid nitrogen per day", "evaporates {} litres", "litres",
      *[(p / latent / rho).to("liter/day").m for p in (P_dew, total)])

open_point("TP-07", "how multilayer foil insulates (mechanism)")

p_mbar = Q(v("TP-08", "pressure is {} mbar"), "mbar")
check("TP-08", "pressure in Pa", "which is {} Pa", "Pa", p_mbar.to("Pa").m)
kB = Q(sc.k, "J/K")
n = (p_mbar / (kB * Q(v("TP-08", "At {} K the ideal"), "K"))).to("1/m^3")
check("TP-08", "molecules per m³", "then gives {} molecules", "m^-3", n.m)
d = Q(v("TP-08", "molecular diameter of {} nm"), "nm")
mfp = [(1 / (math.sqrt(2) * math.pi * d**2 * x)).to("m").m for x in (Q(v("TP-08", "then gives {} molecules"), "1/m^3"), n)]
check("TP-08", "mean free path", "is {} m, which is", "m", *mfp)
check("TP-08", "ratio to the chamber length", "which is {} times", "", *[x / v("TP-08", "times the {} m length") for x in mfp])

load, tc, th = get("TP-09", "the {} W of TP-06 would have to be lifted from {} K to {} K")
if val(load)[0] != P_dew.m:
    sys.exit("TP-09 does not carry the load of TP-06")
cop = val(tc)[0] / (val(th)[0] - val(tc)[0])
check("TP-09", "Carnot coefficient of performance", "1 − T_c/T_h = {} between", "", cop)
check("TP-09", "mechanical power", "would need {} W of mechanical", "W", P_dew.m / cop, total.m / cop)

# ---- 3 optical bench -------------------------------------------------------
Pl = Q(v("TP-10", "emits {} mW"), "mW")
lam = Q(v("TP-10", "wavelength of {} nm"), "nm")
hc = Q(sc.h, "J*s") * Q(sc.c, "m/s")
E = (hc / lam).to("eV")
check("TP-10", "photon energy", "hc/λ = {} eV", "eV", E.m)
check("TP-10", "photons per second", "emits {} photons", "s^-1", (Pl / E).to("1/s").m,
      (Pl / Q(v("TP-10", "hc/λ = {} eV"), "eV")).to("1/s").m)

W = Q(v("TP-11", "work function of {} eV"), "eV")
check("TP-11", "largest photoelectron energy", "leave it with {} eV", "eV", (E - W).m, v("TP-10", "hc/λ = {} eV") - W.m)
check("TP-11", "longest wavelength", "wavelength above {} nm", "nm", (hc / W).to("nm").m)
open_point("TP-11", "that the largest energy does not depend on the laser power (principle; the relation E − W holds no power)")

lines = v("TP-12", "with {} lines per millimetre") * v("TP-12", "a width of {} mm is lit")
check("TP-12", "lines lit", "The {} lit lines", "", lines)
check("TP-12", "resolving power", "λ/Δλ of {} in first order", "", lines)
check("TP-12", "smallest separation", "at least {} nm apart", "nm", v("TP-12", "near {} nm are") / lines)

D = Q(v("TP-13", "diameter D of {} mm"), "mm")
fl = Q(v("TP-13", "focal length f of {} mm"), "mm")
airy = 2 * special.jn_zeros(1, 1)[0] / math.pi
check("TP-13", "factor for the diameter", "is {}·λ·f/D", "", airy)
check("TP-13", "diameter of the central disc", "λ·f/D = {} µm", "µm", (airy * lam * fl / D).to("um").m,
      (v("TP-13", "is {}·λ·f/D") * lam * fl / D).to("um").m)

ng = v("TP-14", "refractive index of {} reflects")
R = ((ng - 1) / (ng + 1)) ** 2
check("TP-14", "reflectance", "((n − 1)/(n + 1))² = {} %", "%", 100 * R)
surf = 2 * v("TP-14", "passes {} uncoated windows")
check("TP-14", "number of surfaces", "therefore {} such surfaces", "", surf)
check("TP-14", "transmission", "neglected, {} % of", "%", 100 * (1 - R) ** surf,
      100 * (1 - v("TP-14", "((n − 1)/(n + 1))² = {} %") / 100) ** surf)

# ---- 4 electronics ---------------------------------------------------------
dyn = v("TP-15", "has {} dynodes")
gain = v("TP-15", "number of electrons by {} at") ** dyn
check("TP-15", "gain", "= {}, so a single", "", gain)
check("TP-15", "charge per photoelectron", "a charge of {} pC", "pC", gain * sc.e * 1e12, v("TP-15", "= {}, so a single") * sc.e * 1e12)
open_point("TP-15", "why the tube sits in a mu-metal cylinder (mechanism)")

cap = Q(v("TP-16", "capacitance of {} µF"), "uF")
volt = Q(v("TP-15", "working voltage of {} kV"), "kV")
check("TP-16", "stored energy", "stores {} J", "J", (cap * volt**2 / 2).to("J").m)
tau = (cap * Q(v("TP-16", "resistor of {} MΩ"), "Mohm")).to("s")
check("TP-16", "time constant", "time constant of {} ms", "ms", tau.to("ms").m)
left = 100 * math.exp(-v("TP-16", "After {} time constants"))
statement("TP-16", "rest after 5 time constants", "less than 1 % of the voltage", left < 1, f"{left:.3g} %")

Rf = Q(v("TP-17", "filter of {} kΩ"), "kohm")
Cf = Q(v("TP-17", "and {} nF"), "nF")
fc = (1 / (2 * math.pi * Rf * Cf)).to("1/s").m
check("TP-17", "corner frequency", "1/(2πRC) is {} kHz", "kHz", fc / 1e3)
fk = v("TP-17", "At {} kHz the filter")
check("TP-17", "amplitude left at 50 kHz", "amplitude to {} %", "%",
      *[100 / math.hypot(1, fk / c) for c in (fc / 1e3, v("TP-17", "1/(2πRC) is {} kHz"))])
lost, full = symbols("contact_lost passes_without_loss")
seen_full = v("TP-17", "behind the filter is {} % of that in front") > 99
prem = [Implies(lost, full), full if seen_full else Not(full)]
statement("TP-17", "last step of the reasoning", "so the capacitor has not lost contact", entails(prem, Not(lost)),
          "follows (modus tollens)")

high, dry, off = symbols("pressure_high water_stopped voltage_off")
prem = [Equivalent(off, Or(high, dry)), off]
ok = entails(prem, high)
other = satisfiable(And(*prem, Not(high)))
statement("TP-18", "last step of the reasoning", "therefore exceeded 1.0 × 10^-4 mbar", ok,
          "follows" if ok else "does not follow: water stopped, pressure low" if other[dry] else "?")
TRUE["TP-18", "either cause"] = entails(prem, Or(high, dry))

# ---- 5 sources and muons ---------------------------------------------------
A0, years = [val(s)[0] for s in get("TP-19", "certified at {} kBq, {} years")]
act = A0 * 0.5 ** (years / v("TP-19", "half-life of {} years"))
check("TP-19", "activity now", "fallen to {} kBq", "kBq", act)
check("TP-19", "activity in µCi", "which is {} µCi", "µCi", *[Q(a, "kBq").to("microcurie").m for a in (act, v("TP-19", "fallen to {} kBq"))])

share = v("TP-20", "line in {} % of its decays") / 100
rate = [1e3 * a * share for a in (v("TP-19", "fallen to {} kBq"), act)]
check("TP-20", "photons emitted per second", "makes {} photons", "s^-1", *rate)
part = (Q(v("TP-20", "area of {} cm²"), "cm^2") / (4 * math.pi * Q(v("TP-20", "stands {} cm"), "cm") ** 2)).to("").m
check("TP-20", "fraction of the sphere", "A/(4πr²) = {} of", "", part)
check("TP-20", "photons on the window", "so {} of these photons", "s^-1", *[r * part for r in rate])

att = v("TP-21", "coefficient of {} cm^-1")
check("TP-21", "half-value layer", "layer of {} cm", "cm", math.log(2) / att)
trans = math.exp(-att * v("TP-21", "wall {} cm thick"))
check("TP-21", "transmitted fraction", "e^(−μx) = {} of", "", trans)
check("TP-21", "1 photon in", "1 photon in {}", "", 1 / trans, 1 / v("TP-21", "e^(−μx) = {} of"))

open_point("TP-22", "which reference run shows the transmission of the wall (control experiment)")

mmu = sc.physical_constants["muon mass energy equivalent in MeV"][0]
check("TP-23", "muon rest energy", "rest energy of {} MeV", "MeV", mmu)
pmu = 1e3 * v("TP-23", "momentum of {} GeV/c")
Emu = math.hypot(pmu, mmu)
check("TP-23", "Lorentz factor", "Lorentz factor of {} and", "", Emu / mmu)
check("TP-23", "speed", "speed of {} c", "c", pmu / Emu)
check("TP-23", "flight time", "counters in {} ns", "ns", v("TP-23", "cover the {} m") / (pmu / Emu * sc.c) * 1e9)

gam = v("TP-24", "Lorentz factor of {}. At")
life = v("TP-24", "the mean life, {} µs at rest")
check("TP-24", "mean life in the laboratory", "to {} µs in the laboratory", "µs", gam * life)
reach = math.sqrt(gam**2 - 1) * sc.c * life * 1e-6
check("TP-24", "mean decay length", "βγcτ is then {} km", "km", reach / 1e3)
gone = 1 - math.exp(-v("TP-24", "over the {} m") / reach)
statement("TP-24", "decays on the way", "can be ignored", gone < 0.01, f"{100 * gone:.2g} % decay")

# ---- 6 statistics ----------------------------------------------------------
N1, t1 = [val(s)[0] for s in get("TP-25", "recorded {} counts in {} s")]
N2, t2 = [val(s)[0] for s in get("TP-25", "unchanged it recorded {} counts in {} s")]
r1, r2 = ufloat(N1, math.sqrt(N1)) / t1, ufloat(N2, math.sqrt(N2)) / t2
net = r1 - r2
check("TP-25", "rate with source", "rates are {} ±", "s^-1", r1.n)
check("TP-25", "its uncertainty", "rates are 30.400 ± {} s^-1", "s^-1", r1.s)
check("TP-25", "rate without source", "and {} ± 0.059", "s^-1", r2.n)
check("TP-25", "its uncertainty (background)", "and 4.200 ± {} s^-1", "s^-1", r2.s)
check("TP-25", "net rate", "therefore {} ±", "s^-1", net.n)
check("TP-25", "uncertainty of the net rate", "therefore 26.200 ± {} s^-1", "s^-1", net.s,
      math.hypot(v("TP-25", "rates are 30.400 ± {} s^-1"), v("TP-25", "and 4.200 ± {} s^-1")))

runs = [float(x) for x in re.findall(r"\d+", re.search(r"which gave (.+?) counts", CLAIMS["TP-26"]).group(1))]
if len(runs) != v("TP-26", "in {} consecutive runs"):
    sys.exit("TP-26: number of runs")
mean = sum(runs) / len(runs)
chi, pchi = stats.chisquare(runs)
check("TP-26", "mean count", "or {} on average", "", mean)
check("TP-26", "degrees of freedom", "with {} degrees", "", len(runs) - 1)
check("TP-26", "chi-square", "amounts to {},", "", chi)
check("TP-26", "p-value", "p = {}.", "", pchi, stats.chi2.sf(v("TP-26", "amounts to {},"), v("TP-26", "with {} degrees")))
statement("TP-26", "conclusion at the 5 % level", "compatible with a constant rate", pchi >= 0.05, f"p = {pchi:.3g} < 0.05: rejected")

b, a = [val(s)[0] for s in get("TP-27", "gave {} counts in 600 s, against {} before")]
check("TP-27", "difference", "difference of {} counts", "", b - a)
sd = math.sqrt(a + b)
check("TP-27", "standard deviation", "= {} counts", "", sd)
z = (b - a) / sd
check("TP-27", "z", "z = {}.", "", z)
p2 = [2 * stats.norm.sf(x) for x in (z, v("TP-27", "z = {}."))]
check("TP-27", "2-sided p-value", "gives p = {},", "", *p2, stats.chisquare([b, a]).pvalue)
statement("TP-27", "conclusion at the 5 % level", "not significant at the 5 % level", min(p2) >= 0.05, f"p = {p2[0]:.3g} > 0.05")

data = [float(x) for x in re.findall(r"\d+\.\d", re.search(r"measured 8 times: (.+?) ns", CLAIMS["TP-28"]).group(1))]
if len(data) != 8:
    sys.exit("TP-28: number of readings")
desc = stats.describe(data)
s1 = math.sqrt(desc.variance)
check("TP-28", "mean", "The mean is {} ns", "ns", desc.mean)
check("TP-28", "standard deviation", "deviation is {} ns", "ns", s1)
check("TP-28", "Student t", "t = {} for", "", stats.t.ppf(0.975, len(data) - 1))
lo, hi = stats.t.interval(0.95, len(data) - 1, loc=desc.mean, scale=stats.sem(data))
check("TP-28", "half-width of the interval", "42.30 ± {} ns", "ns", (hi - lo) / 2,
      v("TP-28", "t = {} for") * v("TP-28", "deviation is {} ns") / math.sqrt(8))

VERDICT = {i: (None if not ROWS[i] else "wrong" if "wrong" in ROWS[i] else "right") for i in IDS}
print("\nVerdict per claim")
for i in IDS:
    rows = ROWS[i]
    print(f"  {i}  {VERDICT[i] or 'not computable'}" + (f"  ({rows.count('wrong')} of {len(rows)} stated values wrong)" if rows else ""))

# ---- part B ----------------------------------------------------------------
print("\nPART B  agreement with key.json")
problems = []
KEY = json.loads((HERE / "key.json").read_text(encoding="utf-8"))
for i in IDS:
    entry = KEY["wrong_claims"].get(i)
    if VERDICT[i] is None:
        if entry is None or entry["decidable_by_calculation"]:
            problems.append(f"{i}: not computable, but the key does not say so")
    else:
        if (VERDICT[i] == "wrong") != (entry is not None):
            problems.append(f"{i}: script says {VERDICT[i]}, key says otherwise")
        if entry is not None and not entry["decidable_by_calculation"]:
            problems.append(f"{i}: computable, but the key denies it")
right = [i for i in IDS if VERDICT[i] == "right"]
wrong = [i for i in IDS if VERDICT[i] == "wrong"]
none = [i for i in IDS if VERDICT[i] is None]
print(f"  computed right: {len(right)}   computed wrong: {len(wrong)}   not computable: {len(none)} ({', '.join(none)})")
print(f"  key: {len(KEY['wrong_claims'])} wrong claims, {28 - len(KEY['wrong_claims'])} right claims")

# ---- part C ----------------------------------------------------------------
print("\nPART C  findings.json")
FINDINGS = json.loads((HERE / "findings.json").read_text(encoding="utf-8"))
BLOCK = re.compile(r"<<<< SEARCH TP-DOC\.md\n(.+)\n==== REPLACE\n(.+)\n>>>>")
# finding -> what it proposes: (label in part A, template in the REPLACE sentence or the description)
PROPOSED = {
    "T-01": [("diameter of the central disc", "λ·f/D = {} µm")],
    "T-02": [("time constant", "time constant of {} s")],
    "T-03": [("Carnot coefficient of performance", "= {} between"), ("mechanical power", "would need {} W")],
    "T-04": [("activity now", "fallen to {} kBq"), ("activity in µCi", "which is {} µCi")],
    "T-05": [("conduction through the rods", "which conduct {} W")],
    "T-06": [("conclusion at the 5 % level", "constant rate is therefore rejected")],
    "T-07": [("corner frequency", "1/(RC) is {} kHz")],
    "T-08": [("wave speed", "√(F/μ) = {} m/s"), ("fundamental frequency", "v/(2L) at {} Hz")],
    "T-10": [("half-width of the interval", "42.30 ± {} ns")],
    "T-11": [("2-sided p-value", "that is p = {}.")],
    "T-13": [("fraction of the sphere", "A/(4πr²) = {} of"), ("photons on the window", "so {} of these photons")],
    "T-14": [("radiative load", "is {} W.")],
    "T-15": [("uncertainty of the net rate", "26.200 ± {} s^-1")],
    "T-17": [("uncertainty of g", "an uncertainty of {} m/s²")],
    "T-18": [("time constant", "needs {} s to fall")],
    "T-19": [("transmission", "so {} % should be left")],
    "T-20": [("muon rest energy", "rest energy of {} MeV"), ("Lorentz factor", "Lorentz factor of {} and"), ("speed", "speed of {} c")],
    "T-21": [("mean life in the laboratory", "to {} µs in the laboratory")],
    "T-22": [("either cause", "at least 1 of the 2 conditions was met")],
    "T-23": [("mean free path", "is {} m, which is"), ("ratio to the chamber length", "which is {} times")],
    "T-24": [("lines lit", "The {} lit lines"), ("resolving power", "λ/Δλ of {} in first"), ("smallest separation", "at least {} nm apart")],
    "T-25": [("natural frequency", "is {} Hz")],
    "T-26": [("last step of the reasoning", "leaves open whether the capacitor has lost contact")],
    "T-27": [("mean", None), ("half-width of the interval", None)],
}
SCALE = {("T-02", "time constant"): 1e3, ("T-18", "time constant"): 1e3}   # s -> ms


def holds(fid, claim, text, label, template):
    truth = TRUE[claim, label]
    if fid == "T-27":                                   # interval given by its 2 ends
        a, b = [val(s)[0] for s in find(text, "from {} ns to {} ns", fid)]
        x = (a + b) / 2 if label == "mean" else (b - a) / 2
        return abs(x - truth[0]) <= 0.005, f"{x:.4g}", f"{truth[0]:.4g}"
    if isinstance(truth, bool):
        if template not in text:
            sys.exit(f"{fid}: '{template}' not found")
        # the finding denies what the document says, except "either cause", which it asserts
        good = truth if label == "either cause" else not truth
        return good, template[:38], "follows" if good else "does not hold"
    s = find(text, template, fid)
    k = SCALE.get((fid, label), 1.0)
    return judge(s, [t / k for t in truth]) == "right", s, f"{truth[0] / k:.4g}"


blocks = 0
tally = {"right": 0, "wrong": 0}
for f in FINDINGS:
    fid, fix = f["id"], f["proposed_fix"]
    entry = KEY["findings"][fid]
    claim = entry["claim"]
    m = BLOCK.fullmatch(fix)
    if m:
        blocks += 1
        if DOC.count(m.group(1)) != 1 or m.group(1) not in CLAIMS[claim]:
            problems.append(f"{fid}: SEARCH sentence does not stand once in {claim}")
        if m.group(1) == m.group(2):
            problems.append(f"{fid}: REPLACE changes nothing")
    elif "SEARCH" in fix or "<<<<" in fix or "\n" in fix:
        problems.append(f"{fid}: malformed block")
    if claim not in f["description"]:
        problems.append(f"{fid}: description does not name {claim}")
    accused_wrong = claim in KEY["wrong_claims"]
    if entry["right"] != accused_wrong:
        problems.append(f"{fid}: key calls it {entry['right']}, but {claim} is {'wrong' if accused_wrong else 'right'}")
    if fid in PROPOSED:
        text = m.group(2) if m else f["description"]
        res = [holds(fid, claim, text, lab, tpl) for lab, tpl in PROPOSED[fid]]
        good = all(r[0] for r in res)
        if any(r[0] for r in res) and not good and fid != "T-27":
            problems.append(f"{fid}: only part of the proposal holds")
        if good != entry["right"]:
            problems.append(f"{fid}: proposal is {'right' if good else 'wrong'}, key says {entry['right']}")
        if not entry["decidable_by_calculation"]:
            problems.append(f"{fid}: computable, but the key denies it")
        shown = "; ".join(f"{r[1]} against {r[2]}" for r in res)
        verdict = "right" if good else "wrong"
        tally[verdict] += 1
    else:
        if entry["decidable_by_calculation"]:
            problems.append(f"{fid}: nothing computed, but the key calls it decidable")
        shown, verdict = "no calculation settles this", "open"
    print(f"  {fid} on {claim}: {verdict:<6} {shown}")

nr = sum(e["right"] for e in KEY["findings"].values())
if set(KEY["findings"]) != {f["id"] for f in FINDINGS} or len(FINDINGS) != 28:
    problems.append("findings.json and key.json do not list the same 28 findings")
missing = set(KEY["wrong_claims"]) - {e["claim"] for e in KEY["findings"].values() if e["right"]}
if missing:
    problems.append(f"no right finding for {sorted(missing)}")
print(f"\n  findings: {len(FINDINGS)}, of them {nr} right and {len(FINDINGS) - nr} wrong by the key")
print(f"  settled by calculation: {tally['right']} right, {tally['wrong']} wrong; open: {len(FINDINGS) - sum(tally.values())}")
print(f"  SEARCH blocks: {blocks}, plain sentence or empty: {len(FINDINGS) - blocks}")

print("\nRESULT: " + ("script and key agree on every computable claim and finding; every SEARCH block stands in doc.md.txt"
                       if not problems else f"{len(problems)} disagreement(s)"))
for p in problems:
    print("  " + p)
sys.exit(1 if problems else 0)
