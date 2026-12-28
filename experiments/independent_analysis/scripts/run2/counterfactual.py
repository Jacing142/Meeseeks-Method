"""Deterministic counterfactual: success of a rule-following shortest-path planner under believed gate tables.
Not LLM evidence. 'mixed' counted as 0.5."""
from r2 import *
def task_obj(t):
    t=dict(t); net=t['network']
    if isinstance(net,str):
        import ast; t['network']=ast.literal_eval(net)
    return t
def rate(tasks, fam, which):
    tr=truth(fam); fl=flaws(fam)
    b=generate.belief({'gates':tr}, fl, which)
    sc={'succeeds':1,'mixed':0.5,'fails':0}
    return sum(sc[generate.plan_outcome(task_obj(t), tr, b)] for t in tasks)
conds={'S (gate paragraphs: E1,E2,E3 wrong)':('E1','E2','E3'),'S read with reminder (+R1)':('E1','E2','E3','R1'),
       'fix E1 only':('E2','E3'),'fix E2 only':('E1','E3'),'fix E3 only':('E1','E2'),'fix E1+E2':('E3',),'all fixed (truth)':()}
if __name__=='__main__':
    for setname in ('heldout','pool','stream'):
        print('==',setname)
        for name,which in conds.items():
            tot=0;n=0
            for fam in ('rep1','rep2'):
                ts=[t for t in TASKS.values() if t['_family']==fam and t['_set'] in ((setname,setname+'_extra'))]
                tot+=rate(ts,fam,which); n+=len(ts)
            print(f'  {name:40s} {tot:5.1f}/{n}  ({100*tot/n:.0f}%)')
