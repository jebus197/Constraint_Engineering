# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_ends_of_a_run_2026-12-24', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 721fe369b29f664380aedb5ed028b454bf806fc39e67a7b794fcd8fb79cf05b9
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""C(b), the arithmetic. The bound behind B77 (scripts/does_the_roster_window_bound_hold_2026-11-02.py):
a round of n seats is quiet with probability A(n) = E_u[(1 - p(u))^n], and W rounds of n_live seats are
at least as unlikely to be quiet by chance as K rounds of n_dec seats when W = ceil(K * n_dec / n_live).
That is proven for a window whose rounds ALL have n_live seats. The gate takes n_live from the CURRENT
round only. With 2 seats silent in 2 quiet rounds and back in the 3rd, the window is 3 rounds of 4, 4
and 6 seats, and it is quiet by chance with probability A(4)^2 * A(6), which is more than A(6)^3.
"""
import sympy as sp
q = sp.symbols("q", positive=True)                     # a seat finds a new critical fault in a round
A = lambda n: (1 - q) ** n                             # seats independent: the case the bound is tight at
mixed, full = A(4) ** 2 * A(6), A(6) ** 3
ratio = sp.simplify(mixed / full)
print("chance that the window is quiet although faults remain, 4+4+6 seats over 6+6+6:", ratio)
assert sp.simplify(ratio - (1 - q) ** -4) == 0             # an even power: (q - 1)^-4 is the same
for value in (sp.Rational(1, 20), sp.Rational(1, 10), sp.Rational(1, 5)):
    print(f"  q = {value}: {float(mixed.subs(q, value)):.4f} against {float(full.subs(q, value)):.4f}, "
          f"{float(ratio.subs(q, value)):.4f} times")
# With any dependence between the seats of a round (the latent factor u): f(n) = -ln A(n) is increasing,
# so 2 f(4) + f(6) < 3 f(6) still. Checked for a two-point factor:
u1, u2, w = sp.Rational(1, 50), sp.Rational(2, 5), sp.Rational(7, 10)
Au = lambda n: w * (1 - u1) ** n + (1 - w) * (1 - u2) ** n
print(f"  seats that share a factor: {float(Au(4) ** 2 * Au(6)):.4f} against {float(Au(6) ** 3):.4f}")
assert Au(4) ** 2 * Au(6) > Au(6) ** 3
print("seat-rounds in the window: 14, where the rule behind B77 asks for 3 * 6 = 18")
