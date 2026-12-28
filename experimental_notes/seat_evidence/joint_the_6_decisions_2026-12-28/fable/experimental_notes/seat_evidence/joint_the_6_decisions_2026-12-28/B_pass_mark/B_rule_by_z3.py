# PRESERVED SEAT EVIDENCE. Written by seat 'fable' during panel round 'joint_the_6_decisions_2026-12-28', at the path shown above.
# Rescued from that round's sandbox harvest, which `.gitignore` keeps out of version control; the harvest path is NOT cited here because a citation a reader cannot follow is not evidence.
# sha256 of the seat's original, before this header: 40f8772976e112bca0d3edef7a34c60572d103f2aa9b2ae96f36626a073a82f1
# Copied by bench/panel_sandbox.py:preserve_seat_evidence. NOT edited.
"""Seat fable: the 2 lines that now decide condition 3 in bench/score_exam.py against the rule written out in
full, over every state, by z3. 1 = met, 0 = not met, -1 = NOT KNOWN.
Rule: filtered -> met; no noise and nothing unnamed -> met; a record unread, a replay that differs or an unnamed
finding lowered by a specialist -> NOT KNOWN; named noise got past -> not met; an unnamed finding got past ->
NOT KNOWN; otherwise met.  Run: python3 -B <this file>"""
from z3 import Bool, If, Implies, And, Or, Not, Solver, IntVal, unsat
filtered, noise, unnamed, unread, perhaps, got_past, unnamed_past = map(Bool, (
    "filtered noise unnamed unread_or_differs perhaps got_past unnamed_past").split())
MET, NOT, OPEN = IntVal(1), IntVal(0), IntVal(-1)
rule = If(filtered, MET, If(And(Not(noise), Not(unnamed)), MET, If(Or(unread, perhaps), OPEN,
       If(got_past, NOT, If(unnamed_past, OPEN, MET)))))
first = If(Or(filtered, Not(noise)), MET, If(unread, OPEN, If(got_past, NOT, MET)))       # the line that was there
truthy = first == MET
code = If(And(Not(filtered), unnamed, Or(perhaps, And(truthy, Or(unread, unnamed_past)))), OPEN, first)
s = Solver()
s.add(Implies(got_past, noise), Implies(unnamed_past, unnamed), Implies(perhaps, unnamed), Implies(filtered, noise))
s.add(code != rule)
print("a state in which the code and the rule differ:", "none (unsat)" if s.check() == unsat else s.model())
s2 = Solver()                                   # and where nothing is unnamed, the old line is untouched
s2.add(Not(unnamed), Not(unnamed_past), Not(perhaps), code != first)
print("a state without unnamed findings in which the result differs from the old line:",
      "none (unsat)" if s2.check() == unsat else s2.model())
