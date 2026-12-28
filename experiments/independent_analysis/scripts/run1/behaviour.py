"""Run 1, M vs O vs P: exact McNemar on matched stream puzzles, paired CIs, Mantel-Haenszel by puzzle, token
comparisons (Wilcoxon, normal approximation), contribution reasoning (Mann-Whitney), retries and confidence."""
from common import *
from math import comb
import math
import statistics as S
def mcn(b,c):
    n=b+c;k=min(b,c); return min(1,2*sum(comb(n,i) for i in range(k+1))/2**n) if n else 1
A=ATT()
st=collections.defaultdict(dict)
for x in A:
    if x['phase']=='stream': st[(x['arm'],x['puzzle'])][x['attempt']]=x
ps=sorted({p for (a,p) in st})
first=lambda a,p:st[(a,p)][1]['passed']; ver=lambda a,p:any(v['passed'] for v in st[(a,p)].values())
for name,f in (('first attempt',first),('verified',ver)):
    for a,b in (('M','O'),('M','P'),('O','P')):
        x=sum(f(a,p) and not f(b,p) for p in ps); y=sum(f(b,p) and not f(a,p) for p in ps); n=len(ps)
        d=(x-y)/n; se=math.sqrt(((x+y)-(x-y)**2/n))/n
        print(f'{name} {a}-{b}: only {a} {x}, only {b} {y}, exact McNemar p={mcn(x,y):.3f}, diff {100*d:+.1f} pts, Wald 95% CI [{100*(d-1.96*se):+.1f}, {100*(d+1.96*se):+.1f}]')
AA=[x for x in A if x['arm'] in 'MO' and x['ans']]
f1=lambda x:x['attempt']==1
print('all first attempts M vs O, MH by puzzle:',mh(AA,lambda x:x['arm']=='M',lambda x:x['passed'],lambda x:x['puzzle'],f1))
for x in A: u=usage(x); x['rt']=u.get('reasoning_tokens',0)
F={(x['arm'],x['puzzle']):x for x in A if x['phase']=='stream' and x['attempt']==1}
d=[F[('M',p)]['rt']-F[('O',p)]['rt'] for p in ps]; print('stream reasoning tokens M-O Wilcoxon (n, W+, z):',wilcoxon(d))
C=recs('contribution')
m=[usage(c).get('reasoning_tokens',0) for c in C if c['arm']=='M']; o=[usage(c).get('reasoning_tokens',0) for c in C if c['arm']=='O']
allv=sorted([(v,0) for v in m]+[(v,1) for v in o]); r=[0]*len(allv); i=0
while i<len(allv):
    j=i
    while j+1<len(allv) and allv[j+1][0]==allv[i][0]: j+=1
    for k in range(i,j+1): r[k]=(i+j)/2+1
    i=j+1
R1=sum(r[k] for k in range(len(allv)) if allv[k][1]==0); n1,n2=len(m),len(o); U_=R1-n1*(n1+1)/2
print('contribution reasoning tokens M median %.0f O median %.0f, Mann-Whitney z %.2f'%(S.median(m),S.median(o),(U_-n1*n2/2)/math.sqrt(n1*n2*(n1+n2+1)/12)))
for arm in 'MOP':
    c=[x['ans'].get('confidence') for x in A if x['arm']==arm and x['ans'] and f1(x)]
    print(arm,'confidence values (top):',collections.Counter(c).most_common(3))
