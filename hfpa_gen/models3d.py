"""Bryly 3D (VRML 2.0) elementow nawijanych projektu: rdzenie z kart katalogowych + uproszczone zwoje kabla.

Uklad wspolrzednych przy budowie: jak footprint (mm, x w prawo, y w dol, z w gore od powierzchni plytki).
Zapis: jednostka VRML w KiCad = 0,1 cala (2,54 mm), os Y w gore -> y_vrml = -y_fp.
Wymiary rdzeni (review/datasheets): Fair-Rite 2643102002 OD 25,9 x ID 12,8 x 28,6; Micrometals T106-26 po powloce
OD 27,43 x ID 13,97 x 11,73; Fair-Rite 2843000302 13,3 x 10,3 x 7,5, otwory 2 x O3,8 w rozstawie 5,7.
Kable (tylko wizualizacja, bez karty): RG316-25 ok. O2,5 mm, RG142 ok. O4,95 mm, drut dlawika O1,5 mm.
"""
import math
import os

FERRITE = (0.22, 0.22, 0.24)
IRONPOWDER = (0.92, 0.86, 0.45)      # mix 26: zolta/biala farba
PTFE_BROWN = (0.72, 0.50, 0.30)      # RG316 / RG142 (FEP)
COPPER = (0.80, 0.50, 0.25)
SILVER = (0.80, 0.80, 0.82)


class Mesh:
    def __init__(self):
        self.shapes = []  # (kolor, punkty, sciany)

    def add(self, color, pts, faces):
        self.shapes.append((color, pts, faces))

    # ------------------------------------------------------------------ bryly
    def tube(self, color, center, axis, ro, ri, length, n=56):
        """Tuleja (rura) wzdluz osi 'x' | 'y' | 'z', srodek center (mm)."""
        cx, cy, cz = center
        pts, faces = [], []

        def P(u, a, r):  # u wzdluz osi, a kat, r promien
            c, s = r * math.cos(a), r * math.sin(a)
            if axis == 'x':
                return (cx + u, cy + c, cz + s)
            if axis == 'y':
                return (cx + c, cy + u, cz + s)
            return (cx + c, cy + s, cz + u)
        h = length / 2
        for u in (-h, h):
            for r in (ro, ri):
                for k in range(n):
                    pts.append(P(u, 2 * math.pi * k / n, r))
        O0, I0, O1, I1 = 0, n, 2 * n, 3 * n
        for k in range(n):
            k2 = (k + 1) % n
            faces.append([O0 + k, O0 + k2, O1 + k2, O1 + k])          # zewnetrzna
            faces.append([I0 + k, I1 + k, I1 + k2, I0 + k2])          # wewnetrzna
            faces.append([O0 + k, I0 + k, I0 + k2, O0 + k2])          # czolo -
            faces.append([O1 + k, O1 + k2, I1 + k2, I1 + k])          # czolo +
        ax = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[axis]

        def want(f):  # kierunek, w ktory ma patrzec sciana f (na zewnatrz bryly)
            c = _centroid(pts, f)
            rel = _sub(c, center)
            along = _dot(rel, ax)
            radial = _sub(rel, _mul(ax, along))
            rr = math.sqrt(_dot(radial, radial))
            if abs(abs(along) - h) < 1e-6:                     # czolo
                return _mul(ax, 1 if along > 0 else -1)
            return radial if rr > (ro + ri) / 2 else _mul(radial, -1)
        self.add(color, pts, _orient(pts, faces, want))

    def box(self, color, x1, y1, z1, x2, y2, z2):
        """Prostopadloscian (mm, wspolrzedne footprintu)."""
        pts = [(x, y, z) for z in (z1, z2) for y in (y1, y2) for x in (x1, x2)]
        faces = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
        c = ((x1 + x2) / 2, (y1 + y2) / 2, (z1 + z2) / 2)
        self.add(color, pts, _orient(pts, faces, lambda f: _sub(_centroid(pts, f), c)))

    def sweep(self, color, path, r, n=12):
        """Kabel/drut: rura o promieniu r wzdluz lamanej (punkty mm), z zaokragleniem naroznikow."""
        path = _smooth(path, r * 2.5)
        pts, faces = [], []
        prev_n = None
        rings = []
        for i, p in enumerate(path):
            a = path[max(i - 1, 0)]
            b = path[min(i + 1, len(path) - 1)]
            t = _norm(_sub(b, a))
            if prev_n is None:
                ref = (0, 0, 1) if abs(t[2]) < 0.9 else (1, 0, 0)
                nn = _norm(_cross(t, ref))
            else:
                nn = _norm(_sub(prev_n, _mul(t, _dot(prev_n, t))))
            bb = _cross(t, nn)
            prev_n = nn
            ring = []
            for k in range(n):
                ang = 2 * math.pi * k / n
                ring.append(len(pts))
                pts.append(_add(p, _add(_mul(nn, r * math.cos(ang)), _mul(bb, r * math.sin(ang)))))
            rings.append(ring)
        for r1, r2 in zip(rings, rings[1:]):
            for k in range(n):
                k2 = (k + 1) % n
                faces.append([r1[k], r1[k2], r2[k2], r2[k]])
        centers = []
        for r1, r2, p1, p2 in zip(rings, rings[1:], path, path[1:]):
            for k in range(n):
                centers.append(_mul(_add(p1, p2), 0.5))
        want_list = [_sub(_centroid(pts, f), c) for f, c in zip(faces, centers)]
        faces.append(list(rings[0]))
        want_list.append(_sub(path[0], path[1]))
        faces.append(list(rings[-1]))
        want_list.append(_sub(path[-1], path[-2]))
        it = iter(want_list)
        self.add(color, pts, _orient(pts, faces, lambda f: next(it)))

    def mirror_y(self):
        m = Mesh()
        for c, pts, faces in self.shapes:
            m.add(c, [(x, -y, z) for x, y, z in pts], [list(reversed(f)) for f in faces])
        return m

    def write(self, path):
        o = ['#VRML V2.0 utf8', '# hfpa_gen/models3d.py - jednostka 0,1 cala (KiCad)']
        for color, pts, faces in self.shapes:
            o.append('Shape { appearance Appearance { material Material { diffuseColor %.3f %.3f %.3f '
                     'specularColor 0.2 0.2 0.2 shininess 0.3 } }' % color)
            o.append(' geometry IndexedFaceSet { creaseAngle 0.9 solid FALSE coord Coordinate { point [')
            o.append(','.join('%.4f %.4f %.4f' % (x / 2.54, -y / 2.54, z / 2.54) for x, y, z in pts))
            o.append('] } coordIndex [')
            # zapis odbija os y (y_vrml = -y), co zmienia skretnosc: odwrocona kolejnosc wierzcholkow
            o.append(','.join(' '.join(str(i) for i in reversed(f)) + ' -1' for f in faces))
            o.append('] } }')
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(o) + '\n')


