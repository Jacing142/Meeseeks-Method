from counterfactual import *
FD=[b for _,b in recs('final_doc')]
by=collections.defaultdict(dict)
for f in FD: by[(f['rep'],f['doc'])][f['task']]=f['passed']
print({k:sum(v.values()) for k,v in by.items()})
sc={'succeeds':1,'mixed':0.5,'fails':0}
for fam in ('rep1','rep2'):
    ts=[t for t in TASKS.values() if t['_family']==fam and t['_set'] in('heldout','heldout_extra')]
    tr=truth(fam); fl=flaws(fam)
    for which,lab in [(('E1','E2','E3'),'S'),((),'C'),(('E2','E3'),'D' if fam=='rep1' else None)]:
        if not lab: continue
        b=generate.belief({'gates':tr},fl,which)
        pred={t['id']:sc[generate.plan_outcome(task_obj(t),tr,b)] for t in ts}
        emp=by[(fam,lab)]
        agree=sum((pred[k]>=0.5)==emp[k] for k in emp)
        print(fam,lab,'planner predicts',sum(pred.values()),'LLM',sum(emp.values()),'/',len(emp),'per-case agreement',agree)
# identical-document test-retest: rep1 S,M,O identical; rep2 S,M,O,D identical
import itertools
for fam,docs in [('rep1',['S','M','O']),('rep2',['S','M','O','D'])]:
    for a,b in itertools.combinations(docs,2):
        A,B=by[(fam,a)],by[(fam,b)]; d=sum(A[k]!=B[k] for k in A)
        print(fam,a,b,'discordant cases',d,'of',len(A))
