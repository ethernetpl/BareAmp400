"""Routing HF_PA_2xHT20340S (etap route): jawna geometria sieci RF/mocy + prosty router dla sieci malej mocy.

Wywolywany z build.py po rozmieszczeniu. Wspolrzedne lokalne plytki (mm, (0,0) = lewy gorny rog, y w dol),
jak w placement.py. Kolejnosc (CLAUDE.md, etap route):
  1. masa: strefa GND na B.Cu (cala plytka, B.Cu dociskana do rozpraszacza: ZADNEJ innej miedzi na B.Cu),
     strefa GND na F.Cu (najnizszy priorytet), przelotki przy padach GND i zszywajace;
  2. dreny i zasilanie: strefy D_A/D_B (F.Cu), korytarze do T2/T3, szyna +50 V (jawne segmenty);
  3. bramki i wejscie (symetria A/B), transformatory i banki C17-C40, wyjscie;
  4. bias/PTT/+12V: router siatkowy A* tylko na F.Cu (szerokosc 0,5 mm).
Polowka B drenow = lustro polowki A wzgledem osi y = 58 (AXIS). Siec bramek: przesuniecie o DY = 40.
"""
import fnmatch
import heapq
import math

import numpy as np
import pcbnew

import placement as PL

mm = pcbnew.FromMM
AX = PL.AXIS            # 58: os T2/T3/T4 (lustro drenow)
RES = 0.2               # siatka routera/rastra, mm
MARGIN = 0.15           # zapas na zaokraglenie rastra
CLR = {"RF_HiPwr": 1.0, "Power_50V": 0.8, "Default": 0.2}
EDGE_CLR = 0.5
SMALL_W = 0.5           # szerokosc sciezek malej mocy
VIA_D, VIA_DRILL = 0.8, 0.4      # przelotki GND (PCBWay: wiertlo >= 0,3, pierscien >= 0,15)

# ----------------------------------------------------------------------------- geometria jawna
# (siec, warstwa, szerokosc, [punkty])  -- warstwa zawsze F.Cu (B.Cu = tylko masa)


def my(pts):
    """Lustro wzgledem osi drenow y = AX (polowka A -> polowka B)."""
    return [(x, 2 * AX - y) for (x, y) in pts]


def sh(pts, dy=PL.DY):
    return [(x, y + dy) for (x, y) in pts]


TRACKS = []


def T(net, w, *pts):
    TRACKS.append((net, w, list(pts)))


# --- wejscie RF (15 W max, klasa Default): J1 -> R1 (bocznik) -> R2 (szeregowy) -> R3 (bocznik) -> T1.1
T("/RF_IN", 2.0, (6.0, 38.0), (31.0, 38.0))
T("/RF_IN", 2.0, (31.0, 38.0), (31.0, 45.5), (43.0, 45.5), (43.0, 38.0))   # objazd pod padem R1.2 (GND)
T("Net-(R2-~-Pad2)", 2.0, (48.08, 38.0), (55.0, 38.0))
T("Net-(R2-~-Pad2)", 2.0, (48.08, 38.0), (48.08, 50.0), (35.0, 50.0), (35.0, 64.0))   # -> T1.1 (rev K: x 35)

# --- uzwojenia wtorne T1 -> C1/C2 (lustro wzgledem osi T1, y = 68): rowne dlugosci
T("/SEC_A", 1.5, (55.0, 65.04), (65.0, 65.04))                    # rev K: T1.3 (55, 64), R4/R5 x 60/65
T("/SEC_A", 1.5, (58.0, 65.04), (58.0, 48.0), (62.53, 48.0))   # pion jak w rev J (C46/C47 obok)
T("/SEC_B", 1.5, (55.0, 70.96), (65.0, 70.96))
T("/SEC_B", 1.5, (58.0, 70.96), (58.0, 88.0), (62.53, 88.0))

# --- siec bramek A; B = przesuniecie o DY (te same odcinki)
GATE_A = [
    ("/G_A", 1.5, [(82.5, 46.96), (65.47, 46.96), (65.47, 48.0)]),
    ("/G_A", 0.8, [(67.91, 44.0), (67.91, 46.96)]),                  # R8.1
    ("Net-(Q1-G)", 1.5, [(80.0, 38.0), (80.0, 44.04)]),
    ("Net-(Q1-G)", 1.2, [(77.5, 44.04), (82.5, 44.04)]),
]
for net, w, pts in GATE_A:
    T(net, w, *pts)
    nb = net.replace("G_A", "G_B").replace("Q1-G", "Q2-G")
    T(nb, w, *sh(pts))