# ---------------------------------------------------------------------- wektory
def _add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def _sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def _mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def _dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def _cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _norm(a):
    L = math.sqrt(_dot(a, a)) or 1.0
    return (a[0] / L, a[1] / L, a[2] / L)


def _centroid(pts, f):
    n = len(f)
    return (sum(pts[i][0] for i in f) / n, sum(pts[i][1] for i in f) / n, sum(pts[i][2] for i in f) / n)


def _orient(pts, faces, want):
    """Odwraca sciany, ktorych normalna (regula prawej dloni) nie patrzy w kierunku want(f)."""
    out = []
    for f in faces:
        a, b, c = pts[f[0]], pts[f[1]], pts[f[2]]
        nrm = _cross(_sub(b, a), _sub(c, a))
        if _dot(nrm, nrm) < 1e-18 and len(f) > 3:
            nrm = _cross(_sub(pts[f[2]], a), _sub(pts[f[3]], a))
        out.append(f if _dot(nrm, want(f)) >= 0 else list(reversed(f)))
    return out


def _smooth(path, rad, steps=6):
    """Zaokragla narozniki lamanej lukiem (Bezier 2. st.) o zasiegu rad."""
    if len(path) < 3:
        return list(path)
    out = [path[0]]
    for a, b, c in zip(path, path[1:], path[2:]):
        ab, bc = _sub(b, a), _sub(c, b)
        la, lc = math.sqrt(_dot(ab, ab)), math.sqrt(_dot(bc, bc))
        d = min(rad, la / 2, lc / 2)
        p0 = _sub(b, _mul(_norm(ab), d))
        p2 = _add(b, _mul(_norm(bc), d))
        for k in range(steps + 1):
            t = k / steps
            out.append(_add(_add(_mul(p0, (1 - t) ** 2), _mul(b, 2 * t * (1 - t))), _mul(p2, t * t)))
    out.append(path[-1])
    return out


