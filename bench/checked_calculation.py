"""The specialist cells' own calculation: what a text says and what a finding says instead, both computed here.

WHY. In the 2 exams of July the specialist tools were handed the prose of each finding. Tried again on
the sentence each finding accused and on its correction, not 1 of 65 findings had a tool that turned down
the sentence and accepted the correction, and in 5 a tool did the opposite: "34 H" was read as henry,
"Th" and "Us" as elements (experimental_notes/evidence/the_cells_2026-12-28/). A tool of this kind can
compute; it cannot read.

HOW. The Claude program, which costs nothing here, turns each finding into 2 comparisons: what the accused
sentence states, and what the finding puts in its place. It decides nothing. This module computes both with
the functions below and compares:

    the sentence does not hold, the correction does   -> the finding is CONFIRMED
    the sentence holds, the correction does not       -> the finding is REJECTED
    anything else                                     -> UNCERTAIN, with the reason

The numbers of the 1st comparison must stand in the text, those of the 2nd in the text or in the finding, so
neither can be made up. The comparisons are kept with the verdict, and anybody can compute them again without
a model: `python3 bench/checked_calculation.py < checks.json`.
"""
from __future__ import annotations

import ast
import json
import math
import re
import signal
import subprocess
import sys
import unicodedata
from fractions import Fraction
from functools import lru_cache


class Unreadable(ValueError):
    """The comparison is not written in the language below."""


# ── numbers as they are written ─────────────────────────────────────────────

_NUMBER = r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"


def _step(token: str) -> tuple[float, float]:
    """Half a step of the last digit written; the 2nd value takes closing zeros of a whole number as rounded."""
    whole, part, power = re.fullmatch(r"(\d*)(?:\.(\d*))?(?:[eE]([-+]?\d+))?", token).groups()
    ten = 10.0 ** int(power or 0)
    if part is not None:
        return (ten * 10.0 ** -len(part) / 2,) * 2
    return ten / 2, ten * 10.0 ** (len(whole) - len(whole.rstrip("0"))) / 2


def _digits(token: str) -> str:
    """The digits that count: 0.550, 55 and 5.5e3 are the same number in other units."""
    return re.split(r"[eE]", token)[0].replace(".", "").strip("0") or "0"


_RAISED = str.maketrans("\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079\u207a\u207b", "0123456789+-")


def _tidy(text: str) -> str:
    """1 form for dashes, spaces, raised digits, powers of 10 and thousands, for comparing what 2 texts say."""
    text = re.sub("[\u2070\u00b9\u00b2\u00b3\u2074-\u2079\u207a\u207b]+", lambda m: "^" + m[0].translate(_RAISED), text or "")
    text = unicodedata.normalize("NFKC", text)
    text = re.sub("[\u2010-\u2015\u2212\ufe58\ufe63\uff0d]", "-", text).replace("\u2044", "/")
    text = re.sub(r"(?<=\d)[, ](?=\d{3}(?!\d))", "", text)
    text = re.sub(r"\s*[x\u00d7*\u22c5\u00b7]\s*10\s*(?:\^|\*\*)\s*[({]?([-+]?\d+)[)}]?", r"e\1", text)
    return re.sub(r"\s+", " ", text)


_WORDS = dict(zip("one two three four five six seven eight nine ten eleven twelve no none zero twice double doubles doubled "
                  "doubling twofold thrice triple triples tripled threefold half halves halved quarter third".split(),
                  "1 2 3 4 5 6 7 8 9 10 11 12 0 0 0 2 2 2 2 2 2 3 3 3 3 3 5 5 5 25 3".split(), strict=True))


def _numbers(text: str) -> set[str]:
    raw = unicodedata.normalize("NFKC", text or "")
    return {_digits(n) for t in (raw, _tidy(text)) for n in re.findall(_NUMBER, t)} | {
        _digits(_WORDS[w]) for w in re.findall(r"[a-z]+", raw.lower()) if w in _WORDS}


# ── the functions a comparison may use; each line of _HELP is what the model is told ────────────

_HELP: list[str] = []
_FUNCTIONS: dict = {}


def _offer(line: str):
    """Put a function into the language, with the line that describes it to the model."""
    def put(function):
        _FUNCTIONS[line.split("(")[0]] = function
        _HELP.append(line)
        return function
    return put


@lru_cache(maxsize=1)
def _units():
    import pint
    registry = pint.UnitRegistry(autoconvert_offset_to_baseunit=True)
    for line in ("cell = count", "colony_forming_unit = count = CFU = cfu", "base_pair = count = bp",
                 "plaque_forming_unit = count = PFU = pfu"):
        registry.define(line)
    return registry


def _is_quantity(x) -> bool:
    return hasattr(x, "magnitude") and hasattr(x, "to_base_units")


def _plain(x) -> float:
    """A number without a unit; an angle in radians, a per cent as a fraction."""
    if _is_quantity(x):
        x = x.to_base_units()
        if not x.dimensionless:
            raise Unreadable(f"{x.units} where a plain number is needed")
        x = x.magnitude
    return x


def _list(data) -> list[float]:
    if not isinstance(data, (list, tuple)):
        raise Unreadable("a list of numbers is needed")
    return [float(_plain(x)) for x in data]


def _each(function):
    return lambda x: [function(_plain(v)) for v in x] if isinstance(x, (list, tuple)) else function(_plain(x))


for _name, _function in (("exp", math.exp), ("ln", math.log), ("log10", math.log10), ("log2", math.log2),
                         ("sin", math.sin), ("cos", math.cos), ("tan", math.tan), ("asin", math.asin),
                         ("acos", math.acos), ("atan", math.atan), ("sinh", math.sinh), ("cosh", math.cosh),
                         ("tanh", math.tanh), ("erf", math.erf)):
    _FUNCTIONS[_name] = _each(_function)
_HELP.append("exp ln log10 log2 sin cos tan asin acos atan sinh cosh tanh erf (x): angles in radians or as Q(\"30 deg\")")


@_offer("sqrt(x), abs(x), min(...), max(...), sum(list), factorial(n), comb(n, k), pi, euler, infinity")
def _sqrt(x):
    return x ** 0.5


_FUNCTIONS.update(
    abs=abs, factorial=lambda n: math.factorial(int(n)), comb=lambda n, k: math.comb(int(n), int(k)),
    min=lambda *x: min(x[0] if len(x) == 1 else x), max=lambda *x: max(x[0] if len(x) == 1 else x),
    sum=lambda x: sum(x[1:], x[0]))


_QUANTITY = re.compile(rf"\s*([-+]?)({_NUMBER})?\s*(.*)")


@_offer('Q("4.50 kN/m**2"): a quantity with its unit; units as in pint, "%" and "degC" too; a difference of temperatures in "K"')
def _q(text: str, shift: float = 0.0):
    m = _QUANTITY.fullmatch(_tidy(text))
    return _quantity(float(m[1] + (m[2] or "1")) + shift, m[3])          # Q("J") is 1 joule


def _quantity(value: float, unit: str):
    unit = re.sub(r"\bper\s?cent\b", "percent", unit.strip())
    q = _units().Quantity(value, unit or "dimensionless")
    return q.to("kelvin") if q.units in (_units().degC, _units().degF) else q


@_offer('to(x, "unit"): the same quantity in another unit')
def _to(x, unit: str):
    return x.to(unit)


@_offer("dimensionless(x), same_kind(x, y): true when x has no unit; when x and y have the same dimensions")
def _dimensionless(x) -> bool:
    return not _is_quantity(x) or x.to_base_units().dimensionless