T("/G_A", 1.5, (72.0, 53.53), (72.0, 46.96))                        # C3.1 -> G_A
T("/G_B", 1.5, (72.0, 79.97), (72.0, 86.96))                        # C4.2 -> G_B
# lancuch tlumiacy C3-R6-R7-C4
T("Net-(C3-~-Pad2)", 1.5, (72.0, 56.47), (72.0, 59.99))
T("Net-(R6-~-Pad2)", 2.0, (72.0, 65.01), (72.0, 68.99))
T("Net-(C4-~-Pad1)", 1.5, (72.0, 74.01), (72.0, 77.03))

# --- dreny (rev K): korytarze do linii Guanella na rdzeniach 2643102002 (pady wejsciowe x = 113)
# D_A: T2.1 (113; 34,5) -> lewy korytarz XL -> T3.1 (113; 74,5); D_B: T3.3 (113; 81,5) -> prawy korytarz XR
# (pod rdzeniami T2/T3) -> T2.3 (113; 41,5). Obie galezie 53,4 mm. Pady 6 x 5 mm, odstep od korytarzy 1,2 mm.
XL, XR = 106.3, 119.7
TP = 113.0                                  # x padow wejsciowych T2/T3
T("/D_A", 3.5, (TP, 34.5), (XL, 34.5))
T("/D_A", 5.0, (XL, 34.5), (XL, 74.5))
T("/D_A", 3.5, (XL, 74.5), (TP, 74.5))
T("/D_B", 3.5, (TP, 81.5), (XR, 81.5))
T("/D_B", 5.0, (XR, 81.5), (XR, 41.5))
T("/D_B", 3.5, (XR, 41.5), (TP, 41.5))
# dlawiki: L1.1 (108, 9) -> D_A (strefa przy T2.1), L2.1 (108, 107) -> D_B (strefa przy T3.3); lustro
T("/D_A", 3.5, (108.0, 9.0), (108.0, 34.5))
T("/D_B", 3.5, (108.0, 81.5), (108.0, 107.0))

# --- wyjscie Guanella -> banki blokady DC -> T4 (polowka OB = lustro OA wzgledem y = 58)
BX0, BX1 = PL.BANK_X, PL.BANK_X + 5 * 3.6          # 166 .. 184
BY = PL.BANK_Y                                      # 30: wiersz C17-C22; 35: wiersz C23-C28
XJ = BX0 - 3.6                                      # spiecie rzedow TLT_OA (1,1 mm od padow banku)
XO = BX1 + 5.0                                      # pionowy odcinek OUT_A do T4.1 (1,5 mm od padow banku)
OUT_A = [
    ("/TLT_OA", 1.8, [(XJ, BY - 1.8), (BX1, BY - 1.8)]),          # gorny rzad C17-C22 (pin 1)
    ("/TLT_OA", 1.8, [(XJ, BY + 6.8), (BX1, BY + 6.8)]),          # dolny rzad C23-C28 (pin 2)
    ("/TLT_OA", 2.3, [(XJ, BY - 1.8), (XJ, BY + 6.8)]),           # spiecie rzedow
    ("/TLT_OA", 3.5, [(157.0, 34.5), (XJ - 1.8, 34.5)]),          # T2.2 -> spiecie (3,5 mm konczy sie
    ("/TLT_OA", 2.3, [(XJ - 1.8, 34.5), (XJ, 34.5)]),             #  2,4 mm od C23.1 OUT_A, dalej 2,3 mm)
    ("/OUT_A", 3.2, [(BX0 + 0.4, BY + 2.5), (XO, BY + 2.5)]),     # srodek bloku (OUT_A)
    ("/OUT_A", 4.3, [(XO, BY + 2.5), (XO, 53.0), (195.0, 53.0)]), # -> T4.1
]
for net, w, pts in OUT_A:
    T(net, w, *pts)
    T(net.replace("OA", "OB").replace("OUT_A", "OUT_B"), w, *my(pts))
T("/TLT_MID", 3.5, (157.0, 41.5), (157.0, 74.5))                 # T2.4 -> T3.2
T("/RF_OUT", 3.5, (233.0, 53.0), (247.0, 53.0))                   # T4.2 -> J2.1
T("GND", 3.0, (233.0, 63.0), (247.0, 63.0), (247.0, 59.0))        # T4.4 (ekran) -> J2.2

