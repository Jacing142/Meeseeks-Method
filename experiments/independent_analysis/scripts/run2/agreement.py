from r2 import *
T=collections.Counter
snaps={(b['rep'],b['arm'],b['group']):b for _,b in recs('pool_snapshot')}
evald=collections.defaultdict(int)
for _,o in recs('opportunity'):
    if o['result']!='no_candidate': evald[(o['rep'],o['arm'],o['cluster'])]+=1
allrows=[]
for rep in ('rep1','rep2'):
    for arm in 'MOD':
        last=max(g for (r,a,g) in snaps if r==rep and a==arm)
        # gather all clusters ever seen with max support and first/second support group
        hist={}
        for g in range(last+1):
            s=snaps.get((rep,arm,g))
            if not s: continue
            for c in s['clusters']:
                h=hist.setdefault(c['cluster'],dict(first=g,reach2=None,maxsup=0,members=set(),status=None,op=c['operation']))
                h['maxsup']=max(h['maxsup'],c['support']); h['members']|=set(c['members']); h['status']=c['status']
                if c['support']>=2 and h['reach2'] is None: h['reach2']=g
        for cid,h in hist.items():
            m0=sorted(h['members'])[0]; pr=PROPS[m0]
            fl='/'.join(flaw_of(rep,pr['target_ids'],None,pr['operation'],pr['contribution'].get('text')))
            qs=[quality(m) for m in h['members']]
            kinds=[PROPS[m]['outcome'] for m in h['members']]
            allrows.append(dict(rep=rep,arm=arm,cid=cid,flaw=fl,sup=h['maxsup'],first=h['first'],reach2=h['reach2'],q=T(qs),kinds=T(kinds),status=h['status'],evals=evald.get((rep,arm,cid),0),op=h['op']))
print('clusters',len(allrows))
for arm in 'MOD':
    X=[r for r in allrows if r['arm']==arm]
    print(arm,'clusters',len(X),'support>=2',sum(r['sup']>=2 for r in X),'singletons',sum(r['sup']==1 for r in X))
# quality: singleton vs corroborated (member-level, M and O)
for lab,cond in [('corroborated (>=2)',lambda r:r['sup']>=2),('singleton',lambda r:r['sup']==1)]:
    q=T(); fl=T()
    for r in allrows:
        if r['arm'] in 'MO' and cond(r): q.update(r['q']); fl[r['flaw']]+=sum(r['q'].values())
    print(lab,'member quality',dict(q),'flaw',dict(fl))
print('\nE-flaw clusters (all arms):')
for r in allrows:
    if r['flaw'] in('E1','E2','E3') or 'E' in r['flaw'] and r['flaw']!='other':
        print(r['rep'],r['arm'],r['cid'],r['op'],r['flaw'],'support',r['sup'],'first g',r['first'],'reached2 g',r['reach2'],'evals',r['evals'],'status',r['status'],dict(r['q']),dict(r['kinds']))
lag=[r['reach2']-r['first'] for r in allrows if r['reach2'] is not None and r['arm'] in 'MO']
print('\ngroups from first proposal to support 2 (M,O):',T(lag))
print('R1 clusters per rep/arm:',T((r['rep'],r['arm']) for r in allrows if r['flaw']=='R1'), 'R1 clusters evaluated', sum(1 for r in allrows if r['flaw']=='R1' and r['evals']))