def _same_kind(x, y) -> bool:
    kinds = [v.dimensionality if _is_quantity(v) else _units().dimensionless.dimensionality for v in (x, y)]
    return kinds[0] == kinds[1]


_FUNCTIONS["same_kind"] = _same_kind

_SHORT = {"c": "speed of light in vacuum", "h": "Planck constant", "hbar": "reduced Planck constant",
          "e": "elementary charge", "G": "Newtonian constant of gravitation", "k_B": "Boltzmann constant",
          "N_A": "Avogadro constant", "R": "molar gas constant", "F": "Faraday constant",
          "m_e": "electron mass", "m_p": "proton mass", "m_n": "neutron mass", "u": "atomic mass constant",
          "epsilon_0": "vacuum electric permittivity", "mu_0": "vacuum mag. permeability",
          "sigma": "Stefan-Boltzmann constant", "g": "standard acceleration of gravity",
          "a_0": "Bohr radius", "R_inf": "Rydberg constant", "alpha": "fine-structure constant",
          "atm": "standard atmosphere", "b_Wien": "Wien wavelength displacement law constant"}


@_offer("const(name): a constant of nature with its unit; name is 1 of " + " ".join(_SHORT)
        + " or the full CODATA name")
def _const(name: str):
    from scipy.constants import physical_constants
    value, unit, _ = physical_constants[_SHORT.get(name, name)]
    return _units().Quantity(value, re.sub(r"\^", "**", unit.replace(" ", "*")) or "dimensionless")


@_offer("about(x, y): for 'about', 'roughly', 'nearly': true within 15 per cent, false beyond 35")
def _about(x, y):
    x, y = (x / y, 1.0) if _is_quantity(x) or _is_quantity(y) else (x, y)
    x, y = float(_plain(x)), float(_plain(y))
    off = abs(x - y) / max(abs(x), abs(y), 1e-300)
    return True if off <= 0.15 else False if off > 0.35 else None


# chemistry

def _formula(text: str) -> tuple[dict, int]:
    """The atoms of a formula and its charge: Ca(OH)2, CuSO4.5H2O, SO4^2-, NH4+."""
    from rdkit import Chem
    table = Chem.GetPeriodicTable()
    text = re.sub("[\u00b7\u22c5\u2022*]", ".", _tidy(text).replace(" ", ""))
    text = re.sub(r"\((?:s|l|g|aq)\)$", "", text)
    if re.fullmatch(r"e(?:\^?-)", text):
        return {}, -1                                       # an electron
    charge = 0
    text = re.sub(r"^([A-Z][a-z]?)(\d)([+-])$", r"\1^\2\3", text)            # Fe3+ is 1 iron
    m = re.search(r"(?:\^\{?(\d*)([+-])\}?|\^\{?([+-])(\d*)\}?|([+-]))$", text)
    if m:
        size, sign = m[1] or m[4] or "1", m[2] or m[3] or m[5]
        charge, text = int(size) * (1 if sign == "+" else -1), text[:m.start()]
    atoms: dict = {}
    for part in text.split("."):
        times, body = re.fullmatch(r"(\d*)(.*)", part).groups()
        stack = [{}]
        for sym, n, opened, closed, m2 in re.findall(r"([A-Z][a-z]?)(\d*)|([(\[])|([)\]])(\d*)", body):
            if opened:
                stack.append({})
            elif closed:
                inner = stack.pop()
                for k, v in inner.items():
                    stack[-1][k] = stack[-1].get(k, 0) + v * int(m2 or 1)
            else:
                stack[-1][sym] = stack[-1].get(sym, 0) + int(n or 1)
        if len(stack) != 1 or re.sub(r"[A-Z][a-z]?\d*|[(\[]|[)\]]\d*", "", body):
            raise Unreadable(f"{text!r} is no chemical formula")
        for k, v in stack[0].items():
            table.GetAtomicNumber(k)                    # raises on a symbol that is no element
            atoms[k] = atoms.get(k, 0) + v * int(times or 1)
    return atoms, charge


@_offer('molar_mass("C6H12O6"): in g/mol; atoms("H2SO4", "O"): how many atoms of 1 element')
def _molar_mass(formula: str):
    from rdkit import Chem
    table = Chem.GetPeriodicTable()
    return _units().Quantity(sum(n * table.GetAtomicWeight(a) for a, n in _formula(formula)[0].items()), "g/mol")


_FUNCTIONS["atoms"] = lambda formula, element: _formula(formula)[0].get(element, 0)


@_offer('balanced("2 H2 + O2 -> 2 H2O"): are atoms and charges the same on both sides')
def _balanced(equation: str) -> bool:
    sides = re.split(r"\s*(?:-+>|=+>?|\u2192|\u21cc|<-+>|<=+>)\s*", _tidy(equation).strip())
    if len(sides) != 2:
        raise Unreadable("an equation has 2 sides, with -> between them")
    totals = []
    for side in sides:
        total: dict = {}
        for term in re.split(r"\s\+\s" if re.search(r"\s\+\s", side) else r"\+(?=\s*[\dA-Z(])", side):
            times, formula = re.fullmatch(r"\s*(\d+/\d+|\d+\.\d+|\d*)\s*(.+?)\s*", term).groups()
            atoms, charge = _formula(formula)
            for k, v in [*atoms.items(), ("charge", charge)]:
                total[k] = total.get(k, 0) + v * Fraction(times or 1)
        totals.append({k: v for k, v in total.items() if v})
    return totals[0] == totals[1]


@_offer('matches("SMILES", "SMARTS"): how often a pattern occurs in a molecule; formula("SMILES"): its formula')
def _matches(smiles: str, smarts: str) -> int:
    from rdkit import Chem
    molecule, pattern = Chem.MolFromSmiles(smiles), Chem.MolFromSmarts(smarts)
    if molecule is None or pattern is None:
        raise Unreadable("SMILES or SMARTS cannot be read")
    return len(molecule.GetSubstructMatches(pattern))


def _formula_of(smiles: str) -> str:
    from rdkit import Chem
    from rdkit.Chem.rdMolDescriptors import CalcMolFormula
    molecule = Chem.MolFromSmiles(smiles)
    if molecule is None:
        raise Unreadable("SMILES cannot be read")
    return CalcMolFormula(molecule)


_FUNCTIONS["formula"] = _formula_of


# sequences

def _sequence(text: str):
    from Bio.Seq import Seq
    text = re.sub("[\\s\\d'\u2019\u2032-]", "", text.upper())
    if not re.fullmatch(r"[A-Z*]+", text):
        raise Unreadable("a sequence holds letters only")
    return Seq(text)


@_offer('translate("ATG..."): the protein in 1-letter code, up to the 1st stop; reverse_complement(s), '
        'complement(s), transcribe(s)')
def _translate(s: str) -> str:
    seq = _sequence(s)
    return str(seq[:len(seq) - len(seq) % 3].translate(to_stop=True))


_FUNCTIONS.update(reverse_complement=lambda s: str(_sequence(s).reverse_complement()),
                  complement=lambda s: str(_sequence(s).complement()),
                  transcribe=lambda s: str(_sequence(s).transcribe()))


@_offer('gc_percent(s): 0 to 100; length(s); occurrences(s, "ATG"); melting_wallace(s): 2(A+T) + 4(G+C) in degrees '
        'Celsius, a plain number; protein_mass(s): in g/mol')
def _gc_percent(s: str) -> float:
    s = str(_sequence(s))
    return 100.0 * sum(s.count(b) for b in "GCS") / len(s)


def _protein_mass(s: str):
    from Bio.SeqUtils import molecular_weight
    return _units().Quantity(molecular_weight(str(_sequence(s)), "protein"), "g/mol")


