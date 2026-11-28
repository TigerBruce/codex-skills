import json, sys, math, collections
d = sys.argv[1]
v = json.loads(open(d + r'\pcb_dump.json', encoding='utf-8-sig').read())['value']
L = {1: 'TOP', 2: 'BOT', 15: 'IN1', 16: 'IN2'}
lines = [l for l in v['lines'] if l.get('Layer') in L]
seglen = lambda l: math.hypot(l['EndX'] - l['StartX'], l['EndY'] - l['StartY'])
print('== track width histogram (mil) by layer ==')
h = collections.Counter((L[l['Layer']], round(l['LineWidth'], 2)) for l in lines)
for k, c in sorted(h.items()): print(' ', k, c)
print('\n== pours by layer/net ==')
for p in v['pours']:
    print(' ', L.get(p.get('Layer'), p.get('Layer')), p.get('Net'), 'prio', p.get('PourPriority'), 'method', p.get('PourFillMethod'))
print('\n== fills ==')
for p in v['fills']: print(' ', L.get(p.get('Layer'), p.get('Layer')), p.get('Net'))
print('\n== vias ==')
vh = collections.Counter((round(x['HoleDiameter'], 1), round(x['Diameter'], 1), x.get('ViaType')) for x in v['vias'])
for k, c in vh.items(): print(' ', 'hole/dia mil', k, c)
vn = collections.Counter(x['Net'] for x in v['vias'])
print('  vias per net:', dict(vn.most_common(40)))
print('\n== per-net routed length (mil) / widths / layers ==')
agg = collections.defaultdict(lambda: [0.0, set(), set()])
for l in lines:
    a = agg[l['Net']]; a[0] += seglen(l); a[1].add(round(l['LineWidth'], 1)); a[2].add(L[l['Layer']])
for n, (ln, w, ly) in sorted(agg.items()):
    print(f'  {n:22s} len={ln:8.0f} w={sorted(w)} layers={sorted(ly)} vias={vn.get(n,0)}')
print('\n== nets with pads but no tracks (may rely on pour) ==')
padnets = collections.Counter(p['net'] for p in v['pads'] if p['net'])
for n, c in sorted(padnets.items()):
    if n not in agg and c > 1: print(' ', n, c, 'pads')