# --- zasilanie +50 V (rev K): J4 -> szyna gorna (L1) i pionowa x = 207 (C48.1, miedzy padami T4,
# pod jego rdzeniami) -> szyna dolna do L2; 10 A na galaz, odcinek J4 - rozgalezienie 20 A
YT = 9.0
XS = 207.0
YB = 107.0
T("+50V", 10.0, (XS, YT), (227.5, YT))           # rev L: konczy sie 0,4 mm przed otworem NPTH J4 (O6,2)
T("+50V", 6.0, (128.0, YT), (XS, YT))
T("+50V", 6.0, (XS, YT), (XS, YB), (128.0, YB))
for x in (135.525, 141.525):                        # C13.1 / C14.1 (+50V) i C15.2 / C16.2 (lustro)
    T("+50V", 2.0, (x, YT + 2.0), (x, 15.5))
    T("+50V", 2.0, (x, YB - 2.0), (x, 100.5))

# ----------------------------------------------------------------------------- strefy
# Strefy drenow (F.Cu), sumy prostokatow (x0, y0, x1, y1); D_B = lustro D_A.
ZONE_DA = [
    (87.7, 35.0, 102.6, 45.3),     # Q1.3 + C49 (pin 1)
    (102.6, 32.0, 116.0, 37.0),    # rev K: do T2.1 (pad 110..116 x 32..37), 2 mm od T2.3 (D_B)
]


def mirror_rect(r):
    x0, y0, x1, y1 = r
    return (x0, 2 * AX - y1, x1, 2 * AX - y0)


# D_B: Q2.3 i C50 sa PRZESUNIECIEM polowki A (C50 pod Q2, jak C49 pod Q1), a dojscie do T3.3
# jest LUSTREM (L2 i T3.3 lustrzane wzgledem y = 58). Odleglosci Q.D-C, Q.D-L, Q.D-T rowne.
ZONE_DB = [(87.7, 35.0 + PL.DY, 102.6, 45.3 + PL.DY)] + [mirror_rect(r) for r in ZONE_DA[1:]]
ZONES = [("/D_A", ZONE_DA, 2), ("/D_B", ZONE_DB, 2),
         ("+50V", [(226.0, YT - 5.0, 236.0, YT + 5.0)], 2)]   # rev L: szyna 10 mm -> pole O10 J4 (pelna szerokosc)

# Sieci malej mocy do routera (kolejnosc ma znaczenie: najdluzsze najpierw)
SMALL_NETS = ["Net-(D3-A)", "+12V", "Net-(D1-A)", "/PTT", "Net-(D2-A)", "Net-(Q3-G)", "/V_BIAS_IN",
              "/BIAS_RAIL", "Net-(R16-~-Pad2)", "Net-(R17-~-Pad2)", "/BIAS_A", "/BIAS_B"]


