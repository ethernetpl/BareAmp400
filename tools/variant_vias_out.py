"""WARIANT (konsultacja z Gemini, 2026-12-12; NIE wdrozony): wszystkie przelotki GND z padow SMD poza pady.
Q1.2/Q2.2: 4 przelotki z padu zrodla -> blok 2x2 pod padem (y = krawedz + 0,65 i + 1,85; x 100,6 / 101,8),
>= 1,5 mm od strefy drenu (x >= 103,7). R1.2, R3.2, J1.2, T1.2: przelotka tuz za krawedzia padu (grobla 0,25 mm).
Uzycie: python.exe tools/variant_vias_out.py plik.kicad_pcb  (na KOPII)
"""
import sys

import pcbnew

MM = pcbnew.FromMM
T = pcbnew.ToMM
P = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))

MOVES = []
for dy in (0.0, 40.0):  # Q1, Q2 (Q2 = Q1 przesuniety o 40 mm w y)
    MOVES += [((101.2, 75.8 + dy), (100.6, 81.15 + dy)), ((101.2, 77.4 + dy), (101.8, 81.15 + dy)),
              ((101.2, 79.0 + dy), (100.6, 82.35 + dy)), ((101.2, 80.6 + dy), (101.8, 82.35 + dy))]
MOVES += [((61.04, 77.65), (61.69, 77.65)),                                  # R1.2
          ((85.04, 77.65), (85.69, 78.25)), ((83.5, 77.5), (85.69, 77.05)),  # R3.2
          ((43.5, 92.5), (43.5, 95.15)),                                     # J1.2 (dolny)
          ((52.0, 112.0), (54.15, 112.0))]                                   # T1.2


def main():
    b = pcbnew.LoadBoard(sys.argv[1])
    vias = [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA' and t.GetNetname() == 'GND']
    for (x, y), (nx, ny) in MOVES:
        v = [v for v in vias if abs(T(v.GetPosition().x) - x) < 0.01 and abs(T(v.GetPosition().y) - y) < 0.01]
        assert len(v) == 1, (x, y)
        v = v[0]
        old, new = v.GetPosition(), P(nx, ny)
        for t in b.GetTracks():
            if t.GetClass() != 'PCB_VIA' and t.GetNetname() == 'GND':
                if t.GetStart() == old:
                    t.SetStart(new)
                if t.GetEnd() == old:
                    t.SetEnd(new)
        v.SetPosition(new)
        print('(%.2f; %.2f) -> (%.2f; %.2f)' % (x, y, nx, ny))
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(sys.argv[1])


if __name__ == '__main__':
    main()
