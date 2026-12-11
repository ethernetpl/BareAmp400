"""Rev T6 (2026-12-11, runda 5 Gemini, zgoda uzytkownika): poprawki PCB przez pcbnew API.
R5-001: strefa +50V do J4.1 poszerzona (pion do x = 250,4, poziom 55,4..64,0); rzad przelotek GND y = 63,6 -> 65,2.
R5-002: przelotki GND przy C50.1 przywrocone (jak przy C49.2, przesuniete o +40 mm w y).
R5-003: przelotki GND przy C14.2, C16.1, C49.2 odsuniete od padow (grobla maski >= 0,25 mm).
Uzycie (python KiCada 10, KiCad zamkniety):  python.exe tools/rev_t6_fixes.py plik.kicad_pcb
"""
import sys

import pcbnew

MM = pcbnew.FromMM
T = pcbnew.ToMM
P = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))


def main():
    b = pcbnew.LoadBoard(sys.argv[1])
    vias = [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA' and t.GetNetname() == 'GND']

    def find_via(x, y):
        v = [v for v in vias if abs(T(v.GetPosition().x) - x) < 0.01 and abs(T(v.GetPosition().y) - y) < 0.01]
        assert len(v) == 1, (x, y, len(v))
        return v[0]

    def move_via(x, y, nx, ny):
        v = find_via(x, y)
        old, new = v.GetPosition(), P(nx, ny)
        for t in b.GetTracks():
            if t.GetClass() != 'PCB_VIA' and t.GetNetname() == 'GND':
                if t.GetStart() == old:
                    t.SetStart(new)
                if t.GetEnd() == old:
                    t.SetEnd(new)
        v.SetPosition(new)
        print('przelotka (%.3f; %.3f) -> (%.3f; %.3f)' % (x, y, nx, ny))

    def add_via(x, y):
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(P(x, y))
        v.SetWidth(MM(0.8))
        v.SetDrill(MM(0.4))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(b.FindNet('GND'))
        b.Add(v)
        print('nowa przelotka GND (%.3f; %.3f)' % (x, y))

    # R5-003
    move_via(161.475, 55.5, 161.78, 55.5)
    move_via(161.475, 140.5, 161.78, 140.5)
    move_via(108.8, 88.0, 109.05, 88.0)

    # R5-002: C50.1 (107; 127,475) jak C49.2 (107; 87,475)
    for x, y in ((104.0, 128.0), (105.0, 128.0), (107.2, 128.7), (109.05, 128.0)):
        add_via(x, y)

    # R5-001
    for x in (248.0, 250.0, 252.0, 254.0, 256.0):
        move_via(x, 63.6, x, 65.2)
    z = [z for z in b.Zones() if z.GetNetname() == '+50V'][0]
    o = z.Outline()
    o.RemoveAllContours()
    o.NewOutline()
    for x, y in ((242.0, 44.0), (250.4, 44.0), (250.4, 55.4), (259.0, 55.4), (259.0, 64.0), (242.0, 64.0)):
        o.Append(MM(x), MM(y))

    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(sys.argv[1])


if __name__ == '__main__':
    main()
