"""Uzupelnia przelotki zszywajace GND po recznych zmianach uzytkownika (rev T).

Uzycie (python KiCada 10, KiCad zamkniety):
    python.exe tools/rev_t_vias.py <ref.kicad_pcb> <in.kicad_pcb> <out.kicad_pcb> [--dry]
ref = wersja odniesienia (np. z ostatniego commitu). Zakres naprawy: otoczenie (9 mm) przelotek usunietych wzgledem ref
oraz starych i nowych pozycji przesunietych footprintow. Najpierw probuje przywrocic usuniete przelotki, potem dopelnia
luki > 6 mm siatka 5 mm. Przelotka jest dodawana tylko, gdy cala (r + 0,15 mm) lezy w wypelnieniu GND F.Cu i B.Cu, poza
courtyardami (+0,3 mm) i >= 0,5 mm od otworow. Wspolrzedne lokalne plytki (ORIGIN 50, 40).
"""
import math
import sys

import pcbnew

T, F = pcbnew.ToMM, pcbnew.FromMM
OX, OY = 50.0, 40.0
R_VIA, DRILL, MARGIN = 0.4, 0.4, 0.15


def loc(p):
    return (round(T(p.x) - OX, 2), round(T(p.y) - OY, 2))


def vias_of(b):
    return [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == "GND"]


def fill(b):
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())


def gnd_fill(b, layer):
    ps = pcbnew.SHAPE_POLY_SET()
    for z in b.Zones():
        if z.GetNetname() == "GND" and z.IsOnLayer(layer):
            ps.BooleanAdd(z.GetFilledPolysList(layer))
    return ps


def inside_full(ps, p, r):
    return ps.Contains(p) and all(
        ps.Contains(pcbnew.VECTOR2I(int(p.x + F(r) * math.cos(a)), int(p.y + F(r) * math.sin(a))))
        for a in [k * math.pi / 8 for k in range(16)])


def main():
    ref, src, dst = sys.argv[1:4]
    dry = "--dry" in sys.argv
    r = pcbnew.LoadBoard(ref)
    b = pcbnew.LoadBoard(src)
    v_ref = {loc(v.GetPosition()) for v in vias_of(r)}
    v_now = [loc(v.GetPosition()) for v in vias_of(b)]
    removed = sorted(v_ref - set(v_now))
    fp_ref = {f.GetReference(): loc(f.GetPosition()) for f in r.GetFootprints()}
    moved = []
    for f in b.GetFootprints():
        old = fp_ref.get(f.GetReference())
        if old != loc(f.GetPosition()):
            moved += [loc(f.GetPosition())] + ([old] if old else [])
    for ref_, pos in fp_ref.items():
        if not b.FindFootprintByReference(ref_):
            moved.append(pos)
    scope = removed + moved
    print("usuniete wzgl. ref:", len(removed), "przesuniete/nowe/usuniete fp (punkty):", len(moved))

    fill(b)
    fF, fB = gnd_fill(b, pcbnew.F_Cu), gnd_fill(b, pcbnew.B_Cu)
    cys = []
    for f in b.GetFootprints():
        for lay in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
            c = f.GetCourtyard(lay)
            if c.OutlineCount():
                c2 = pcbnew.SHAPE_POLY_SET(c)
                c2.Inflate(F(0.3), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, F(0.01))
                cys.append(c2)
    holes = [(loc(p.GetPosition()), max(T(p.GetDrillSize().x), T(p.GetDrillSize().y)) / 2)
             for f in b.GetFootprints() for p in f.Pads() if p.GetDrillSize().x > 0]

    edge = b.GetBoardEdgesBoundingBox()
    x0, x1 = math.floor(T(edge.GetX()) - OX), T(edge.GetRight()) - OX
    y0, y1 = math.floor(T(edge.GetY()) - OY), T(edge.GetBottom()) - OY
    cands = [(x, y, 2.0) for x, y in removed]
    gx = x0 + ((3.5 - x0) % 5)
    while gx < x1:
        gy = y0 + ((2.5 - y0) % 5)
        while gy < y1:
            cands.append((gx, gy, 6.0))
            gy += 5
        gx += 5

    added = []
    for x, y, dmin in cands:
        if not any(math.hypot(x - a, y - c) < 9 for a, c in scope):
            continue
        if min((math.hypot(x - a, y - c) for a, c in v_now + added), default=99) < dmin:
            continue
        p = pcbnew.VECTOR2I(F(x + OX), F(y + OY))
        if not (inside_full(fF, p, R_VIA + MARGIN) and inside_full(fB, p, R_VIA + MARGIN)):
            continue
        if any(c.Contains(p) for c in cys):
            continue
        if any(math.hypot(hx - x, hy - y) <= hr + DRILL / 2 + 0.5 for (hx, hy), hr in holes):
            continue
        added.append((x, y))
    print("dodaje", len(added), added)
    if dry:
        return
    gnd = b.GetNetInfo().GetNetItem("GND")
    for x, y in added:
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(pcbnew.VECTOR2I(F(x + OX), F(y + OY)))
        v.SetWidth(F(2 * R_VIA))
        v.SetDrill(F(DRILL))
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(gnd)
        b.Add(v)
    fill(b)
    b.Save(dst)
    print("zapisano", dst, "przelotek GND:", len(vias_of(b)))


if __name__ == "__main__":
    main()
