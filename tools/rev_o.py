"""Rev O na plytce (przez API pcbnew; generator PCB zamkniety). Decyzja uzytkownika 2026-12-08 (szkic decyduje):
  - T4: footprint Coax_Balun_2x2643102002_Osiowy w (264, 98), obrot 0: rdzenie jeden nad drugim, srodek na osi plytki,
    pady w tych samych miejscach co wczesniej (OUT_A/OUT_B po lewej, RF_OUT/GND po prawej) - sciezki bez zmian.
  - H12 (otwor M3 plyty Cu) z (250, 81) do (250, 135): kolidowal z gornym rdzeniem T4.
  - C48 o 3 mm w gore (y 64 -> 61): zachodzil na gorny rdzen T4.
  - T1, T2, T3, L1, L2, C48 przeladowane z biblioteki (ta sama geometria) - dostaja bryly 3D (HF_PA.3dshapes).
Uruchom pythonem KiCada 10 z folderu glownego:  tools/rev_o.py HF_PA_2xHT20340S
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


swap_fp("T4", "Coax_Balun_2x2643102002_Osiowy", pos=(264.0, 98.0), rot=0)
for ref, fpn in (("T1", "Binocular_4Pad_26x15"), ("T2", "Coax_Core_2x2643102002_TLT_Gorny"),
                 ("T3", "Coax_Core_2x2643102002_TLT_Dolny"), ("L1", "Wound_2Pad_Large"), ("L2", "Wound_2Pad_Large"),
                 ("C48", "CP_Elec_18x16.5_Panasonic_K16")):
    swap_fp(ref, fpn)

for ref, (x, y) in (("H12", (250.0, 135.0)), ("C48", (263.9, 61.0))):
    f = b.FindFootprintByReference(ref)
    old = (mm(f.GetPosition().x), mm(f.GetPosition().y))
    f.SetPosition(pcbnew.VECTOR2I(I(x), I(y)))
    log.append(f"{ref}: ({old[0]:.1f}, {old[1]:.1f}) -> ({x}, {y})")

pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(pcb)
print("\n".join(log))