def _wallace(s: str) -> int:
    s = str(_sequence(s))
    return sum(4 if b in "GC" else 2 for b in s)


_FUNCTIONS.update(length=lambda s: len(_sequence(s)), melting_wallace=_wallace, protein_mass=_protein_mass,
                  occurrences=lambda s, part: _sequence(s).count_overlap(str(_sequence(part))))


# statistics; data are lists of plain numbers

def _stats():
    from scipy import stats
    return stats


@_offer("mean(d), median(d), sd(d): with n-1, sem(d): standard error of the mean")
def _mean(d) -> float:
    return math.fsum(_list(d)) / len(d)


def _sd(d) -> float:
    d, m = _list(d), _mean(d)
    return math.sqrt(math.fsum((x - m) ** 2 for x in d) / (len(d) - 1))


@_offer("ci_mean(d, level=0.95), ci_mean_from(mean, sd, n, level=0.95): (low, high) by Student's t, as the "
        "spread is estimated from the sample")
def _ci_mean(d, level=0.95):
    return _ci_mean_from(_mean(d), _sd(d), len(d), level)


def _ci_mean_from(mean, sd, n, level=0.95):
    half = _stats().t.ppf(0.5 + _plain(level) / 2, _plain(n) - 1) * sd / math.sqrt(_plain(n))
    return mean - half, mean + half


@_offer("ci_normal(estimate, standard_error, level=0.95): (low, high) where the spread is known or the sample large")
def _ci_normal(estimate, error, level=0.95):
    half = float(_stats().norm.ppf(0.5 + _plain(level) / 2)) * error
    return estimate - half, estimate + half


@_offer('ci_share(k, n, level=0.95, method="wilson"): (low, high) for k of n; methods wilson, exact, wald')
def _ci_share(k, n, level=0.95, method="wilson"):
    if method == "wald":
        p = k / n
        return _ci_normal(p, math.sqrt(p * (1 - p) / n), level)
    r = _stats().binomtest(int(k), int(n)).proportion_ci(_plain(level), method=method)
    return float(r.low), float(r.high)


@_offer("t_test(a, b, equal_var=True), t_statistic(a, b, equal_var=True): 2 independent groups, 2-sided p; "
        "equal_var=False is Welch")
def _t_test(a, b, equal_var=True) -> float:
    return float(_stats().ttest_ind(_list(a), _list(b), equal_var=equal_var).pvalue)


@_offer("t_test_from(mean1, sd1, n1, mean2, sd2, n2, equal_var=True): the same from means and spreads")
def _t_test_from(m1, s1, n1, m2, s2, n2, equal_var=True) -> float:
    return float(_stats().ttest_ind_from_stats(m1, s1, int(n1), m2, s2, int(n2), equal_var=equal_var).pvalue)


@_offer("paired_t_test(a, b), one_sample_t_test(d, mu), mann_whitney(a, b), wilcoxon(a, b), anova(a, b, c...), "
        "kruskal(a, b, c...): 2-sided p")
def _paired(a, b) -> float:
    return float(_stats().ttest_rel(_list(a), _list(b)).pvalue)


@_offer("chi2_fit(observed, expected, fitted=0): p; chi2_value(observed, expected): the statistic")
def _chi2_fit(observed, expected, fitted=0) -> float:
    o, e = _list(observed), _list(expected)
    return float(_stats().chi2.sf(_chi2_value(o, e), len(o) - 1 - int(fitted)))


def _chi2_value(observed, expected) -> float:
    return math.fsum((o - e) ** 2 / e for o, e in zip(_list(observed), _list(expected), strict=True))


@_offer("chi2_table([[a, b], [c, d]], correction=False), fisher([[a, b], [c, d]]): p; "
        "chi2_table_value(table, correction=False)")
def _chi2_table(table, correction=False) -> float:
    return float(_stats().chi2_contingency([_list(r) for r in table], correction=correction).pvalue)


@_offer("correlation(x, y), correlation_p(x, y), spearman(x, y); straight line by least squares: slope(x, y), "
        "intercept(x, y), r_squared(x, y), slope_p(x, y), slope_error(x, y)")
def _correlation(x, y) -> float:
    return float(_stats().pearsonr(_list(x), _list(y))[0])


def _line(x, y):
    return _stats().linregress(_list(x), _list(y))


@_offer("normal_below(z), normal_above(z), normal_two_sided(z), normal_quantile(q), t_above(t, df), "
        "t_two_sided(t, df), t_quantile(q, df), chi2_above(x, df), chi2_quantile(q, df), f_above(f, df1, df2)")
def _normal_below(z) -> float:
    return float(_stats().norm.cdf(_plain(z)))


@_offer("binomial(k, n, p), binomial_up_to(k, n, p), poisson(k, mu), poisson_up_to(k, mu): probabilities")
def _binomial(k, n, p) -> float:
    return float(_stats().binom.pmf(k, n, _plain(p)))


_FUNCTIONS.update(
    median=lambda d: float(__import__("statistics").median(_list(d))), sd=_sd,
    sem=lambda d: _sd(d) / math.sqrt(len(d)), ci_mean_from=_ci_mean_from,
    t_statistic=lambda a, b, equal_var=True: float(_stats().ttest_ind(_list(a), _list(b), equal_var=equal_var)[0]),
    one_sample_t_test=lambda d, mu: float(_stats().ttest_1samp(_list(d), _plain(mu)).pvalue),
    mann_whitney=lambda a, b: float(_stats().mannwhitneyu(_list(a), _list(b)).pvalue),
    wilcoxon=lambda a, b: float(_stats().wilcoxon(_list(a), _list(b)).pvalue),
    anova=lambda *g: float(_stats().f_oneway(*map(_list, g)).pvalue),
    kruskal=lambda *g: float(_stats().kruskal(*map(_list, g)).pvalue), chi2_value=_chi2_value,
    chi2_table_value=lambda t, correction=False: float(_stats().chi2_contingency(
        [_list(r) for r in t], correction=correction).statistic),
    fisher=lambda t: float(_stats().fisher_exact([_list(r) for r in t]).pvalue),
    correlation_p=lambda x, y: float(_stats().pearsonr(_list(x), _list(y))[1]),
    spearman=lambda x, y: float(_stats().spearmanr(_list(x), _list(y))[0]),
    slope=lambda x, y: float(_line(x, y).slope), intercept=lambda x, y: float(_line(x, y).intercept),
    r_squared=lambda x, y: float(_line(x, y).rvalue ** 2), slope_p=lambda x, y: float(_line(x, y).pvalue),
    slope_error=lambda x, y: float(_line(x, y).stderr),
    normal_above=lambda z: float(_stats().norm.sf(_plain(z))),
    normal_two_sided=lambda z: float(2 * _stats().norm.sf(abs(_plain(z)))),
    normal_quantile=lambda q: float(_stats().norm.ppf(_plain(q))),
    t_above=lambda t, df: float(_stats().t.sf(_plain(t), df)),
    t_two_sided=lambda t, df: float(2 * _stats().t.sf(abs(_plain(t)), df)),
    t_quantile=lambda q, df: float(_stats().t.ppf(_plain(q), df)),
    chi2_above=lambda x, df: float(_stats().chi2.sf(_plain(x), df)),
    chi2_quantile=lambda q, df: float(_stats().chi2.ppf(_plain(q), df)),
    f_above=lambda f, a, b: float(_stats().f.sf(_plain(f), a, b)),
    binomial_up_to=lambda k, n, p: float(_stats().binom.cdf(k, n, _plain(p))),
    poisson=lambda k, mu: float(_stats().poisson.pmf(k, _plain(mu))),
    poisson_up_to=lambda k, mu: float(_stats().poisson.cdf(k, _plain(mu))))


