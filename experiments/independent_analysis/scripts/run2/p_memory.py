"""Lists P's rewrites by task with exposures. Its flaw columns use the repository's registered claims parser, which
misses compact multi-gate lines and therefore shows "absent"; use p_rewrites.py / gatetable.py for gate-table status."""
from r2 import *
from run2 import quality as Q
for rep in ('rep1','rep2'):
    E=sorted([e for e in episodes('learning/') if e['arm']=='P' and e['rep']==rep], key=lambda e:e['stream_index'])
    names=list(truth(rep)); fl=flaws(rep); tr=truth(rep)
    print('=====',rep)
    nrew=0
    for e in E:
        tev=[t for c in e['calls'] for t in (c.get('tool_events') or [])]
        ex=exposures(rep,e['events'])
        for t in tev:
            if t['tool']=='update_instructions':
                nrew+=1; txt=t['arguments'].get('new_text','')
                cl=Q.claims(txt,names)
                st={f:('fixed' if cl.get((s['gate'],s['state']),'absent')==s['true'] else 'FLAWED' if cl.get((s['gate'],s['state']),'absent')==s['claimed'] else cl.get((s['gate'],s['state']),'absent')) for f,s in fl.items()}
                wrong={k:v for k,v in Q.false_claims(cl,tr).items()}
                print(f"#{e['stream_index']:2d} {e['task'][:22]} {e['outcome'][:5]} exp={dict(ex)} rewrite len={len(txt.split())}w flaws={st} other_false={ {k:v for k,v in wrong.items() if k not in {(s['gate'],s['state']) for s in fl.values()}} }")
            elif t['tool']!='update_instructions':
                print(f"#{e['stream_index']:2d} tool {t['tool']} {json.dumps(t['arguments'])[:120]}")
    print('rewrites',nrew)
