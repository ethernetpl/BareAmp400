"""Rev T5 (2026-12-11): polaryzacja XT60 J3/J4 (uwaga Gemini R4-001, potwierdzona przez uzytkownika na probce).
Gniazdo ze scietymi naroznikami to '-', prostokatne to '+'. Footprint AMASS_XT60PT-M: pad 1 (+) na dol, pad 2 (-) do gory
(hfpa_gen/footprints.py). Na PCB: zamiana pozycji padow i znakow +/- w J3/J4, strefa +50V w ksztalcie L do nowego padu
J4.1, przelotki GND przy J4.2 i J3.2, D3 obrocona o 180 st. i nowe sciezki D3-A / +12V.
Uzycie (python KiCada 10, KiCad zamkniety):  python.exe tools/rev_t5_xt60.py plik.kicad_pcb
"""
import sys

import pcbnew

MM = pcbnew.FromMM
T = pcbnew.ToMM
P = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))


def near(a, x, y, tol=0.03):
    return abs(T(a.x) - x) < tol and abs(T(a.y) - y) < tol


def main():
    b = pcbnew.LoadBoard(sys.argv[1])

    # 1. zamiana padow 1<->2 i znakow +/- w J3, J4 (pady i znaki symetryczne wzgledem osi zlacza)
    for ref in ('J3', 'J4'):
        fp = b.FindFootprintByReference(ref)
        p1 = [p for p in fp.Pads() if p.GetNumber() == '1'][0]
        p2 = [p for p in fp.Pads() if p.GetNumber() == '2'][0]
        a, c = p1.GetPosition(), p2.GetPosition()
        p1.SetPosition(c)
        p2.SetPosition(a)
        txt = {t.GetText(): t for t in fp.GraphicalItems() if isinstance(t, pcbnew.PCB_TEXT) and t.GetText() in ('+', '-')}
        a, c = txt['+'].GetPosition(), txt['-'].GetPosition()
        txt['+'].SetPosition(c)
        txt['-'].SetPosition(a)
        print(ref, 'pad 1', T(p1.GetPosition().x), T(p1.GetPosition().y), 'pad 2', T(p2.GetPosition().x), T(p2.GetPosition().y))

    def add_via(x, y, netname='GND'):
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(P(x, y))
        v.SetWidth(MM(0.8))
        v.SetDrill(MM(0.4))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(b.FindNet(netname))
        b.Add(v)

    def trk(pts, w, netname):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(P(x0, y0))
            t.SetEnd(P(x1, y1))
            t.SetWidth(MM(w))
            t.SetLayer(pcbnew.F_Cu)
            t.SetNet(b.FindNet(netname))
            b.Add(t)

    def remove(cond):
        n = 0
        for t in list(b.GetTracks()):
            if cond(t):
                b.Remove(t)
                n += 1
        return n

    # 2. J4: strefa +50V w ksztalcie L (od sciezki 10 mm w dol i w prawo do J4.1 na y = 59,6)
    z = [z for z in b.Zones() if z.GetNetname() == '+50V'][0]
    o = z.Outline()
    o.RemoveAllContours()
    o.NewOutline()
    for x, y in ((242.0, 44.0), (249.5, 44.0), (249.5, 56.2), (259.0, 56.2), (259.0, 62.6), (242.0, 62.6)):
        o.Append(MM(x), MM(y))
    # przelotki GND wewnatrz nowej strefy +50V
    gone = remove(lambda t: t.GetClass() == 'PCB_VIA' and t.GetNetname() == 'GND' and
                  any(near(t.GetPosition(), x, y) for x, y in ((243.5, 57.5), (244.3, 59.6), (243.5, 62.5))))
    print('J4: usuniete przelotki GND w strefie +50V:', gone)
    # przelotki GND przy nowym J4.2 (u gory, y 50,2..54,6): jak wczesniej przy starym padzie GND
    for x, y in ((260.3, 50.6), (260.3, 52.4), (260.3, 54.2), (252.0, 48.4), (254.0, 48.4), (256.0, 48.4)):
        add_via(x, y)

    # 3. J3: D3 obrot o 180 st. (anoda do gory, przy nowym J3.1 na y = 139,4)
    d3 = b.FindFootprintByReference('D3')
    refpos = d3.Reference().GetPosition()
    d3.SetOrientationDegrees(90)
    d3.Reference().SetPosition(refpos)  # opis zostaje tam, gdzie byl (inaczej wchodzi na sitodruk J3)
    pa = [p for p in d3.Pads() if p.GetNumber() == '2'][0].GetPosition()   # D3-A
    pk = [p for p in d3.Pads() if p.GetNumber() == '1'][0].GetPosition()   # +12V
    print('D3 A', T(pa.x), T(pa.y), 'K', T(pk.x), T(pk.y))
    n = remove(lambda t: t.GetClass() != 'PCB_VIA' and (
        (t.GetNetname() == 'Net-(D3-A)' and near(t.GetStart(), 55.26, 145.6, 0.05)) or
        (t.GetNetname() == '+12V' and (near(t.GetStart(), 59.16, 142.8, 0.05) and near(t.GetEnd(), 61.4, 142.8, 0.05)))))
    print('J3: usuniete odcinki:', n)
    ax, ay = T(pa.x), T(pa.y)
    kx, ky = T(pk.x), T(pk.y)
    trk([(55.5, ay - 2.0), (ax - 2.0, ay - 2.0), (ax, ay)], 1.0, 'Net-(D3-A)')
    trk([(kx, ky), (61.9, ky), (63.35, 144.15)], 0.5, '+12V')
    # przelotki GND przy nowym J3.2 (u dolu, y 144,4..148,8)
    for x, y in ((50.0, 151.2), (53.0, 151.2), (56.0, 151.2)):
        add_via(x, y)

    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(sys.argv[1])


if __name__ == '__main__':
    main()
