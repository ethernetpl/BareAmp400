"""Przeladowanie footprintow z biblioteki projektu (ta sama nazwa, pozycja i obrot), zeby dostaly bryly 3D
z HF_PA.3dshapes (hfpa_gen/models3d.py). Bez zmian elektrycznych i geometrii padow.
Uzycie (python KiCada 10, z folderu glownego):  tools/modele_3d.py HF_PA_2xHT20340S Q1 Q2 R1 R2 R3
"""
import os
import sys

import pcbnew

I = pcbnew.FromMM
mm = pcbnew.ToMM
proj = sys.argv[1] if len(sys.argv) > 1 else "HF_PA_2xHT20340S"
refs = sys.argv[2:]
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


for r in refs:
    swap_fp(r, str(b.FindFootprintByReference(r).GetFPID().GetLibItemName()))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(pcb)
print(chr(10).join(log))
