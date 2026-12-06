"""Pomocnik: wypisuje rozmiar courtyardu i pozycje padow footprintow z netlisty.
Uruchom pythonem KiCada:  "C:/Program Files/KiCad/10.0/bin/python.exe" hfpa_pcb/fpinfo.py <netlista.net>
"""
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(__file__))
from netlist import read_netlist  # noqa: E402
from libs import load_footprint  # noqa: E402

comps, _ = read_netlist(sys.argv[1])
seen = {}
for ref, c in sorted(comps.items()):
    seen.setdefault(c["footprint"], []).append(ref)
for fpid, refs in seen.items():
    fp = load_footprint(fpid)
    cy = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    print(f"{fpid}  [{','.join(refs)}]")
    print(f"   courtyard x {pcbnew.ToMM(cy.GetLeft()):.2f}..{pcbnew.ToMM(cy.GetRight()):.2f}"
          f"  y {pcbnew.ToMM(cy.GetTop()):.2f}..{pcbnew.ToMM(cy.GetBottom()):.2f}")
    for p in fp.Pads():
        pos = p.GetPosition()
        print(f"   pad {p.GetNumber()}: ({pcbnew.ToMM(pos.x):.2f}, {pcbnew.ToMM(pos.y):.2f})"
              f" size {pcbnew.ToMM(p.GetSizeX()):.2f}x{pcbnew.ToMM(p.GetSizeY()):.2f}")