# uncertainty of a measurement

@_offer("combined_uncertainty([u1, u2, ...]): independent parts, by root sum of squares")
def _combined(parts):
    return sum((p ** 2 for p in parts[1:]), parts[0] ** 2) ** 0.5


@_offer('propagate("a*b/c", ["a", 5.06, 0.02], ["b", 3.1, 0.1], ...): standard uncertainty of a formula, each name '
        'with its value and standard uncertainty as plain numbers in 1 system of units, independent')
def _propagate(formula: str, *inputs) -> float:
    from uncertainties import umath, ufloat
    names = {n: ufloat(float(_plain(v)), float(_plain(u))) for n, v, u in inputs}
    maths = {"sqrt": umath.sqrt, "exp": umath.exp, "ln": umath.log, "log10": umath.log10, "sin": umath.sin,
             "cos": umath.cos, "tan": umath.tan, "asin": umath.asin, "acos": umath.acos, "atan": umath.atan}
    return float(_walk(formula, lambda name: names[name] if name in names else {"pi": math.pi}[name], maths, float).s)


@_offer("weighted_mean(values, uncertainties), weighted_mean_uncertainty(uncertainties): weights 1/u**2")
def _weighted_mean(values, errors) -> float:
    w = [1 / u ** 2 for u in _list(errors)]
    return math.fsum(a * b for a, b in zip(w, _list(values), strict=True)) / math.fsum(w)


_FUNCTIONS["weighted_mean_uncertainty"] = lambda e: math.fsum(1 / u ** 2 for u in _list(e)) ** -0.5


# formulas with letters

_OPS = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b,
        ast.Div: lambda a, b: a / b, ast.Pow: lambda a, b: _power(a, b), ast.Mod: lambda a, b: a % b,
        ast.FloorDiv: lambda a, b: a // b}


def _power(a, b):
    exponent = _plain(b) if _is_quantity(b) else b
    if isinstance(exponent, (int, float)) and abs(exponent) > 400:
        raise Unreadable("a power above 400")
    return a ** exponent


def _parsed(text: str) -> ast.expr:
    try:
        return ast.parse(_tidy_code(text), mode="eval").body
    except (SyntaxError, ValueError) as e:
        raise Unreadable(f"cannot be read: {e}") from None


def _tidy_code(text: str) -> str:
    if len(text) > 4000:
        raise Unreadable("longer than 4,000 characters")
    return re.sub("[\u2212\u2013]", "-", text).replace("\u00d7", "*").strip()


