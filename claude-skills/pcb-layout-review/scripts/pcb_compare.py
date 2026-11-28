import json, sys
d = sys.argv[1]
net = json.loads(json.loads(open(d + r'\net_jlc.json', encoding='utf-8-sig').read())['value'])
sch = {}
for c in net['components'].values():
    p = c['props']
    sch[p['Designator']] = {'fp': p.get('FootprintName', ''), 'pcb': p.get('Convert to PCB') == 'yes',
                            'pins': {k: v.get('net', '') for k, v in c.get('pinInfoMap', {}).items()}}
pcb = json.loads(open(d + r'\pcb_audit.json', encoding='utf-8-sig').read())['value']
ol = pcb['outline']
print('board outline bbox:', ol, 'errs:', pcb['outlineErr'])
pd = {c['d']: c for c in pcb['comps']}
print('PCB comps', len(pd), 'SCH comps with PCB=yes', sum(1 for v in sch.values() if v['pcb']))
print('\n== in schematic (PCB=yes) but missing on PCB ==')
for k, v in sch.items():
    if v['pcb'] and k not in pd: print(' ', k)
print('\n== on PCB but not in schematic / PCB=no ==')
for k in pd:
    if k not in sch or not sch[k]['pcb']: print(' ', k)
print('\n== footprint mismatch ==')
for k, c in pd.items():
    if k in sch and sch[k]['fp'] and c['fp'] != sch[k]['fp']: print(' ', k, 'PCB', c['fp'], 'SCH', sch[k]['fp'])
print('\n== pad net mismatch ==')
for k, c in pd.items():
    if k not in sch: continue
    sp = sch[k]['pins']
    for num, n in c['pads']:
        s = sp.get(num)
        if s is None:
            if n: print(' ', f'{k}.{num}', 'PCB', n, 'SCH <no pin>')
            continue
        if (s or '') != (n or ''): print(' ', f'{k}.{num}', 'PCB', repr(n), 'SCH', repr(s))
if ol:
    print('\n== components outside board outline ==')
    for k, c in sorted(pd.items()):
        if not (ol[0] <= c['x'] <= ol[2] and ol[1] <= c['y'] <= ol[3]): print(' ', k, c['x'], c['y'])
