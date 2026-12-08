"""Symetria A/B liczona na rzeczywistej miedzi (pady + sciezki + wypelnione strefy), nie na sumie odcinkow.

Dla kazdej pary sieci A/B (warstwa F.Cu, siatka RES mm):
  - pole i objetosc miedzi calej sieci,
  - rezystancja miedzi drog drenowych w kwadratach (rownanie Laplace, miara ~ indukcyjnosci nad masa),
  - dlugosc drogi przez miedz od padu zrodla do kazdego padu docelowego (najkrotsza droga po miedzi,
    Dijkstra 8-sasiadow + wygladzenie "string pulling" z kontrola widocznosci, wiec wynik ~ euklidesowy),
  - najwezsze przewezenie na najszerszej mozliwej drodze (maximin po lokalnej szerokosci miedzi);
    to wylapuje szyjki w strefach (np. 2 mm w D_A wobec 5 mm w D_B), ktorych suma odcinkow nie widzi.

Uzycie samodzielne (python KiCada 10, z folderu glownego):
    "C:/Program Files/KiCad/10.0/bin/python.exe" tools/pcb_sym.py HF_PA_2xHT20340S
Import: pcb_sym.analyze(board) -> lista wierszy (dict), uzywa jej tools/pcb_check.py (sekcja 10).
Ograniczenia: tylko F.Cu (B.Cu = GND); szerokosc przewezenia z transformaty odleglosci (metryka
osmiokatna, dokladnosc ok. +-RES); przy dwoch rownoleglych waskich drogach przewezenie jest zanizone.
"""
import heapq
import math
import sys

import numpy as np
import pcbnew

RES = 0.1          # mm, krok siatki
CU_MM = 0.070      # grubosc miedzi zewnetrznej (BRIEF: 2 oz)
MAXERR = pcbnew.FromMM(0.01)

# (siec A, siec B, zrodlo A, zrodlo B, [(cel A, cel B), ...] albo "mirror", rodzaj)
# "mirror": cele = wszystkie pady sieci A, para w B = pad najblizszy odbiciu wzgledem osi Q1/Q2.
SPEC = [
    ("/D_A", "/D_B", "Q1.3", "Q2.3",
     [("L1.1", "L2.1"), ("T2.1", "T3.3"), ("T3.1", "T2.3"), ("C49.1", "C50.2")], "RF/DC"),
    ("Net-(Q1-G)", "Net-(Q2-G)", "Q1.1", "Q2.1", [("R10.2", "R12.2"), ("R11.2", "R13.2")], "RF"),
    ("/G_A", "/G_B", "C1.2", "C2.2",
     [("R10.1", "R12.1"), ("R11.1", "R13.1"), ("R8.1", "R9.2"), ("C3.1", "C4.2")], "RF"),
    ("/SEC_A", "/SEC_B", "T1.3", "T1.4", [("C1.1", "C2.1"), ("R4.1", "R4.2"), ("R5.1", "R5.2")], "RF"),
    ("/TLT_OA", "/TLT_OB", "T2.2", "T3.4", "mirror", "RF"),
    ("/OUT_A", "/OUT_B", "T4.1", "T4.3", "mirror", "RF"),
    ("/BIAS_A", "/BIAS_B", "R8.2", "R9.1", [("C46.1", "C47.1"), ("RV1.2", "RV2.2")], "DC"),
]

# progi (roznica wzgledna i bezwzgledna musza byc przekroczone obie)
LEN_WARN = (0.02, 0.5)     # 2 % i 0,5 mm -> UWAGA
LEN_ERR = (0.05, 1.0)      # 5 % i 1 mm  -> BLAD (ROUTING_RULES 2.2: 5 %)
NECK_WARN = (0.10, 0.3)
NECK_ERR = (0.25, 0.5)
AREA_WARN = 0.05
SQ_WARN = (0.05, 0.2)      # rezystancja w kwadratach (tylko dreny): 5 % -> UWAGA
SQ_ERR = (0.10, 0.5)       # 10 % -> BLAD


def _mm(v):
    return pcbnew.ToMM(v)


def _pad(board, refpin):
    ref, num = refpin.split(".")
    fp = board.FindFootprintByReference(ref)
    for p in fp.Pads():
        if p.GetNumber() == num:
            return p
    raise KeyError(refpin)


