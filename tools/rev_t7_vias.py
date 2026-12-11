"""Rev T7 (2026-12-12, zgoda uzytkownika; konsultacja Gemini review/consult_vias.json, rekomendacja A + V-001..V-004):
wszystkie przelotki GND z padow SMD poza pady.
Q1.2/Q2.2: 4 przelotki z padu zrodla -> blok 2x2 pod padem (x 100,4/101,6; y 81,45/82,65; Q2 +40 mm), 1,70 mm do /D_A,/D_B;
kolumna x = 99,6 przy padzie zrodla -> 99,5 (grobla 0,29 mm). R1.2, R3.2, J1.2, T1.2: przelotki za krawedzia padu
(poza linia sitodruku). J6.2: (85; 140) -> (85; 139,8).
Uzycie (python KiCada 10, KiCad zamkniety):  python.exe tools/rev_t7_vias.py plik.kicad_pcb
"""
import sys

import pcbnew

MM = pcbnew.FromMM
T = pcbnew.ToMM
P = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))

MOVES = []
for dy in (0.0, 40.0):  # Q1, Q2 (Q2 = Q1 + 40 mm w y)
    MOVES += [((101.2, 75.8 + dy), (100.4, 81.45 + dy)), ((101.2, 77.4 + dy), (101.6, 81.45 + dy)),
              ((101.2, 79.0 + dy), (100.4, 82.65 + dy)), ((101.2, 80.6 + dy), (101.6, 82.65 + dy))]
    MOVES += [((99.6, y + dy), (99.5, y + dy)) for y in (75.8, 77.4, 79.0, 80.6)]
MOVES += [((61.04, 77.65), (61.94, 77.65)),                                  # R1.2
          ((85.04, 77.65), (85.94, 78.25)), ((83.5, 77.5), (85.94, 77.05)),  # R3.2
          ((43.5, 92.5), (43.5, 95.4)),                                      # J1.2 (dolny)
          ((52.0, 112.0), (54.15, 112.0)),                                   # T1.2
          ((85.0, 140.0), (85.0, 139.8))]                                    # J6.2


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
