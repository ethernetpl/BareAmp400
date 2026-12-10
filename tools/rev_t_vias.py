"""Uzupelnia przelotki zszywajace GND (siatka 5 mm) tam, gdzie ich brak. Uzycie: stitch.py in.kicad_pcb out.kicad_pcb [--dry]"""
import sys, math, pcbnew
T, F = pcbnew.ToMM, pcbnew.FromMM
src, dst = sys.argv[1], sys.argv[2]
DRY = "--dry" in sys.argv
b = pcbnew.LoadBoard(src)
OX, OY = 50.0, 40.0
gnd = b.GetNetInfo().GetNetItem("GND")

def fill():
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())

def gnd_fill(layer):
    ps = pcbnew.SHAPE_POLY_SET()
    for z in b.Zones():
        if z.GetNetname() == "GND" and z.IsOnLayer(layer):
            ps.BooleanAdd(z.GetFilledPolysList(layer))
    return ps

fill()
fF, fB = gnd_fill(pcbnew.F_Cu), gnd_fill(pcbnew.B_Cu)

# raport wysp GND na F.Cu
vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == "GND"]
pads = [p for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() == "GND"]
print("wyspy GND F.Cu:", fF.OutlineCount())
for i in range(fF.OutlineCount()):
    one = pcbnew.SHAPE_POLY_SET(); one.AddOutline(fF.Outline(i))
    for h in range(fF.HoleCount(i)): one.AddHole(fF.Hole(i, h))
    nv = sum(1 for v in vias if one.Contains(v.GetPosition()))
    area = one.Area() / 1e12
    bb = one.BBox()
    if nv < 2:
        print(f"  wyspa {i}: {area:.1f} mm2, przelotek {nv}, bbox ({T(bb.GetX())-OX:.1f},{T(bb.GetY())-OY:.1f})-({T(bb.GetRight())-OX:.1f},{T(bb.GetBottom())-OY:.1f})")

R_VIA, DRILL = 0.4, 0.4
MARGIN = 0.15
edge = b.GetBoardEdgesBoundingBox()
cys = []
for f in b.GetFootprints():
    for lay in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
        c = f.GetCourtyard(lay)
        if c.OutlineCount():
            c2 = pcbnew.SHAPE_POLY_SET(c); c2.Inflate(F(0.3), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, F(0.01))
            cys.append((f.GetReference(), c2))
holes = [(p.GetPosition(), max(T(p.GetDrillSize().x), T(p.GetDrillSize().y)) / 2) for f in b.GetFootprints() for p in f.Pads()
         if p.GetDrillSize().x > 0]

def inside_full(ps, p, r):
    if not ps.Contains(p):
        return False
    return all(ps.Contains(pcbnew.VECTOR2I(int(p.x + F(r) * math.cos(a)), int(p.y + F(r) * math.sin(a))))
            for a in [k * math.pi / 8 for k in range(16)])

x0 = math.floor(T(edge.GetX()) - OX); x1 = T(edge.GetRight()) - OX
y0 = math.floor(T(edge.GetY()) - OY); y1 = T(edge.GetBottom()) - OY
added = []
existing = [(T(v.GetPosition().x) - OX, T(v.GetPosition().y) - OY) for v in vias]
REMOVED = [(17.5, 99.74), (23.5, 7.5), (24.5, 97.84), (28.5, 7.5), (28.5, 99.28), (32.13, 96.91), (32.5, 99.28), (32.5, 104.74), (32.5, 109.74), (32.5, 114.74), (36.5, 98.76), (37.13, 96.91), (43.5, 92.5), (43.5, 95.24), (47.5, 92.0), (47.5, 94.74), (48.5, 92.5), (48.5, 95.24), (52.5, 94.74), (52.5, 104.74), (52.5, 109.74), (53.5, 95.24), (53.5, 105.24), (56.46, 107.32), (57.5, 92.0), (57.5, 109.74), (58.5, 92.5), (58.5, 97.5), (58.5, 102.5), (63.5, 92.5), (63.5, 97.5), (63.5, 102.5), (63.5, 107.5), (63.5, 112.5), (63.5, 117.5), (203.5, 107.5), (208.5, 92.5), (208.5, 97.5)]
MOVED = [(64.0, 58.0), (34.0, 12.0), (25.58, 8.06), (64.0, 12.0), (65.87, 25.05), (33.0, 52.8), (30.57, 55.61), (166.0, 95.0), (157.46, 96.77), (191.0, 111.0), (209.08, 97.16), (116.0, 114.5), (116.41, 115.5)]
def in_scope(x, y):
    return (x < 72 and y > 85) or (170 < x < 220 and y > 85) or any(math.hypot(x - a, y - c) < 9 for a, c in MOVED)
cands = [(x, y, 2.0) for x, y in REMOVED]
gx = x0 + ((3.5 - x0) % 5)
while gx < x1:
    gy = y0 + ((2.5 - y0) % 5)
    while gy < y1:
        cands.append((gx, gy, 6.0)); gy += 5
    gx += 5
for gx, gy, dmin in cands:
        if not in_scope(gx, gy): continue
        if min((math.hypot(gx - ex, gy - ey) for ex, ey in existing + added), default=99) >= dmin:
            p = pcbnew.VECTOR2I(F(gx + OX), F(gy + OY))
            rr = R_VIA + MARGIN
            ok = inside_full(fF, p, rr) and inside_full(fB, p, rr)
            ok = ok and not any(c.Contains(p) for _, c in cys)
            ok = ok and all(math.hypot(T(h.x) - gx - OX, T(h.y) - gy - OY) > hr + DRILL / 2 + 0.5 for h, hr in holes)
            if ok:
                added.append((gx, gy))
print("dodaje", len(added), added)
if not DRY:
    for gx, gy in added:
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(pcbnew.VECTOR2I(F(gx + OX), F(gy + OY)))
        v.SetWidth(F(2 * R_VIA)); v.SetDrill(F(DRILL)); v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(gnd)
        b.Add(v)
    fill()
    b.Save(dst)
    print("zapisano", dst)
