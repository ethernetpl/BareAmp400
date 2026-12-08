"""Generator PCB HF_PA_2xHT20340S (etap place): netlista + placement.py -> .kicad_pcb.

Uruchom z folderu glownego HF_PA pythonem KiCada 10:
  "C:/Program Files/KiCad/10.0/bin/python.exe" hfpa_pcb/build.py HF_PA_2xHT20340S
Kroki: kicad-cli eksportuje netliste, footprinty z biblioteki KiCada / HF_PA.pretty, pozycje z
placement.py, obrys Edge.Cuts z oknami nad rozpraszaczem, sieci przypisane do padow. Klasy sieci
(RF_HiPwr, Power_50V) pochodza z .kicad_pro (wzorce nazw), wiec plik PCB ich nie powtarza.
Wynik: raport kolizji courtyardow i elementow poza obrysem; konczy sie "ERRORS: <n>".
"""
import os
import subprocess
import sys
import tempfile

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import placement as PL  # noqa: E402
import routing  # noqa: E402
from libs import load_footprint  # noqa: E402
from netlist import read_netlist  # noqa: E402

KICAD_CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
mm = pcbnew.FromMM


def P(x, y):
    return pcbnew.VECTOR2I(mm(PL.ORIGIN[0] + x), mm(PL.ORIGIN[1] + y))


def add_line(board, a, b, layer, width=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(*a))
    s.SetEnd(P(*b))
    s.SetLayer(layer)
    s.SetWidth(mm(width))
    board.Add(s)


def add_rect(board, x0, y0, x1, y1, layer, width=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_RECT)
    s.SetStart(P(x0, y0))
    s.SetEnd(P(x1, y1))
    s.SetLayer(layer)
    s.SetWidth(mm(width))
    board.Add(s)


def add_arc(board, center, start, angle_deg, layer, width=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetCenter(P(*center))
    s.SetStart(P(*start))
    s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(angle_deg, pcbnew.DEGREES_T), True)
    s.SetLayer(layer)
    s.SetWidth(mm(width))
    board.Add(s)


