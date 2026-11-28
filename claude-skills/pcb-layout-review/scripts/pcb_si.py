"""Catoo PCB SI/PI review: impedance, reference planes, return vias, RF gaps, power width."""
import json, sys, math, collections

d = sys.argv[1]
# ---- stackup (mil): JLC04121H-3313, overridable by argv JSON ----
S = dict(H=3.913, er=4.1, t=1.38, H2=3.913)  # L1-L2 prepreg 3313 0.0994mm; outer 1oz finished
if len(sys.argv) > 2: S.update(json.loads(sys.argv[2]))
v = json.loads(open(d + r'\pcb_dump.json', encoding='utf-8-sig').read())['value']
pv = json.loads(open(d + r'\pcb_poured.json', encoding='utf-8-sig').read())['value']
pm = {p['id']: p for p in json.loads(open(d + r'\pour_map.json', encoding='utf-8-sig').read())['value']}

# ---------- impedance formulas ----------
def weff(w, t, h):
    if t <= 0: return w
    return w + (t / math.pi) * (1 + math.log(4 * math.e / math.sqrt((t / h) ** 2 + (1 / math.pi / (w / t + 1.1)) ** 2)))
def microstrip(w, h=None, er=None, t=None):
    h = h or S['H']; er = er or S['er']; t = S['t'] if t is None else t
    we = weff(w, t, h); u = we / h
    a = 1 + (1 / 49) * math.log((u ** 4 + (u / 52) ** 2) / (u ** 4 + 0.432)) + (1 / 18.7) * math.log(1 + (u / 18.1) ** 3)
    b = 0.564 * ((er - 0.9) / (er + 3)) ** 0.053
    ee = (er + 1) / 2 + (er - 1) / 2 * (1 + 10 / u) ** (-a * b)
    f = 6 + (2 * math.pi - 6) * math.exp(-(30.666 / u) ** 0.7528)
    z = 60 / math.sqrt(ee) * math.log(f / u + math.sqrt(1 + (2 / u) ** 2))
    return z, ee
def K_ratio(k):
    kp = math.sqrt(1 - k * k)
    if k <= 0.7071: return math.pi / math.log(2 * (1 + math.sqrt(kp)) / (1 - math.sqrt(kp)))
    return math.log(2 * (1 + math.sqrt(k)) / (1 - math.sqrt(k))) / math.pi
def cpwg(w, s, h=None, er=None):
    h = h or S['H']; er = er or S['er']
    k = w / (w + 2 * s)
    k1 = math.tanh(math.pi * w / (4 * h)) / math.tanh(math.pi * (w + 2 * s) / (4 * h))
    r, r1 = K_ratio(k), K_ratio(k1)  # K/K'
    ee = (1 + er * r1 / r) / (1 + r1 / r)
    z = 60 * math.pi / math.sqrt(ee) / (r + r1)
    return z, ee
def zdiff(w, s, h=None):
    z0, _ = microstrip(w, h)
    return 2 * z0 * (1 - 0.48 * math.exp(-0.96 * s / (h or S['H'])))
def solve(fn, target, lo=1, hi=60):
    for _ in range(60):
        m = (lo + hi) / 2
        if fn(m) > target: lo = m
        else: hi = m
    return (lo + hi) / 2

print(f"Stackup used: H={S['H']:.3f} mil (L1->L2), er={S['er']}, t={S['t']} mil")
print('== single-ended microstrip Z0 (no soldermask) ==')
for w in [5, 5.6, 6, 8, 10, 12, 15, 20, 24]:
    print(f'  w={w:5} mil  Z0={microstrip(w)[0]:6.1f} ohm')
w50 = solve(lambda w: microstrip(w)[0], 50)
print(f'  -> 50 ohm microstrip width ~ {w50:.1f} mil ({w50*0.0254:.3f} mm); soldermask lowers Z ~2-3 ohm')
for s in [6, 8, 10]:
    wc = solve(lambda w: cpwg(w, s)[0], 50)
    print(f'  -> 50 ohm CPWG gap {s} mil: w ~ {wc:.1f} mil ({wc*0.0254:.3f} mm)')
for w in [5, 6, 8]:
    sp = solve(lambda s: -zdiff(w, s), -90, 2, 40)
    print(f'  -> 90 ohm diff: w={w} mil needs s~{sp:.1f} mil; s=6 gives {zdiff(w,6):.1f}')

