"""Run 1, contributions: every contribution mapped to the planted flaw it targets, and agreement membership."""
from common import *
V={v['id']:v for v in recs('version')}; Un={u['unit']:u for u in recs('unit')}
agree={(a['arm'],a['batch']):a for a in recs('agreement')}
label={'s04':'F1','s10':'F2','s07':'F3','s08':'F4','s02':'B1','s06':'B1','s13':'B1','s12':'B2'}
tally=collections.Counter()
for con in recs('contribution'):
    arm,b=con['arm'],con['batch']; v=V[Un[f"stream/{arm}/b{b:02d}"]['version']]; cc=con['contribution']
    tg=[v['rules'][t-1]['id'] for t in cc['targets'] if 0<t<=len(v['rules'])] if cc['operation']!='ADD' else ['ADD']
    lab='/'.join(label.get(t,t) for t in tg) or 'none'
    inc=next((f"candidate(support {c['agreement']})" for c in (agree.get((arm,b)) or {}).get('candidates',[]) if con['agent'] in c['agents']),'-')
    tally[(arm,cc['operation'],lab)]+=1
    print(con['agent'],cc['operation'],lab,inc,'|',cc['text'][:140])
print()
for k,v in sorted(tally.items()): print(k,v)
