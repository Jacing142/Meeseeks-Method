"""Counterfactual (deterministic planner, not LLM evidence): held-out success if every CORRECT E-repair present in an
arm's own proposal pool had been published, versus the start document."""
from counterfactual import *
pools=collections.defaultdict(set)
for r in learning_rows():
    for f in r['flaw']:
        if f in ('E1','E2','E3') and r['q']=='CORRECT_REPAIR': pools[(r['rep'],r['arm'])].add(f)
sc={'succeeds':1,'mixed':0.5,'fails':0}
for (rep,arm),fixed in sorted(pools.items()):
    ts=[t for t in TASKS.values() if t['_family']==rep and t['_set'] in('heldout','heldout_extra')]
    base=rate(ts,rep,('E1','E2','E3')); cf=rate(ts,rep,tuple(f for f in ('E1','E2','E3') if f not in fixed))
    print(rep,arm,'correct E-repairs in pool',sorted(fixed),'planner held-out: start %.1f/24 -> %.1f/24'%(base,cf))
