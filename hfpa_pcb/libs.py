"""Ladowanie footprintow: biblioteka KiCada 10 albo HF_PA.pretty projektu."""
import os

import pcbnew

KICAD_FP = r"C:\Program Files\KiCad\10.0\share\kicad\footprints"
PROJECT_FP = os.path.join(os.path.dirname(__file__), "..", "HF_PA_2xHT20340S", "HF_PA.pretty")


def lib_path(lib):
    if lib == "HF_PA":
        return os.path.abspath(PROJECT_FP)
    return os.path.join(KICAD_FP, lib + ".pretty")


def load_footprint(fpid):
    lib, name = fpid.split(":", 1)
    fp = pcbnew.FootprintLoad(lib_path(lib), name)
    if fp is None:
        raise SystemExit(f"Brak footprintu {fpid} w {lib_path(lib)}")
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp
