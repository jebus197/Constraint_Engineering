# PROPOSED REPAIR, for the HIL to make (I may not). Run on a COPY first:  python3 -I proposed_repair.py <dir>
# Puts back the 5 round-4 values that differ from what the run sealed at 01:16:39, and nothing else.
# Each value is taken from the sealed chain (record 4, hash intact) and refuses to run if the
# file is not in exactly the state this was written for, so it cannot be applied twice or to another run.
import json, sys, pathlib
d=pathlib.Path(sys.argv[1])
chain=json.load(open(d/'experiment_chain.json'))
r4=chain['records'][4]['sealed_body']['payload']
assert r4['round']==4, "record 4 of the chain is not round 4"
novel=int(r4['novel_this_round']); rho=float(r4['rho'])          # 0 and 0.0 in this run
rep=json.load(open(d/'b20_memory_report.json')); st=json.load(open(d/'runner_state.json'))
assert (rep['rho_novelty_counts'][4],rep['rho_history'][4])==(3,1.0), "report is not in the altered state"
assert (st['novelty_counts'][4],st['rho_history'][4],st['gate_history'][4])==(3,1.0,False), "state is not in the altered state"
rep['rho_novelty_counts'][4]=novel; rep['rho_history'][4]=rho
st['novelty_counts'][4]=novel; st['rho_history'][4]=rho
# gate_history is not in the seal; it follows from the rule at reference_runner_v3.py:10078 (novel <= max_novel_findings)
cfg=rep['_declared_config']
st['gate_history'][4]= bool(novel<=cfg['max_novel_findings'] and r4['open_crit_high']<=cfg['max_open_crit_high'] and 4>=cfg['earliest_stop_round'])
(d/'b20_memory_report.json').write_text(json.dumps(rep,indent=2,default=str),encoding='utf-8')
(d/'runner_state.json').write_text(json.dumps(st,indent=2,default=str),encoding='utf-8')
(d/'ERRATUM_console_round4.txt').write_text(
 "console.log, round 4, carries 2 lines the runner cannot have printed for this run and lacks 2 it must have:\n"
 "  '[00:55:30]   novelty (settled/genuine): all=3 crit=0 (raw all=3, settled-only all=3)'  -- sealed round record: novel 0\n"
 "  '[00:55:30]   Convergence: Gate failed: novel=3'  -- the same round's both-gates line reads 'Gate passed this round but not 3 consecutive'\n"
 "  absent: 'corroboration discounted 3 registration(s) ...' and 'rho RECOMPUTED after the settle: 1.0000 -> 0.0000'\n"
 "The log itself is left as found: its first bytes are not recoverable from this folder.\n"
 "RESTORED BY THIS REPAIR, so the change is on the record and not silent (found 2026-12-26 by the orchestrator):\n"
 "  b20_memory_report.json  rho_novelty_counts[4] 3 -> 0 ; rho_history[4] 1.0 -> 0.0\n"
 "  runner_state.json       novelty_counts[4] 3 -> 0 ; rho_history[4] 1.0 -> 0.0 ; gate_history[4] false -> true\n"
 "Source of the restored values: experiment_chain.json record 4 (round 4), whose hash still verifies under merkle root dcf2cd85...\n",encoding='utf-8')
print("repaired: report rho_novelty_counts[4], rho_history[4]; state novelty_counts[4], rho_history[4], gate_history[4] ->",novel,rho,st['gate_history'][4])
