import json, sys, math, collections, importlib.util
d = sys.argv[1]
spec = importlib.util.spec_from_file_location('si', d + r'\pcb_si.py')
# reuse geometry helpers without rerunning prints: exec selected parts
src = open(d + r'\pcb_si.py', encoding='utf-8').read().split("print(f\"Stackup used")[0]
g = {'__name__': 'x', 'sys': sys}
sys.argv = [sys.argv[0], d]
exec(src, g)
src2 = open(d + r'\pcb_si.py', encoding='utf-8').read()
helpers = src2[src2.index('# ---------- geometry helpers'):src2.index('POWER = ')]
exec(helpers, g)
v, copper, covered = g['v'], g['copper'], g['covered']
pads = v['pads']
def pads_near(x, y, net, r=12):
    return sorted({p['d'] + '.' + p['n'] for p in pads if p['net'] == net and math.hypot(p['x'] - x, p['y'] - y) < r})
lines = [l for l in v['lines'] if l.get('Layer') in (1, 2)]
def seglen(l): return math.hypot(l['EndX'] - l['StartX'], l['EndY'] - l['StartY'])
# build per-net segment chains -> pads at connected endpoints (simple: endpoints within 12 mil of pad)
print('== narrow power segments: which pads they touch (endpoint within 12 mil, via chain) ==')
for net, wmax in [('VSYS', 15), ('CHG_IN_PROT', 12), ('BAT_CELL_POS', 12), ('BAT_CELL_NEG', 20), ('AUD_SW', 12), ('AUD_BOOST', 12), ('BAT_FET_D', 25)]:
    segs = [l for l in lines if l['Net'] == net and l['LineWidth'] <= wmax]
    # group connected segments
    groups = []
    for s in segs:
        e = {(round(s['StartX']), round(s['StartY'])), (round(s['EndX']), round(s['EndY']))}
        hit = [gp for gp in groups if gp['pts'] & e]
        ng = {'pts': set(e), 'segs': [s]}
        for gp in hit: ng['pts'] |= gp['pts']; ng['segs'] += gp['segs']; groups.remove(gp)
        groups.append(ng)
    for gp in groups:
        touch = set()
        for (x, y) in gp['pts']: touch |= set(pads_near(x, y, net))
        vias = sum(1 for x in v['vias'] if x['Net'] == net and any(math.hypot(x['X'] - px, x['Y'] - py) < 10 for px, py in gp['pts']))
        pour = any(covered((px, py), s['Layer'], net) for px, py in gp['pts'] for s in gp['segs'][:1])
        print(f"  {net:12s} w={sorted({s['LineWidth'] for s in gp['segs']})} len={sum(map(seglen, gp['segs'])):.0f} pads={sorted(touch)} vias={vias} endsInPour={pour}")

print('\n== inner plane coverage ==')
ol = [p for p in v['outline']]
xs = [p['x'] for p in pads]; ys = [p['y'] for p in pads]
bx = (min(xs), min(ys), max(xs), max(ys))
grid = [(x, y) for x in range(int(bx[0]), int(bx[2]), 40) for y in range(int(bx[1]), int(bx[3]), 40)]
gnd_top_outline = [r for rings in copper.get((1, 'GND'), []) for r in rings]
inboard = [pt for pt in grid if any(g['in_poly'](pt, rings) for rings in copper.get((1, 'GND'), []))] or grid
for layer, name in [(15, 'IN1'), (16, 'IN2'), (2, 'BOT'), (1, 'TOP')]:
    cnt = collections.Counter()
    for pt in grid:
        n = g['any_net_at'](pt, layer); cnt[n] += 1
    tot = len(grid)
    print(f'  {name}: ' + ', '.join(f'{k}={c*100/tot:.0f}%' for k, c in cnt.most_common(6)) + '  (grid over component bbox)')

print('\n== decoupling / ESD / crystal distances (pad-to-pad, mil) ==')
P = {(p['d'], p['n']): p for p in pads}
def dist(a, b):
    pa = P.get(a); pb = P.get(b)
    return math.hypot(pa['x'] - pb['x'], pa['y'] - pb['y']) if pa and pb else None
