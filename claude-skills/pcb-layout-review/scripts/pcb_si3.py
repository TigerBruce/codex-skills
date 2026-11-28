import json, sys, math, collections
d = sys.argv[1]
core = float(sys.argv[2]) if len(sys.argv) > 2 else 35.4  # mil, JLC04121H-3313 core estimate
src2 = open(d + r'\pcb_si.py', encoding='utf-8').read()
g = {'__name__': 'x', 'sys': sys}
sys.argv = [sys.argv[0], d]
exec(src2.split("print(f\"Stackup used")[0], g)
exec(src2[src2.index('# ---------- geometry helpers'):src2.index('POWER = ')], g)
S, microstrip, cpwg, covered, copper, v = g['S'], g['microstrip'], g['cpwg'], g['covered'], g['copper'], g['v']
H2 = S['H'] + 0.6 + core  # top -> IN2 when IN1 is cut
print(f'RF reference to IN2: H = {H2:.1f} mil (prepreg {S["H"]} + IN1 cu 0.6 + core {core})')
lines = [l for l in v['lines'] if l.get('Layer') in (1, 2)]
seglen = lambda l: math.hypot(l['EndX'] - l['StartX'], l['EndY'] - l['StartY'])
for l in [q for q in lines if q['Net'] in ('S31_RF', 'RF_FEED')]:
    pts = g['samples'](l, 5)
    rings = [r for rr in copper.get((1, 'GND'), []) for r in rr]
    gap = min(g['edge_dist'](pt, rings) for pt in pts) - l['LineWidth'] / 2
    in1 = sum(covered(pt, 15, 'GND') for pt in pts) / len(pts)
    in2 = sum(covered(pt, 16, 'GND') for pt in pts) / len(pts)
    h = S['H'] if in1 > 0.5 else H2
    z = cpwg(l['LineWidth'], gap, h, S['er'])[0]
    print(f"  {l['Net']:8s} w={l['LineWidth']:4} len={seglen(l):4.0f} gap={gap:5.1f} IN1={in1*100:3.0f}% IN2={in2*100:3.0f}% ref={'IN1' if h==S['H'] else 'IN2'} Zcpwg={z:5.1f}")
for gap in [6, 8, 10]:
    w = g['solve'](lambda w: cpwg(w, gap, H2, S['er'])[0], 50, 2, 120)
    print(f'  50 ohm CPWG referencing IN2, gap {gap} mil -> w ~ {w:.1f} mil ({w*0.0254:.2f} mm)')
for p in v['pads']:
    if p['net'] in ('S31_RF', 'RF_FEED'):
        pt = (p['x'], p['y'])
        print(f"  pad {p['d']}.{p['n']} IN1-GND under={covered(pt,15,'GND')} IN2-GND under={covered(pt,16,'GND')}")
print('\n== reference plane check v2: TOP over IN1 GND, BOT over IN2 (GND or 3V3) ==')
POWER = {'GND', 'VSYS', '3V3', 'BAT_CELL_POS', 'BAT_CELL_NEG', 'CHG_IN_PROT', 'CHG_CONTACT_5V', 'CHG_SW', 'BUCK_SW', 'AUD_BOOST', 'AUD_SW', 'LCD_VDD', 'S31_VDD_SPI', 'S31_PSRAM_1V8', 'AUD_1V8', 'BAT_FET_D', 'MIC_VDD', 'HAP_VREG', 'S31_VDDA_RF', 'BR_EXC', 'S31_RF', 'RF_FEED'}
bad = collections.defaultdict(float)
for l in lines:
    if l['Net'] in POWER or not l['Net']: continue
    pts = g['samples'](l)
    if l['Layer'] == 1: miss = [pt for pt in pts if not covered(pt, 15, 'GND')]
    else: miss = [pt for pt in pts if not (covered(pt, 16, 'GND') or covered(pt, 16, '3V3'))]
    if miss: bad[(l['Net'], 'TOP' if l['Layer'] == 1 else 'BOT')] += seglen(l) * len(miss) / len(pts)
for k, ln in sorted(bad.items(), key=lambda x: -x[1]):
    if ln > 20: print(f'  {k[0]:18s} on {k[1]} without solid reference ~{ln:.0f} mil')
print('\n== USB pairs reference & ESD ==')
for n in ['USB_DP_PORT', 'USB_DM_PORT', 'USB_JTAG_DP', 'USB_JTAG_DM']:
    ls = [l for l in lines if l['Net'] == n]
    print(f"  {n}: layers={sorted({l['Layer'] for l in ls})} widths={sorted({l['LineWidth'] for l in ls})} len={sum(map(seglen, ls)):.0f}")