# ============================================================================= implementacja
class Ctx:
    def __init__(self, board, P):
        self.b = board
        self.P = P
        self.items = []          # (layers:set, net, kind, geom)
        self.paths = {}          # net -> lista polilinii (do raportu)

    def netobj(self, name):
        ni = self.b.FindNet(name)
        if ni is None:
            raise SystemExit(f"routing: brak sieci {name}")
        return ni

    @staticmethod
    def cls(net):
        # te same wzorce co w .kicad_pro (net_settings.netclass_patterns)
        if any(fnmatch.fnmatchcase(net or "", p) for p in ("/D_A", "/D_B", "/TLT_*", "/OUT_*", "/RF_OUT")):
            return "RF_HiPwr"
        if net == "+50V":
            return "Power_50V"
        return "Default"

    # --- dodawanie miedzi
    def track(self, net, w, pts, layer=pcbnew.F_Cu):
        ni = self.netobj(net)
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(self.b)
            t.SetStart(self.P(*a))
            t.SetEnd(self.P(*b))
            t.SetWidth(mm(w))
            t.SetLayer(layer)
            t.SetNet(ni)
            self.b.Add(t)
            self.items.append(({"F" if layer == pcbnew.F_Cu else "B"}, net, "cap", (a, b, w / 2)))
        self.paths.setdefault(net, []).append((w, pts))

    def via(self, net, x, y, d=VIA_D, drill=VIA_DRILL):
        v = pcbnew.PCB_VIA(self.b)
        v.SetPosition(self.P(x, y))
        v.SetWidth(mm(d))
        v.SetDrill(mm(drill))
        v.SetNet(self.netobj(net))
        self.b.Add(v)
        self.items.append(({"F", "B"}, net, "cap", ((x, y), (x, y), d / 2)))

    def zone(self, net, rects, layer, prio, connection=pcbnew.ZONE_CONNECTION_FULL, min_w=0.25):
        poly = None
        for (x0, y0, x1, y1) in rects:
            sp = pcbnew.SHAPE_POLY_SET()
            sp.NewOutline()
            for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
                v = self.P(x, y)
                sp.Append(v.x, v.y)
            if poly is None:
                poly = sp
            else:
                poly.BooleanAdd(sp)
        z = pcbnew.ZONE(self.b)
        z.SetLayer(layer)
        z.SetNet(self.netobj(net))
        z.SetAssignedPriority(prio)
        z.SetPadConnection(connection)
        z.SetMinThickness(mm(min_w))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetThermalReliefGap(mm(0.5))
        z.SetThermalReliefSpokeWidth(mm(0.8))
        z.Outline().RemoveAllContours()
        for i in range(poly.OutlineCount()):
            z.Outline().AddOutline(poly.Outline(i))
        self.b.Add(z)
        if net != "GND":
            for r in rects:
                self.items.append(({"F" if layer == pcbnew.F_Cu else "B"}, net, "rect", r))
        return z

    # --- przeszkody z padow
    def collect_pads(self):
        O = PL.ORIGIN
        for fp in self.b.GetFootprints():
            # router malej mocy nie przechodzi miedzy padami elementow 2-padowych SMD, gdy przerwa < 3 mm
            pads = [p for p in fp.Pads() if p.GetNumber() and not p.HasHole()]
            if len(pads) == 2:
                (a, b) = [p.GetBoundingBox() for p in pads]
                xs = sorted([pcbnew.ToMM(a.GetLeft()), pcbnew.ToMM(a.GetRight()),
                             pcbnew.ToMM(b.GetLeft()), pcbnew.ToMM(b.GetRight())])
                ys = sorted([pcbnew.ToMM(a.GetTop()), pcbnew.ToMM(a.GetBottom()),
                             pcbnew.ToMM(b.GetTop()), pcbnew.ToMM(b.GetBottom())])
                if fp.GetReference()[0] in "CRD" and fp.GetReference()[:2] != "RV":
                    s = 0.75  # zawezenie wzdluz osi padow: po poszerzeniu pas nie zaslania samych padow
                    if abs(a.GetCenter().x - b.GetCenter().x) > abs(a.GetCenter().y - b.GetCenter().y):
                        r = (xs[1] + s, ys[0], xs[2] - s, ys[3])
                    else:
                        r = (xs[0], ys[1] + s, xs[3], ys[2] - s)
                    gap = (xs[2] - xs[1]) if r[1] == ys[0] else (ys[2] - ys[1])
                    if r[2] > r[0] and r[3] > r[1] and gap < 3.0:   # pod szerokim korpusem (2512) wolno
                        self.items.append(({"F"}, "__body__", "rect",
                                           (r[0] - O[0], r[1] - O[1], r[2] - O[0], r[3] - O[1])))
            for pad in fp.Pads():
                bb = pad.GetBoundingBox()
                x0 = pcbnew.ToMM(bb.GetLeft()) - O[0]
                x1 = pcbnew.ToMM(bb.GetRight()) - O[0]
                y0 = pcbnew.ToMM(bb.GetTop()) - O[1]
                y1 = pcbnew.ToMM(bb.GetBottom()) - O[1]
                lays = set()
                if pad.IsOnLayer(pcbnew.F_Cu):
                    lays.add("F")
                if pad.IsOnLayer(pcbnew.B_Cu):
                    lays.add("B")
                net = pad.GetNetname()
                if pad.GetShape(pcbnew.F_Cu) == pcbnew.PAD_SHAPE_CIRCLE:
                    c = ((x0 + x1) / 2, (y0 + y1) / 2)
                    self.items.append((lays, net, "cap", (c, c, (x1 - x0) / 2)))
                else:
                    self.items.append((lays, net, "rect", (x0, y0, x1, y1)))
                if pad.HasHole():
                    self.items.append(({"F", "B"}, "__hole__" + net, "cap", (((x0 + x1) / 2, (y0 + y1) / 2),) * 2
                                       + (pcbnew.ToMM(pad.GetDrillSizeX()) / 2,)))


# ----------------------------------------------------------------------------- raster
NX = int(round(PL.BOARD_W / RES)) + 1
NY = int(round(PL.BOARD_H / RES)) + 1
GX = np.arange(NX) * RES
GY = np.arange(NY) * RES


def _sl(x0, x1, n):
    i0 = max(0, int(math.floor(x0 / RES)))
    i1 = min(n - 1, int(math.ceil(x1 / RES)))
    return i0, i1