# ---------- geometry helpers ----------
def ring_pts(ring, scale=1.0):
    pts = []
    if not ring: return pts
    if ring[0] == 'R':
        x, y, w, h = ring[1:5]; x, y, w, h = [q * scale for q in (x, y, w, h)]
        return [(x, y), (x + w, y), (x + w, y - h), (x, y - h)]
    if ring[0] == 'CIRCLE':
        cx, cy, r = [q * scale for q in ring[1:4]]
        return [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in [i * math.pi / 16 for i in range(32)]]
    i = 0; mode = 'L'
    cur = (ring[0] * scale, ring[1] * scale); pts.append(cur); i = 2
    while i < len(ring):
        tok = ring[i]
        if isinstance(tok, str):
            mode = tok; i += 1
            if mode == 'ARC': continue
            continue
        if mode == 'ARC':
            ang = tok; x, y = ring[i + 1] * scale, ring[i + 2] * scale; i += 3
            # approximate arc by 6 chords using circle through endpoints with given sweep
            x0, y0 = cur; ch = math.hypot(x - x0, y - y0)
            if abs(ang) < 1e-6 or ch < 1e-9: pts.append((x, y)); cur = (x, y); continue
            th = math.radians(ang); r = ch / 2 / math.sin(abs(th) / 2)
            mx, my = (x0 + x) / 2, (y0 + y) / 2; dd = math.sqrt(max(r * r - (ch / 2) ** 2, 0))
            ux, uy = -(y - y0) / ch, (x - x0) / ch
            sgn = 1 if (th > 0) == (abs(th) < math.pi) else -1
            cx, cy = mx + sgn * dd * ux, my + sgn * dd * uy
            a0 = math.atan2(y0 - cy, x0 - cx)
            for k in range(1, 7): a = a0 + th * k / 6; pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            cur = (x, y)
        else:
            x, y = tok * scale, ring[i + 1] * scale; i += 2; pts.append((x, y)); cur = (x, y)
    return pts
def in_poly(pt, rings):
    x, y = pt; inside = False
    for pts in rings:
        n = len(pts)
        for k in range(n):
            (x1, y1), (x2, y2) = pts[k], pts[(k + 1) % n]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1: inside = not inside
    return inside
def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)
def edge_dist(pt, rings):
    return min(seg_dist(pt, r[k], r[(k + 1) % len(r)]) for r in rings for k in range(len(r)))

# poured copper by (layer, net); poured fills are in 10-mil units
copper = collections.defaultdict(list)
for p in pv['poured']:
    net = pm.get(p['pourPrimitiveId'], {}).get('net')
    for f in p['pourFills']:
        rings = [ring_pts(r, 10.0) for r in f['path']['complexPolygon']]
        copper[(p['layer'], net)].append(rings)
def covered(pt, layer, net):
    return any(in_poly(pt, rings) for rings in copper.get((layer, net), []))
def any_net_at(pt, layer):
    for (ly, n), lst in copper.items():
        if ly == layer and any(in_poly(pt, r) for r in lst): return n
    return None

lines = [l for l in v['lines'] if l.get('Layer') in (1, 2)]
seglen = lambda l: math.hypot(l['EndX'] - l['StartX'], l['EndY'] - l['StartY'])
def samples(l, step=10):
    n = max(1, int(seglen(l) / step))
    return [(l['StartX'] + (l['EndX'] - l['StartX']) * k / n, l['StartY'] + (l['EndY'] - l['StartY']) * k / n) for k in range(n + 1)]

POWER = {'GND', 'VSYS', '3V3', 'BAT_CELL_POS', 'BAT_CELL_NEG', 'CHG_IN_PROT', 'CHG_CONTACT_5V', 'CHG_SW', 'BUCK_SW', 'AUD_BOOST', 'AUD_SW', 'LCD_VDD', 'S31_VDD_SPI', 'S31_PSRAM_1V8', 'AUD_1V8', 'BAT_FET_D', 'MIC_VDD', 'HAP_VREG', 'S31_VDDA_RF', 'BR_EXC'}
print('\n== reference plane check (signals) ==')
print('  TOP signals referenced to IN1 GND; BOTTOM signals to IN2 3V3')
bad = collections.defaultdict(float)
for l in lines:
    if l['Net'] in POWER or not l['Net']: continue
    ref_layer, ref_net = (15, 'GND') if l['Layer'] == 1 else (16, '3V3')
    pts = samples(l); miss = [pt for pt in pts if not covered(pt, ref_layer, ref_net)]
    if miss: bad[(l['Net'], 'TOP' if l['Layer'] == 1 else 'BOT', ref_net)] += seglen(l) * len(miss) / len(pts)
for k, ln in sorted(bad.items(), key=lambda x: -x[1]):
    if ln > 15: print(f'  {k[0]:18s} on {k[1]} not over {k[2]} for ~{ln:.0f} mil')

print('\n== signal vias: nearest GND via (return path) ==')
gv = [(x['X'], x['Y']) for x in v['vias'] if x['Net'] == 'GND']
far = []
for x in v['vias']:
    if x['Net'] in POWER or not x['Net']: continue
    dmin = min(math.hypot(x['X'] - g[0], x['Y'] - g[1]) for g in gv)
    far.append((dmin, x['Net'], round(x['X']), round(x['Y'])))
far.sort(reverse=True)
for dmin, n, xx, yy in far:
    flag = '  <-- >100mil' if dmin > 100 else ''
    print(f'  {n:18s} via@({xx},{yy}) nearest GND via {dmin:5.0f} mil{flag}')

