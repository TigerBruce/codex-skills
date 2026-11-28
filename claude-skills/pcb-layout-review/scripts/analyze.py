import json, sys, re, collections
d = sys.argv[1]
env = json.loads(open(d + r'\net_jlc.json', encoding='utf-8-sig').read())
net = json.loads(env['value'])
comps = net['components']
out = open(d + r'\summary.txt', 'w', encoding='utf-8')
p = lambda *a: print(*a, file=out)

nets = collections.defaultdict(list)
desigs = collections.Counter()
p('== COMPONENTS ==')
for uid, c in sorted(comps.items(), key=lambda kv: kv[1]['props'].get('Designator', '')):
    pr = c['props']
    des = pr.get('Designator', '?')
    desigs[des] += 1
    val = pr.get('Value', '') or pr.get('Manufacturer Part', '') or pr.get('DeviceName', '')
    p(f"{des} | {pr.get('DeviceName','')} | MPN={pr.get('Manufacturer Part','')} | LCSC={pr.get('Supplier Part','')} | FP={pr.get('FootprintName','')} | BOM={pr.get('Add into BOM','')} PCB={pr.get('Convert to PCB','')} | val={pr.get('Value','')}")
    for k, pin in c.get('pinInfoMap', {}).items():
        n = pin.get('net', '')
        nets[n].append(f"{des}.{pin['number']}({pin['name']})")
        p(f"    {pin['number']:>4} {pin['name']:<20} -> {n or '<NC>'}")

p('\n== DUPLICATE DESIGNATORS ==')
for k, v in desigs.items():
    if v > 1: p(k, v)

p('\n== NETS (pin count) ==')
for n, pins in sorted(nets.items(), key=lambda kv: (len(kv[1]), kv[0])):
    if n == '': continue
    p(f"[{len(pins)}] {n}: {' '.join(pins)}")

p('\n== UNCONNECTED PINS ==')
p(' '.join(nets.get('', [])))
out.close()
print('components', len(comps), 'nets', len(nets) - (1 if '' in nets else 0), 'nc pins', len(nets.get('', [])))