def paint(mask, kind, geom, infl):
    if kind == "rect":
        x0, y0, x1, y1 = geom
        x0, y0, x1, y1 = x0 - infl, y0 - infl, x1 + infl, y1 + infl
        i0, i1 = _sl(x0, x1, NX)
        j0, j1 = _sl(y0, y1, NY)
        xs = GX[i0:i1 + 1]
        ys = GY[j0:j1 + 1]
        mx = (xs >= x0) & (xs <= x1)
        mys = (ys >= y0) & (ys <= y1)
        mask[j0:j1 + 1, i0:i1 + 1] |= mys[:, None] & mx[None, :]
    else:
        (ax, ay), (bx, by), r = geom
        r = r + infl
        i0, i1 = _sl(min(ax, bx) - r, max(ax, bx) + r, NX)
        j0, j1 = _sl(min(ay, by) - r, max(ay, by) + r, NY)
        X = GX[i0:i1 + 1][None, :]
        Y = GY[j0:j1 + 1][:, None]
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        if L2 == 0:
            d2 = (X - ax) ** 2 + (Y - ay) ** 2
        else:
            t = np.clip(((X - ax) * dx + (Y - ay) * dy) / L2, 0, 1)
            d2 = (X - ax - t * dx) ** 2 + (Y - ay - t * dy) ** 2
        mask[j0:j1 + 1, i0:i1 + 1] |= d2 <= r * r


def edge_mask(infl):
    """Komorki poza plytka lub w oknach (z odstepem od krawedzi)."""
    m = np.zeros((NY, NX), bool)
    m[:, GX < infl] = True
    m[:, GX > PL.BOARD_W - infl] = True
    m[GY < infl, :] = True
    m[GY > PL.BOARD_H - infl, :] = True
    for (x0, y0, x1, y1) in PL.WINDOWS:
        paint(m, "rect", (x0, y0, x1, y1), infl)
    return m


def blocked(ctx, net, half, layer="F", extra=0.0, holes_all=False):
    """Maska: gdzie os obiektu sieci `net` (polszerokosc `half`) NIE moze lezec."""
    c_net = CLR.get(ctx.cls(net), 0.2)
    m = edge_mask(half + EDGE_CLR + MARGIN)
    for lays, n, kind, geom in ctx.items:
        if layer not in lays or n == net or (n == "__hole__" + net and not holes_all):
            continue
        if n.startswith("__hole__"):
            clr = 0.55 if holes_all else 0.25   # przelotka: otwor-otwor >= 0,5 mm (+ pierscien)
        else:
            clr = max(c_net, CLR.get(ctx.cls(n), 0.2))
        paint(m, kind, geom, half + clr + MARGIN + extra)
    return m


def own_cells(ctx, net, layer="F", shrink=0.15):
    m = np.zeros((NY, NX), bool)
    for lays, n, kind, geom in ctx.items:
        if n != net or layer not in lays:
            continue
        if kind == "rect":
            x0, y0, x1, y1 = geom
            paint(m, "rect", (x0 + shrink, y0 + shrink, x1 - shrink, y1 - shrink), 0)
        else:
            a, b, r = geom
            paint(m, "cap", (a, b, max(r - shrink, 0.05)), 0)
    return m


def pad_groups(ctx, net):
    """Pady sieci jako osobne grupy (kazdy pad = cel)."""
    out = []
    for fp in ctx.b.GetFootprints():
        for pad in fp.Pads():
            if pad.GetNetname() != net:
                continue
            m = np.zeros((NY, NX), bool)
            bb = pad.GetBoundingBox()
            O = PL.ORIGIN
            g = (pcbnew.ToMM(bb.GetLeft()) - O[0] + 0.15, pcbnew.ToMM(bb.GetTop()) - O[1] + 0.15,
                 pcbnew.ToMM(bb.GetRight()) - O[0] - 0.15, pcbnew.ToMM(bb.GetBottom()) - O[1] - 0.15)
            paint(m, "rect", g, 0)
            out.append((f"{fp.GetReference()}.{pad.GetNumber()}", m))
    return out


# ----------------------------------------------------------------------------- router A*
DIRS = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
        (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]


