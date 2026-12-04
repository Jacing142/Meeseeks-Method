"""Run 2 analysis loader (read-only). Opens the store with mode=ro and imports the repo's run2.routing oracle and run2.quality parser."""
import sys; sys.dont_write_bytecode = True
import sqlite3, json, collections, math, statistics as S, pathlib
R = str(pathlib.Path(__file__).resolve().parents[3] / 'meeseeks_run2') + '/'
sys.path.insert(0, R)
from run2.routing import oracle, brute, generate, env  # repo code, read-only use
DB = sqlite3.connect('file:' + R + 'live/run.sqlite?mode=ro', uri=True)
def recs(kind, like=None):
    q = "select id,body from records where kind=?" + (" and id like ?" if like else "") + " order by seq"
    return [(i, json.loads(b)) for i, b in DB.execute(q, (kind, like) if like else (kind,))]
HID = json.load(open(R + 'hidden/routing.json'))['families']
BANK = json.load(open(R + 'data/routing_tasks.json'))['families']
TASKS = {}
for fam, v in BANK.items():
    for setname, lst in v['sets'].items():
        for t in lst:
            t = dict(t); t['_family'] = fam; t['_set'] = setname; TASKS[t['id']] = t
def truth(fam): return HID[fam]['table']['gates']
def flaws(fam): return HID[fam].get('flaws') or {}
QUAL = {}
for i, q in recs('quality'):
    QUAL.setdefault(q['key'], []).append(q)
def quality(key):
    """final rating: recheck if present else last."""
    qs = QUAL.get(key, [])
    if not qs: return None
    rc = [q for q in qs if q.get('id', '').endswith('/recheck') or q.get('recheck')]
    return (rc or qs)[-1]['category']

from run2 import quality as Q
def quality(key):
    qs = QUAL.get(key, [])
    return qs[-1]['category'] if qs else None
def quality_orig(key):
    qs = QUAL.get(key, [])
    return qs[0]['category'] if qs else None
VERS = {b['id']: b for _, b in recs('version')}
FLAWPARA = {}  # (family, para id) -> flaw
for fam in ('rep1', 'rep2'):
    fl = flaws(fam)
    for p in BANK[fam]['start_doc']:
        for f, spec in fl.items():
            if f == 'R1':
                if p['text'].startswith('Reminder'): FLAWPARA[(fam, p['id'])] = 'R1'
            elif p['text'].startswith('Gate ' + spec['gate'] + ':'):
                FLAWPARA[(fam, p['id'])] = f
def flaw_of(fam, target_ids, target_texts, op, text):
    """Which planted flaw a contribution addresses: by target paragraph, else by (gate,state) claims in new text."""
    fl = flaws(fam); found = set()
    for t in target_ids or []:
        if (fam, t) in FLAWPARA: found.add(FLAWPARA[(fam, t)])
    names = list(truth(fam))
    cl = Q.claims(text or '', names)
    for f, spec in fl.items():
        if (spec['gate'], spec['state']) in cl: found.add(f)
    return sorted(found) or ['other']
def exposures(fam, events):
    """Flaws whose contradiction was observed in this episode's environment feedback."""
    fl = flaws(fam); out = collections.Counter()
    for e in events:
        for o in e.get('observations') or []:
            for f, spec in fl.items():
                if o['gate'] != spec['gate'] or o['state_before'] != spec['state']: continue
                if f == 'E2' and o['result'] == 'REJECTED' and o['code'] == 'GATE_REFUSED': out[f] += 1
                if f == 'E3' and o['result'] == 'MOVED': out[f] += 1
                if f in ('E1', 'R1') and o['result'] == 'MOVED': out[f] += 1
    return out
def episodes(set_prefix=None):
    out = []
    for i, e in recs('episode'):
        if set_prefix and not i.startswith(set_prefix): continue
        out.append(e)
    return out

PROPS = {}
for i, pe in recs('pool_event'):
    if pe.get('event') == 'proposal': PROPS[pe['proposal']['id']] = pe['proposal']
def learning_rows(arms='MOD'):
    rows = []
    for e in episodes('learning/'):
        if e['arm'] not in arms: continue
        t = TASKS[e['task']]; c = (e.get('contribution') or {}); p = c.get('parsed') or {}
        op = p.get('operation') if c.get('valid') else 'INVALID'
        pr = PROPS.get(e['agent'])
        fl = ['none'] if op in ('NOTHING', 'INVALID') else flaw_of(e['rep'], pr['target_ids'] if pr else [], None, op, p.get('text'))
        rows.append(dict(rep=e['rep'], arm=e['arm'], group=e['group'], task=e['task'], cat=t['category'],
                         solvable=t['labels']['solvable'], outcome=e['outcome'], close=e['close_reason'], kind=c.get('kind'),
                         op=op, flaw=fl, q=quality(e['agent']), q0=quality_orig(e['agent']), exp=exposures(e['rep'], e['events']),
                         aband=e['summary'].get('premature_abandonment'), agent=e['agent'], text=p.get('text'), evidence=p.get('evidence'),
                         ev=e))
    return rows
