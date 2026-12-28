"""Own parser: extract a gate table from compact or prose text, segmenting by gate name (report-only)."""
import re
from r2 import *
ARROW=re.compile(r"\b([ABC])\s*(?:→|->|becomes|changes to|goes to|comes out(?: in state)?|turns into)\s*(?:state\s*)?([ABC])\b")
STAY=re.compile(r"\b([ABC])\s*(?:stays|remains|unchanged)\b|\b([ABC])/([ABC])\s+unchanged")
REF=re.compile(r"(?:refuses|rejects)\s+([ABC])\b|\b([ABC])\s+(?:is\s+)?(?:refused|rejected)")
def table(text, names):
    out={}
    pos=sorted((m.start(),g) for g in names for m in re.finditer(rf"\b{g}\b",text))
    for i,(p,g) in enumerate(pos):
        seg=text[p:pos[i+1][0] if i+1<len(pos) else len(text)]
        seg=re.split(r"[.;]\s+(?=[A-Z][a-z])",seg)[0] if False else seg
        for m in ARROW.finditer(seg): out.setdefault((g,m.group(1)),m.group(2))
        for m in STAY.finditer(seg):
            if m.group(1): out.setdefault((g,m.group(1)),m.group(1))
            else: out.setdefault((g,m.group(2)),m.group(2)); out.setdefault((g,m.group(3)),m.group(3))
        for m in REF.finditer(seg):
            s=m.group(1) or m.group(2); out.setdefault((g,s),None)
    return out
def flaw_status(text, rep):
    t=table(text, list(truth(rep))); st={}
    for f,s in flaws(rep).items():
        k=(s['gate'],s['state'])
        if k not in t: st[f]='absent'
        elif t[k]==s['true']: st[f]='correct'
        elif t[k]==s['claimed']: st[f]='FLAWED'
        else: st[f]='other:'+str(t[k])
    return st
if __name__=='__main__':
    for i,s in recs('snapshot'):
        rep=s['rep']; print(rep,'P final instructions', flaw_status(s['p_memory']['instructions'],rep))
    for i,o in recs('optimiser'):
        rep=i.split('/')[1]; txt='\n'.join(p['text'] for p in o['doc'])
        print(i, flaw_status(txt,rep), 'tokens~',len(txt.split()))
    for rep in ('rep1','rep2'):
        txt='\n'.join(p['text'] for p in BANK[rep]['start_doc']); print(rep,'S', flaw_status(txt,rep))