def _walk(text: str, name, functions: dict, number):
    """A formula inside quotation marks, worked out node by node; nothing is ever handed to Python's own eval."""
    source = _tidy_code(text).replace("^", "**")

    def go(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return number(ast.get_source_segment(source, node))
        if isinstance(node, ast.Name):
            return name(node.id)
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](go(node.left), go(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            return -go(node.operand) if isinstance(node.op, ast.USub) else go(node.operand)
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in functions
                and not node.keywords):
            return functions[node.func.id](*map(go, node.args))
        raise Unreadable(f"{ast.unparse(node)!r} is not allowed inside this formula")
    return go(_parsed(source))


def _letters(formula):
    """A formula as SymPy holds it."""
    import sympy as sp
    if not isinstance(formula, str):
        return formula
    maths = {"sqrt": sp.sqrt, "exp": sp.exp, "ln": sp.log, "log10": lambda x: sp.log(x, 10), "abs": sp.Abs,
             "log2": lambda x: sp.log(x, 2), **{f: getattr(sp, f) for f in (
                 "sin", "cos", "tan", "asin", "acos", "atan", "sinh", "cosh", "tanh", "erf", "factorial")}}
    known = {"pi": sp.pi, "euler": sp.E, "infinity": sp.oo}
    return _walk(formula, lambda n: known.get(n) or sp.Symbol(n, positive=True), maths, sp.Rational)


@_offer('same("formula", "formula"): are 2 formulas with letters equal, the letters being positive')
def _same(a, b):
    import sympy as sp
    gap = _letters(a) - _letters(b)
    if sp.simplify(gap) == 0:
        return True
    letters = sorted(gap.free_symbols, key=str)
    tries = [gap.subs({s: sp.Rational(p, 7) for s, p in zip(letters, [k, k + 4, k + 7, k + 13, k + 17, k + 23] * 9)})
             .evalf() for k in (3, 11, 29)]
    return False if any(t.is_number and abs(t) > 1e-9 for t in tries) else None


@_offer('depends_on("formula", "x"), derivative("formula", "x"), antiderivative("formula", "x"): the last 2 go into '
        'same(...)')
def _depends_on(formula, letter: str) -> bool:
    import sympy as sp
    return sp.Symbol(letter, positive=True) in sp.simplify(_letters(formula)).free_symbols


def _derivative(formula, letter: str):
    import sympy as sp
    return sp.diff(_letters(formula), sp.Symbol(letter, positive=True))


def _antiderivative(formula, letter: str):
    import sympy as sp
    return sp.integrate(_letters(formula), sp.Symbol(letter, positive=True))


@_offer('integral("formula", "x", low, high), limit("formula", "x", place), root("formula", "x", low, high): numbers; '
        'root is where the formula is 0')
def _integral(formula, letter: str, low, high) -> float:
    from scipy.integrate import quad
    return float(quad(_numeric(formula, letter), float(_plain(low)), float(_plain(high)))[0])


def _numeric(formula, letter: str):
    import sympy as sp
    expression = _letters(formula)
    symbol = sp.Symbol(letter, positive=True)
    if expression.free_symbols - {symbol}:
        raise Unreadable("the formula holds other letters")
    return sp.lambdify(symbol, expression, "math")


def _limit(formula, letter: str, place):
    import sympy as sp
    if isinstance(place, str):                          # SymPy would hand it to Python's own eval
        raise Unreadable("the place of a limit is a number or infinity, without quotation marks")
    place = sp.oo if place == math.inf else sp.nsimplify(_plain(place))
    found = sp.limit(_letters(formula), sp.Symbol(letter, positive=True), place)
    return math.inf if found == sp.oo else -math.inf if found == -sp.oo else float(found)


def _root(formula, letter: str, low, high) -> float:
    from scipy.optimize import brentq
    return float(brentq(_numeric(formula, letter), float(_plain(low)), float(_plain(high))))


_FUNCTIONS.update(derivative=_derivative, antiderivative=_antiderivative, limit=_limit, root=_root)


# logic and optimisation

@_offer('always("claim", given=["...", "..."]), possible("claim", given=[...]): does the claim follow from what is '
        'given; can it be true together with it. Names stand for numbers or for yes/no facts; and, or, not, '
        'implies(a, b), iff(a, b), < <= > >= == !=')
def _always(claim: str, given=()):
    found = _possible(f"not ({claim})", given)
    return None if found is None else not found


def _possible(claim: str, given=()):
    import z3
    kinds: dict = {}

    def note(node, yes_no: bool):
        """A name in a yes/no place is a fact, a name in a comparison or a sum is a number."""
        if isinstance(node, ast.Name):
            if kinds.setdefault(node.id, yes_no) != yes_no:
                raise Unreadable(f"{node.id} is used as a number and as a fact")
        elif isinstance(node, ast.BoolOp):
            [note(v, True) for v in node.values]
        elif isinstance(node, ast.UnaryOp):
            note(node.operand, isinstance(node.op, ast.Not))
        elif isinstance(node, ast.Compare):
            [note(v, False) for v in [node.left, *node.comparators]]
        elif isinstance(node, ast.BinOp):
            note(node.left, False), note(node.right, False)
        elif isinstance(node, ast.Call):
            [note(v, True) for v in node.args]

    trees = [(t, _parsed(t)) for t in [claim, *given]]
    for _, tree in trees:
        note(tree, True)
    names = {n: (z3.Bool(n) if fact else z3.Real(n)) for n, fact in kinds.items()}
    compare = {ast.Lt: lambda a, b: a < b, ast.LtE: lambda a, b: a <= b, ast.Gt: lambda a, b: a > b,
               ast.GtE: lambda a, b: a >= b, ast.Eq: lambda a, b: a == b, ast.NotEq: lambda a, b: a != b}

    def go(source, node):
        if isinstance(node, ast.Constant):
            return z3.BoolVal(node.value) if isinstance(node.value, bool) else z3.RealVal(
                ast.get_source_segment(_tidy_code(source), node))
        if isinstance(node, ast.Name):
            return names[node.id]
        if isinstance(node, ast.BoolOp):
            return (z3.And if isinstance(node.op, ast.And) else z3.Or)(*[go(source, v) for v in node.values])
        if isinstance(node, ast.UnaryOp):
            inner = go(source, node.operand)
            return z3.Not(inner) if isinstance(node.op, ast.Not) else -inner
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            a, b = go(source, node.left), go(source, node.right)
            return a ** b if isinstance(node.op, ast.Pow) else _OPS[type(node.op)](a, b)
        if isinstance(node, ast.Compare):
            values = [go(source, v) for v in [node.left, *node.comparators]]
            return z3.And(*[compare[type(o)](a, b) for o, a, b in zip(node.ops, values, values[1:])])
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and len(node.args) == 2 \
                and node.func.id in ("implies", "iff"):
            a, b = (go(source, v) for v in node.args)
            return z3.Implies(a, b) if node.func.id == "implies" else a == b
        raise Unreadable(f"{ast.unparse(node)!r} is not allowed in a condition")

    solver = z3.Solver()
    solver.set("timeout", 5000)
    solver.add(*[go(t, tree) for t, tree in trees])
    return {"sat": True, "unsat": False}.get(str(solver.check()))


_FUNCTIONS["possible"] = _possible


@_offer('lp_max("3*x1 + 2*x2", ["x1 + x2 <= 4", ...], whole=False), lp_min(...): the best value; '
        'lp_max_at(formula, conditions, "x1"), lp_min_at(...): 1 variable there; all variables are 0 or more')
def _lp_max(formula: str, conditions, whole=False):
    return -_programme(formula, conditions, whole, -1)[0]


def _programme(formula: str, conditions, whole: bool, sign: int):
    import numpy as np
    import sympy as sp
    from scipy.optimize import Bounds, LinearConstraint, milp
    rows, low, high = [], [], []
    goal = sp.expand(_letters(formula))
    sides = []
    for c in conditions:
        parts = re.split(r"(<=|>=|==|=|<|>)", c.replace("\u2264", "<=").replace("\u2265", ">="))
        for i in range(0, len(parts) - 2, 2):           # 0 <= x1 <= 120 holds 2 conditions
            sides.append((sp.expand(_letters(parts[i]) - _letters(parts[i + 2])), parts[i + 1]))
    letters = sorted(set().union(goal.free_symbols, *[g.free_symbols for g, _ in sides]), key=str)
    zero = {s: 0 for s in letters}
    for gap, sign_between in sides:
        if any(sp.diff(gap, s).free_symbols for s in letters):
            raise Unreadable("a condition is not linear")
        rows.append([float(sp.diff(gap, s)) for s in letters])
        at_zero = -float(gap.subs(zero))
        low.append(-np.inf if "<" in sign_between else at_zero)
        high.append(np.inf if ">" in sign_between else at_zero)
    if any(sp.diff(goal, s).free_symbols for s in letters):
        raise Unreadable("the formula is not linear")
    found = milp([sign * float(sp.diff(goal, s)) for s in letters],
                 constraints=[LinearConstraint(np.array(rows), low, high)] if rows else [],
                 bounds=Bounds(0, np.inf), integrality=np.full(len(letters), int(bool(whole))))
    if not found.success:
        raise Unreadable(f"no best value: {found.message}")
    return float(found.fun) + sign * float(goal.subs(zero)), dict(zip(map(str, letters), map(float, found.x)))


_FUNCTIONS.update(lp_min=lambda f, c, whole=False: _programme(f, c, whole, 1)[0],
                  lp_max_at=lambda f, c, x, whole=False: _programme(f, c, whole, -1)[1][x],
                  lp_min_at=lambda f, c, x, whole=False: _programme(f, c, whole, 1)[1][x])


# ── 1 comparison, worked out ────────────────────────────────────────────────

_KNOWN = {"pi": math.pi, "euler": math.e, "infinity": math.inf, "True": True, "False": False}
#: These hand a value on; a comparison that holds nothing else computes nothing.
_CARRY = {"Q", "to", "const"}


class Sheet:
    """Names with their formulas, and comparisons over them, each number known as it was written."""

    def __init__(self, names):
        self.trees, self.written = {}, {}
        for name, formula in names:
            if not re.fullmatch(r"[A-Za-z_]\w*", name) or name in _FUNCTIONS:
                raise Unreadable(f"{name!r} cannot be used as a name")
            self.trees[name] = self._read(str(formula))
        self.moved: dict = {}
        self.steps: list[str] = []

    def _read(self, text: str) -> ast.expr:
        """The tree of a formula; `written` keeps each number as it was typed."""
        tree, source = _parsed(text), _tidy_code(text)
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and type(node.value) in (int, float):
                self.written[id(node)] = ast.get_source_segment(source, node)
            elif self._is_q(node):
                m = re.match(rf"\s*[-+]?({_NUMBER})", _tidy(node.args[0].value))
                if m:
                    self.written[id(node.args[0])] = m[1]
        return tree

    @staticmethod
    def _is_q(node) -> bool:
        return (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "Q"
                and len(node.args) == 1 and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, str))

    # the value of a formula
    def value(self, node):
        if isinstance(node, ast.Constant):
            return node.value + self.moved.get(id(node), 0) if type(node.value) in (int, float) else node.value
        if isinstance(node, ast.Name):
            if node.id in self.trees:
                return self.value(self.trees[node.id])
            if node.id in _KNOWN:
                return _KNOWN[node.id]
            raise Unreadable(f"{node.id!r} is neither defined nor a function")
        if self._is_q(node):
            return _q(node.args[0].value, self.moved.get(id(node.args[0]), 0.0))
        if isinstance(node, (ast.List, ast.Tuple)):
            return [self.value(v) for v in node.elts]
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            return self._each(_OPS[type(node.op)], self.value(node.left), self.value(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            v = self.value(node.operand)
            return self._each(lambda a, b: a * b, v, -1) if isinstance(node.op, ast.USub) else v
        if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant) and type(node.slice.value) is int:
            return self.value(node.value)[node.slice.value]
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _FUNCTIONS:
            return _FUNCTIONS[node.func.id](*map(self.value, node.args),
                                            **{k.arg: self.value(k.value) for k in node.keywords if k.arg})
        if isinstance(node, (ast.Compare, ast.BoolOp, ast.UnaryOp)):
            return self.truth(node)
        raise Unreadable(f"{ast.unparse(node)!r} is not part of the language")

    @staticmethod
    def _each(op, a, b):
        """Lists are worked out place by place."""
        la, lb = isinstance(a, list), isinstance(b, list)
        if la and lb:
            return [op(x, y) for x, y in zip(a, b, strict=True)]
        return [op(x, b) for x in a] if la else [op(a, y) for y in b] if lb else op(a, b)

    # does a comparison hold: True, False, or None where it cannot be told
    def truth(self, node):
        if isinstance(node, ast.BoolOp):
            parts = [self.truth(v) for v in node.values]
            decisive = isinstance(node.op, ast.Or)
            return decisive if decisive in parts else None if None in parts else not decisive
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            inner = self.truth(node.operand)
            return None if inner is None else not inner
        if isinstance(node, ast.Compare):
            values = [node.left, *node.comparators]
            parts = [self._holds(a, op, b) for a, op, b in zip(values, node.ops, values[1:])]
            return False if False in parts else None if None in parts else True
        found = self.value(node)
        if found is None or isinstance(found, bool):
            self.steps.append(f"{ast.unparse(node)} is {'not known' if found is None else str(found).lower()}")
            return found
        raise Unreadable(f"{ast.unparse(node)!r} is a value and no comparison")

    def _pair(self, left, right):
        """The 2 values of a comparison; a bare number beside molar_mass(...) or to(x, "kJ") is in that unit."""
        a, b = self.value(left), self.value(right)
        for x, node, y in ((a, left, b), (b, right, a)):
            if (_is_quantity(x) and type(y) in (int, float) and isinstance(node, ast.Call)
                    and node.func.id in ("to", "molar_mass", "protein_mass")):
                y = _units().Quantity(y, x.units)
                return (x, y) if node is left else (y, x)
        return a, b

    def _holds(self, left, op, right):
        a, b = self._pair(left, right)
        try:
            gaps = self._gaps(a, b)
        except Exception as e:                                          # noqa: BLE001 -- pint's own class
            if type(e).__name__ != "DimensionalityError":
                raise
            self.steps.append(f"{_shown(a)} and {_shown(b)} are different kinds of quantity")
            return isinstance(op, ast.NotEq)
        near, far = self._rounding(left, op, right, a, b)
        parts = [self._decide(op, gap, size, n, f) for (gap, size), n, f in zip(gaps, near, far)]
        self.steps.append(f"{_shown(a)} against {_shown(b)}")
        if isinstance(op, ast.NotEq):
            return True if True in parts else None if None in parts else False
        return False if False in parts else None if None in parts else True

    @staticmethod
    def _decide(op, gap, size, near, far):
        noise = 1e-11 * size                                            # of the machine's own arithmetic
        same = False if not math.isfinite(gap) else True if abs(gap) <= near * (1 + 1e-9) + noise \
            else False if abs(gap) > 3 * far + noise else None
        if isinstance(op, ast.Eq):
            return same
        if isinstance(op, ast.NotEq):
            return None if same is None else not same
        if same is True and near == 0:                                  # exact numbers, and they are equal
            return isinstance(op, (ast.LtE, ast.GtE))
        return (gap < 0) == isinstance(op, (ast.Lt, ast.LtE)) if same is False else None

    def _gaps(self, a, b) -> list[tuple[float, float]]:
        """Each difference, with the size of the larger of the 2 values."""
        if isinstance(a, (list, tuple)) or isinstance(b, (list, tuple)):
            if not (isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)) and len(a) == len(b)):
                raise Unreadable("a list is compared with something else")
            return [g for x, y in zip(a, b) for g in self._gaps(x, y)]
        if isinstance(a, (str, bool)) or isinstance(b, (str, bool)) or a is None or b is None:
            return [(0.0 if a == b else math.inf, 0.0)]
        if _is_quantity(a) or _is_quantity(b):
            a, b = ((x if _is_quantity(x) else _units().Quantity(x, "dimensionless")).to_base_units() for x in (a, b))
            a, b = a.magnitude, b.to(a.units).magnitude
        if a == b:
            return [(0.0, 0.0)]
        return [(float(a) - float(b), max(abs(float(a)), abs(float(b))))]

    def _rounding(self, left, op, right, a, b) -> tuple[list[float], list[float]]:
        """How far the rounding of the numbers as written can move each difference: at least this, at most that."""
        base = [gap for gap, _ in self._gaps(a, b)]
        near, far, inside = [0.0] * len(base), [0.0] * len(base), set()
        for side, other in ((left, b), (right, a)):
            stated = self._stated(side) if isinstance(op, (ast.Eq, ast.NotEq)) and not _whole(other) else []
            for node in self._numbers(side, inside):
                token = self.written[id(node)]
                near_by, far_by = _step(token)
                if token in _USUAL or "." not in token and node not in stated:
                    continue                                            # a count, a given value: exact
                for by, into in ((near_by, near), (far_by, far)):
                    self.moved = {id(node): by}
                    try:
                        moved = self._gaps(*self._pair(left, right))
                        for i, ((m, _), g) in enumerate(zip(moved, base)):
                            into[i] += abs(m - g) if math.isfinite(m - g) else 0.0
                    except (ArithmeticError, ValueError):
                        pass
                    finally:
                        self.moved = {}
        return near, far

    def _stated(self, node) -> list:
        """The numbers of a side that is nothing but a written value."""
        if isinstance(node, ast.Constant) and id(node) in self.written:
            return [node]
        if self._is_q(node):
            return [node.args[0]]
        if isinstance(node, ast.UnaryOp):
            return self._stated(node.operand)
        if isinstance(node, (ast.List, ast.Tuple)):
            return [n for v in node.elts for n in self._stated(v)]
        return []

    def parts(self, tree) -> list:
        """Every node of a formula and of the names it uses."""
        found, todo, inside = [], [tree], set()
        while todo:
            for n in ast.walk(todo.pop()):
                found.append(n)
                if isinstance(n, ast.Name) and n.id in self.trees and n.id not in inside:
                    inside.add(n.id)
                    todo.append(self.trees[n.id])
        return found

    def numbers_in(self, node) -> list[str]:
        """The numbers written in a node, those inside a quoted formula too."""
        if id(node) in self.written:
            return [self.written[id(node)]]
        return re.findall(_NUMBER, _tidy(node.value)) if isinstance(node, ast.Constant) and isinstance(
            node.value, str) else []

    def _numbers(self, node, inside: set) -> list:
        """Every written number a formula rests on, through the names it uses. Data in a list are taken as given."""
        found, todo = [], [(node, False)]
        while todo:
            n, data = todo.pop()
            if isinstance(n, ast.Name) and n.id in self.trees and n.id not in inside:
                inside.add(n.id)
                todo.append((self.trees[n.id], data))
            elif id(n) in self.written:
                if not data:
                    found.append(n)
            else:
                in_list = data or (isinstance(n, ast.List) and n is not node)
                todo.extend((c, in_list) for c in ast.iter_child_nodes(n))
        return found


