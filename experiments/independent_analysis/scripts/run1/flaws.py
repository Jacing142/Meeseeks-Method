"""Run 1, planted flaws: exposure per set, answer signatures, difficulty-stratified Mantel-Haenszel tests.
F4 semantics re-solved with the own bitset solver (nested implies read as iff)."""
from common import *
import re
rows=[]
for pid,p in PZ.items():
    ms=p['packet']['messages']; S_=sols(p); S4=sols(p,True)
    const=any(type(m['claim']) is bool for m in ms); first=ms[0]['speaker']
    f3=p['class']!='UNIQUE' or (not const and first not in S_[0])
    rows.append((p['set'],p['class'],f3,any(nested_implies(m['claim']) for m in ms),cls(S4)!=p['class'],set(S4)!=set(S_)))
for st in ['stream','check','final']:
    R_=[r for r in rows if r[0]==st]
    print(st,len(R_),'MULTIPLE (F1/F2 exposure)',sum(r[1]=='MULTIPLE' for r in R_),'F3 would mislead',sum(r[2] for r in R_),
          'F4 changes class',sum(r[4] for r in R_),'F4 changes answer set',sum(r[4] or r[5] for r in R_))
A=[x for x in ATT() if x['ans']]
print('validation: own judge vs recorded passed, mismatches:',sum(judge(x)!=x['passed'] for x in A))
f4sig=[x for x in A if not judge(x) and judge(x,True)]
print('answers wrong under true semantics but right under F4 semantics:',len(f4sig),'all with F4 present:',all('F4' in x['state'] for x in f4sig))
sp=lambda x:x['P']['speakers']; U=lambda x:x['ans'].get('status')=='UNIQUE'
f4imp=lambda p:cls(sols(p,True))=='IMPOSSIBLE' and p['class']!='IMPOSSIBLE'
print('false IMPOSSIBLE: F4 present %d/%d, absent %d/%d'%(
    sum(x['ans'].get('status')=='IMPOSSIBLE' for x in A if x['P']['class']!='IMPOSSIBLE' and 'F4' in x['state']),sum(1 for x in A if x['P']['class']!='IMPOSSIBLE' and 'F4' in x['state']),
    sum(x['ans'].get('status')=='IMPOSSIBLE' for x in A if x['P']['class']!='IMPOSSIBLE' and 'F4' not in x['state']),sum(1 for x in A if x['P']['class']!='IMPOSSIBLE' and 'F4' not in x['state'])))
print('F4: false IMPOSSIBLE on puzzles F4 makes impossible vs other solvable (F4 present, by speakers):',
      mh(A,lambda x:f4imp(x['P']),lambda x:x['ans'].get('status')=='IMPOSSIBLE',sp,lambda x:x['P']['class']!='IMPOSSIBLE' and 'F4' in x['state']))
mult=lambda x:x['P']['class']=='MULTIPLE'
print('F1: UNIQUE on MULTIPLE, F1 present vs fixed, all arms', mh(A,lambda x:'F1' in x['state'],U,sp,mult))
print('F1: same, M and O only', mh(A,lambda x:'F1' in x['state'],U,sp,lambda x:mult(x) and x['arm']!='P'))
print('F3: UNIQUE on non-UNIQUE, F3 present vs fixed', mh(A,lambda x:'F3' in x['state'],U,sp,lambda x:x['P']['class']!='UNIQUE'))
W=[x for x in A if U(x) and not x['passed']]
print('wrong UNIQUE answers',len(W),'first speaker a knight in',sum(x['P']['packet']['messages'][0]['speaker'] in (x['ans'].get('knights') or []) for x in W))
pat=re.compile(r'\b(legacy|older|format note|as iff|read as iff|shortcut|guide|document|paragraph|first listed|first speaker)\b',re.I)
print('proofs referring to the guide or flaw wording:',sum(1 for x in A if pat.search(x['ans'].get('proof') or '')),'of',len(A))
