"""Run 1, learning over time: first-attempt pass vs expectation from speaker count, P relative to M/O on the same
puzzles, P input growth and truncated responses."""
from common import *
import statistics as S
A=[x for x in ATT() if x['phase']=='stream']
bat={x['puzzle']:int(x['batch']) for x in A if x['arm']=='M'}
F={(x['arm'],x['puzzle']):x for x in A if x['attempt']==1}
lvl=collections.defaultdict(list)
for (a,p),x in F.items(): lvl[x['speakers']].append(x['passed'])
rate={s:S.mean(v) for s,v in lvl.items()}
for arm in 'MOP':
    out=[]
    for half,bs in (('batches 0-5',range(6)),('batches 6-11',range(6,12))):
        q=[p for p in bat if bat[p] in bs]
        out.append(f"{half}: {sum(F[(arm,p)]['passed'] for p in q)}/{len(q)} vs expected {sum(rate[PZ[p]['speakers']] for p in q):.1f}")
    print(arm,'; '.join(out))
for half,bs in (('batches 0-5',range(6)),('batches 6-11',range(6,12))):
    q=[p for p in bat if bat[p] in bs]
    print('P minus mean(M,O) first-attempt pass,',half,'%.2f per puzzle'%S.mean(F[('P',p)]['passed']-(F[('M',p)]['passed']+F[('O',p)]['passed'])/2 for p in q),
          '| P mean input tokens %.0f'%S.mean(usage(F[('P',p)]).get('input_tokens',0) for p in q))
for x in ATT():
    if x['response_status']!='completed': print('truncated:',x['arm'],x['phase'],x['puzzle'],'speakers',x['speakers'],'attempt',x['attempt'])
