from r2 import *
from math import comb
T=collections.Counter
def mc(b,c):
    n=b+c;k=min(b,c); return min(1,2*sum(comb(n,i) for i in range(k+1))/2**n) if n else 1.0
def usage_sum(calls, kind):
    return sum((c.get('usage') or {}).get('output_tokens',0) for c in calls if c.get('call')==kind)
def rows(prefix, arms):
    out={}
    for e in episodes(prefix):
        if e['arm'] not in arms: continue
        if prefix.startswith('learning') and not (e['arm'] in 'MO' or (e['arm']=='D' and e['rep']=='rep2')): continue
        s=e['summary']; c=e.get('contribution') or {}; p=c.get('parsed') or {}
        dec=[x for x in e['events'] if x.get('decision')]
        out[(e['rep'] if prefix.startswith('learning') else '', e['task'], e['arm'])]=dict(
            solv=TASKS[e['task']]['labels']['solvable'], ver=e['outcome']=='verified', ab=bool(s.get('premature_abandonment')),
            just=bool(s.get('justified_report')), dec=s.get('decisions'), blind=s.get('invalid_submissions_blind',0),
            first=dec[0]['decision'] if dec else None, exec_out=usage_sum(e['calls'],'decision'),
            con_out=(c.get('usage') or {}).get('output_tokens',0), op=p.get('operation') if c.get('valid') else 'INVALID',
            clen=len(p.get('text') or ''), q=quality(e['agent']), refusals=s.get('gate_refusals',0), reports=s.get('inability_reports',0))
    return out
def compare(R, arms, label):
    print('=====',label)
    keys=sorted({(r,t) for (r,t,a) in R})
    for a in arms:
        X=[R[(r,t,a)] for r,t in keys if (r,t,a) in R]
        sol=[x for x in X if x['solv']]; imp=[x for x in X if not x['solv']]
        print(f" {a}: n={len(X)} verified {sum(x['ver'] for x in sol)}/{len(sol)} abandon {sum(x['ab'] for x in sol)} imp-correct-report {sum(x['just'] for x in imp)}/{len(imp)} decisions/ep {S.mean(x['dec'] for x in X):.2f} first=EXECUTE_AND_SUBMIT {sum(x['first']=='EXECUTE_AND_SUBMIT' for x in X)} first=REPORT {sum(x['first']=='REPORT_INABILITY' for x in X)} blind-invalid {sum(x['blind'] for x in X)} reports {sum(x['reports'] for x in X)} exec out tok med {S.median(x['exec_out'] for x in X):.0f} contrib out tok med {S.median(x['con_out'] for x in X):.0f} NOTHING {sum(x['op']=='NOTHING' for x in X)} ops {dict(T(x['op'] for x in X))}")
    for a,b in [('M','O'),('M','X'),('M','D'),('O','X'),('O','D')]:
        if a not in arms or b not in arms: continue
        ks=[(r,t) for r,t in keys if (r,t,a) in R and (r,t,b) in R]
        for f in ('ver','ab'):
            x=sum(R[(r,t,a)][f] and not R[(r,t,b)][f] for r,t in ks); y=sum(R[(r,t,b)][f] and not R[(r,t,a)][f] for r,t in ks)
            if x+y: print(f'   {a}-{b} {f}: {x} vs {y} p={mc(x,y):.2f}')
        d=[math.log((R[(r,t,a)]['exec_out']+1)/(R[(r,t,b)]['exec_out']+1)) for r,t in ks]
        dc=[math.log((R[(r,t,a)]['con_out']+1)/(R[(r,t,b)]['con_out']+1)) for r,t in ks]
        print(f'   {a}/{b} exec output tokens geo ratio {math.exp(S.mean(d)):.2f} (n={len(ks)}), contribution output ratio {math.exp(S.mean(dc)):.2f}')
if __name__=='__main__':
    compare(rows('partA/','MOX'),'MOX','Part A (clean guide)')
    compare(rows('learning/','MOD'),'MOD','Learning streams on unchanged flawed guide (M,O both reps; D rep2)')