# ---------------------------------------------------------------------- modele
TUBE_OD, TUBE_ID, TUBE_L = 25.9, 12.8, 28.6          # Fair-Rite 2643102002


def tlt_pair_gorny(swap=False):
    """T2: para tulei obok siebie (x -/+12,95), osie wzdluz y od -15,6 (dalsze czolo) do 13 (blizsze), 3 zw. RG316-25.
    Start: lewy otwor, blizsze czolo -> pady 1 (zyla) i 3 (ekran); koniec: prawy otwor -> pady 2 i 4."""
    m = Mesh()
    zc, yf, yn = TUBE_OD / 2, -15.6, 13.0
    for xc in (-12.95, 12.95):
        m.tube(FERRITE, (xc, (yf + yn) / 2, zc), 'y', TUBE_OD / 2, TUBE_ID / 2, TUBE_L)
    rc = 1.25
    offs = [(-2.6, -1.6), (2.6, -1.6), (0.0, 2.9)]       # 3 przejscia w otworze (dx, dz)
    path = [(-20.0, 19.5, 3.0), (-12.95 + offs[0][0], yn + 4.0, zc + offs[0][1])]
    for k in range(3):
        dx, dz = offs[k]
        path += [(-12.95 + dx, yn + 1.5, zc + dz), (-12.95 + dx, yf - 1.5, zc + dz),          # lewa tuleja ->
                 (-12.95 + dx, yf - 3.0, zc + dz), (12.95 + dx, yf - 3.0, zc + dz),    # petla dalsze czolo (w rezerwacji 4,4 mm)
                 (12.95 + dx, yf - 1.5, zc + dz), (12.95 + dx, yn + 1.5, zc + dz)]             # prawa tuleja <-
        if k < 2:
            ndx, ndz = offs[k + 1]
            path += [(12.95 + dx, yn + 2.8, zc + dz), (-12.95 + ndx, yn + 2.8, zc + ndz)]  # petla blizsze czolo
    path += [(12.95 + offs[2][0], yn + 4.0, zc + offs[2][1]), (20.0, 19.5, 3.0)]
    m.sweep(PTFE_BROWN, path, rc)
    # rozplot: zyla (srebrna) i ekran (miedz) do padow
    for (sx, sy), p_in, p_sh in (((-20.0, 19.5), (-23.5, 16.5), (-17.0, 23.5)),
                                 ((20.0, 19.5), (24.0, 16.5), (17.0, 23.5))):
        if swap:  # T3: pady 1<->3 i 2<->4 zamienione miejscami (po odbiciu zyla trafia na pin 1/2)
            p_in, p_sh = p_sh, p_in
        m.sweep(SILVER, [(sx, sy, 3.0), (p_in[0], p_in[1], 1.5), (p_in[0], p_in[1], 0.3)], 0.45)
        m.sweep(COPPER, [(sx, sy, 3.0), (p_sh[0], p_sh[1], 1.5), (p_sh[0], p_sh[1], 0.3)], 0.8)
    return m


