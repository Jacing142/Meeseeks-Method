"""Run 1 loader (read-only): records, own bitset knights-and-knaves solver, stratified tests."""
import sys; sys.dont_write_bytecode = True
import sqlite3,json,itertools,collections,pathlib
R=str(pathlib.Path(__file__).resolve().parents[3]/'meeseeks_run1')+'/'
c=sqlite3.connect('file:'+R+'live/run.sqlite?mode=ro',uri=True)
def recs(k): return [json.loads(b) for (b,) in c.execute("select body from records where kind=? order by seq",(k,))]
PZ={}
for s,v in json.load(open(R+'data/puzzles.json'))['sets'].items():
    for p in v: PZ[p['id']]=p
def ev(e,K,f4=False,depth=0):
    if type(e) is bool: return e
    if isinstance(e,str): return e in K
    if e[0]=='not': return not ev(e[1],K,f4,depth+1)
    a=ev(e[1],K,f4,depth+1); b=ev(e[2],K,f4,depth+1); op=e[0]
    if op=='implies' and f4 and depth>0: op='iff'
    return {'and':a and b,'or':a or b,'iff':a==b,'xor':a!=b,'implies':(not a) or b}[op]
_cache={}
def sols(p,f4=False,limit=50):
    key=(p['id'],f4)
    if key in _cache: return _cache[key]
    ms=p['packet']['messages']; ppl=sorted(m['speaker'] for m in ms); n=len(ppl); W=1<<n; full=(1<<W)-1
    cols={}
    for i,q in enumerate(ppl):
        # column bit w set iff bit i of w set
        block=((1<<(1<<i))-1)<<(1<<i); period=1<<(i+1); x=0
        rep=block
        # build by doubling
        x=block; length=period
        while length<W: x|=x<<length; length*=2
        cols[q]=x&full
    def col(e,d):
        if type(e) is bool: return full if e else 0
        if isinstance(e,str): return cols[e]
        if e[0]=='not': return full^col(e[1],d+1)
        a=col(e[1],d+1); b=col(e[2],d+1); op=e[0]
        if op=='implies' and f4 and d>0: op='iff'
        return {'and':a&b,'or':a|b,'iff':full^a^b,'xor':a^b,'implies':(full^a)|b}[op]
    mask=full
    for m in ms: mask&=full^cols[m['speaker']]^col(m['claim'],0)
    out=[]; w=0
    while mask and len(out)<limit:
        low=mask&-mask; w=low.bit_length()-1; mask^=low
        out.append(frozenset(q for i,q in enumerate(ppl) if w>>i&1))
    _cache[key]=out; return out
def cls(S): return 'IMPOSSIBLE' if not S else 'UNIQUE' if len(S)==1 else 'MULTIPLE' 
def nested_implies(e,depth=0):
    if not isinstance(e,list): return False
    if e[0]=='implies' and depth>0: return True
    return any(nested_implies(x,depth+1) for x in e[1:])

import ast
ALL={'F1','F2','F3','F4'}
VSTATE={'b64a49e5':ALL,'786e3118':ALL-{'F1'},'a7c13931':ALL,'f88804dc':ALL-{'F1'},'9e05f47d':{'F2','F4'},'b63534e0':{'F4'},'df274149':{'F4'}}
CANDFIX={('M',0):'F1',('O',0):'F1',('O',1):'F1',('O',2):'F1',('M',2):'F3',('M',3):'F3',('O',3):'F3',('M',4):'F3',('O',4):'F2',('M',6):'F3',('O',6):None,('M',7):'F3',('M',8):'F3',('O',8):None,('M',9):'F3',('O',10):None,('M',11):'F3',('O',11):None}
FSTATE={'start-M':ALL,'start-O':ALL,'clean-M':set(),'clean-O':set(),'M-final':ALL-{'F1'},'O-final':{'F4'},'P-final':ALL}
def ans(x):
    a=x.get('answer')
    if isinstance(a,str):
        try: a=ast.literal_eval(a)
        except Exception: a=None
    return a or {}
def state(x):
    ph=x['phase']
    if ph.startswith('final'): return FSTATE[x['condition']]
    if x['arm']=='P': return ALL
    s=set(VSTATE[x['version'][:8]])
    if ph=='check:candidate':
        f=CANDFIX[(x['arm'],int(x['batch']))]
        if f: s.discard(f)
    return s
def ATT():
    out=[]
    for x in recs('attempt'):
        x=dict(x); x['ans']=ans(x); x['state']=state(x); x['P']=PZ[x['puzzle']]
        x['passed']= x['passed'] in (True,'True'); x['attempt']=int(x['attempt']); x['speakers']=int(x['speakers'])
        out.append(x)
    return out

def valid(p,K,f4=False):
    return all((m['speaker'] in K)==ev(m['claim'],K,f4) for m in p['packet']['messages'])
def judge(x,f4=False):
    a=x['ans']; p=x['P']; st=a.get('status'); S=sols(p,f4); c=cls(S)
    if st!=c: return False
    if st=='UNIQUE': return frozenset(a.get('knights') or [])==S[0]
    if st=='MULTIPLE':
        w=[frozenset(z) for z in (a.get('witnesses') or [])]
        return len(w)==2 and w[0]!=w[1] and all(valid(p,z,f4) for z in w)
    return True

def mh(A, group, outcome, stratum, keep=lambda x:True):
    st=collections.defaultdict(lambda:[0,0,0,0])
    for x in A:
        if not keep(x): continue
        g=group(x)
        if g is None: continue
        s=stratum(x); o=outcome(x)
        if g: st[s][0]+=o; st[s][1]+=1
        else: st[s][2]+=o; st[s][3]+=1
    O=E=V=0
    for s,(a,n1,b,n2) in st.items():
        N=n1+n2; m=a+b
        if n1==0 or n2==0: continue
        O+=a; E+=n1*m/N
        if N>1: V+=n1*n2*m*(N-m)/(N*N*(N-1))
    tot=[sum(v[i] for v in st.values()) for i in range(4)]
    return dict(group1='%d/%d'%(tot[0],tot[1]),group0='%d/%d'%(tot[2],tot[3]),obs=O,exp=round(E,2),z=round((O-E)/V**.5,2) if V else None)

def usage(x):
    u=x.get('usage')
    if isinstance(u,str):
        try: u=ast.literal_eval(u)
        except Exception: u={}
    return u or {}
def wilcoxon(d):
    # signed-rank normal approx with tie handling; returns (n, W+, z)
    d=[v for v in d if v!=0]; n=len(d)
    if n==0: return (0,0,None)
    a=sorted(range(n),key=lambda i:abs(d[i])); r=[0]*n; i=0
    while i<n:
        j=i
        while j+1<n and abs(d[a[j+1]])==abs(d[a[i]]): j+=1
        for k in range(i,j+1): r[a[k]]=(i+j)/2+1
        i=j+1
    Wp=sum(r[i] for i in range(n) if d[i]>0); mu=n*(n+1)/4; sd=(n*(n+1)*(2*n+1)/24)**.5
    return (n,Wp,round((Wp-mu)/sd,2))
