# Independent connectivity check reading ONLY the written .kicad_sch file
import sys, math
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kicad import parse
t = parse(open(sys.argv[1]).read())[0]
def find(node, key): return [x for x in node if isinstance(x, list) and x and x[0] == key]
def val(node, key):
    r = find(node, key); return r[0][1:] if r else None
lib = {}
for sy in find(find(t, 'lib_symbols')[0], 'symbol'):
    name = sy[1].strip('"'); pins = []
    power = bool(find(sy, 'power'))
    for sub in find(sy, 'symbol'):
        for p in find(sub, 'pin'):
            at = val(p, 'at'); num = val(p, 'number')[0].strip('"')
            pins.append((num, float(at[0]), float(at[1]), p[1]))
    lib[name] = (pins, power)
parent = {}
def F(a):
    parent.setdefault(a, a)
    while parent[a] != a: a = parent[a]
    return a
def Un(a, b): parent[F(a)] = F(b)
R = lambda v: round(float(v), 3)
pinpts = {}
for s in find(t, 'symbol'):
    lid = val(s, 'lib_id')[0].strip('"'); at = val(s, 'at'); X, Y, rot = float(at[0]), float(at[1]), int(at[2])
    ref = [p[2].strip('"') for p in find(s, 'property') if p[1] == '"Reference"'][0]
    value = [p[2].strip('"') for p in find(s, 'property') if p[1] == '"Value"'][0]
    pins, power = lib[lid]
    mir = find(s, 'mirror')
    for num, px, py, typ in pins:
        if mir and mir[0][1] == 'x': py = -py
        r = math.radians(rot); x = px * math.cos(r) - py * math.sin(r); y = px * math.sin(r) + py * math.cos(r)
        pt = (R(X + x), R(Y - y))
        node = ('pin', ref, num)
        Un(node, ('pt', pt)); pinpts.setdefault(pt, []).append(node)
        if power and typ == 'power_in': Un(node, ('net', value))
for w in find(t, 'wire'):
    a, b = [tuple(R(v) for v in xy[1:]) for xy in find(find(w, 'pts')[0], 'xy')]
    Un(('pt', a), ('pt', b))
for l in find(t, 'label'):
    at = val(l, 'at'); Un(('pt', (R(at[0]), R(at[1]))), ('net', l[1].strip('"')))
nets = {}
for k in list(parent):
    if k[0] == 'pin' and not k[1].startswith('#'):
        nets.setdefault(F(k), []).append('%s.%s' % (k[1], k[2]))
names = {F(k): k[1] for k in parent if k[0] == 'net'}
out = {}
for r, m in nets.items():
    out[names.get(r, 'N$' + sorted(m)[0])] = sorted(m)
ref = {}
for line in open(sys.argv[2]):
    n, *m = line.split(); ref[n] = sorted(m)
a = {tuple(v) for v in out.values()}; b = {tuple(v) for v in ref.values()}
print('nets in file:', len(a), ' nets expected:', len(b), ' identical:', a == b)
print('named nets match:', all(out.get(k) == v for k, v in ref.items() if not k.startswith('N$')))
singles = [v for v in out.values() if len(v) == 1]
print('single-pin nets (unconnected pins):', singles)
# --- ERC-like power pin check: power_out drivers per net, power_in pins must be driven
types = {}
for s_ in find(t, 'symbol'):
    lid = val(s_, 'lib_id')[0].strip('"')
    ref_ = [p[2].strip('"') for p in find(s_, 'property') if p[1] == '"Reference"'][0]
    for num, px, py, typ in lib[lid][0]:
        types[('pin', ref_, num)] = typ
drv, sinks = {}, {}
for k, typ in types.items():
    r = F(k)
    if typ == 'power_out': drv.setdefault(r, []).append('%s.%s' % k[1:])
    if typ == 'power_in': sinks.setdefault(r, []).append('%s.%s' % k[1:])
netname = lambda r: names.get(r, '?')
bad = [(netname(r), v) for r, v in drv.items() if len(v) > 1]
undriven = [(netname(r), v[:3]) for r, v in sinks.items() if r not in drv]
print('nets with >1 power_out:', bad)
print('power_in nets without driver:', undriven)
print('drivers:', {netname(r): v for r, v in drv.items()})
