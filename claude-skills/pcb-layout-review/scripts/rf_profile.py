"""Lateral copper profile around RF traces on every layer (actual cutouts)."""
import json, sys, math
d = sys.argv[1]
src = open(d + r'\pcb_si.py', encoding='utf-8').read()
g = {'__name__': 'x', 'sys': sys}; sys.argv = [sys.argv[0], d, '{"H":3.913,"er":4.1,"t":1.6}']
exec(src.split('print(f"Stackup used')[0], g); exec(src[src.index('# ---------- geometry helpers'):src.index('POWER = ')], g)
v, any_net_at = g['v'], g['any_net_at']
rf = [l for l in v['lines'] if l.get('Net') in ('S31_RF', 'RF_FEED') and l.get('Layer') in (1, 2)]
print('RF segments:')
for l in rf:
    print(f"  {l['Net']:8s} L{l['Layer']} w={l['LineWidth']:.2f}mil ({l['LineWidth']*0.0254:.3f}mm) ({l['StartX']:.0f},{l['StartY']:.0f})->({l['EndX']:.0f},{l['EndY']:.0f}) len={math.hypot(l['EndX']-l['StartX'],l['EndY']-l['StartY'])*0.0254:.2f}mm")
names = {1: 'TOP', 15: 'IN1', 16: 'IN2', 2: 'BOT'}
print('\nLateral scan (perpendicular to trace) at segment midpoints: distance from trace CENTER to first copper on each side, per layer (mm)')
for l in rf:
    L = math.hypot(l['EndX'] - l['StartX'], l['EndY'] - l['StartY'])
    if L < 5: continue
    ux, uy = (l['EndX'] - l['StartX']) / L, (l['EndY'] - l['StartY']) / L
    nx, ny = -uy, ux
    for frac in (0.25, 0.5, 0.75):
        cx, cy = l['StartX'] + ux * L * frac, l['StartY'] + uy * L * frac
        out = []
        for ly in (1, 15, 16, 2):
            res = []
            for sgn in (1, -1):
                found = None
                for k in range(1, 400):  # 0.5 mil steps up to 200 mil
                    dd = k * 0.5
                    n = any_net_at((cx + sgn * nx * dd, cy + sgn * ny * dd), ly)
                    if n == 'GND': found = dd; break
                res.append(found)
            center = any_net_at((cx, cy), ly)
            fmt = lambda x: '-' if x is None else f'{x*0.0254:.3f}'
            out.append(f"{names[ly]}:center={center or 'void'} L/R={fmt(res[0])}/{fmt(res[1])}")
        print(f"  {l['Net']:8s} @({cx:.0f},{cy:.0f}) " + ' | '.join(out))
