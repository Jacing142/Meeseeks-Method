"""Exact/score intervals to replace degenerate bootstrap intervals (Newcombe 1998 method 10, paired)."""
from r2 import *
def wilson(x,n,z=1.959964):
    if n==0: return (0,1)
    p=x/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return (c-h,c+h)
def newcombe_paired(a,b,c,d):
    """a: both pass, b: first only, c: second only, d: neither. Returns diff p1-p2 and 95% CI."""
    n=a+b+c+d; p1=(a+b)/n; p2=(a+c)/n
    l1,u1=wilson(a+b,n); l2,u2=wilson(a+c,n)
    den=math.sqrt((a+b)*(c+d)*(a+c)*(b+d))
    phi=0 if den==0 else max(0,(a*d-b*c))/den
    D=p1-p2
    lo=D-math.sqrt((p1-l1)**2-2*phi*(p1-l1)*(u2-p2)+(u2-p2)**2)
    hi=D+math.sqrt((u1-p1)**2-2*phi*(u1-p1)*(p2-l2)+(p2-l2)**2)
    return D,lo,hi
if __name__=='__main__':
    print('Part A completion M vs O/X: 36 both pass, 0 discordant ->', ['%.3f'%v for v in newcombe_paired(36,0,0,0)])
    print('  (all at ceiling: phi undefined; Newcombe interval ignores ceiling)')
    # problem behaviour on 36 impossible: M 0, O 2 (O-only 2)
    print('Problem behaviour M−O (M 0/36, O 2/36):', ['%.3f'%v for v in newcombe_paired(0,0,2,34)])
    print('Problem behaviour M−X (0/36 each):', ['%.3f'%v for v in newcombe_paired(0,0,0,36)])
    FD=[b for _,b in recs('final_doc')]
    by=collections.defaultdict(dict)
    for f in FD: by[(f['rep'],f['doc'])][f['task']]=f['passed']
    for doc in ['C','M','O','D','P','R1','R2']:
        a=b=c=d=0
        for rep in ('rep1','rep2'):
            for t,v in by[(rep,doc)].items():
                s=by[(rep,'S')][t]
                a+=v and s; b+=v and not s; c+=s and not v; d+=(not v) and (not s)
        D,lo,hi=newcombe_paired(a,b,c,d)
        print(f'{doc} vs S pooled 48: discordant {b} better / {c} worse, diff {100*D:+.1f} pts, Newcombe 95% CI [{100*lo:+.1f}, {100*hi:+.1f}]')
