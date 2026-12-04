from r2 import *
T=collections.Counter
O=[b for _,b in recs('opportunity')]
rows=[]
for o in O:
    if o['result']=='no_candidate': rows.append((o['rep'],o['arm'],o['group'],None)); continue
    c=o['contribution']; mem=o['members']
    pr=PROPS.get(o['representative'])
    fl=flaw_of(o['rep'], pr['target_ids'] if pr else [], None, c['operation'], c.get('text'))
    kinds=[PROPS[m]['outcome'] for m in mem if m in PROPS]
    q=quality(o['representative'])
    s1=o['stage1']; s2=o.get('stage2') or {}
    cats=T(TASKS[t]['category'] for t in s1['cases'])
    rows.append((o['rep'],o['arm'],o['group'],dict(cluster=o['cluster'],support=o['support'],op=c['operation'],flaw='/'.join(fl),q=q,kinds=T(kinds),
        s1=f"{s1['wins']}/{s1['losses']}",s2=(f"{s2.get('wins')}/{s2.get('losses')}" if s2 else ''),result=o['result'],evals_before=o['evaluations'],cases=dict(cats))))
for r in rows: print(r[0],r[1],r[2],r[3] and {k:v for k,v in r[3].items()})
ev=[r[3] for r in rows if r[3]]
print('\nEvaluated',len(ev),'by flaw',T(e['flaw'] for e in ev),'by arm x flaw',sorted(T((r[1],r[3]['flaw']) for r in rows if r[3]).items()))
print('distinct clusters evaluated',len({(r[0],r[1],r[3]['cluster']) for r in rows if r[3]}))
print('stage1 wins/losses by flaw', {f:(sum(int(e['s1'].split('/')[0]) for e in ev if e['flaw']==f), sum(int(e['s1'].split('/')[1]) for e in ev if e['flaw']==f)) for f in set(e['flaw'] for e in ev)})