def _net_polys(board, net):
    """Lista (SHAPE_POLY_SET) miedzi sieci na F.Cu."""
    out = []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname() == net and p.IsOnLayer(pcbnew.F_Cu):
                ps = pcbnew.SHAPE_POLY_SET()
                p.TransformShapeToPolygon(ps, pcbnew.F_Cu, 0, MAXERR, pcbnew.ERROR_INSIDE)
                out.append(ps)
    for t in board.GetTracks():
        if t.GetNetname() == net and t.IsOnLayer(pcbnew.F_Cu):
            ps = pcbnew.SHAPE_POLY_SET()
            t.TransformShapeToPolygon(ps, pcbnew.F_Cu, 0, MAXERR, pcbnew.ERROR_INSIDE)
            out.append(ps)
    for z in board.Zones():
        if z.GetNetname() == net and z.IsOnLayer(pcbnew.F_Cu):
            if not z.IsFilled():
                raise RuntimeError(f"strefa {net} niewypelniona - wypelnij strefy (B) i zapisz")
            out.append(z.GetFilledPolysList(pcbnew.F_Cu))
    return out


def _chains(ps):
    """Dla kazdego wielokata: lista lancuchow (obrys + otwory) jako tablice Nx2 mm."""
    res = []
    for i in range(ps.OutlineCount()):
        group = [ps.Outline(i)] + [ps.Hole(i, j) for j in range(ps.HoleCount(i))]
        arrs = []
        for ch in group:
            n = ch.PointCount()
            arrs.append(np.array([(_mm(ch.CPoint(k).x), _mm(ch.CPoint(k).y)) for k in range(n)]))
        res.append(arrs)
    return res


class Grid:
    def __init__(self, groups):
        allp = np.vstack([a for g in groups for a in g])
        self.x0 = math.floor(allp[:, 0].min() / RES) * RES - 2 * RES
        self.y0 = math.floor(allp[:, 1].min() / RES) * RES - 2 * RES
        self.nx = int(math.ceil((allp[:, 0].max() - self.x0) / RES)) + 3
        self.ny = int(math.ceil((allp[:, 1].max() - self.y0) / RES)) + 3
        self.mask = np.zeros((self.ny, self.nx), bool)
        for g in groups:
            self.mask |= self._fill(g)

    def _fill(self, chains):
        """Parzystosc przeciec (obrys + otwory), srodki komorek."""
        acc = np.zeros((self.ny, self.nx + 1), np.int32)
        for a in chains:
            b = np.roll(a, -1, axis=0)
            for (x1, y1), (x2, y2) in zip(a, b):
                if y1 == y2:
                    continue
                ylo, yhi = min(y1, y2), max(y1, y2)
                r0 = max(0, math.ceil((ylo - self.y0) / RES - 0.5))
                r1 = min(self.ny - 1, math.ceil((yhi - self.y0) / RES - 0.5) - 1)
                if r1 < r0:
                    continue
                rows = np.arange(r0, r1 + 1)
                yc = self.y0 + (rows + 0.5) * RES
                xi = x1 + (yc - y1) * (x2 - x1) / (y2 - y1)
                k = np.clip(np.ceil((xi - self.x0) / RES - 0.5).astype(int), 0, self.nx)
                np.add.at(acc, (rows, k), 1)
        return (np.cumsum(acc, axis=1)[:, :self.nx] % 2) == 1

    def cell(self, x, y):
        return int((y - self.y0) / RES), int((x - self.x0) / RES)

    def xy(self, r, c):
        return self.x0 + (c + 0.5) * RES, self.y0 + (r + 0.5) * RES

    def halfwidth(self):
        """Liczba erozji przezytych przez komorke (krzyz/kwadrat na przemian ~ metryka osmiokatna)."""
        d = np.zeros(self.mask.shape, np.int32)
        cur = self.mask.copy()
        k = 0
        while cur.any():
            k += 1
            d[cur] = k
            p = np.pad(cur, 1)
            e = p[1:-1, 1:-1] & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
            if k % 2 == 0:
                e &= p[:-2, :-2] & p[:-2, 2:] & p[2:, :-2] & p[2:, 2:]
            cur = e
        return d

    def visible(self, a, b):
        ax, ay = self.xy(*a)
        bx, by = self.xy(*b)
        n = max(1, int(math.hypot(bx - ax, by - ay) / (RES / 3)))
        t = np.linspace(0, 1, n + 1)
        r = ((ay + (by - ay) * t - self.y0) / RES).astype(int)
        c = ((ax + (bx - ax) * t - self.x0) / RES).astype(int)
        return bool(self.mask[r, c].all())