def astar(block, starts, goal):
    """starts: maska startu, goal: maska celu. Zwraca liste komorek (j, i) od startu do celu."""
    gj, gi = np.nonzero(goal)
    if len(gj) == 0:
        return None
    gcj, gci = gj.mean(), gi.mean()
    sj, si = np.nonzero(starts & ~block)
    if len(sj) == 0:
        return None
    openh = []
    best = {}
    for j, i in zip(sj.tolist(), si.tolist()):
        best[(j, i, -1)] = 0.0
        h = math.hypot(j - gcj, i - gci) * 0.9
        heapq.heappush(openh, (h, 0.0, j, i, -1))
    parent = {}
    ny, nx = block.shape
    while openh:
        f, g, j, i, d = heapq.heappop(openh)
        if best.get((j, i, d), 1e18) < g:
            continue
        if goal[j, i]:
            path = [(j, i)]
            key = (j, i, d)
            while key in parent:
                key = parent[key]
                path.append((key[0], key[1]))
            return path[::-1]
        for k, (di, dj, c) in enumerate(DIRS):
            jj, ii = j + dj, i + di
            if not (0 <= jj < ny and 0 <= ii < nx) or block[jj, ii]:
                continue
            ng = g + c + (0.0 if d in (-1, k) else 2.0)   # kara za zakret
            key = (jj, ii, k)
            if ng < best.get(key, 1e18):
                best[key] = ng
                parent[key] = (j, i, d)
                h = math.hypot(jj - gcj, ii - gci) * 0.9
                heapq.heappush(openh, (ng + h, ng, jj, ii, k))
    return None


def simplify(cells):
    pts = [(i * RES, j * RES) for (j, i) in cells]
    out = [pts[0]]
    for k in range(1, len(pts) - 1):
        ax, ay = out[-1]
        bx, by = pts[k]
        cx, cy = pts[k + 1]
        if abs((bx - ax) * (cy - by) - (by - ay) * (cx - bx)) > 1e-9:
            out.append(pts[k])
    out.append(pts[-1])
    return out


def route_small(ctx, net, w=SMALL_W, log=print):
    """Trasuje siec wirtualnie (przeszkody w ctx.items), zwraca (ok, [polilinie])."""
    half = w / 2
    groups = pad_groups(ctx, net)
    out = []
    if len(groups) < 2:
        return True, out
    blk = blocked(ctx, net, half)
    tree = groups[0][1].copy()
    names = [groups[0][0]]
    rest = groups[1:]
    ok = True
    while rest:
        goal = np.zeros_like(tree)
        for _, m in rest:
            goal |= m
        path = astar(blk, tree, goal)
        if path is None:
            log(f"  router: {net}: brak drogi od {names} do {[n for n, _ in rest]}")
            ok = False
            break
        pts = simplify(path)
        if len(pts) >= 2 and pts[0] != pts[-1]:
            out.append(pts)
            for a, b in zip(pts, pts[1:]):
                ctx.items.append(({"F"}, net, "cap", (a, b, half)))
        j, i = path[-1]
        hit = [k for k, (_, m) in enumerate(rest) if m[j, i]][0]
        names.append(rest[hit][0])
        tree |= rest[hit][1]
        for (jj, ii) in path:
            tree[jj, ii] = True
        rest.pop(hit)
    return ok, out


def route_small_all(ctx, nets, log=print, attempts=8):
    """Kolejne proby: siec, ktora sie nie zmiescila, idzie na poczatek kolejki."""
    snap = list(ctx.items)
    order = list(nets)
    for k in range(attempts):
        ctx.items = list(snap)
        res, failed = {}, []
        for net in order:
            ok, polys = route_small(ctx, net, log=lambda *_: None)
            res[net] = polys
            if not ok:
                failed.append(net)
        log(f"  router: proba {k + 1}, kolejnosc {order[:4]}..., niepoprowadzone: {failed}")
        if not failed:
            break
        order = failed + [n for n in order if n not in failed]
    ctx.items = list(snap)
    for net in order:
        for pts in res[net]:
            ctx.track(net, SMALL_W, pts)
    return failed


# ----------------------------------------------------------------------------- przelotki GND
# Runda 5 (S-1): skupiska przelotek GND przy zrodlach Q1/Q2 (w padzie S i pod nim) i przy padach GND C49/C50.
# Obszary (x0, y0, x1, y1) dla polowki A; polowka B = przesuniecie o DY. Przelotka tylko tam, gdzie miejsce jest
# wolne w OBU polowkach (symetria). Te pady pomija gnd_vias_at_pads().
CLUSTERS = [
    ("Q.S", (83.6, 35.8, 87.2, 46.0), 8),     # pad Q1.2 (85,44; 38 +-2,5) i pole pod nim do sieci G_A
    ("C.GND", (88.0, 46.4, 94.0, 51.0), 5),   # pad GND C49.2 (91; 47,47), pod strefa D_A
]
CLUSTER_PADS = {"Q1.2", "Q2.2", "C49.2", "C50.1"}
CLUSTER_PITCH = 1.6


