"""Rev N na plytce (przez API pcbnew; generator PCB zamkniety). Decyzje uzytkownika 2026-12-08, szkic decyduje:
  1. Srodek lancucha C3-R6-R7-C4 do GND (siec Net-(R6-~-Pad2) -> GND, przelotka GND w srodku sciezki).
  2. T2/T3: footprinty Coax_Core_2x2643102002_TLT_Gorny / _Dolny (para tulei, 3 zw.; pady bez zmian).
     OA/OB: z padu w prawo i w gore/dol obok tulei (nie pod rdzeniem) do pionu banku TLT_OA/OB.
  3. J1/J2: pady ekranu wg nowego Coax_Pigtail_Pads (odstep 2,5 mm). Odstepy HV od GND z regul .kicad_dru
     (strefy wypelniane z regulami); przelotki GND zbyt blisko sieci HV usuwane.
Uruchom pythonem KiCada 10 z folderu glownego:  tools/rev_n.py HF_PA_2xHT20340S
Plik plytki zapisywany w katalogu projektu (pcbnew zapisuje tez .kicad_pro: sprawdz git diff).
Usuwanie przez BOARD.Delete (BOARD.Remove w petli psuje typy SWIG, patrz tools/tlt_rev_m.py).
"""
import math
import os
import sys

import pcbnew

I = pcbnew.FromMM
mm = pcbnew.ToMM
proj = sys.argv[1] if len(sys.argv) > 1 else "HF_PA_2xHT20340S"
name = os.path.basename(os.path.normpath(proj))
pcb = os.path.join(proj, name + ".kicad_pcb")
lib = os.path.join(proj, "HF_PA.pretty")
b = pcbnew.LoadBoard(pcb)
log = []


def V(x, y):
    return pcbnew.VECTOR2I(I(x), I(y))


def swap_fp(ref, fpname):
    old = b.FindFootprintByReference(ref)
    nets = {}
    for p in old.Pads():
        nets.setdefault(p.GetNumber(), p.GetNet())
    new = pcbnew.FootprintLoad(lib, fpname)
    new.SetFPID(pcbnew.LIB_ID("HF_PA", fpname))
    new.SetPosition(old.GetPosition())
    new.SetOrientation(old.GetOrientation())
    new.SetReference(ref)
    new.SetValue(old.GetValue())
    new.SetPath(old.GetPath())
    new.SetSheetname(old.GetSheetname())
    new.SetSheetfile(old.GetSheetfile())
    for f in old.GetFields():
        if f.IsReference() or f.IsValue():
            continue
        if new.HasField(f.GetName()):
            new.GetField(f.GetName()).SetText(f.GetText())
            continue
        nf = pcbnew.PCB_FIELD(new, 0, f.GetName())
        nf.SetText(f.GetText())
        nf.SetVisible(False)
        nf.SetLayer(pcbnew.F_Fab)
        nf.SetPosition(new.GetPosition())
        new.Add(nf)
    for p in new.Pads():
        p.SetNet(nets[p.GetNumber()])
    b.Remove(old)
    b.Add(new)
    log.append(f"{ref} -> {fpname}")


# ---------------------------------------------------------------- footprinty
swap_fp("T2", "Coax_Core_2x2643102002_TLT_Gorny")
swap_fp("T3", "Coax_Core_2x2643102002_TLT_Dolny")
swap_fp("J1", "Coax_Pigtail_Pads")
swap_fp("J2", "Coax_Pigtail_Pads")
# pole Spec T2/T3/T4 wg schematu rev N (parity)
SPEC = {"T2": "3 zw. kabla 25 ohm PTFE (RG316-25) przez parę rdzeni Fair-Rite 2643102002 (mat. 43, OD 25,9 x dł. 28,6 mm) "
              "obok siebie, jak dwuotworowy; wg szkicu main_scheme.jpg (rev N); Guanella 1:4: wejścia równolegle, wyjścia szeregowo",
        "T4": "3 zw. kabla koncentrycznego PTFE 50 ohm (RG142/RG303) przez 2 rdzenie Fair-Rite 2643102002 (mat. 43) obok siebie; "
              "liczba zwojów wg szkicu main_scheme.jpg (rev N; Forte: 2 zw.)"}
for r, t in SPEC.items():
    f = b.FindFootprintByReference(r)
    if f.HasField("Spec"):
        f.GetField("Spec").SetText(t)