print('\n== RF / USB detail ==')
def report(net):
    for l in [q for q in lines if q['Net'] == net]:
        pts = samples(l, 5)
        gaps = [edge_dist(pt, [r for rings in copper.get((l['Layer'], 'GND'), []) for r in rings]) - l['LineWidth'] / 2 for pt in pts] if copper.get((l['Layer'], 'GND')) else [999]
        g = min(gaps)
        under = sum(covered(pt, 15, 'GND') for pt in pts) / len(pts)
        z_ms = microstrip(l['LineWidth'])[0]; z_cp = cpwg(l['LineWidth'], max(g, 1))[0] if g < 60 else z_ms
        print(f'  {net:14s} w={l["LineWidth"]:4} len={seglen(l):5.0f} gapToGND={g:5.1f} IN1-GND under={under*100:3.0f}%  Zms={z_ms:5.1f} Zcpwg={z_cp:5.1f}')
for n in ['S31_RF', 'RF_FEED']: report(n)
gnd_rf = [(x['X'], x['Y']) for x in v['vias'] if x['Net'] == 'GND']
rf_pts = [pt for l in lines if l['Net'] in ('S31_RF', 'RF_FEED') for pt in samples(l, 5)]
near = sorted({g for g in gnd_rf for pt in rf_pts if math.hypot(g[0] - pt[0], g[1] - pt[1]) < 60})
print(f'  GND vias within 60 mil of RF path: {len(near)}  (RF length {sum(seglen(l) for l in lines if l["Net"] in ("S31_RF","RF_FEED")):.0f} mil)')
def pairinfo(a, b):
    la = [l for l in lines if l['Net'] == a]; lb = [l for l in lines if l['Net'] == b]
    La, Lb = sum(map(seglen, la)), sum(map(seglen, lb))
    sp = []
    for l in la:
        for pt in samples(l, 5):
            dm = min(seg_dist(pt, (q['StartX'], q['StartY']), (q['EndX'], q['EndY'])) for q in lb)
            sp.append(dm - (l['LineWidth']) )
    sp = [s for s in sp if s < 40]
    w = la[0]['LineWidth'] if la else 0
    s_med = sorted(sp)[len(sp) // 2] if sp else None
    print(f'  {a}/{b}: w={w} len {La:.0f}/{Lb:.0f} (diff {abs(La-Lb):.0f} mil); coupled gap median={s_med and round(s_med,1)} min={sp and round(min(sp),1)} -> Zdiff~{zdiff(w, s_med):.0f} ohm' if s_med else f'  {a}/{b}: not coupled')
pairinfo('USB_DP_PORT', 'USB_DM_PORT'); pairinfo('USB_JTAG_DP', 'USB_JTAG_DM')
for n in ['USB_DP_PORT', 'USB_DM_PORT', 'USB_JTAG_DP', 'USB_JTAG_DM']:
    ls = [l for l in lines if l['Net'] == n]
    u = sum(covered(pt, 15, 'GND') for l in ls for pt in samples(l)) / max(1, sum(len(samples(l)) for l in ls))
    print(f'  {n}: IN1 GND under {u*100:.0f}%')

print('\n== power path: narrowest track segments (IPC-2221 ext, dT=10C, outer 1oz) ==')
def ipc_ext(w, t=1.38, dT=10): return 0.048 * dT ** 0.44 * (w * t) ** 0.725
need = {'VSYS': 1.5, '3V3': 0.6, 'BAT_CELL_POS': 1.6, 'BAT_CELL_NEG': 1.6, 'CHG_IN_PROT': 1.2, 'CHG_CONTACT_5V': 1.2, 'AUD_BOOST': 1.0, 'AUD_SW': 1.5, 'LCD_VDD': 0.03, 'S31_VDD_SPI': 0.05, 'MOTOR_P': 0.3, 'MOTOR_N': 0.3, 'SPK_P': 0.6, 'SPK_N': 0.6, 'BAT_FET_D': 1.6, 'S31_PSRAM_1V8': 0.1, 'AUD_1V8': 0.02}
for n, I in need.items():
    segs = [l for l in lines if l['Net'] == n]
    if not segs: print(f'  {n:14s} (no tracks, pour only)'); continue
    wmin = min(l['LineWidth'] for l in segs)
    narrow = [l for l in segs if ipc_ext(l['LineWidth']) < I]
    tot = sum(seglen(l) for l in narrow)
    print(f'  {n:14s} need~{I}A  min w={wmin} mil -> {ipc_ext(wmin):.2f}A; segments below need: {len(narrow)} ({tot:.0f} mil)')
    for l in sorted(narrow, key=lambda q: q['LineWidth'])[:4]:
        print(f'      w={l["LineWidth"]} {("TOP" if l["Layer"]==1 else "BOT")} ({l["StartX"]:.0f},{l["StartY"]:.0f})->({l["EndX"]:.0f},{l["EndY"]:.0f}) len {seglen(l):.0f}')
vc = collections.Counter(x['Net'] for x in v['vias'])
print('  power vias (0.3mm, ~1A each conservative 0.5A):', {n: vc.get(n, 0) for n in ['VSYS', '3V3', 'BAT_CELL_POS', 'BAT_CELL_NEG', 'CHG_IN_PROT', 'AUD_BOOST']})