def gnd_via_clusters(ctx, log=print):
    r = VIA_D / 2
    blk = blocked(ctx, "GND", r, extra=0.1, holes_all=True)
    paint_gnd_vias(ctx, blk)
    total = 0
    for name, (x0, y0, x1, y1), nmax in CLUSTERS:
        placed = 0
        y = y0
        while y <= y1 + 1e-6 and placed < nmax:
            x = x0
            while x <= x1 + 1e-6 and placed < nmax:
                ok = True
                for dy in (0.0, PL.DY):
                    i, j = int(round(x / RES)), int(round((y + dy) / RES))
                    if not (0 <= i < NX and 0 <= j < NY) or blk[j, i]:
                        ok = False
                if ok:
                    for dy in (0.0, PL.DY):
                        ctx.via("GND", x, y + dy)
                        paint(blk, "cap", ((x, y + dy), (x, y + dy), 0), 2 * r + 0.3)
                    placed += 1
                x += CLUSTER_PITCH
            y += CLUSTER_PITCH
        log(f"  GND: skupisko {name}: {placed} przelotek na polowke")
        total += 2 * placed
    return total


def mask_opening_spreader(board, P):
    """Runda 5 (S-2): otwarcie maski B.Mask nad rozpraszaczem (wykonczenie ENIG, decyzja uzytkownika).
    rev L: PL.SPREADER = cala plytka (plyta Cu 3 mm pod calym PCB), wiec B.Cu = tylko GND."""
    x0, y0, x1, y1 = PL.SPREADER
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_RECT)
    s.SetStart(P(x0, y0))
    s.SetEnd(P(x1, y1))
    s.SetFilled(True)
    s.SetWidth(0)
    s.SetLayer(pcbnew.B_Mask)
    board.Add(s)


def gnd_vias_power_return(ctx, ref="J5", radii=(6.3, 7.6), n=12):
    """rev L: J5 (GND, 20 A) to zacisk SMD na F.Cu: dwa pierscienie przelotek do B.Cu / plyty Cu wokol pola O10."""
    fp = PL.P[ref]
    cx, cy = fp[0], fp[1]
    k = 0
    for i, rad in enumerate(radii):
        for a in range(n):
            ang = 2 * math.pi * (a + 0.5 * i) / n
            ctx.via("GND", cx + rad * math.cos(ang), cy + rad * math.sin(ang))
            k += 1
    return k


def gnd_vias_at_pads(ctx, log=print):
    """Kazdy pad SMD GND na F.Cu dostaje przelotke (najblizsze wolne miejsce do 4 mm) i krotka sciezke."""
    r = VIA_D / 2
    blk_via = blocked(ctx, "GND", r, holes_all=True)
    paint_gnd_vias(ctx, blk_via)
    blk_trk = blocked(ctx, "GND", 0.4)
    n_ok = 0
    for fp in ctx.b.GetFootprints():
        for pad in fp.Pads():
            if pad.GetNetname() != "GND" or pad.HasHole() or not pad.IsOnLayer(pcbnew.F_Cu):
                continue
            if f"{fp.GetReference()}.{pad.GetNumber()}" in CLUSTER_PADS:
                continue
            c = pad.GetPosition()
            cx = pcbnew.ToMM(c.x) - PL.ORIGIN[0]
            cy = pcbnew.ToMM(c.y) - PL.ORIGIN[1]
            best = None
            for rad in np.arange(1.0, 4.01, 0.2):
                for a in range(0, 360, 15):
                    x = cx + rad * math.cos(math.radians(a))
                    y = cy + rad * math.sin(math.radians(a))
                    i, j = int(round(x / RES)), int(round(y / RES))
                    if not (0 <= i < NX and 0 <= j < NY) or blk_via[j, i]:
                        continue
                    seg = np.zeros((NY, NX), bool)
                    paint(seg, "cap", ((cx, cy), (x, y), 0.0), 0)
                    if (seg & blk_trk).any():
                        continue
                    best = (float(x), float(y))
                    break
                if best:
                    break
            ref = f"{fp.GetReference()}.{pad.GetNumber()}"
            if not best:
                log(f"  GND: brak miejsca na przelotke przy {ref}")
                continue
            ctx.track("GND", 0.8, [(cx, cy), best])
            ctx.via("GND", *best)
            paint(blk_via, "cap", (best, best, 0), 2 * r + 0.3)
            n_ok += 1
    return n_ok


