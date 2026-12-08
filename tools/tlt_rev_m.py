"""Rev M: przebudowa sekcji drenow/TLT wg szkicu main_scheme.jpg i Forte 600 TLT_Trafo (przez API pcbnew).

Generator PCB (hfpa_pcb/build.py) jest zamkniety, wiec zmiana jest zapisana jako ten skrypt (powtarzalny):
  "C:/Program Files/KiCad/10.0/bin/python.exe" tools/tlt_rev_m.py HF_PA_2xHT20340S
Plik plytki wczytywany i zapisywany w katalogu projektu (pcbnew zapisuje tez .kicad_pro obok plytki!).

Co robi:
  1. T2/T3: footprinty Coax_Core_2643102002_TLT_Gorny / _Dolny (pady w pasie miedzy rdzeniami, y 92..104),
     z zachowaniem polaczenia ze schematem (path, sheet) i sieci padow.
  2. Usuwa stare polaczenia: korytarze/meander D_A, korytarz D_B, TLT_MID, odcinki T2.2/T3.4 -> banki.
  3. Strefy D_A/D_B: dren -> pady T2/T3 lustrzanie wzgledem osi y = 98 (bloki przy Q1/Q2 przesuniete, bo Q1/Q2
     maja ten sam footprint: C49 pod Q1, C50 pod Q2).
  4. Sciezki: OA (T2.2 -> bank TLT_OA), OB (lustro), MID (T2.4 - T3.2).
  (kolejnosc w kodzie: 1, 3, 2, 4, 5; usuwanie przez BOARD.Delete, bo Remove oddaje obiekt Pythonowi i po kilku
   usunieciach psul typy SWIG kolejnych obiektow)
  5. Usuwa przelotki GND w nowej miedzi drenow/TLT, wypelnia strefy, zapisuje.
"""
import math
import os
import sys

import pcbnew

I = pcbnew.FromMM
mm = pcbnew.ToMM
AX = 98.0  # os symetrii (y, mm)

proj = sys.argv[1] if len(sys.argv) > 1 else "HF_PA_2xHT20340S"
pcb = os.path.join(proj, os.path.basename(os.path.normpath(proj)) + ".kicad_pcb")
lib = os.path.join(proj, "HF_PA.pretty")
b = pcbnew.LoadBoard(pcb)
log = []


def V(x, y):
    return pcbnew.VECTOR2I(I(x), I(y))


# ---------------------------------------------------------------- 1. footprinty T2/T3
for ref, name in (("T2", "Coax_Core_2643102002_TLT_Gorny"), ("T3", "Coax_Core_2643102002_TLT_Dolny")):
    old = b.FindFootprintByReference(ref)
    nets = {p.GetNumber(): p.GetNet() for p in old.Pads()}
    new = pcbnew.FootprintLoad(lib, name)
    new.SetFPID(pcbnew.LIB_ID("HF_PA", name))
    new.SetPosition(old.GetPosition())
    new.SetOrientation(old.GetOrientation())
    new.SetReference(ref)
    new.SetValue(old.GetValue())
    new.SetPath(old.GetPath())
    new.SetSheetname(old.GetSheetname())
    new.SetSheetfile(old.GetSheetfile())
    for f in old.GetFields():
        if f.IsReference() or f.IsValue() or new.HasField(f.GetName()):
            if not (f.IsReference() or f.IsValue()):
                new.GetField(f.GetName()).SetText(f.GetText())
            continue
        nf = pcbnew.PCB_FIELD(new, f.GetId() if hasattr(f, "GetId") else 0, f.GetName())
        nf.SetText(f.GetText())
        nf.SetVisible(False)
        nf.SetLayer(pcbnew.F_Fab)
        nf.SetPosition(new.GetPosition())
        new.Add(nf)
    for p in new.Pads():
        p.SetNet(nets[p.GetNumber()])
    b.Remove(old)
    b.Add(new)
    log.append(f"{ref}: {name} @ ({mm(new.GetPosition().x):.1f}, {mm(new.GetPosition().y):.1f}), pady " +
               ", ".join(f"{p.GetNumber()}={p.GetNetname()}@({mm(p.GetPosition().x):.1f},{mm(p.GetPosition().y):.1f})"
                         for p in new.Pads()))


