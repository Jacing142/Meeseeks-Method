from r2 import *
J=[b for _,b in recs('judgement')]
T=collections.Counter
print('verdicts',T(j['verdict'] for j in J), 'by arm', T((j['arm'],j['verdict']) for j in J))
def eff(p, rep):
    names=list(truth(rep)); c=p['contribution']
    return p['operation'], tuple(p['target_ids']), tuple(sorted(Q.claims(c.get('text') or '',names).items(), key=str))
sus=[]
for j in J:
    ps=[PROPS.get(x) for x in j['proposals']]
    if len(ps)!=2 or None in ps: continue
    a,b=(eff(p,j['rep']) for p in ps)
    if j['verdict']=='different' and a[0]==b[0] and a[1]==b[1] and a[2] and a[2]==b[2]:
        sus.append((j['rep'],j['arm'],ps[0]['contribution']['text'][:110],'||',ps[1]['contribution']['text'][:110]))
    if j['verdict']=='same' and a[2]!=b[2] and a[2] and b[2]:
        print('SAME but different claims:',j['rep'],j['arm'],a[2],b[2])
print('judged different despite identical op, target and parsed gate claims:',len(sus))
for s in sus: print(' ',s)