checks = [
    ('U1 VDDA3/4 <- C21', ('U1', '2'), ('C21', '1')), ('U1 VDD_SPI <- C18', ('U1', '39'), ('C18', '1')),
    ('U5 VCC <- C18', ('U5', '8'), ('C18', '1')), ('U5 VCC <- C17', ('U5', '8'), ('C17', '1')),
    ('U1 CHIP_PU <- C1', ('U1', '4'), ('C1', '1')), ('U1 XTAL_N <- Y1.3', ('U1', '78'), ('Y1', '3')),
    ('U1 XTAL_P <- L2', ('U1', '79'), ('L2', '1')), ('U1 ANT <- C38', ('U1', '1'), ('C38', '1')),
    ('U1 VDD_PSRAM <- C31', ('U1', '30'), ('C31', '1')), ('U1 VDD_LDO_1P8 <- C32', ('U1', '35'), ('C32', '1')),
    ('U4 VIN <- C10', ('U4', '1'), ('C10', '1')), ('U4 SW <- L1', ('U4', '8'), ('L1', '1')), ('U4 VOS <- C11', ('U4', '3'), ('C11', '1')),
    ('U6 IN <- C41', ('U6', '2'), ('C41', '2')), ('U6 SYS <- C42', ('U6', '1'), ('C42', '2')), ('U6 BATT <- C43', ('U6', '14'), ('C43', '2')),
    ('U6 SW <- L5', ('U6', '3'), ('L5', '1')), ('U16 VDD <- C67', ('U16', 'D5'), ('C67', '1')), ('U16 PVDD <- C63', ('U16', 'F4'), ('C63', '1')),
    ('U16 SW <- L6', ('U16', 'F1'), ('L6', '2')), ('U16 DVDD <- C62', ('U16', 'C1'), ('C62', '1')),
    ('U12 VDD <- C46', ('U12', '3'), ('C46', '1')), ('U14 VDD <- C53/C51', ('U14', '5'), ('C51', '2')),
    ('FPC3 D+ <- D3', ('FPC3', '2'), ('D3', '2')), ('FPC3 D- <- D4', ('FPC3', '3'), ('D4', '2')),
    ('FPC4.5 <- D5', ('FPC4', '5'), ('D5', '2')), ('J11 <- D10', ('J11', '1'), ('D10', '2')),
    ('U2 VDD <- nearest 3V3 cap', None, None),
]
for name, a, b in checks:
    if not a: continue
    dd = dist(a, b)
    print(f'  {name:26s} {"n/a" if dd is None else f"{dd:6.0f}"}')
# U1 3V3 pins nearest 3V3 cap
caps3 = [p for p in pads if p['net'] == '3V3' and p['d'].startswith('C')]
for pin in ['11', '43', '54', '64', '77', '80']:
    pp = P.get(('U1', pin))
    if pp:
        m = min(caps3, key=lambda c: math.hypot(c['x'] - pp['x'], c['y'] - pp['y']))
        print(f'  U1.{pin:3s} 3V3 nearest cap {m["d"]:4s} {math.hypot(m["x"]-pp["x"], m["y"]-pp["y"]):6.0f}')
print('\n== RF segment geometry ==')
for l in [q for q in lines if q['Net'] in ('S31_RF', 'RF_FEED')]:
    print(f"  {l['Net']:8s} w={l['LineWidth']} ({l['StartX']:.0f},{l['StartY']:.0f})->({l['EndX']:.0f},{l['EndY']:.0f}) pads@start={pads_near(l['StartX'], l['StartY'], l['Net'], 25)} end={pads_near(l['EndX'], l['EndY'], l['Net'], 25)}")
for dsg in ['C36', 'C37', 'C38', 'L4', 'J5', 'U1']:
    for p in pads:
        if p['d'] == dsg and p['net'] in ('S31_RF', 'RF_FEED'): print(f"  pad {dsg}.{p['n']} {p['net']} @({p['x']},{p['y']}) {p.get('pad')}")
