"""Rev T4 (2026-12-11, runda 4 Gemini, zgoda uzytkownika): poprawki PCB przez pcbnew API.
R4-002: R14 i C45 poza droge wtyku PHR-2 gniazda J6 (na prawo od sciezki bramki Q3), V_BIAS_IN nowa sciezka do zrodla Q3.
R4-004: przelotki GND w padach kondensatorow SMD (C13, C15, C47, C49, C50) przesuniete poza pady (grobla maski).
Uzycie (python KiCada 10, KiCad zamkniety):  python.exe tools/rev_t4_fixes.py plik.kicad_pcb
"""
import math
import sys

import pcbnew

MM = pcbnew.FromMM
T = pcbnew.ToMM


def main():
    pcb = sys.argv[1]
    b = pcbnew.LoadBoard(pcb)
    net = lambda n: b.FindNet(n)
    tracks = list(b.GetTracks())

    def seg_is(t, a, c, tol=0.02):
        s, e = t.GetStart(), t.GetEnd()
        p = [(T(s.x), T(s.y)), (T(e.x), T(e.y))]
        f = lambda u, v: abs(u[0] - v[0]) < tol and abs(u[1] - v[1]) < tol
        return (f(p[0], a) and f(p[1], c)) or (f(p[0], c) and f(p[1], a))

    # --- R4-002: usun stare odcinki V_BIAS_IN do R14/C45 i krotki odcinek bramki do starego C45
    old = [((97.42, 141.25), (97.42, 144.24)), ((97.42, 144.24), (97.42, 153.8)), ((97.42, 153.8), (97.35, 153.88)),
           ((97.42, 144.24), (97.42, 144.24)), ((99.44, 144.16), (99.33, 144.27))]
    removed = 0
    for t in tracks:
        if t.GetClass() == 'PCB_VIA':
            continue
        if any(seg_is(t, a, c) for a, c in old):
            b.Remove(t)
            removed += 1
    print('usuniete odcinki:', removed)

    # przelotka GND na miejscu nowego C45 -> nizej
    for t in tracks:
        if t.GetClass() == 'PCB_VIA' and abs(T(t.GetPosition().x) - 102.5) < 0.02 and abs(T(t.GetPosition().y) - 144.74) < 0.02:
            t.SetPosition(pcbnew.VECTOR2I(MM(102.5), MM(145.6)))
            print('przelotka GND (102,5; 144,74) -> (102,5; 145,6)')

    r14 = b.FindFootprintByReference('R14')
    c45 = b.FindFootprintByReference('C45')
    r14.SetOrientationDegrees(180)  # pad 2 (Q3-G) po lewej
    r14.SetPosition(pcbnew.VECTOR2I(MM(102.6), MM(141.5)))
    c45.SetOrientationDegrees(0)    # pad 1 (Q3-G) po lewej
    c45.SetPosition(pcbnew.VECTOR2I(MM(102.6), MM(143.5)))

    # opisy R14/C45 rozsuniete (nachodzily na siebie)
    r14.Reference().SetPosition(pcbnew.VECTOR2I(r14.Reference().GetPosition().x, MM(140.6)))
    c45.Reference().SetPosition(pcbnew.VECTOR2I(c45.Reference().GetPosition().x, MM(144.4)))

    def pad(fp, n):
        return [p for p in fp.Pads() if p.GetNumber() == n][0].GetPosition()

    def trk(a, c, w, netname):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(a)
        t.SetEnd(c)
        t.SetWidth(MM(w))
        t.SetLayer(pcbnew.F_Cu)
        t.SetNet(net(netname))
        b.Add(t)

    P = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))
    g_r, g_c = pad(r14, '2'), pad(c45, '1')
    v_r, v_c = pad(r14, '1'), pad(c45, '2')
    # bramka: z pionu x = 99,44 do lewych padow
    trk(P(99.44, T(g_r.y)), g_r, 0.25, 'Net-(Q3-G)')
    trk(P(99.44, T(g_c.y)), g_c, 0.25, 'Net-(Q3-G)')
    # V_BIAS_IN: prawe pady -> x 105,5 -> w dol miedzy padem bramki a tabem Q3 -> pad zrodla Q3 (102,2; 153,87)
    trk(v_r, P(105.5, T(v_r.y)), 0.25, '/V_BIAS_IN')
    trk(v_c, P(105.5, T(v_c.y)), 0.25, '/V_BIAS_IN')
    trk(P(105.5, T(v_r.y)), P(105.5, 153.87), 0.25, '/V_BIAS_IN')
    trk(P(105.5, 153.87), P(102.2, 153.87), 0.25, '/V_BIAS_IN')

    # --- R4-004: przelotki GND w padach kondensatorow SMD -> poza pad
    vias = [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA' and t.GetNetname() == 'GND']
    for ref in ('C13', 'C15', 'C47', 'C49', 'C50'):
        fp = b.FindFootprintByReference(ref)
        for p in fp.Pads():
            if p.GetNetname() != 'GND':
                continue
            bb = p.GetBoundingBox()
            for v in vias:
                r = v.GetWidth(pcbnew.F_Cu) / 2
                if not p.HitTest(v.GetPosition(), int(r)):
                    continue
                vx, vy = T(v.GetPosition().x), T(v.GetPosition().y)
                cx, cy = T(p.GetPosition().x), T(p.GetPosition().y)
                hx, hy = T(bb.GetWidth()) / 2, T(bb.GetHeight()) / 2
                rr = T(r) + 0.25  # pierscien + grobla maski 0,25 mm od krawedzi pola
                # wyjdz z pola po najkrotszej osi, w strone, w ktora przelotka juz byla przesunieta
                dx, dy = vx - cx, vy - cy
                outx = (hx + rr) - abs(dx)
                outy = (hy + rr) - abs(dy)
                if ref in ('C13', 'C15'):  # w prawo jest sciezka +50V (2 mm): wyjdz w dol, wzdluz osi padu
                    nx, ny = cx, cy + hy + rr
                elif outx <= outy:
                    nx, ny = cx + math.copysign(hx + rr, dx if dx else 1), vy
                else:
                    nx, ny = vx, cy + math.copysign(hy + rr, dy if dy else 1)
                newp = P(round(nx, 3), round(ny, 3))
                oldp = v.GetPosition()
                for t in b.GetTracks():  # krotkie odcinki do przelotki ida za nia
                    if t.GetClass() == 'PCB_VIA' or t.GetNetname() != 'GND':
                        continue
                    if t.GetStart() == oldp:
                        t.SetStart(newp)
                    if t.GetEnd() == oldp:
                        t.SetEnd(newp)
                v.SetPosition(newp)
                print('%s.%s przelotka (%.2f; %.2f) -> (%.2f; %.2f)' % (ref, p.GetNumber(), vx, vy, nx, ny))

    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(pcb)


if __name__ == '__main__':
    main()