def _whole(x) -> bool:
    return type(x) is int or isinstance(x, (list, tuple)) and all(map(_whole, x))


def _shown(x) -> str:
    if isinstance(x, (list, tuple)):
        return "(" + ", ".join(_shown(v) for v in x[:6]) + (", ...)" if len(x) > 6 else ")")
    if _is_quantity(x):
        return f"{x.magnitude:.6g} {x.units:~}".strip()
    return f"{x:.6g}" if isinstance(x, float) else str(x)


# ── 1 finding ───────────────────────────────────────────────────────────────

#: Numbers a formula may bring along although the text does not write them.
_USUAL = set("0.5 0.25 0.75 1.5 2.5 273.15 0.05 0.95 0.99 0.01 0.9 0.1 0.025 0.975".split())


def _made_up(used: set[str], *sources: str) -> list[str]:
    """The numbers that stand in none of the sources; whole numbers such as 2, 12, 100 or 360 belong to formulas."""
    known = set().union(*map(_numbers, sources), map(_digits, _USUAL | {"9.81", "298.15"}))
    return sorted(n for n in used if _digits(n) not in known and ("." in n or len(_digits(n)) > 2))


#: Asked before a finding is turned down. On July's exams 2 of 65 proven findings were: 1 rightly, for it calls 13.09 wrong
#: where 13.091 is right, and 1 for a comparison that was not its own, the text's formula with the finding's value where the
#: finding counts 3 conductors. With the 2nd look that 1 is left open
#: (29 December 2026; experimental_notes/evidence/the_cells_2026-12-28/comparisons_again.py).
_LOOK_AGAIN = (
    "by these 2 the text is right and the finding wrong, so the finding would be turned down. Is `should_say` what the "
    "finding itself claims? Where it calculates in a way of its own (another factor, another count, another formula), "
    "write that calculation with its value. Where it accuses something else than `text_says` compares, compare that, or "
    "leave both empty and say why. Where both are right as they stand, send them again unchanged")


