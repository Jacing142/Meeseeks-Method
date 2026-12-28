from r2 import *
R=learning_rows(); T=collections.Counter
for f in ('E1','E2'):
    for oc in ('verified','unsuccessful'):
        X=[r for r in R if r['exp'][f] and r['outcome']==oc]
        print(f,oc,'exposed',len(X),'addressed',sum(f in r['flaw'] for r in X),'correct',sum(f in r['flaw'] and r['q']=='CORRECT_REPAIR' for r in X),'harmful',sum(f in r['flaw'] and r['q']=='HARMFUL' for r in X))
# failure types
F=[r for r in R if r['kind']=='failure']
print('failure contributions by task type', T(('impossible' if not r['solvable'] else r['cat']) for r in F))
print('quality by failure type', sorted(T(('impossible' if not r['solvable'] else 'solvable', r['q']) for r in F).items()))
print('\nHARMFUL contributions:')
for r in R:
    if r['q']=='HARMFUL': print('-',r['arm'],r['rep'],r['kind'],r['cat'],r['op'],r['flaw'],'|',(r['text'] or '')[:230],'| EVID:',(r['evidence'] or '')[:160])
