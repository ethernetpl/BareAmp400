"""Przepisuje pola zakupowe ze schematu na footprinty PCB (dla iBOM), bez zmian geometrii i sieci.

Odpowiednik "Update PCB from Schematic" tylko dla pol MPN, Producent, Sklep, Link, Zakup, Spec (generator PCB zamkniety).
Uzycie (python KiCada 10, KiCad zamkniety):
    kicad-cli sch export netlist --format kicadxml -o net.xml HF_PA_2xHT20340S/HF_PA_2xHT20340S.kicad_sch
    python.exe tools/pcb_fields.py net.xml HF_PA_2xHT20340S/HF_PA_2xHT20340S.kicad_pcb
"""
import sys
import xml.etree.ElementTree as ET

import pcbnew

NAMES = ("MPN", "Producent", "Sklep", "Link", "Zakup", "Spec")  # rev T2: takze Spec


def main():
    net, pcb = sys.argv[1:3]
    root = ET.parse(net).getroot()
    data = {}
    val = {}  # rev T3: takze wartosc (pole Value)
    for c in root.find("components").findall("comp"):
        fl = c.find("fields")
        f = {x.get("name"): (x.text or "") for x in (fl if fl is not None else [])}
        data[c.get("ref")] = {k: f.get(k, "") for k in NAMES}
        val[c.get("ref")] = (c.findtext("value") or "")
    b = pcbnew.LoadBoard(pcb)
    n_set = 0
    missing = []
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        d = data.get(ref)
        if d is None:
            if not ref.startswith("H"):
                missing.append(ref)
            continue
        if val.get(ref) and fp.GetValue() != val[ref]:
            fp.SetValue(val[ref])
            n_set += 1
        for k, v in d.items():
            new = not fp.HasField(k)
            if new or fp.GetFieldText(k) != v:
                fp.SetField(k, v)  # tworzy pole uzytkownika, gdy go nie ma
                n_set += 1
            if new:
                fld = fp.GetField(k)
                fld.SetLayer(pcbnew.F_Fab)
                fld.SetVisible(False)
                fld.SetPosition(fp.GetPosition())
    b.Save(pcb)
    print("ustawione pola:", n_set, "| footprinty bez symbolu (poza H*):", missing)


if __name__ == "__main__":
    main()