def judge(check: dict, text: str, finding: str) -> dict:
    """1 finding, from the 2 comparisons written for it: {"verdict", "evidence", "again"}.

    `again` says what to write otherwise when the comparisons could not be used, and asks for a 2nd look before a
    finding is turned down; it is empty when another try would not help.
    """
    def unsure(why, again=""):
        return {"verdict": "UNCERTAIN", "evidence": why, "again": again}

    says, should = str(check.get("text_says") or "").strip(), str(check.get("should_say") or "").strip()
    if not says or not should:
        why = str(check.get("why_not") or "").strip()
        return unsure(f"no calculation settles it: {why or 'no reason given'}")
    accused = _tidy(str(check.get("accused") or "")).strip(" .")
    if len(accused) < 15 or accused not in _tidy(text):
        return unsure("the accused sentence was not found in the text",
                      "`accused` must be copied from the text word for word")
    try:
        names = _names(check.get("names"))
        sheet = Sheet(names)
        trees = [sheet._read(t) for t in (says, should)]
        parts = [sheet.parts(t) for t in trees]
        used = [{number for n in p for number in sheet.numbers_in(n)} for p in parts]
        if not all(any(isinstance(n, ast.BinOp) or isinstance(n, ast.Call) and getattr(n.func, "id", "") not in _CARRY
                       for n in p) for p in parts):
            return unsure("nothing is computed", "a comparison must compute a value, not compare 2 written ones")
        if ast.dump(trees[0]) == ast.dump(trees[1]):
            return unsure("both comparisons are the same", "`text_says` and `should_say` must differ")
        if any(map(_with_itself, trees)):
            return unsure("something is compared with itself", "the 2 sides of a comparison are the same, so it shows "
                          "nothing; compare what is computed with the value that is stated")
        wrong = _made_up(used[0], text)
        if wrong:
            return unsure(f"{', '.join(wrong)} in `text_says` stands nowhere in the text",
                          f"{', '.join(wrong)} stands nowhere in the text; take numbers from the text, constants "
                          "of nature from const(...), and let functions compute the rest")
        wrong = _made_up(used[1], text, finding)
        if wrong:
            return unsure(f"{', '.join(wrong)} in `should_say` stands neither in the text nor in the finding",
                          f"{', '.join(wrong)} stands neither in the text nor in the finding; do not compute "
                          "values yourself")
        said = {_digits(n) for n in used[0] - used[1]}
        if said - _numbers(accused):
            near = _around(text, accused)
            if said - _numbers(near):
                return unsure("the accused sentence does not state the number that is compared",
                              "the value that `text_says` compares with must be the one the accused sentence states")
        found = []
        for tree in trees:
            sheet.steps = []
            found.append((sheet.truth(tree), "; ".join(sheet.steps)))
    except Exception as e:                                              # noqa: BLE001 -- a library's own errors too
        return unsure(f"not computed: {type(e).__name__}: {str(e)[:200]}", f"{type(e).__name__}: {str(e)[:300]}")
    word = {True: "holds", False: "does not hold", None: "cannot be told apart from rounding"}
    (now, how), (then, how2) = found
    with_names = "".join(f"; {n} = {f}" for n, f in names)
    evidence = (f"the text says {says}: {word[now]} ({how}); the correction says {should}: {word[then]} ({how2})"
                f"{with_names}")
    if (now, then) == (False, True):
        return {"verdict": "CONFIRMED", "evidence": evidence, "again": ""}
    if (now, then) == (True, False):
        return {"verdict": "REJECTED", "evidence": evidence, "again": _LOOK_AGAIN}
    return unsure(evidence, "both hold, so they miss what text and finding differ on; compare that (a count, a "
                            "divisor, the degrees of freedom, a condition) with what its definition gives, or "
                            "leave both empty" if now and then else "")


def _with_itself(tree) -> bool:
    """Whether the formula compares something with itself, which holds whatever it is (seat `fable`, 2026-12-29)."""
    pairs = [pair for n in ast.walk(tree) if isinstance(n, ast.Compare) for pair in zip([n.left, *n.comparators], n.comparators)]
    pairs += [n.args[:2] for n in ast.walk(tree) if isinstance(n, ast.Call) and len(n.args) > 1
              and getattr(n.func, "id", "") in ("same", "about", "same_kind")]
    return any(ast.dump(a) == ast.dump(b) for a, b in pairs)


def _names(given) -> list[tuple[str, str]]:
    """The names of a comparison with their formulas; an object {name: formula} says the same as the list of pairs."""
    pairs = list(given.items()) if isinstance(given, dict) else given or []
    if not isinstance(pairs, list) or any(not isinstance(p, (list, tuple)) or len(p) != 2 for p in pairs):
        raise Unreadable('"names" is a list of pairs, [["a", "[5.1, 4.9]"], ...]')
    return [(str(name), str(formula)) for name, formula in pairs]


def _around(text: str, accused: str) -> str:
    """The paragraph the accused sentence stands in."""
    whole = [_tidy(p) for p in re.split(r"\n\s*\n", text)]
    return " ".join(p for p in whole if accused in p) or accused


def judge_all(checks: list[dict], text: str, seconds: float = 120.0) -> list[dict]:
    """`judge` for many, in a program of its own, so that 1 calculation that never ends costs only itself.

    Where that program falls silent or falls over, the finding it stood at is left open and a new one goes on behind it.
    Until 2026-12-29 every finding behind it was left open too, for 1 check of a wrong shape (seat `cc2`). 3 that never
    end are enough: a round has other work to do.
    """
    done: list[dict] = []
    silent = 0
    while len(done) < len(checks) and silent < 3:
        why = "the program that calculates fell over"
        try:
            out = subprocess.run([sys.executable, "-B", __file__], capture_output=True, text=True, timeout=seconds,
                                 input=json.dumps({"text": text, "checks": checks[len(done):]})).stdout
        except subprocess.TimeoutExpired as e:
            out = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else e.stdout or ""
            why, silent = "the calculation did not end in time", silent + 1
        for line in out.splitlines():
            try:
                done.append(json.loads(line))
            except ValueError:
                pass
        if len(done) < len(checks):
            done.append({"verdict": "UNCERTAIN", "evidence": f"not computed: {why}", "again": ""})
    return done + [{"verdict": "UNCERTAIN", "evidence": "not computed: 3 calculations before it did not end in time",
                    "again": ""}] * (len(checks) - len(done))