def balun_osiowy():
    """T4: dwa rdzenie jeden nad drugim (y -/+12,95), osie wzdluz x (-14,3..14,3), 3 zw. RG142.
    Oba konce z lewego czola: start gorny otwor -> pady 1/3 (lewo), koniec dolny otwor -> kabel owija dolny rdzen
    i biegnie wprost do gniazda J2 na panelu (rev P), jak wygiety kabel wyjsciowy na szkicu."""
    m = Mesh()
    zc, xl, xr = TUBE_OD / 2, -TUBE_L / 2, TUBE_L / 2
    for yc in (-12.95, 12.95):
        m.tube(FERRITE, (0.0, yc, zc), 'x', TUBE_OD / 2, TUBE_ID / 2, TUBE_L)
    rc = 2.45
    offs = [(-2.9, -1.7), (2.9, -1.7), (0.0, 3.0)]       # (dy, dz) w otworze
    path = [(-19.0, -2.0, 4.5), (xl - 3.5, -12.95 + offs[0][0], zc + offs[0][1])]
    for k in range(3):
        dy, dz = offs[k]
        path += [(xl - 1.5, -12.95 + dy, zc + dz), (xr + 1.5, -12.95 + dy, zc + dz),              # gorny ->
                 (xr + 3.5, -12.95 + dy, zc + dz), (xr + 3.5, 12.95 + dy, zc + dz),  # petla prawa
                 (xr + 1.5, 12.95 + dy, zc + dz), (xl - 1.5, 12.95 + dy, zc + dz)]              # dolny <-
        if k < 2:
            ndy, ndz = offs[k + 1]
            path += [(xl - 3.5, 12.95 + dy, zc + dz), (xl - 3.5, -12.95 + ndy, zc + ndz)]
    path += [(xl - 6.5, 12.95 + offs[2][0], zc + offs[2][1]), (xl - 7.0, 29.5, 6.0),             # owiniecie
             (xr + 7.0, 29.5, 6.0), (40.0, 29.5, 6.0)]        # rev P: wprost do gniazda J2 (krawedz plytki x 38)
    m.sweep(PTFE_BROWN, path, rc)
    for (sx, sy), p_in, p_sh in (((-19.0, -2.0), (-19.0, -5.0), (-19.0, 5.0)),):
        m.sweep(SILVER, [(sx, sy, 4.5), (p_in[0], p_in[1], 1.5), (p_in[0], p_in[1], 0.3)], 0.6)
        m.sweep(COPPER, [(sx, sy, 4.5), (p_sh[0], p_sh[1], 1.5), (p_sh[0], p_sh[1], 0.3)], 1.0)
    return m


def dlawik_t106():
    """L1/L2: T106-26 pionowo, os wzdluz y, pady -/+10; ok. 7 zw. drutu O1,5 mm."""
    m = Mesh()
    od, idd, ht = 27.43, 13.97, 11.73
    zc = od / 2 + 0.3
    m.tube(IRONPOWDER, (0.0, 0.0, zc), 'y', od / 2, idd / 2, ht)
    rw, n = 0.75, 7
    ro, ri = od / 2 + rw, idd / 2 - rw
    path = [(-10.0, 0.0, 0.3)]
    for k in range(n):  # zwoje rozlozone na gornej polowie toroidu (kat 200..340 st. od osi x)
        a = math.radians(200 + 140 * k / (n - 1))
        cx, cz = math.cos(a), math.sin(a)
        y0 = ht / 2 + rw
        path += [(ri * cx, -y0, zc - ri * cz), (ro * cx, -y0, zc - ro * cz),
                 (ro * cx, y0, zc - ro * cz), (ri * cx, y0, zc - ri * cz)]
    path += [(10.0, 0.0, 0.3)]
    m.sweep(COPPER, path, rw, n=8)
    return m


