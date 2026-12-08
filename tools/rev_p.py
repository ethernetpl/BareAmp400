"""Rev P na plytce (przez API pcbnew; generator PCB zamkniety). Decyzja uzytkownika 2026-12-08 (szkic decyduje):
kabel balunu T4 idzie wprost do gniazda wyjsciowego J2 na panelu (J2 poza plytka, on_board = no).
  - T4: footprint Coax_Balun_2x2643102002_Osiowy przeladowany (tylko pady 1/3: OUT_A/OUT_B; koniec kabla -> J2).
  - usuniete: footprint J2 (pola pigtail) i sciezka RF_OUT (T4.2 -> J2.1).
Uruchom pythonem KiCada 10 z folderu glownego:  tools/rev_p.py HF_PA_2xHT20340S
"""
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


def swap_fp(ref, fpname, pos=None, rot=None):
    old = b.FindFootprintByReference(ref)
    nets = {}
    for p in old.Pads():
        nets.setdefault(p.GetNumber(), p.GetNet())
    new = pcbnew.FootprintLoad(lib, fpname)
    new.SetFPID(pcbnew.LIB_ID("HF_PA", fpname))
    new.SetPosition(pcbnew.VECTOR2I(I(pos[0]), I(pos[1])) if pos else old.GetPosition())
    new.SetOrientation(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T) if rot is not None else old.GetOrientation())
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
    log.append(f"{ref} -> {fpname} @ ({mm(new.GetPosition().x):.1f}, {mm(new.GetPosition().y):.1f}), obrot "
               f"{new.GetOrientation().AsDegrees():.0f}; pady " +
               ", ".join(f"{p.GetNumber()}={p.GetNetname()}@({mm(p.GetPosition().x):.1f},{mm(p.GetPosition().y):.1f})"
                         for p in new.Pads()))


swap_fp("T4", "Coax_Balun_2x2643102002_Osiowy")
# pole Spec T4 wg schematu rev P (parity)
b.FindFootprintByReference("T4").GetField("Spec").SetText(
    "3 zw. kabla koncentrycznego PTFE 50 ohm (RG142/RG303) przez 2 rdzenie Fair-Rite 2643102002 (mat. 43) jeden nad drugim; "
    "wg szkicu main_scheme.jpg (rev N-P; Forte: 2 zw.); wyjście (piny 2/4) kablem wprost do gniazda J2 na panelu")
def _xy(t):
    return tuple(round(mm(v), 2) for v in (t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y))


# sciezka RF_OUT (T4.2 -> J2.1) i sciezki GND T4.4 -> J2.2 (x 282,5-298,5, y 86,5-103,5); przelotki GND zostaja
dele = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T and
        (t.GetNetname() == "/RF_OUT" or (t.GetNetname() == "GND" and
                                          all(282.5 <= v <= 298.5 for v in _xy(t)[0::2]) and
                                          all(86.5 <= v <= 103.5 for v in _xy(t)[1::2])))]
for t in dele:
    b.Delete(t)
j2 = b.FindFootprintByReference("J2")
if j2 is not None:
    b.Delete(j2)
log.append(f"usuniete: sciezki RF_OUT + GND T4.4-J2 ({len(dele)}), footprint J2: {j2 is not None}")
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(pcb)
print(chr(10).join(log))
