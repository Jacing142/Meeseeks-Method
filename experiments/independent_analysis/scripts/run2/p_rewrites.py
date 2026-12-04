from gatetable import *
for rep in ('rep1','rep2'):
    names=list(truth(rep))
    S=table('\n'.join(p['text'] for p in BANK[rep]['start_doc'] if not p['text'].startswith('Reminder')),names)
    E=sorted([e for e in episodes('learning/') if e['arm']=='P' and e['rep']==rep], key=lambda e:e['stream_index'])
    n=0; changed=0; exposed_tasks=0
    for e in E:
        ex=exposures(rep,e['events'])
        if any(ex[f] for f in ('E1','E2','E3')): exposed_tasks+=1
        for c in e['calls']:
            for t in c.get('tool_events') or []:
                if t['tool']!='update_instructions': print(rep,'other tool',t['tool']); continue
                n+=1; tb=table(t['arguments']['new_text'],names)
                diff={k:(S.get(k),v) for k,v in tb.items() if S.get(k)!=v}
                miss=[k for k in S if k not in tb]
                if diff or miss: changed+=1; print(rep,e['stream_index'],'gate table differs from S:',diff,'missing',miss[:6])
    print(rep,'rewrites',n,'rewrites changing gate table',changed,'tasks exposing E1-E3',exposed_tasks,'of',len(E))