def binocular_bn43_302():
    """T1: Fair-Rite 2843000302 13,3 x 10,3 x 7,5, otwory O3,8 wzdluz x (dl. 10,3), w rozstawie 5,7 (y -/+2,85).
    Uzwojenia jak w Forte 600 (praca SP6GK s. 23): pierwotne 2 zw. (pady 1/2 po lewej, x -10), wtorne 1 zw.
    (pady 3/4 po prawej, x +10); w kazdym otworze 2 przejscia pierwotnego + 1 wtornego. Srednice orientacyjne."""
    m = Mesh()
    zc, xl, xr = 3.75, -5.15, 5.15
    for yc in (-2.85, 2.85):
        m.tube(FERRITE, (0.0, yc, zc), 'x', 3.75, 1.9, 10.3)
    ya, yb = -2.85, 2.85
    rp, rs = 0.45, 0.75
    # pierwotne: pad 1 (-10, -4) -> otwor A L->P -> petla -> otwor B P->L -> petla -> otwor A -> ... -> pad 2 (-10, 4)
    o1, o2 = (-0.9, -0.6), (0.9, -0.6)                   # (dy, dz) dwa przejscia w otworze
    path = [(-10.0, -4.0, 0.3), (xl - 3.0, ya + o1[0], zc + o1[1])]
    for k, (dy, dz) in enumerate((o1, o2)):
        path += [(xl - 1.0, ya + dy, zc + dz), (xr + 1.0, ya + dy, zc + dz),
                 (xr + 2.2, ya + dy, zc + dz + 1.2), (xr + 2.2, yb + dy, zc + dz + 1.2),
                 (xr + 1.0, yb + dy, zc + dz), (xl - 1.0, yb + dy, zc + dz)]
        if k == 0:
            path += [(xl - 2.2, yb + dy, zc + dz + 1.2), (xl - 2.2, ya + o2[0], zc + o2[1] + 1.2)]
    path += [(xl - 3.0, yb + o2[0], zc + o2[1]), (-10.0, 4.0, 0.3)]
    m.sweep(COPPER, path, rp, n=8)
    # wtorne 1 zw. (gorna czesc otworow): pad 3 (10, -4) -> otwor A P->L -> petla -> otwor B L->P -> pad 4 (10, 4)
    dz = 0.9
    path = [(10.0, -4.0, 0.3), (xr + 3.0, ya, zc + dz), (xr + 1.0, ya, zc + dz), (xl - 1.0, ya, zc + dz),
            (xl - 3.4, ya, zc + dz + 1.0), (xl - 3.4, yb, zc + dz + 1.0), (xl - 1.0, yb, zc + dz),
            (xr + 1.0, yb, zc + dz), (xr + 3.0, yb, zc + dz), (10.0, 4.0, 0.3)]
    m.sweep(TIN, path, rs, n=10)
    return m


def pot_3269w():
    """RV1/RV2: Bourns 3269W (karta: korpus 6,35 x 6,35, wys. 4,32, wyprowadzenia 1,02 mm, calk. 7,44 mm), na padach
    KiCad Potentiometer_Bourns_3269W_Vertical (1 i 3: y -2,415, 2: y +2,415). Sruba regulacyjna orientacyjnie."""
    m = Mesh()
    h = 6.35 / 2
    m.box((0.86, 0.78, 0.58), -h, -h, 0.25, h, h, 4.32)          # korpus (bezowy)
    for x, sgn in ((2.54, -1), (-2.54, -1), (0.0, 1)):
        m.box(TIN, x - 0.51, sgn * 1.3, 0.0, x + 0.51, sgn * 3.72, 0.3)
    m.tube((0.75, 0.62, 0.30), (-1.4, -1.4, 4.32 + 0.4), 'z', 1.15, 0.05, 0.8)   # sruba (mosiadz)
    m.box((0.15, 0.12, 0.05), -2.4, -1.5, 5.11, -0.4, -1.3, 5.14)                  # nacięcie
    return m


PLASTIC = (0.07, 0.07, 0.08)
TIN = (0.78, 0.78, 0.80)
HOLE = (0.01, 0.01, 0.01)
PCB_T = 1.6          # obudowy w oknach PCB: spod obudowy na plycie Cu = 1,6 mm pod F.Cu


def _otwor(m, cx, cy, ztop, d):
    """Otwor montazowy pokazany jako czarna tarcza z metalowym pierscieniem (bez CSG)."""
    m.tube(HOLE, (cx, cy, ztop + 0.02), 'z', d / 2, 0.05, 0.04)
    m.tube(TIN, (cx, cy, ztop + 0.03), 'z', d / 2 + 0.35, d / 2, 0.06)


