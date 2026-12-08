"""Dodaje brylę 3D Bourns 3269W (HF_PA.3dshapes/Potentiometer_Bourns_3269W.wrl, z hfpa_gen/models3d.py) do RV1/RV2.
Footprint RV1/RV2 jest biblioteczny (Potentiometer_SMD:Potentiometer_Bourns_3269W_Vertical) i wskazuje na plik .step,
ktorego nie ma w instalacji KiCada 10, wiec drugi model dopisujemy na plytce. Skrypt mozna uruchamiac wielokrotnie
(np. po "Update footprints from library", ktore usuwa dopisany model).
Uzycie (python KiCada 10, z folderu glownego):  tools/model_3269w.py HF_PA_2xHT20340S
"""
import os
import sys

import pcbnew

proj = sys.argv[1] if len(sys.argv) > 1 else "HF_PA_2xHT20340S"
pcb = os.path.join(proj, os.path.basename(os.path.normpath(proj)) + ".kicad_pcb")
MODEL = "${KIPRJMOD}/HF_PA.3dshapes/Potentiometer_Bourns_3269W.wrl"
b = pcbnew.LoadBoard(pcb)
for ref in ("RV1", "RV2"):
    f = b.FindFootprintByReference(ref)
    if any(m.m_Filename == MODEL for m in f.Models()):
        print(ref, "model juz jest")
        continue
    m = pcbnew.FP_3DMODEL()
    m.m_Filename = MODEL
    f.Models().push_back(m)
    print(ref, "dodany model", MODEL)
b.Save(pcb)
