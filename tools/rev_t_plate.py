"""Rysunek plyty Cu 3 mm pod PCB na Dwgs.User (rev T), z aktualnych pozycji otworow.

Uzycie (python KiCada 10, KiCad zamkniety): python.exe tools/rev_t_plate.py <in.kicad_pcb> <out.kicad_pcb>
Usuwa poprzedni rysunek plyty (prostokat i opis na Dwgs.User, poziom plytki) i rysuje od nowa:
  - obrys plyty = glowny obrys PCB z Edge.Cuts (bez wystepu pod J5), naroza R3 jak PCB,
  - otwor przelotowy O3,4 pod sruby M3 (PCB -> plyta -> radiator) w osi kazdego otworu H*,
  - przeswit O3,0 pod kazdym kolkiem NPTH zlaczy (J3/J4/J5), zeby kolki nie opieraly sie o plyte.
Wymiary w opisie: lokalne wspolrzedne plytki (0,0 = lewy gorny rog obrysu bez wystepu).
"""
import sys

import pcbnew

T, F = pcbnew.ToMM, pcbnew.FromMM
LAY = pcbnew.Dwgs_User
W = 0.2
D_SCREW, D_PEG = 3.4, 3.0


def main():
    src, dst = sys.argv[1:3]
    b = pcbnew.LoadBoard(src)
    # glowny obrys: prostokat z Edge.Cuts bez wystepu J5 (najdluzsze odcinki pionowe/poziome)
    xs, ys = [], []
    for d in b.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts and d.GetShapeStr() == "Line":
            s, e = d.GetStart(), d.GetEnd()
            if s.x == e.x and abs(T(s.y - e.y)) > 20:
                xs.append(s.x)
            if s.y == e.y and abs(T(s.x - e.x)) > 20:
                ys.append(s.y)
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    r = F(3.0)
    for d in [d for d in b.GetDrawings() if d.GetLayer() == LAY]:
        b.Delete(d)

    def seg(a, c):
        s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(pcbnew.VECTOR2I(*a)); s.SetEnd(pcbnew.VECTOR2I(*c))
        s.SetLayer(LAY); s.SetWidth(F(W)); b.Add(s)

    def arc(cx, cy, sx, sy, ang):
        s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_ARC)
        s.SetCenter(pcbnew.VECTOR2I(cx, cy)); s.SetStart(pcbnew.VECTOR2I(sx, sy))
        s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T), True)
        s.SetLayer(LAY); s.SetWidth(F(W)); b.Add(s)

    def circle(p, d):
        s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_CIRCLE)
        s.SetCenter(p); s.SetEnd(pcbnew.VECTOR2I(p.x + F(d / 2), p.y))
        s.SetLayer(LAY); s.SetWidth(F(0.1)); b.Add(s)

    def text(t, x, y, h=1.0, just_left=False):
        s = pcbnew.PCB_TEXT(b)
        s.SetText(t); s.SetPosition(pcbnew.VECTOR2I(x, y)); s.SetLayer(LAY)
        s.SetTextSize(pcbnew.VECTOR2I(F(h), F(h))); s.SetTextThickness(F(h * 0.15))
        if just_left:
            s.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
        b.Add(s)

    seg((x0 + r, y0), (x1 - r, y0)); seg((x1, y0 + r), (x1, y1 - r))
    seg((x1 - r, y1), (x0 + r, y1)); seg((x0, y1 - r), (x0, y0 + r))
    arc(x0 + r, y0 + r, x0, y0 + r, 90); arc(x1 - r, y0 + r, x1 - r, y0, 90)
    arc(x1 - r, y1 - r, x1, y1 - r, 90); arc(x0 + r, y1 - r, x0 + r, y1, 90)

    n_screw = n_peg = 0
    rows = []
    for f in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
        ref = f.GetReference()
        for p in f.Pads():
            if p.GetDrillSize().x <= 0:
                continue
            pos = p.GetPosition()
            lx, ly = T(pos.x - x0), T(pos.y - y0)
            if ref.startswith("H") and T(p.GetDrillSize().x) > 3.0:
                circle(pos, D_SCREW); n_screw += 1
                text(f"{ref} Ø{D_SCREW:.1f}".replace(".", ","), pos.x, pos.y - F(3.0), 0.8)
                rows.append(f"{ref}: ({lx:.2f}; {ly:.2f}) Ø{D_SCREW}")
            elif p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                circle(pos, D_PEG); n_peg += 1
                rows.append(f"{ref} kołek: ({lx:.2f}; {ly:.2f}) Ø{D_PEG}")
    W_mm, H_mm = T(x1 - x0), T(y1 - y0)
    c = lambda v: f"{v:.2f}".rstrip("0").rstrip(".").replace(".", ",")
    text(f"rev T: PŁYTA Cu 3 mm {c(W_mm)} × {c(H_mm)} mm, naroża R3 (= obrys PCB bez występu J5); "
         f"{n_screw} × Ø{c(D_SCREW)} przelotowe pod M3 (PCB → płyta → radiator), {n_peg} × Ø{c(D_PEG)} prześwit pod kołki złączy",
         x0 + F(2.0), y1 - F(1.5), 1.0, just_left=True)
    b.Save(dst)
    print(f"plyta {W_mm:.2f} x {H_mm:.2f} mm; otwory M3: {n_screw}; kolki: {n_peg}")
    print("\n".join(rows))


if __name__ == "__main__":
    main()