NB = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0),
      (-1, -1, math.sqrt(2)), (-1, 1, math.sqrt(2)), (1, -1, math.sqrt(2)), (1, 1, math.sqrt(2))]


def _nearest_cu(g, rc):
    r, c = rc
    if g.mask[r, c]:
        return rc
    rr, cc = np.nonzero(g.mask)
    i = int(np.argmin((rr - r) ** 2 + (cc - c) ** 2))
    return int(rr[i]), int(cc[i])


def _dijkstra(g, src, targets):
    """Najkrotsze drogi po miedzi; zwraca {cel: lista komorek}."""
    ny, nx = g.mask.shape
    dist = np.full(ny * nx, np.inf)
    prev = np.full(ny * nx, -1, np.int64)
    s = src[0] * nx + src[1]
    dist[s] = 0
    todo = {t[0] * nx + t[1] for t in targets}
    h = [(0.0, s)]
    m = g.mask.ravel()
    while h and todo:
        d, u = heapq.heappop(h)
        if d > dist[u]:
            continue
        todo.discard(u)
        r, c = divmod(u, nx)
        for dr, dc, w in NB:
            rr, cc = r + dr, c + dc
            if 0 <= rr < ny and 0 <= cc < nx:
                v = rr * nx + cc
                if m[v] and d + w < dist[v]:
                    dist[v] = d + w
                    prev[v] = u
                    heapq.heappush(h, (d + w, v))
    paths = {}
    for t in targets:
        u = t[0] * nx + t[1]
        if not np.isfinite(dist[u]):
            paths[t] = None
            continue
        p = []
        while u != -1:
            p.append(divmod(int(u), nx))
            u = prev[u]
        paths[t] = p[::-1]
    return paths


