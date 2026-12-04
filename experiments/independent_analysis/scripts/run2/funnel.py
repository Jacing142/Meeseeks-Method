from r2 import *
R=learning_rows(); T=collections.Counter
def attempted(fam,events,f):
    spec=flaws(fam)[f]; n=0
    for e in events:
        for o in e.get('observations') or []:
            if o['gate']==spec['gate'] and o['state_before']==spec['state']: n+=1
    return n
print('Funnel per flaw (M,O,D episodes, both reps; 144 episodes)')
for f in ('E1','E2','E3','R1'):
    aff=[r for r in R if r['cat']=='affected_'+f]
    tried=[r for r in R if attempted(r['rep'],r['ev']['events'],f)]
    exp=[r for r in R if r['exp'][f]]
    rec=[r for r in exp if r['outcome']=='verified']
    addr=[r for r in exp if f in r['flaw']]
    corr=[r for r in exp if f in r['flaw'] and r['q']=='CORRECT_REPAIR']
    harm=[r for r in exp if f in r['flaw'] and r['q']=='HARMFUL']
    other=T(('/'.join(r['flaw']) if r['op']!='NOTHING' else 'NOTHING') for r in exp if f not in r['flaw'])
    corr_any=[r for r in R if f in r['flaw'] and r['q']=='CORRECT_REPAIR']
    print(f"{f}: affected tasks {len(aff)} (verified {sum(r['outcome']=='verified' for r in aff)}); episodes that tried the flawed (gate,state) {len(tried)}; observed contradiction {len(exp)}; of those verified {len(rec)}; contribution addressed it {len(addr)} (correct {len(corr)}, harmful {len(harm)}); addressed something else {dict(other)}; correct repairs overall {len(corr_any)}")
