"""Dodaje bryle 3D JST S2B-PH-SM4-TB (HF_PA.3dshapes/JST_PH_S2B-PH-SM4-TB.wrl, z hfpa_gen/models3d.py) do J6-J8.
Footprint biblioteczny wskazuje na .step, ktorego nie ma w instalacji KiCada 10 ani w repozytorium kicad-packages3D,
wiec dopisujemy drugi model na plytce. Mozna uruchamiac wielokrotnie (np. po "Update footprints from library").
Uzycie (python KiCada 10, z folderu glownego):  tools/model_jst_ph.py HF_PA_2xHT20340S [plik.kicad_pcb]
"""
import os
import sys

import pcbnew

proj = sys.argv[1] if len(sys.argv) > 1 else "HF_PA_2xHT20340S"
pcb = sys.argv[2] if len(sys.argv) > 2 else os.path.join(proj, os.path.basename(os.path.normpath(proj)) + ".kicad_pcb")
MODEL = "${KIPRJMOD}/HF_PA.3dshapes/JST_PH_S2B-PH-SM4-TB.wrl"
b = pcbnew.LoadBoard(pcb)
for f in b.GetFootprints():
    if "S2B-PH-SM4-TB" not in str(f.GetFPID().GetLibItemName()):
        continue
    if any(m.m_Filename == MODEL for m in f.Models()):
        print(f.GetReference(), "model juz jest")
        continue
    m = pcbnew.FP_3DMODEL()
    m.m_Filename = MODEL
    f.Models().push_back(m)
    print(f.GetReference(), "dodany model", MODEL)
b.Save(pcb)