def paint_gnd_vias(ctx, blk):
    """Istniejace przelotki GND jako przeszkoda dla nowych (odstep otwor-otwor)."""
    for lays, n, kind, geom in ctx.items:
        if n == "GND" and kind == "cap" and lays == {"F", "B"}:
            paint(blk, "cap", geom[:2] + (0,), VIA_D + 0.3)


def stitching(ctx, pitch=5.0):
    r = VIA_D / 2
    blk = blocked(ctx, "GND", r, extra=0.3, holes_all=True)
    paint_gnd_vias(ctx, blk)
    # nie wiercic w padach SMD GND ani pod korpusami elementow (courtyard)
    for fp in ctx.b.GetFootprints():
        if fp.GetReference().startswith("H"):
            continue
        cy = fp.GetCourtyard(pcbnew.F_CrtYd)
        if cy.OutlineCount() == 0:
            continue
        bb = cy.BBox()
        O = PL.ORIGIN
        paint(blk, "rect", (pcbnew.ToMM(bb.GetLeft()) - O[0], pcbnew.ToMM(bb.GetTop()) - O[1],
                            pcbnew.ToMM(bb.GetRight()) - O[0], pcbnew.ToMM(bb.GetBottom()) - O[1]), 0.3)
    n = 0
    y = 2.5
    while y < PL.BOARD_H:
        x = 2.5
        while x < PL.BOARD_W:
            i, j = int(round(x / RES)), int(round(y / RES))
            if not blk[j, i]:
                ctx.via("GND", x, y)
                paint(blk, "cap", ((x, y), (x, y), 0), 2 * r + 0.3)
                n += 1
            x += pitch
        y += pitch
    return n


# ----------------------------------------------------------------------------- raport
def length(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def report(ctx):
    print("routing: dlugosci sciezek (suma odcinkow, mm)    A  |  B")
    pairs = [("/SEC_A", "/SEC_B"), ("/G_A", "/G_B"), ("Net-(Q1-G)", "Net-(Q2-G)"),
             ("/D_A", "/D_B"), ("/TLT_OA", "/TLT_OB"), ("/OUT_A", "/OUT_B"), ("/BIAS_A", "/BIAS_B")]
    errs = []
    for a, b in pairs:
        la = sum(length(p) for _, p in ctx.paths.get(a, []))
        lb = sum(length(p) for _, p in ctx.paths.get(b, []))
        print(f"  {a:<12} {b:<12} {la:7.1f} | {lb:7.1f} | {la - lb:+6.1f}")
        if a not in ("/BIAS_A",) and abs(la - lb) > 0.05 * max(la, lb, 1):
            errs.append(f"asymetria sciezek {a}/{b}: {la:.1f} / {lb:.1f} mm")
    return errs


# ----------------------------------------------------------------------------- glowna
def route(board, P, log=print):
    errs = []
    ctx = Ctx(board, P)
    ctx.collect_pads()
    # 1-3: geometria jawna i strefy drenow
    for net, w, pts in TRACKS:
        ctx.track(net, w, pts)
    for net, rects, prio in ZONES:
        ctx.zone(net, rects, pcbnew.F_Cu, prio)
    # 4: siec malej mocy
    for net in route_small_all(ctx, SMALL_NETS, log=log):
        errs.append(f"router: nie poprowadzono {net}")
    # masa: przelotki przy padach, zszywanie, strefy GND
    n_cl = gnd_via_clusters(ctx, log=log)
    n_cl += gnd_vias_power_return(ctx)
    n_pad = gnd_vias_at_pads(ctx, log=log)
    n_st = stitching(ctx)
    log(f"routing: przelotki GND w skupiskach {n_cl}, przy padach {n_pad}, zszywajace {n_st}")
    mask_opening_spreader(board, P)
    W, H = PL.BOARD_W, PL.BOARD_H
    ctx.zone("GND", [(0, 0, W, H)], pcbnew.B_Cu, 0, pcbnew.ZONE_CONNECTION_THT_THERMAL)
    ctx.zone("GND", [(0, 0, W, H)], pcbnew.F_Cu, 0, pcbnew.ZONE_CONNECTION_THT_THERMAL)
    errs += report(ctx)
    return errs


def fill_zones(pcb_path):
    """Wypelnienie stref po ponownym wczytaniu pliku (dopiero wtedy sieci maja przypisane klasy
    z .kicad_pro, wiec odstepy stref = odstepy klas RF_HiPwr / Power_50V)."""
    b = pcbnew.LoadBoard(pcb_path)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(pcb_path)