def to247_ht20340s():
    """Q1/Q2: HT20340S TO-247-3L (karta Rev1.1 s. 5-6, wartosci typowe): A 15,8 x B 21,0, H 5,0 (kolnierz J 2,0),
    nozki F 1,2 x L 0,6, ramiona D 2,0 x E 2,1, raster G 5,44, os nozek K 2,35 nad spodem; nozki przyciete do 7,5 mm.
    Footprint: pad 1 (G) w (0, 0), korpus od y -5,03 w gore. Otwor O3,6, srodek 6,17 od gornej krawedzi (14,78 nad
    dolna): karta HT20340S nie podaje, wartosci z biblioteki KiCada TO-247-3_Horizontal_TabDown (korpus 15,9 x 20,95)."""
    m = Mesh()
    z0 = -PCB_T
    x1, x2 = 5.44 - 15.8 / 2, 5.44 + 15.8 / 2
    y2, y1 = -5.03, -5.03 - 21.0
    m.box(TIN, x1, y1, z0, x2, y2, z0 + 2.0)                     # kolnierz (zrodlo) na plycie Cu
    m.box(PLASTIC, x1 + 0.3, y1 + 0.3, z0 + 2.0, x2 - 0.3, y2, z0 + 5.0)
    _otwor(m, 5.44, y2 - 14.78, z0 + 5.0, 3.6)
    zl = z0 + 2.35
    for xp in (0.0, 5.44, 10.88):
        m.box(TIN, xp - 1.0, y2, zl - 0.3, xp + 1.0, y2 + 2.1, zl + 0.3)       # ramie
        m.box(TIN, xp - 0.6, y2 + 2.1, zl - 0.3, xp + 0.6, 2.5, zl + 0.3)      # nozka do konca pola
    return m


def to220_pwr220t():
    """R1-R3: Bourns PWR220T-20 (karta s. 2): 10,1 x (6,0 tab + 8,63 korpus), grubosc 4,0, tab 1,23 z otworem O3,6,
    nozki 0,72 w rastrze 5,08, os nozek 2,25 od tylu. Footprint: pad 1 w (0, 0), korpus od y -3,76 w gore."""
    m = Mesh()
    z0 = -PCB_T
    x1, x2 = 2.54 - 10.1 / 2, 2.54 + 10.1 / 2
    yb = -3.76
    m.box(TIN, x1, yb - 14.63, z0, x2, yb, z0 + 1.23)              # tab (izolowany) na plycie Cu
    m.box(PLASTIC, x1, yb - 8.63, z0 + 1.23, x2, yb, z0 + 4.0)     # korpus
    _otwor(m, 2.54, yb - 14.63 + 2.5, z0 + 1.23, 3.6)
    zl = z0 + 2.25
    for xp in (0.0, 5.08):
        m.box(TIN, xp - 0.36, yb, zl - 0.25, xp + 0.36, 2.0, zl + 0.25)
    return m


def elektrolit_k16():
    """C48: Panasonic FK rozmiar K16 (karta FK s. 2): O18 x 16,5 mm na podstawie 19 x 19."""
    m = Mesh()
    m.tube((0.12, 0.12, 0.14), (0.0, 0.0, 1.5 + 15.0 / 2), 'z', 9.0, 0.4, 15.0)
    m.tube((0.75, 0.75, 0.78), (0.0, 0.0, 0.75), 'z', 9.5, 0.4, 1.5)
    return m


XT60_YELLOW = (0.95, 0.74, 0.10)
GOLD = (0.90, 0.72, 0.30)


def xt60pt_m():
    """J4: AMASS XT60PT-M (karta V1.2): korpus 22,7 x 15,5, wysokosc 8,4; styki co 7,2 na osi korpusu (z = 4,2);
    pola lutownicze ok. 5,7 x 3,5 od 20,8 od czola. Tyl (strona lutowania) nizszy i zaokraglony: stopnie odczytane ze
    skali widoku bocznego (orientacyjnie). Footprint: srodek korpusu w (0, 0), czolo (wtyk) w strone +x."""
    m = Mesh()
    yb = 7.75
    for x1, x2, h in ((-11.35, -8.5, 3.6), (-8.5, -5.8, 5.6), (-5.8, -3.15, 7.4), (-3.15, 11.35, 8.4)):
        m.box(XT60_YELLOW, x1, -yb, 0.15, x2, yb, h)
    for sy in (-1, 1):
        y = sy * 3.6
        m.box(HOLE, 11.35, y - 2.3, 4.2 - 2.3, 11.37, y + 2.3, 4.2 + 2.3)          # gniazdo w oslonie (czolo)
        m.tube(GOLD, (11.0, y, 4.2), 'x', 1.75, 0.6, 1.0)                           # pin O3,5 (czolo)
        m.box(GOLD, -9.45, y - 1.7, 0.0, -3.7, y + 1.7, 0.2)                        # pole lutownicze styku
    m.box((0.2, 0.2, 0.2), -1.0, -yb - 0.02, 6.0, 1.0, -yb, 6.4)                     # znak "+" na boku (od pinu 1)
    m.box((0.2, 0.2, 0.2), -0.2, -yb - 0.02, 5.2, 0.2, -yb, 7.2)
    return m


