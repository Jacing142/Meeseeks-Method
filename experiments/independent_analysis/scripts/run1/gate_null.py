"""Run 1, regression gate: baseline/candidate vectors, cached baseline reuse, and the probability that a change
with zero effect passes the check given its (cached) baseline. Assumes independent puzzles and per-puzzle pass
rates pooled over all 200 check runs (baselines and candidates, both arms)."""
from common import *
import math
pcs=recs('publication_check'); bl=recs('baseline')
P=sorted(pcs[0]['baseline'])
vec=lambda r:''.join('1' if r[k] else '0' for k in P)
print('Puzzles in check order:',P)
for b in bl: print('baseline',b['arm'],'gen',b['generation'],vec(b['results']))
cnt=collections.defaultdict(lambda:[0,0])
for r in [b['results'] for b in bl]+[p['check'] for p in pcs]:
    for k,v in r.items(): cnt[k][0]+=v; cnt[k][1]+=1
rate={k:cnt[k][0]/cnt[k][1] for k in P}
print('pooled pass rate per check puzzle:',{k:round(v,2) for k,v in rate.items()})
tot=0
for i,p in enumerate(pcs):
    pr=math.prod(rate[k] for k in P if p['baseline'][k]); tot+=pr
    print(f"C{i+1} {p['arm']} b{p['batch']} base {vec(p['baseline'])} cand {vec(p['check'])} P(no-effect passes)={pr:.2f} -> {p['result']}")
print(f'expected passes if all {len(pcs)} candidates had zero effect: {tot:.1f}; observed: {sum(p["result"]=="published" for p in pcs)}')
print('P(all 8 M F3 fixes blocked | zero effect, P(pass)=0.16) = %.2f'%(0.84**8))