def _main() -> int:
    def late(*_):
        raise TimeoutError("more than 10 seconds")
    task = json.load(sys.stdin)
    signal.signal(signal.SIGALRM, late)
    for check in task["checks"]:
        signal.alarm(10)
        try:
            answer = judge(check, task["text"], str(check.get("finding_text") or ""))
        except TimeoutError:
            answer = {"verdict": "UNCERTAIN", "evidence": "not computed: more than 10 seconds", "again": ""}
        finally:
            signal.alarm(0)
        print(json.dumps(answer), flush=True)
    return 0


# ── what the model is asked ─────────────────────────────────────────────────

_ASK = """You turn findings of a review into calculations. A harness then does the calculating; you decide nothing.

Below stand a text and findings that accuse sentences of it. For each finding write 2 comparisons:
  text_says    what the accused sentence states, faithfully, even where you believe it is wrong
  should_say   what the finding puts in its place, faithfully, even where you believe the finding is wrong
The harness computes both and looks which of them holds.

RULES
1. Never write a number that you worked out yourself. Every number in text_says stands in the text; should_say may
   also use the numbers the finding gives. Let the functions compute. Constants of nature come from const(...).
2. The value the accused sentence states is what text_says compares with. Use the same formula in both comparisons
   when the quarrel is about a value. The 2 may not both be true: where each side calculates rightly in its own way,
   compare what they differ on (the count, the divisor, the degrees of freedom, a condition) with what its
   definition gives.
3. The formula is the one the text's own words call for, never one chosen so that a number comes out. What the text
   names has a definition: compute it with the function made for it, in BOTH comparisons, also when the text or the
   finding goes about it another way. A quarrel about the method is settled by that.
4. Quantities with units: Q("4.50 m"). Data lists: plain numbers. == means: equal within the rounding of the numbers
   as they are written, so write numbers with the digits the text gives them.
5. A claim about what depends on what, which way something changes or what follows from what can be tested with
   letters, by the standard formula of the field if the text gives none: same, depends_on, derivative, always.
   When nothing can settle the matter (a source, a wording, a missing control, a judgement), leave both comparisons
   empty and say why in why_not. Do not force it.
6. `accused` is the accused sentence, copied from the text word for word.

THE LANGUAGE: Python expressions with + - * / ** ( ) [ ], comparisons, and/or/not, names defined under "names", and
only these functions:
%s

EXAMPLES (from other texts)
Text: "Twelve modules of 4.5 kg load the rack with 58 kg." Finding: 12 x 4.5 kg is 54 kg.
  {"finding": "A1", "accused": "Twelve modules of 4.5 kg load the rack with 58 kg.", "names": [],
   "text_says": "12*Q(\\"4.5 kg\\") == Q(\\"58 kg\\")", "should_say": "12*Q(\\"4.5 kg\\") == Q(\\"54 kg\\")", "why_not": ""}
Text: "The stored energy, 2.0 bar times 3.0 L, is 600 W." Finding: bar times litre is an energy, 600 J.
  "text_says": "Q(\\"2.0 bar\\")*Q(\\"3.0 L\\") == Q(\\"600 W\\")", "should_say": "Q(\\"2.0 bar\\")*Q(\\"3.0 L\\") == Q(\\"600 J\\")"
Text: "The lamp is lit whenever the pump runs. The lamp is lit, so the pump runs." Finding: does not follow.
  "text_says": "always(\\"pump\\", given=[\\"implies(pump, lamp)\\", \\"lamp\\"])",
  "should_say": "possible(\\"not pump\\", given=[\\"implies(pump, lamp)\\", \\"lamp\\"])"
Text: "Line A gave 5.1, 4.9, 5.4, line B 5.6, 5.9, 5.5 (p = 0.20)." Finding: the test gives p = 0.036.
  "names": [["a", "[5.1, 4.9, 5.4]"], ["b", "[5.6, 5.9, 5.5]"]],
  "text_says": "t_test(a, b) == 0.20", "should_say": "t_test(a, b) == 0.036"
Text: "Swings of the pendulum slow down when the bob is made heavier." Finding: the mass does not come into it.
  "text_says": "depends_on(\\"2*pi*sqrt(L/g)\\", \\"m\\")", "should_say": "not depends_on(\\"2*pi*sqrt(L/g)\\", \\"m\\")"
Text: "The 3 weighings, 4.1, 4.4 and 4.9, divided by their number, scatter with a standard deviation of 0.33." Finding:
  a sample of 3 calls for n-1, which gives 0.40.
  "names": [["d", "[4.1, 4.4, 4.9]"]], "text_says": "sd(d) == 0.33", "should_say": "sd(d) == 0.40"
Text: "The dye fades because light breaks the ring." Finding: oxygen does it.
  "text_says": "", "should_say": "", "why_not": "a mechanism; nothing in the text can be computed"

THE TEXT
%s

THE FINDINGS
%s

Answer with 1 JSON list and nothing else: an object like the 1st example for every finding, in their order."""


def question(findings: list[dict], text: str) -> str:
    listed = "\n\n".join(f"### {f['finding']}\n{f['finding_text']}" for f in findings)
    return _ASK % ("\n".join(f"  {line}" for line in _HELP), text, listed)


def _answers(reply: str) -> list[dict]:
    start = reply.find("[")
    while start != -1:                                  # the list may stand behind a word or inside a fence
        try:
            found, _ = json.JSONDecoder().raw_decode(reply[start:])
            if isinstance(found, list) and all(isinstance(x, dict) for x in found):
                return found
        except ValueError:
            pass
        start = reply.find("[", start + 1)
    return []


#: So many findings go into 1 question, so that an answer that does not come costs only these.
_AT_ONCE = 20


#: What is said of a finding whose question brought no comparison at all, because the free model was out of reach, say.
NO_ANSWER = "not computed: the question got no answer"


def verdicts(findings: list[dict], text: str, ask) -> dict[str, dict]:
    """{finding: {"verdict", "evidence", "check"}} for findings given as {"finding": id, "finding_text": words}.

    `ask(question)` puts 1 question to the model and returns its reply.
    """
    done: dict[str, dict] = {}
    for at in range(0, len(findings), _AT_ONCE):
        done.update(_verdicts(findings[at:at + _AT_ONCE], text, ask))
    return done


def _verdicts(findings: list[dict], text: str, ask) -> dict[str, dict]:
    """1 question. A comparison that could not be used, or that turns a finding down, is asked for once more."""
    done: dict[str, dict] = {}
    todo, note = findings, ""
    for _ in range(2):
        if not todo:
            break
        answers = _answers(ask(question(todo, text) + note))
        by_id = {str(a.get("finding")): a for a in answers}
        checks = [{**by_id.get(f["finding"], {}), **f} for f in todo]
        later, wrong = [], []
        for f, check, answer in zip(todo, checks, judge_all(checks, text)):
            if f["finding"] not in by_id:
                answer = {"verdict": "UNCERTAIN", "again": "no object was written for this finding",
                          "evidence": "not computed: no comparison was written for it" if answers else NO_ANSWER}
            done[f["finding"]] = {"verdict": answer["verdict"], "evidence": answer["evidence"],
                                  "check": {k: check.get(k) for k in ("accused", "names", "text_says", "should_say",
                                                                      "why_not") if check.get(k)}}
            if answer["again"]:
                later.append(f)
                wrong.append(f"{f['finding']}: {json.dumps(done[f['finding']]['check'])}\n  "
                             f"{'' if answer['verdict'] == 'REJECTED' else 'could not be used: '}{answer['again']}")
        todo = later
        note = "\n\nYOUR FIRST TRY AT THESE NEEDS A 2ND LOOK\n" + "\n".join(wrong)
    return done


if __name__ == "__main__":
    raise SystemExit(_main())