def jack_sj3523():
    """J5: Same Sky SJ-3523-SMT (karta SJ-352X-SMT 04/2025): korpus 6 x 14,5, wys. 5; nos O5 dl. 2,5 z otworem O3,6.
    Wspolrzedne footprintu Jack_3.5mm_SJ-3523-SMT_Edge: nos w strone -y, korpus y -6...8,5."""
    m = Mesh()
    m.box(PLASTIC, -3.0, -6.0, 0.0, 3.0, 8.5, 5.0)
    m.tube(PLASTIC, (0.0, -7.25, 2.5), 'y', 2.5, 1.8, 2.5)
    m.box(HOLE, -1.8, -6.02, 0.7, 1.8, -6.0, 4.3)
    for x, y, w, h in ((3.7, -1.6, 2.8, 2.2), (-3.7, -3.6, 2.8, 2.2), (-3.7, 5.8, 2.8, 2.8)):
        m.box(TIN, x - w / 2 + 0.3, y - 0.6, 0.0, x + w / 2 - 0.3, y + 0.6, 0.2)
    return m


PA_IVORY = (0.93, 0.90, 0.80)


def jst_ph_s2b_sm4_tb():
    """J6-J8: JST S2B-PH-SM4-TB (karta ePH, s. 4 Header SMT side entry: B 7,9 dla 2 styków, głębokość 6, wys. 5,5,
    końcówki 2,6 za korpusem; s. 2: raster 2, pola uchwytów 1,5 x 3,4). Footprint KiCada
    JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal: pady styków (-/+1; -2,85), uchwyty MP (-/+3,35; 2,9),
    korpus (F.Fab) x -/+3,95, y -1,6...4,4; wejście wtyku od strony +y. Gniazdo w czole orientacyjnie."""
    m = Mesh()
    m.box(PA_IVORY, -3.95, -1.6, 0.0, 3.95, 4.4, 5.5)                         # korpus PA (naturalny)
    m.box(HOLE, -2.9, 4.4, 1.0, 2.9, 4.42, 4.3)                               # gniazdo wtyku w czole
    for x in (-1.0, 1.0):
        m.box(TIN, x - 0.32, -4.2, 0.0, x + 0.32, -1.6, 0.3)                  # końcówki styków (2,6 za korpusem)
        m.box(TIN, x - 0.32, -1.62, 0.0, x + 0.32, -1.6, 2.5)
    for sx in (-1, 1):
        m.box(TIN, sx * 3.95 - 0.15 * sx - 0.6, 1.2, 0.0, sx * 3.95 - 0.15 * sx + 0.6, 4.6, 0.25)   # uchwyty (MP)
    return m


MODELS = {
    'TLT_Para_2643102002_Gorny': tlt_pair_gorny,
    'TLT_Para_2643102002_Dolny': lambda: tlt_pair_gorny(swap=True).mirror_y(),
    'Balun_2x2643102002_Osiowy': balun_osiowy,
    'Dlawik_T106-26_pionowo': dlawik_t106,
    'Binocular_BN43-302': binocular_bn43_302,
    'CP_Panasonic_FK_K16': elektrolit_k16,
    'TO-247-3L_HT20340S': to247_ht20340s,
    'TO-220-2_PWR220T-20': to220_pwr220t,
    'Potentiometer_Bourns_3269W': pot_3269w,
    'XT60PT-M_AMASS': xt60pt_m,
    'Jack_3.5mm_SJ-3523-SMT': jack_sj3523,
    'JST_PH_S2B-PH-SM4-TB': jst_ph_s2b_sm4_tb,
}


def write_all(d):
    os.makedirs(d, exist_ok=True)
    for name, fn in MODELS.items():
        fn().write(os.path.join(d, name + '.wrl'))