# ---------------------------------------------------------------- 3. strefy D_A / D_B
ZA = [(137.7, 75.0), (160.0, 75.0), (171.5, 86.5), (171.5, 97.0), (145.5, 97.0), (145.5, 85.3), (137.7, 85.3)]
# D_B: lustro polaczenia (x >= 145,5) wzgledem osi + blok przy Q2 przesuniety jak Q2 (C50 pod Q2)
# przejscie blok -> polaczenie przy x = 145,5 ma w obu strefach 10,3 mm (Q.y - 3 ... Q.y + 7,3)
ZB = [(137.7, 115.0), (145.5, 115.0), (145.5, 99.0), (171.5, 99.0), (171.5, 109.5), (160.0, 121.0),
      (156.5, 121.0), (152.2, 125.3), (137.7, 125.3)]
for z in [b.GetArea(i) for i in range(b.GetAreaCount())]:
    n = z.GetNetname()
    if n in ("/D_A", "/D_B") and z.IsOnLayer(pcbnew.F_Cu):
        o = z.Outline()
        o.RemoveAllContours()
        o.NewOutline()
        for x, y in (ZA if n == "/D_A" else ZB):
            o.Append(I(x), I(y))

# ---------------------------------------------------------------- 2. usun stare polaczenia
def seg_xy(t):
    return (round(mm(t.GetStart().x), 2), round(mm(t.GetStart().y), 2), round(mm(t.GetEnd().x), 2), round(mm(t.GetEnd().y), 2))


KEEP = {  # zasilanie dlawikow L1/L2 (bez zmian) i odcinki 2,3 mm przy bankach
    ("/D_A", (158.0, 49.0, 158.0, 74.5)), ("/D_B", (158.0, 121.5, 158.0, 147.0)),
    ("/TLT_OA", (210.6, 74.5, 212.4, 74.5)), ("/TLT_OB", (210.6, 121.5, 212.4, 121.5)),
}
removed = 0
for t in list(b.GetTracks()):
    n = t.GetNetname()
    if t.Type() != pcbnew.PCB_TRACE_T or n not in ("/D_A", "/D_B", "/TLT_MID", "/TLT_OA", "/TLT_OB"):
        continue
    xy = seg_xy(t)
    rev = (xy[2], xy[3], xy[0], xy[1])
    if (n, xy) in KEEP or (n, rev) in KEEP:
        continue
    if n in ("/TLT_OA", "/TLT_OB") and abs(mm(t.GetWidth()) - 3.5) > 0.01:
        continue  # banki (1,8 / 2,3 mm) zostaja; usuwany tylko odcinek 3,5 mm od starego padu
    b.Delete(t)
    removed += 1
log.append(f"usuniete odcinki: {removed}")

# ---------------------------------------------------------------- 4. sciezki OA / OB / MID


def trk(net, pts, w):
    ni = b.FindNet(net)
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(V(x1, y1))
        t.SetEnd(V(x2, y2))
        t.SetWidth(I(w))
        t.SetLayer(pcbnew.F_Cu)
        t.SetNet(ni)
        b.Add(t)


trk("/TLT_OA", [(209.0, 94.5), (209.0, 74.5), (210.6, 74.5)], 3.5)
trk("/TLT_OB", [(209.0, 101.5), (209.0, 121.5), (210.6, 121.5)], 3.5)
trk("/TLT_MID", [(202.0, 94.5), (202.0, 101.5)], 5.0)

# ---------------------------------------------------------------- 5. przelotki GND w nowej miedzi
keep_out = []  # (wielokat) strefy drenow + prostokaty padow/sciezek TLT, z zapasem


def inside(px, py, poly):
    c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > py) != (y2 > py) and px < x1 + (py - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def dist_poly(px, py, poly):
    d = 1e9
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        dx, dy = x2 - x1, y2 - y1
        ll = dx * dx + dy * dy
        t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / ll))
        d = min(d, math.hypot(px - x1 - t * dx, py - y1 - t * dy))
    return d


boxes = [ZA, ZB,
         [(158.5, 91.5), (211.8, 91.5), (211.8, 104.5), (158.5, 104.5)],      # pas padow T2/T3
         [(206.8, 72.5), (211.2, 72.5), (211.2, 123.5), (206.8, 123.5)]]       # OA/OB
gone = []
for v in list(b.GetTracks()):
    if v.Type() != pcbnew.PCB_VIA_T or v.GetNetname() != "GND":
        continue
    px, py = mm(v.GetPosition().x), mm(v.GetPosition().y)
    r = mm(v.GetWidth(pcbnew.F_Cu)) / 2
    if any(inside(px, py, p) or dist_poly(px, py, p) < r + 1.0 for p in boxes):
        gone.append((round(px, 2), round(py, 2)))
        b.Delete(v)
log.append(f"usuniete przelotki GND ({len(gone)}): {gone}")

pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(pcb)
print("\n".join(log))