# ---------------------------------------------------------------- srodek R6-R7 -> GND
gnd = b.FindNet("GND")
mid = b.FindFootprintByReference("R6").FindPadByNumber("2").GetNetname()
for r, n in (("R6", "2"), ("R7", "1")):
    b.FindFootprintByReference(r).FindPadByNumber(n).SetNet(gnd)
vtpl = None
for t in b.GetTracks():
    if t.GetNetname() == mid and t.Type() == pcbnew.PCB_TRACE_T:
        t.SetNet(gnd)
    if vtpl is None and t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == "GND":
        vtpl = t
v = pcbnew.PCB_VIA(b)
v.SetPosition(V(122.0, 107.0))
v.SetWidth(vtpl.GetWidth(pcbnew.F_Cu))
v.SetDrill(vtpl.GetDrillValue())
v.SetNet(gnd)
b.Add(v)
log.append(f"siec {mid} -> GND (R6.2, R7.1, sciezka), przelotka GND (122, 107)")

# ---------------------------------------------------------------- OA / OB obok tulei
def seg(t):
    return tuple(round(mm(c), 2) for c in (t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y))


OLD = {("/TLT_OA", (209.0, 94.5, 209.0, 74.5)), ("/TLT_OA", (209.0, 74.5, 210.6, 74.5)),
       ("/TLT_OA", (210.6, 74.5, 212.4, 74.5)),
       ("/TLT_OB", (209.0, 101.5, 209.0, 121.5)), ("/TLT_OB", (209.0, 121.5, 210.6, 121.5)),
       ("/TLT_OB", (210.6, 121.5, 212.4, 121.5))}
dele = []
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_TRACE_T:
        s = seg(t)
        if (t.GetNetname(), s) in OLD or (t.GetNetname(), (s[2], s[3], s[0], s[1])) in OLD:
            dele.append(t)
for t in dele:
    b.Delete(t)
log.append(f"usuniete stare odcinki OA/OB: {len(dele)}")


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


# pion x 212,1 (2,9 mm): 1,1 mm do padow OUT_A/OUT_B banku, krawedz tulei x 210,85
trk("/TLT_OA", [(209.0, 94.5), (212.1, 94.5), (212.1, 76.8)], 2.9)
trk("/TLT_OB", [(209.0, 101.5), (212.1, 101.5), (212.1, 119.2)], 2.9)

# ---------------------------------------------------------------- przelotki GND za blisko sieci HV
HV = {"/RF_OUT": 2.0, "/OUT_A": 2.0, "/OUT_B": 2.0, "/TLT_OA": 2.0, "/TLT_OB": 2.0, "/TLT_MID": 2.0,
      "/D_A": 1.5, "/D_B": 1.5}
shapes = []  # (siec, SHAPE_POLY_SET) miedz HV na F.Cu
for t in b.GetTracks():
    if t.GetNetname() in HV and t.Type() != pcbnew.PCB_VIA_T:
        ps = pcbnew.SHAPE_POLY_SET()
        t.TransformShapeToPolygon(ps, pcbnew.F_Cu, 0, I(0.01), pcbnew.ERROR_INSIDE)
        shapes.append((t.GetNetname(), ps))
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNetname() in HV:
            ps = pcbnew.SHAPE_POLY_SET()
            p.TransformShapeToPolygon(ps, pcbnew.F_Cu, 0, I(0.01), pcbnew.ERROR_INSIDE)
            shapes.append((p.GetNetname(), ps))
for z in [b.GetArea(i) for i in range(b.GetAreaCount())]:
    if z.GetNetname() in HV:
        ps = pcbnew.SHAPE_POLY_SET(z.Outline())
        shapes.append((z.GetNetname(), ps))
dv = []
for t in b.GetTracks():
    if t.Type() != pcbnew.PCB_VIA_T or t.GetNetname() != "GND":
        continue
    r = t.GetWidth(pcbnew.F_Cu) // 2
    for n, ps in shapes:
        if ps.Collide(t.GetPosition(), r + I(HV[n] + 0.05)):
            dv.append(t)
            break
gone = [(round(mm(t.GetPosition().x), 2), round(mm(t.GetPosition().y), 2)) for t in dv]
for t in dv:
    b.Delete(t)
log.append(f"usuniete przelotki GND przy sieciach HV ({len(gone)}): {gone}")

pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(pcb)
print("\n".join(log))
