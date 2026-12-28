from h1 import *
import random
def boot(d,B=4000):
    random.seed(1); m=sorted(S.mean(random.choices(d,k=len(d))) for _ in range(B)); return math.exp(S.mean(d)),math.exp(m[int(.025*B)]),math.exp(m[int(.975*B)])
def kk():
    A=[r for r in csv.DictReader(open(R+'live/attempts.csv')) if r['set']=='kk' and r['call']=='contribution']
    return {(r['task'],r['arm']):int(r['output_tokens']) for r in A}
import csv
sets={'PartA':rows('partA/','MOX'),'Learning(flawed)':rows('learning/','MOD')}
for name,Rr in sets.items():
    for a,b in [('M','O'),('M','X'),('X','O'),('M','D')]:
        ks=[(r,t) for (r,t,x) in Rr if x==a and (r,t,b) in Rr]
        if not ks: continue
        for f in ('exec_out','con_out'):
            d=[math.log((Rr[(r,t,a)][f]+1)/(Rr[(r,t,b)][f]+1)) for r,t in ks]
            print(name,a,'/',b,f,'ratio %.2f [%.2f, %.2f]'%boot(d),'n',len(ks))
K=kk()
for a,b in [('M','O'),('M','X'),('X','O')]:
    ts=[t for (t,x) in K if x==a and (t,b) in K]
    d=[math.log((K[(t,a)]+1)/(K[(t,b)]+1)) for t in ts]
    print('K&K contribution',a,'/',b,'ratio %.2f [%.2f, %.2f]'%boot(d),'n',len(ts))