def _pull(g, path):
    """Wygladzenie drogi: zachlannie najdalszy widoczny punkt -> dlugosc ~ euklidesowa po miedzi."""
    pts = [path[0]]
    i = 0
    n = len(path)
    while i < n - 1:
        lo, hi = i + 1, n - 1
        j = i + 1
        # najdalszy widoczny (wyszukiwanie od konca z krokiem, potem doprecyzowanie)
        step = max(1, (hi - lo) // 32)
        k = hi
        while k > i + 1 and not g.visible(path[i], path[k]):
            k -= step
        k = max(k, i + 1)
        while k + 1 <= hi and g.visible(path[i], path[k + 1]):
            k += 1
        j = k
        pts.append(path[j])
        i = j
    length = sum(math.dist(g.xy(*a), g.xy(*b)) for a, b in zip(pts, pts[1:]))
    return length, pts


def _widest(g, hw, src, targets):
    """Maximin: dla kazdego celu najwieksza mozliwa najmniejsza polszerokosc na drodze + miejsce szyjki."""
    ny, nx = g.mask.shape
    best = np.zeros(ny * nx, np.int32)
    argmin = np.full(ny * nx, -1, np.int64)
    hwf = hw.ravel()
    s = src[0] * nx + src[1]
    best[s] = hwf[s]
    argmin[s] = s
    h = [(-int(best[s]), s)]
    todo = {t[0] * nx + t[1] for t in targets}
    res = {}
    while h and todo:
        nb, u = heapq.heappop(h)
        if -nb < best[u]:
            continue
        if u in todo:
            todo.discard(u)
        r, c = divmod(u, nx)
        for dr, dc, _ in NB:
            rr, cc = r + dr, c + dc
            if 0 <= rr < ny and 0 <= cc < nx:
                v = rr * nx + cc
                if hwf[v] == 0:
                    continue
                if hwf[v] < best[u]:
                    val, am = hwf[v], v
                else:
                    val, am = best[u], argmin[u]
                if val > best[v]:
                    best[v] = val
                    argmin[v] = am
                    heapq.heappush(h, (-int(val), v))
    for t in targets:
        u = t[0] * nx + t[1]
        res[t] = (int(best[u]), divmod(int(argmin[u]), nx) if argmin[u] >= 0 else None)
    return res


def _width_mm(k):
    """Liczba erozji -> szerokosc miedzi w mm (k komorek z kazdej strony, srodek wspolny)."""
    return max(RES, (2 * k - 1) * RES)


class Net:
    def __init__(self, board, net):
        self.net = net
        self.g = Grid([grp for ps in _net_polys(board, net) for grp in _chains(ps)])
        self.hw = self.g.halfwidth()
        self.area = float(self.g.mask.sum()) * RES * RES

    def measure(self, src_xy, tgt_xys):
        g = self.g
        src = _nearest_cu(g, g.cell(*src_xy))
        tg = [_nearest_cu(g, g.cell(*t)) for t in tgt_xys]
        paths = _dijkstra(g, src, tg)
        wide = _widest(g, self.hw, src, tg)
        out = []
        for t in tg:
            if paths[t] is None:
                out.append(None)
                continue
            ln, _ = _pull(g, paths[t])
            k, at = wide[t]
            out.append((ln, _width_mm(k), g.xy(*at) if at else None))
        return out


def _pad_cells(board, g, refpin):
    """Komorki siatki g lezace w padzie (zacisk dla rownania Laplace'a)."""
    ps = pcbnew.SHAPE_POLY_SET()
    _pad(board, refpin).TransformShapeToPolygon(ps, pcbnew.F_Cu, 0, MAXERR, pcbnew.ERROR_INSIDE)
    m = np.zeros_like(g.mask)
    for grp in _chains(ps):
        m |= g._fill(grp)
    return m & g.mask


def squares(board, net, src, dst, tol=1e-7, maxit=20000):
    """Rezystancja miedzi sieci miedzy padami src i dst w kwadratach (R / R_sq).

    Rownanie Laplace'a na siatce RES (5-punktowe, Neumann na krawedziach miedzi), pady = zaciski
    ekwipotencjalne, pozostale pady sieci plywajace; gradienty sprzezone bez macierzy. Nad plaszczyzna
    masy L ~ mu0*h*kwadraty, wiec to miara proporcjonalna do indukcyjnosci drogi (bez sprzezen wzajemnych).
    """
    g = Net(board, net).g
    cu = g.mask
    s = _pad_cells(board, g, src)
    t = _pad_cells(board, g, dst)
    free = cu & ~s & ~t
    V0 = s.astype(float)                                  # 1 V na src, 0 V na dst

    def lap(V, active):
        """Suma (V_i - V_j) po sasiadach miedzianych, tylko dla komorek active."""
        out = np.zeros_like(V)
        for sl_a, sl_b in (((slice(1, None), slice(None)), (slice(None, -1), slice(None))),
                           ((slice(None, -1), slice(None)), (slice(1, None), slice(None))),
                           ((slice(None), slice(1, None)), (slice(None), slice(None, -1))),
                           ((slice(None), slice(None, -1)), (slice(None), slice(1, None)))):
            both = cu[sl_a] & cu[sl_b]
            out[sl_a] += np.where(both, V[sl_a] - V[sl_b], 0.0)
        return np.where(active, out, 0.0)

    b = -lap(V0, free)
    x = np.zeros_like(V0)
    r = b.copy()
    p = r.copy()
    rr = (r * r).sum()
    b2 = rr
    for _ in range(maxit):
        Ap = lap(p, free)
        a = rr / (p * Ap).sum()
        x += a * p
        r -= a * Ap
        rn = (r * r).sum()
        if rn < tol * tol * b2:
            break
        p = r + (rn / rr) * p
        rr = rn
    V = V0 + x
    cur = lap(V, s).sum()                                 # prad wyplywajacy z src (G * 1 V)
    return 1.0 / cur


def _status(a, b, warn, err):
    d = abs(a - b)
    rel = d / max(abs(a), abs(b), 1e-9)
    if rel > err[0] and d > err[1]:
        return "BLAD", rel
    if rel > warn[0] and d > warn[1]:
        return "UWAGA", rel
    return "OK", rel


def analyze(board, origin=(0.0, 0.0)):
    """Zwraca liste wierszy: dict(pair, kind, item, a, b, metric, status, rel, note)."""
    ox, oy = origin
    q1 = _pad(board, "Q1.3").GetPosition()
    q2 = _pad(board, "Q2.3").GetPosition()
    ym = (_mm(q1.y) + _mm(q2.y)) / 2
    rows = []
    for na, nb, sa, sb, tgts, kind in SPEC:
        A, B = Net(board, na), Net(board, nb)
        st, rel = _status(A.area, B.area, (AREA_WARN, 0.5), (0.15, 2.0))
        rows.append(dict(pair=f"{na}|{nb}", kind=kind, item="pole miedzi F.Cu [mm2]", a=A.area, b=B.area,
                         status=st if kind != "DC" else "INFO", rel=rel,
                         note=f"objetosc {A.area * CU_MM:.1f} | {B.area * CU_MM:.1f} mm3"))
        if tgts == "mirror":
            pads_a = [(f"{fp.GetReference()}.{p.GetNumber()}", p) for fp in board.GetFootprints()
                      for p in fp.Pads() if p.GetNetname() == na]
            pads_b = [(f"{fp.GetReference()}.{p.GetNumber()}", p) for fp in board.GetFootprints()
                      for p in fp.Pads() if p.GetNetname() == nb]
            tgts = []
            for ra, pa in pads_a:
                if ra == sa:
                    continue
                mx, my = _mm(pa.GetPosition().x), 2 * ym - _mm(pa.GetPosition().y)
                rb, pb = min(pads_b, key=lambda q: math.hypot(_mm(q[1].GetPosition().x) - mx,
                                                               _mm(q[1].GetPosition().y) - my))
                tgts.append((ra, rb))
        xy = lambda rp: (_mm(_pad(board, rp).GetPosition().x), _mm(_pad(board, rp).GetPosition().y))
        ma = A.measure(xy(sa), [xy(t[0]) for t in tgts])
        mb = B.measure(xy(sb), [xy(t[1]) for t in tgts])
        for (ta, tb), ra, rb in zip(tgts, ma, mb):
            item = f"{sa}->{ta} | {sb}->{tb}"
            if ra is None or rb is None:
                rows.append(dict(pair=f"{na}|{nb}", kind=kind, item=item, a=0, b=0, metric="droga",
                                 status="BLAD", rel=1, note="brak polaczenia po miedzi F.Cu"))
                continue
            st, rel = _status(ra[0], rb[0], LEN_WARN, LEN_ERR)
            rows.append(dict(pair=f"{na}|{nb}", kind=kind, item=item, a=ra[0], b=rb[0], metric="dlugosc [mm]",
                             status=st if kind != "DC" else "INFO", rel=rel, note=""))
            if na == "/D_A":
                qa, qb = squares(board, na, sa, ta), squares(board, nb, sb, tb)
                st, rel = _status(qa, qb, SQ_WARN, SQ_ERR)
                rows.append(dict(pair=f"{na}|{nb}", kind=kind, item=item, a=qa, b=qb,
                                 metric="rezystancja miedzi [kw]", status=st, rel=rel,
                                 note="~ indukcyjnosc nad masa (Laplace, prad skupia sie w narozach)"))
            st, rel = _status(ra[1], rb[1], NECK_WARN, NECK_ERR)
            loc = lambda p: f"({p[0] - ox:.1f},{p[1] - oy:.1f})" if p else "?"
            rows.append(dict(pair=f"{na}|{nb}", kind=kind, item=item, a=ra[1], b=rb[1],
                             metric="przewezenie [mm]", status=st if kind != "DC" else "INFO", rel=rel,
                             note=f"szyjka A @ {loc(ra[2])}, B @ {loc(rb[2])}"))
    return rows


def format_rows(rows):
    lines = []
    for r in rows:
        m = r.get("metric", r["item"])
        head = r["item"] if "metric" in r else ""
        lines.append(f"[{r['status']}] {r['pair']} {head} {m}: {r['a']:.2f} | {r['b']:.2f} "
                     f"({100 * r['rel']:.1f} %) {r['note']}".replace("  ", " "))
    return lines


if __name__ == "__main__":
    import os
    proj = sys.argv[1] if len(sys.argv) > 1 else "HF_PA_2xHT20340S"
    b = pcbnew.LoadBoard(os.path.join(proj, os.path.basename(proj) + ".kicad_pcb"))
    for ln in format_rows(analyze(b)):
        print(ln)
