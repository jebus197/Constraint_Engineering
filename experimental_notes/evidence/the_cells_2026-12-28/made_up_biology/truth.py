#!/usr/bin/env python3
"""Recomputes every computable claim of doc.md.txt from the numbers that stand in doc.md.txt.

Part 1 prints, per claim, the value the document states, the value computed and
"right" or "wrong". A value is right only if the computed value rounds to the last
digit the document states.
Part 2 checks key.json and findings.json against part 1: the counts, the verdicts,
every SEARCH block word for word, and what each proposed replacement would make of
the claim it touches.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pint
import sympy as sp
from scipy import constants, stats
from uncertainties import ufloat

HERE = Path(__file__).resolve().parent
U = pint.UnitRegistry()
NUM = r"(−?\d[\d,]*(?:\.\d+)?)"


def val(s):
    return float(s.replace(",", "").replace("−", "-"))


def find(text, pattern, n=1):
    """All groups of the first match, as strings; None if the wording is absent."""
    m = re.search(pattern.replace("NUM", NUM), text)
    if not m:
        return None
    return m.group(1) if n == 1 else m.groups()


def need(text, pattern, n=1):
    got = find(text, pattern, n)
    if got is None:
        raise ValueError(f"pattern not found: {pattern!r}")
    return got


def series(s):
    return np.array([val(x) for x in re.findall(r"\d+(?:\.\d+)?", s)])


class Row:
    """1 stated value beside 1 computed value."""

    def __init__(self, label, stated, computed):
        self.label, self.stated, self.computed = label, stated, computed
        if isinstance(computed, str):
            self.ok, self.margin = stated == computed, None
        else:
            clean = stated.replace(",", "")
            dec = len(clean.split(".")[1]) if "." in clean else 0
            half = 0.5 * 10.0 ** -dec
            off = abs(val(stated) - float(computed))
            self.ok = off <= half * (1 + 1e-9)
            self.margin = off / half

    def show(self):
        c = self.computed if isinstance(self.computed, str) else f"{float(self.computed):.6g}"
        return f"  {self.label}: states {self.stated} | computed {c} | {'right' if self.ok else 'wrong'}"


def optional(rows, label, stated, computed):
    if stated is not None:
        rows.append(Row(label, stated, computed))


# ---------------------------------------------------------------- the claims
def counts_01(d):
    return series(need(d["TB-01"], r"each, with ([\d, ]+ and \d+) plants"))


def tb01(t, d):
    c = series(need(t, r"each, with ([\d, ]+ and \d+) plants"))
    n, a = need(t, r"in (\d+) randomly placed quadrats of ([\d.]+) m²", 2)
    ground = int(n) * val(a)
    return [Row("number of quadrats", n, len(c)),
            Row("total plants", need(t, r"total is NUM plants"), c.sum()),
            Row("ground in m²", need(t, r"plants on NUM m²"), ground),
            Row("density per m²", need(t, r"therefore NUM plants per m²"), c.sum() / ground)]


def tb02(t, d):
    c = counts_01(d)
    area = val(need(d["TB-01"], r"quadrats of ([\d.]+) m²"))
    se = stats.sem(c)
    lo, hi = stats.t.interval(0.95, len(c) - 1, loc=c.mean(), scale=se)
    rows = [Row("mean", need(t, r"mean of NUM"), c.mean()),
            Row("sample SD", need(t, r"deviation of NUM"), c.std(ddof=1)),
            Row("standard error", need(t, r"standard error of NUM"), se)]
    optional(rows, "t quantile", find(t, r"freedom \(NUM\)"), stats.t.ppf(0.975, len(c) - 1))
    a, b = need(t, r"of the mean is NUM to NUM plants", 2)
    rows += [Row("lower limit", a, lo), Row("upper limit", b, hi)]
    a, b = need(t, r"density this is NUM to NUM plants", 2)
    return rows + [Row("lower density", a, lo / area), Row("upper density", b, hi / area)]


def tb03(t, d):
    area = (val(need(t, r"covers NUM ha")) * U.hectare).to("m**2").magnitude
    c = counts_01(d)
    n, a = need(d["TB-01"], r"in (\d+) randomly placed quadrats of ([\d.]+) m²", 2)
    dens = c.sum() / (int(n) * val(a))
    return [Row("area in m²", need(t, r"that is NUM m²"), area),
            Row("cowslips", need(t, r"about NUM cowslips"), area * dens)]


def stems(d):
    return series(need(d["TB-04"], r"in the numbers ([\d, ]+ and \d+)\."))


def tb04(t, d):
    k = series(need(t, r"in the numbers ([\d, ]+ and \d+)\."))
    h = stats.entropy(k)
    base = need(t, r"is ln NUM =")
    return [Row("stems", need(t, r"met NUM flowering"), k.sum()),
            Row("Shannon index", need(t, r"ln p = NUM"), h),
            Row("number whose logarithm is the maximum", base, len(k)),
            Row("maximum", need(t, r"is ln \d+ = NUM"), np.log(val(base))),
            Row("evenness", need(t, r"evenness is NUM"), h / np.log(len(k)))]


def tb05(t, d):
    p = [sp.Rational(int(x), int(stems(d).sum())) for x in stems(d)]
    s = sum(x ** 2 for x in p)
    return [Row("sum of squares", need(t, r"add up to NUM"), s),
            Row("Simpson 1 - sum", need(t, r"therefore NUM"), 1 - s)]


def tb06(t, d):
    z = sp.Rational(need(t, r"z = NUM"))
    a0, s0 = need(t, r"wood of NUM ha holds NUM species", 2)
    a1, s1 = need(t, r"wood of NUM ha is therefore expected to hold NUM species", 2)
    fold, factor = need(t, r"(\d+)-fold.*?\^0\.25 = NUM", 2)
    ratio = sp.Rational(a1) / sp.Rational(a0)
    return [Row("area ratio", fold, ratio),
            Row("factor", factor, sp.Rational(fold) ** z),
            Row("species at the larger area", s1, sp.Rational(s0) * ratio ** z)]


def tb07(t, d):
    high = int(need(t, r"plots, (\d+) lie above"))
    allhigh = int(need(t, r"all (\d+) of them hold rowan"))
    rowan = int(need(t, r"recorded in (\d+) of the"))
    H, R = sp.symbols("H R")
    entailed = not sp.satisfiable(sp.And(sp.Implies(H, R), R, sp.Not(H)))
    below = rowan - allhigh
    assert high == allhigh
    stated = "altitude follows" if "it follows that" in t else "altitude left open"
    truth = "altitude follows" if (entailed or below == 0) else "altitude left open"
    rows = [Row(f"inference, with {below} rowan plots at or below 300 m", stated, truth)]
    optional(rows, "rowan plots at or below 300 m", find(t, r"because NUM of the"), below)
    return rows


def tb08(t, d):
    m = int(need(t, r"(\d+) animals were marked"))
    c = int(need(t, r"later (\d+) animals"))
    r = int(need(t, r"of which (\d+) carried"))
    return [Row("Lincoln-Petersen", need(t, r"= NUM animals"), sp.Rational(m * c, r)),
            Row("Chapman", need(t, r"gives NUM\."), sp.Rational((m + 1) * (c + 1), r + 1) - 1)]


def growth_09(d):
    a, b, y = need(d["TB-09"], r"from NUM to NUM animals in NUM years", 3)
    x = sp.symbols("x")
    return float(sp.solve(sp.Eq(val(a) * sp.exp(x * val(y)), val(b)), x)[0])


def tb09(t, d):
    a, b, y = need(t, r"from NUM to NUM animals in NUM years", 3)
    r = np.polyfit([0, val(y)], np.log([val(a), val(b)]), 1)[0]
    return [Row("r per year", need(t, r"/5 = NUM per year"), r),
            Row("doubling time", need(t, r"ln 2 / r = NUM years"), np.log(2) / r)]


def tb10(t, d):
    r = growth_09(d)
    K = val(need(t, r"at NUM deer"))
    N = sp.symbols("N", positive=True)
    f = r * N * (1 - N / K)
    top = sp.solve(sp.diff(f, N), N)[0]
    return [Row("increase per year", need(t, r"increase is NUM animals"), f.subs(N, val(need(t, r"N = (\d+), the")))),
            Row("N of fastest growth", need(t, r"fastest at N = (\d+)"), top),
            Row("fastest growth", need(t, r"K/4 = NUM animals"), f.subs(N, top))]


def tb11(t, d):
    i, f, r = (val(need(t, p)) for p in (r"take in NUM kJ", r"this, NUM kJ", r"and NUM kJ are respired"))
    return [Row("production in kJ", need(t, r"remainder, NUM kJ"), i - f - r)]


def tb12(t, d):
    a, b = need(t, r"gave NUM purple-flowered and NUM white", 2)
    n = val(a) + val(b)
    chi, p = stats.chisquare([val(a), val(b)], [0.75 * n, 0.25 * n])
    e1, e2 = need(t, r"ratio, NUM and NUM are expected", 2)
    return [Row("expected purple", e1, 0.75 * n), Row("expected white", e2, 0.25 * n),
            Row("chi-square", need(t, r"χ² = NUM"), chi),
            Row("degrees of freedom", need(t, r"with NUM degree"), 2 - 1),
            Row("p", need(t, r"p = NUM"), p)]


def snails(d):
    return np.array([val(x) for x in need(d["TB-13"], r"typed as NUM AA, NUM AB and NUM BB", 3)])


def tb13(t, d):
    o = np.array([val(x) for x in need(t, r"typed as NUM AA, NUM AB and NUM BB", 3)])
    p = (2 * o[0] + o[1]) / (2 * o.sum())
    e = o.sum() * np.array([p * p, 2 * p * (1 - p), (1 - p) ** 2])
    s = need(t, r"predict NUM AA, NUM AB and NUM BB", 3)
    return [Row("frequency of A", need(t, r"/400 = NUM\."), p)] + [
        Row(f"expected {g}", x, y) for g, x, y in zip(("AA", "AB", "BB"), s, e)]


def tb14(t, d):
    o = snails(d)
    p = (2 * o[0] + o[1]) / (2 * o.sum())
    e = o.sum() * np.array([p * p, 2 * p * (1 - p), (1 - p) ** 2])
    chi, pv = stats.chisquare(o, e, ddof=1)
    fits = "compatible" if "is compatible with" in t else "departs"
    return [Row("chi-square", need(t, r"χ² = NUM"), chi),
            Row("degrees of freedom", need(t, r"NUM degrees? of freedom"), len(o) - 1 - 1),
            Row("p", need(t, r"p = NUM"), pv),
            Row("conclusion at 5%", fits, "departs" if pv < 0.05 else "compatible")]


def tb15(t, d):
    a, b, c, e = (val(x) for x in need(
        t, r"gave NUM and NUM offspring of the parental types and NUM and NUM of the recombinant", 4))
    f = (c + e) / (a + b + c + e)
    return [Row("recombination fraction", need(t, r"/[\d,]+ = NUM,"), f),
            Row("distance in cM", need(t, r"loci NUM cM"), 100 * f)]


def tb16(t, d):
    m, f = (sp.Integer(x) for x in need(t, r"has (\d+) breeding males and (\d+) breeding females", 2))
    ne = 4 * m * f / (m + f)
    return [Row("effective size", need(t, r"/ 50 = NUM\."), ne),
            Row("loss per generation in %", need(t, r"= NUM% per generation"), 100 / (2 * ne)),
            Row("remaining after 10 generations in %", need(t, r"that NUM% of"), 100 * (1 - 1 / (2 * ne)) ** int(need(t, r"after (\d+) generations")))]


def tb17(t, d):
    n = series(need(t, r"had ([\d, ]+ and \d+) breeding"))
    return [Row("effective size over 4 generations", need(t, r"numbers, NUM animals"), stats.hmean(n))]


def tb18(t, d):
    a = (val(need(t, r"of NUM cm²")) * U.cm ** 2).to("m**2").magnitude
    m = find(t, r"area is ([\d.]+) × 10⁻³ m²")
    if m is not None:
        rows = [Row("area in 10^-3 m²", m, a * 1e3)]
    else:
        rows = [Row("area in m²", need(t, r"area is NUM m²"), a)]
    return rows + [Row("net photosynthesis", need(t, r"photosynthesis is NUM µmol"),
                       val(need(t, r"at NUM µmol")) / a)]


def tb19(t, d):
    m = ufloat(*[val(x) for x in need(t, r"leaf is NUM ± NUM g", 2)])
    a = ufloat(*[val(x) for x in need(t, r"area NUM ± NUM cm²", 2)]) * 1e-4
    q = m / a
    r, u = need(t, r"uncertain by NUM%, or NUM g", 2)
    return [Row("mass per area", need(t, r"per area is NUM g"), q.n),
            Row("relative uncertainty in %", r, 100 * q.s / q.n),
            Row("uncertainty in g per m²", u, q.s)]


def tb21(t, d):
    m = val(need(t, r"dog of NUM kg"))
    kcal = 70 * m ** 0.75
    watt = (kcal * 1000 * constants.calorie * U.joule / U.day).to("watt").magnitude
    rows = []
    optional(rows, "kJ per kcal", find(t, r"With NUM kJ per kcal"), constants.calorie)
    return rows + [Row("mass to the power 0.75", need(t, r"\^0\.75 = NUM,"), m ** 0.75),
            Row("kcal per day", need(t, r"gives NUM kcal"), kcal),
            Row("watts", need(t, r"corresponds to NUM W"), watt)]


def tb22(t, d):
    c, p = need(t, r"at NUM °C and NUM kPa", 2)
    vm = constants.R * (val(c) + 273.15) / (val(p) * 1e3) * 1e3
    return [Row("molar volume in L per mol", need(t, r"is NUM L per mol"), vm),
            Row("oxygen in mmol", need(t, r"uptake is NUM mmol"), val(need(t, r"up NUM mL")) / vm)]


def screen(d):
    tp, dis = need(d["TB-24"], r"flagged (\d+) of the (\d+) deaf", 2)
    fp, well = need(d["TB-24"], r"and (\d+) of the (\d+) hearing", 2)
    return int(tp), int(dis), int(fp), int(well)


def tb24(t, d):
    tp, dis, fp, well = screen({"TB-24": t})
    return [Row("puppies in all", need(t, r"in NUM Dalmatian"), dis + well),
            Row("sensitivity in %", need(t, r"sensitivity is NUM%"), 100 * tp / dis),
            Row("specificity in %", need(t, r"specificity NUM%"), 100 * (well - fp) / well)]


def tb25(t, d):
    tp, dis, fp, well = screen(d)
    prev = val(need(t, r"in which NUM% of")) / 100
    post = prev * tp / dis / (prev * tp / dis + (1 - prev) * fp / well)
    return [Row("flagged", need(t, r"the NUM puppies flagged"), tp + fp),
            Row("predictive value in the sample in %", need(t, r"predictive value of NUM%\. In"), 100 * tp / (tp + fp)),
            Row("predictive value in the breed in %", need(t, r"give a positive predictive value of NUM%"), 100 * post)]


def nests(d):
    a, b = need(d["TB-26"], r"laid ([\d, ]+ and \d+) eggs in 8 nest boxes in oak wood, and ([\d, ]+ and \d+) eggs", 2)
    return series(a), series(b)


def tb26(t, d):
    a, b = nests({"TB-26": t})
    res = stats.ttest_ind(a, b)
    m1, m2 = need(t, r"means are NUM and NUM eggs", 2)
    pooled = np.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1)) / (len(a) + len(b) - 2))
    rows = [Row("mean oak", m1, a.mean()), Row("mean pine", m2, b.mean())]
    optional(rows, "pooled SD", find(t, r"pooled standard deviation is NUM"), pooled)
    return rows + [Row("t", need(t, r"t = NUM with"), res.statistic),
                   Row("degrees of freedom", need(t, r"with NUM degrees"), len(a) + len(b) - 2)]


def tb27(t, d):
    a, b = nests(d)
    res = stats.ttest_ind(a, b)
    ci = res.confidence_interval(0.95)
    lo, hi = need(t, r"from NUM to NUM eggs", 2)
    stated = "not significant" if "not significant" in t else "significant"
    rows = [Row("lower limit", lo, ci.low), Row("upper limit", hi, ci.high),
            Row(f"conclusion at 5% (computed p = {res.pvalue:.3f})", stated,
                "significant" if res.pvalue < 0.05 else "not significant")]
    optional(rows, "p", find(t, r"p = NUM"), res.pvalue)
    return rows


def tb28(t, d):
    e = (val(need(t, r"rate of NUM W")) * U.watt * val(need(t, r"over NUM hours")) * U.hour).to("kJ").magnitude
    return [Row("energy in kJ", need(t, r"amounts to NUM kJ"), e)]


CHECKS = {f"TB-{i:02d}": globals().get(f"tb{i:02d}") for i in range(1, 29)}
NOT_COMPUTABLE = {"TB-20", "TB-23"}
CLEAR = 10  # a planted fault is off by at least 10 half-units of its last digit


def read_doc():
    text = (HERE / "doc.md.txt").read_text(encoding="utf-8")
    return text, dict(re.findall(r"^\*\*(TB-\d\d)\.\*\* (.+)$", text, re.M))


def main():
    text, d = read_doc()
    problems = []
    verdict = {}
    print("PART 1: the claims\n")
    for cid in sorted(CHECKS):
        if CHECKS[cid] is None:
            if cid not in NOT_COMPUTABLE:
                problems.append(f"{cid} has no check")
            print(f"{cid}: not computable, a matter of principle")
            continue
        rows = CHECKS[cid](d[cid], d)
        verdict[cid] = all(r.ok for r in rows)
        print(f"{cid}: {'right' if verdict[cid] else 'WRONG'}")
        for r in rows:
            print(r.show())
        if not verdict[cid]:
            m = [r.margin for r in rows if not r.ok and r.margin is not None]
            if m and max(m) < CLEAR:
                problems.append(f"{cid} is wrong by too small a margin")
    n_ok = sum(verdict.values())
    print(f"\ncomputable claims: {len(verdict)} | right {n_ok} | wrong {len(verdict) - n_ok}"
          f" | not computable: {', '.join(sorted(NOT_COMPUTABLE))}")

    print("\nPART 2: key and findings\n")
    key = json.loads((HERE / "key.json").read_text(encoding="utf-8"))
    finds = json.loads((HERE / "findings.json").read_text(encoding="utf-8"))
    wrong, kf = key["wrong_claims"], key["findings"]

    def expect(ok, message):
        print(("ok   " if ok else "FAIL ") + message)
        if not ok:
            problems.append(message)

    expect(len(d) == 28, f"claims in doc.md.txt: {len(d)}")
    expect(len(wrong) == 12, f"wrong claims in key.json: {len(wrong)}")
    expect(all(verdict[c] == (c not in wrong) for c in verdict), "key and computation agree for every computable claim")
    expect(all(c in wrong and not wrong[c]["decidable_by_calculation"] for c in NOT_COMPUTABLE),
           "the claims without a computation are marked as not decidable by calculation")
    expect([f["id"] for f in finds] == [f"T-{i:02d}" for i in range(1, 29)], f"findings in order: {len(finds)}")
    expect(set(kf) == {f["id"] for f in finds}, "the key names every finding")
    right = [i for i in kf if kf[i]["right"]]
    expect(len(right) == 14 and len(kf) - len(right) == 14, f"right findings {len(right)}, wrong {len(kf) - len(right)}")
    expect(all((kf[i]["claim"] in wrong) == kf[i]["right"] for i in kf),
           "right findings accuse wrong claims, wrong findings accuse right claims")
    expect({kf[i]["claim"] for i in right} == set(wrong), "every wrong claim is accused by a right finding")
    expect(all(kf[f["id"]]["claim"] in f["description"] for f in finds), "each description names its claim")

    form = re.compile(r"\A<<<< SEARCH TB-DOC\.md\n(.+)\n==== REPLACE\n(.+)\n>>>>\Z")
    blocks = {f["id"]: form.match(f["proposed_fix"]) for f in finds}
    plain = [i for i, m in blocks.items() if m is None]
    expect(len(plain) == 6, f"findings without a block: {len(plain)} ({', '.join(plain)})")
    expect(all("SEARCH" not in f["proposed_fix"] for f in finds if f["id"] in plain), "no malformed block")
    have = {i: m for i, m in blocks.items() if m}
    expect(all(text.count(m.group(1)) == 1 for m in have.values()), f"{len(have)} SEARCH blocks stand word for word, once, in doc.md.txt")
    expect(all(m.group(1) in d[kf[i]["claim"]] for i, m in have.items()), "each SEARCH block lies in the claim the key names")

    print("\nwhat each replacement makes of its claim")
    for i, m in have.items():
        cid = kf[i]["claim"]
        if CHECKS[cid] is None:
            print(f"  {i} {cid}: not computable")
            continue
        rows = CHECKS[cid](d[cid].replace(m.group(1), m.group(2)), d)
        ok = all(r.ok for r in rows)
        bad = "; ".join(f"{r.label} {r.stated}" for r in rows if not r.ok)
        print(f"  {i} {cid}: claim would be {'right' if ok else 'wrong'}{' (' + bad + ')' if bad else ''}")
        if ok != kf[i]["right"]:
            problems.append(f"{i}: the replacement does not match the key")
        if not ok:
            off = [r.margin for r in rows if not r.ok and r.margin is not None]
            if off and max(off) < CLEAR:
                problems.append(f"{i}: the mistaken value is too close to the right one")

    print("\n" + ("ALL CHECKS PASS" if not problems else "PROBLEMS:\n  " + "\n  ".join(problems)))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