def add_text(board, text, x, y, layer, size=1.5):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text)
    t.SetPosition(P(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(size * 0.15))
    board.Add(t)


def outline(board):
    W, H, r = PL.BOARD_W, PL.BOARD_H, PL.CORNER_R
    e = pcbnew.Edge_Cuts
    add_line(board, (r, 0), (W - r, 0), e)
    add_line(board, (W, r), (W, H - r), e)
    add_line(board, (W - r, H), (r, H), e)
    add_line(board, (0, H - r), (0, r), e)
    add_arc(board, (r, r), (0, r), 90, e)
    add_arc(board, (W - r, r), (W - r, 0), 90, e)
    add_arc(board, (W - r, H - r), (W, H - r), 90, e)
    add_arc(board, (r, H - r), (r, H), 90, e)
    for (x0, y0, x1, y1) in PL.WINDOWS:
        add_rect(board, x0, y0, x1, y1, e)
    x0, y0, x1, y1 = PL.SPREADER
    add_rect(board, x0, y0, x1, y1, pcbnew.Dwgs_User, 0.2)
    add_text(board, "rev L: PLYTA Cu 3 mm pod CALA plytka (B.Cu = GND, maska B otwarta)",
             x0 + 22.0, y1 - 1.5, pcbnew.Dwgs_User, 1.0)


def export_netlist(proj_dir, name):
    sch = os.path.join(proj_dir, name + ".kicad_sch")
    out = os.path.join(tempfile.gettempdir(), "hfpa_pcb_netlist.net")
    subprocess.run([KICAD_CLI, "sch", "export", "netlist", "--output", out, sch],
                   check=True, capture_output=True)
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    place_only = "--place-only" in sys.argv
    proj_dir = os.path.abspath(args[0] if args else "HF_PA_2xHT20340S")
    name = os.path.basename(proj_dir)
    pcb_path = os.path.join(proj_dir, name + ".kicad_pcb")
    comps, nets = read_netlist(export_netlist(proj_dir, name))
    errors = []

    board = pcbnew.NewBoard(pcb_path)  # laduje ustawienia z .kicad_pro (klasy sieci)
    board.SetCopperLayerCount(2)
    ds = board.GetDesignSettings()
    ds.SetBoardThickness(mm(1.6))
    # Reguly producenta (BRIEF: PCBWay, 2 warstwy, 2 oz; minima przyjete zachowawczo, do potwierdzenia):
    ds.m_TrackMinWidth = mm(0.2)
    ds.m_MinClearance = mm(0.2)
    ds.m_ViasMinSize = mm(0.6)
    ds.m_MinThroughDrill = mm(0.3)
    ds.m_ViasMinAnnularWidth = mm(0.15)
    ds.m_CopperEdgeClearance = mm(0.5)
    ds.m_HoleToHoleMin = mm(0.5)
    ds.m_MinResolvedSpokes = 1   # pady THT GND maja pelne polaczenie z plaszczyzna B.Cu; na F.Cu wystarczy 1 mostek

    netinfo = {}
    for nname in sorted(nets):
        ni = pcbnew.NETINFO_ITEM(board, nname)
        board.Add(ni)
        netinfo[nname] = ni
    pin_net = {(r, p): n for n, nodes in nets.items() for (r, p) in nodes}

    missing = sorted(set(comps) - set(PL.P))
    extra = sorted(set(PL.P) - set(comps))
    if missing:
        errors.append(f"brak pozycji w placement.py: {missing}")
    if extra:
        errors.append(f"w placement.py, a nie ma w schemacie: {extra}")

    for ref in sorted(comps):
        if ref not in PL.P:
            continue
        c = comps[ref]
        x, y, rot, side = PL.P[ref]
        fp = load_footprint(c["footprint"])
        fp.SetReference(ref)
        fp.SetValue(c["value"])
        fp.SetPath(pcbnew.KIID_PATH("/" + c["uuid"]))
        fp.SetSheetname("/")
        fp.SetSheetfile(name + ".kicad_sch")
        fp.SetExcludedFromBOM("exclude_from_bom" in c["props"])
        if c["datasheet"]:
            fp.GetField(pcbnew.FIELD_T_DATASHEET).SetText(c["datasheet"])
        if c["description"]:
            fp.GetField(pcbnew.FIELD_T_DESCRIPTION).SetText(c["description"])
        for k, v in c["props"].items():
            if k.startswith("ki_") or k in ("Sheetname", "Sheetfile"):
                continue
            f = pcbnew.PCB_FIELD(fp, pcbnew.FIELD_T_USER, k)
            f.SetText(v)
            f.SetVisible(False)
            f.SetLayer(pcbnew.F_Fab)
            fp.Add(f)
        if ref in PL.HIDE_REF:
            fp.Reference().SetLayer(pcbnew.F_Fab)
        board.Add(fp)
        if side == "B":
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
        fp.SetOrientationDegrees(rot)
        fp.SetPosition(P(x, y))
        for pad in fp.Pads():
            num = pad.GetNumber()
            if not num:
                continue  # otwor mocujacy footprintu (TO-247/TO-220), bez sieci
            n = pin_net.get((ref, num))
            if n is None:
                errors.append(f"{ref}.{num}: pad bez sieci w netliscie")
                continue
            pad.SetNet(netinfo[n])

    gnd = netinfo.get("GND")
    for href, (x, y) in PL.HOLES.items():
        fp = load_footprint(PL.HOLE_FP)
        fp.SetReference(href)
        fp.SetValue("M3")
        fp.SetBoardOnly(True)
        fp.SetExcludedFromBOM(True)
        fp.SetExcludedFromPosFiles(True)
        board.Add(fp)
        fp.SetPosition(P(x, y))
        for pad in fp.Pads():
            pad.SetNet(gnd)

    outline(board)
    for text, x, y in PL.BANK_LABELS:
        add_text(board, text, x, y, pcbnew.F_SilkS, 1.0)

    # --- kontrole: kolizje courtyardow i polozenie wzgledem obrysu ---
    fps = list(board.GetFootprints())
    W, H = PL.BOARD_W, PL.BOARD_H
    polys = {}
    for fp in fps:
        cy = fp.GetCourtyard(pcbnew.F_CrtYd)
        polys[fp.GetReference()] = cy
    refs = sorted(polys)
    for i, a in enumerate(refs):
        for b in refs[i + 1:]:
            pa, pb = polys[a], polys[b]
            if pa.OutlineCount() == 0 or pb.OutlineCount() == 0:
                continue
            inter = pa.CloneDropTriangulation()
            inter.BooleanIntersection(pb)
            if inter.OutlineCount() and inter.Area() > 0:
                errors.append(f"kolizja courtyardow {a} / {b} ({inter.Area() / 1e12:.2f} mm2)")
    for fp in fps:
        ref = fp.GetReference()
        for pad in fp.Pads():
            bb = pad.GetBoundingBox()
            x0 = pcbnew.ToMM(bb.GetLeft()) - PL.ORIGIN[0]
            x1 = pcbnew.ToMM(bb.GetRight()) - PL.ORIGIN[0]
            y0 = pcbnew.ToMM(bb.GetTop()) - PL.ORIGIN[1]
            y1 = pcbnew.ToMM(bb.GetBottom()) - PL.ORIGIN[1]
            if x0 < 0.5 or y0 < 0.5 or x1 > W - 0.5 or y1 > H - 0.5:
                errors.append(f"{ref}.{pad.GetNumber()}: pad za blisko krawedzi lub poza plytka")
            for (wx0, wy0, wx1, wy1) in PL.WINDOWS:
                if x1 > wx0 - 0.5 and x0 < wx1 + 0.5 and y1 > wy0 - 0.5 and y0 < wy1 + 0.5:
                    if pad.GetNumber():
                        errors.append(f"{ref}.{pad.GetNumber()}: pad w oknie rozpraszacza")

    # --- raport symetrii polowek A/B ---
    pads = {(f.GetReference(), p.GetNumber()): p.GetPosition() for f in fps for p in f.Pads()}

    def dist(r1, p1, r2, p2):
        a, b = pads[(r1, p1)], pads[(r2, p2)]
        return pcbnew.ToMM(int(((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5))
    print("symetria (odleglosc pin-pin, mm):  A  |  B  | roznica")
    for a, b in PL.SYM_PAIRS:
        da, db = dist(*a), dist(*b)
        print(f"  {a[0]}.{a[1]}-{a[2]}.{a[3]:<4} {da:6.1f} | {db:6.1f} | {da - db:+5.1f}"
              f"   ({b[0]}.{b[1]}-{b[2]}.{b[3]})")

    # sciezki drenow przez punkty rozdzialu (dlugosc Manhattan, jak przyszla sciezka)
    def man(p0, p1):
        return abs(p0[0] - p1[0]) + abs(p0[1] - p1[1])

    def loc(r, n):
        v = pads[(r, n)]
        return (pcbnew.ToMM(v.x) - PL.ORIGIN[0], pcbnew.ToMM(v.y) - PL.ORIGIN[1])
    fa, fb = PL.FEED_A, PL.FEED_B
    rows = [("Q.D -> punkt rozdzialu", man(loc("Q1", "3"), fa), man(loc("Q2", "3"), fb)),
            ("rozdzial -> T2 (A: T2.1, B: T2.3)", man(fa, loc("T2", "1")), man(fb, loc("T2", "3"))),
            ("rozdzial -> T3 (A: T3.1, B: T3.3)", man(fa, loc("T3", "1")), man(fb, loc("T3", "3")))]
    print("dreny przez punkty rozdzialu (Manhattan, mm):  A  |  B")
    for name, da, db in rows:
        print(f"  {name:<36} {da:6.1f} | {db:6.1f} | {da - db:+5.1f}")
        if abs(da - db) > 0.05:
            errors.append(f"asymetria drenow: {name}")

    if not place_only:
        errors += routing.route(board, P)
    board.Save(pcb_path)
    if not place_only:
        routing.fill_zones(pcb_path)
    n_fp = len([f for f in fps if not f.IsBoardOnly()])
    print(f"zapisano {pcb_path}")
    print(f"elementy ze schematu: {n_fp}/{len(comps)}, sieci: {len(nets)}, otwory: {len(PL.HOLES)}")
    for e in errors:
        print("ERR:", e)
    print(f"ERRORS: {len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
