import sys, math, pickle
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Arc
from kicad import xf, SYMS, U

s = pickle.load(open(__import__('os').environ.get('PKL', 'sch.pkl'), 'rb'))
W, H = 420, 297
crop = None
if len(sys.argv) > 2:
    crop = [float(v) for v in sys.argv[2].split(',')]  # x0,y0,x1,y1 in mm
fig = plt.figure(figsize=(42 / 2.54 * (1 if not crop else (crop[2] - crop[0]) / W * 2),
                          29.7 / 2.54 * (1 if not crop else (crop[3] - crop[1]) / H * 2)), dpi=int(__import__("os").environ.get("DPI","110")))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(*(crop[0::2] if crop else (0, W)))
ax.set_ylim(*((crop[3], crop[1]) if crop else (H, 0)))
ax.set_aspect('equal')
ax.axis('off')
ax.add_patch(plt.Rectangle((10, 10), W - 20, H - 20, fill=False, lw=0.6, color='#900'))
C = '#a00000'


def T(p, px, py):
    return xf(px, py, p.X, p.Y, p.rot, p.mirror)


for p in s.parts:
    sy = SYMS[p.lib]
    for it in sy['gfx']:
        k = it[0]
        if k == 'rect':
            _, x1, y1, x2, y2, fill = it
            pts = [T(p, x1, y1), T(p, x2, y1), T(p, x2, y2), T(p, x1, y2), T(p, x1, y1)]
            ax.plot([a for a, b in pts], [b for a, b in pts], color=C, lw=0.8)
        elif k == 'poly':
            pts = [T(p, a, b) for a, b in it[1]]
            ax.plot([a for a, b in pts], [b for a, b in pts], color=C, lw=0.8 + it[2] * 2)
        elif k == 'circle':
            _, cx, cy, r, fill = it
            c = T(p, cx, cy)
            ax.add_patch(plt.Circle(c, r, fill=(fill == 'outline'), color=C, lw=0.8))
        elif k == 'arc':
            _, a, m, e = it
            pa, pm, pe = T(p, *a), T(p, *m), T(p, *e)
            # circle through 3 points
            ax_, ay_ = pa; bx, by = pm; cx_, cy_ = pe
            d = 2 * (ax_ * (by - cy_) + bx * (cy_ - ay_) + cx_ * (ay_ - by))
            ux = ((ax_ ** 2 + ay_ ** 2) * (by - cy_) + (bx ** 2 + by ** 2) * (cy_ - ay_) + (cx_ ** 2 + cy_ ** 2) * (ay_ - by)) / d
            uy = ((ax_ ** 2 + ay_ ** 2) * (cx_ - bx) + (bx ** 2 + by ** 2) * (ax_ - cx_) + (cx_ ** 2 + cy_ ** 2) * (bx - ax_)) / d
            r = math.hypot(ax_ - ux, ay_ - uy)
            angs = [math.atan2(y - uy, x - ux) for x, y in (pa, pm, pe)]
            ts = [i / 20 for i in range(21)]
            # choose direction passing through mid
            a0, am, a1 = angs
            def norm(t): return (t - a0) % (2 * math.pi)
            if norm(am) < norm(a1):
                span = norm(a1)
            else:
                span = norm(a1) - 2 * math.pi
            xs = [ux + r * math.cos(a0 + span * t) for t in ts]
            ys = [uy + r * math.sin(a0 + span * t) for t in ts]
            ax.plot(xs, ys, color=C, lw=0.8)
        elif k == 'text':
            _, t, x, y, sz = it
            c = T(p, x, y)
            ax.text(c[0], c[1], t, fontsize=sz * 3, color=C, ha='center', va='center')
    for pin in sy['pins']:
        a = T(p, pin['x'], pin['y'])
        ang = math.radians(pin['ang'])
        b = T(p, pin['x'] + pin['len'] * math.cos(ang), pin['y'] + pin['len'] * math.sin(ang))
        ax.plot([a[0], b[0]], [a[1], b[1]], color=C, lw=0.8)
        if not sy['hide_pin_numbers'] and not sy['power']:
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            ax.text(mx, my - 0.3, pin['num'], fontsize=3.2, color=C, ha='center', va='bottom')
    (rx, ry, ra, rj), (vx, vy, va, vj) = s.field_positions(p)
    al = 'left' if rj == 'left' else 'center'
    rrot = 90 if (ra == 90) != (p.rot in (90, 270)) else 0
    if not sy['ref_hidden']:
        ax.text(rx, ry, p.ref + (' (DNP)' if p.dnp else ''), fontsize=4.2, color='#006060', ha=al, va='center', rotation=rrot)
    if not (sy['val_hidden'] or p.hide_val):
        ax.text(vx, vy, p.value, fontsize=4.2, color='#006060', ha=al, va='center')
    if p.dnp:
        xs = [q[0] for n, q in p.pins()]; ys = [q[1] for n, q in p.pins()]
        ax.plot([min(xs), max(xs)], [min(ys), max(ys)], color='#888', lw=0.5)

for a, b in s.wires:
    ax.plot([a[0], b[0]], [a[1], b[1]], color='#008000', lw=0.9)
for j in s.junctions:
    ax.add_patch(plt.Circle(j, 0.45, color='#008000'))
for name, xy, ang in s.labels:
    ha = 'right' if ang in (180, 270) else 'left'
    ax.text(xy[0], xy[1] - 0.2, name, fontsize=4.5, color='black', ha=ha, va='bottom',
            rotation=90 if ang in (90, 270) else 0)
for t, x, y, size, bold in s.texts:
    ax.text(x, y, t, fontsize=size * 3.2, color='#000080', ha='left', va='top', weight='bold' if bold else 'normal')
fig.savefig(sys.argv[1])
