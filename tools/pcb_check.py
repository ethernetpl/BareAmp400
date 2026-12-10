"""Deterministyczny przeglad PCB wg review/ROUTING_RULES.md (bez modelu jezykowego).

Uruchom pythonem KiCada 10 z folderu glownego:
    "C:/Program Files/KiCad/10.0/bin/python.exe" tools/pcb_check.py HF_PA_2xHT20340S [raport.md]

Nic nie zmienia w plikach projektu. Wspolrzedne w raporcie: lokalne plytki (mm, (0,0) = lewy gorny rog),
jak w hfpa_pcb/placement.py. Kazdy punkt ma status OK / UWAGA / BLAD i liczby, z ktorych wynika.
"""
import math
import os
import sys
from collections import defaultdict

import pcbnew

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hfpa_pcb"))
import placement as PL  # noqa: E402

TOMM = pcbnew.ToMM
OX, OY = PL.ORIGIN

# --- dane z BRIEF.md / ROUTING_RULES.md
CU_UM = 70.0              # miedz zewnetrzna 2 oz
I_BRANCH = 10.0           # A DC na galaz drenu
DT_MAX = 10.0             # K, proponowany limit przyrostu temperatury
SYM_TOL = 0.05            # 5 % (ROUTING_RULES 2.2)
CLASS_W = {"RF_HiPwr": 5.0, "Power_50V": 6.0}
HV_NETS = ("/D_A", "/D_B", "+50V", "/TLT_OA", "/TLT_OB", "/TLT_MID", "/OUT_A", "/OUT_B", "/RF_OUT")
SMALL = ("/BIAS_A", "/BIAS_B", "/BIAS_RAIL", "/V_BIAS_IN", "/PTT", "+12V", "Net-(R16-~-Pad2)", "Net-(R17-~-Pad2)",
         "Net-(Q3-G)", "Net-(D2-A)", "Net-(D3-A)", "Net-(D1-A)")
GATE = ("/G_A", "/G_B", "Net-(Q1-G)", "Net-(Q2-G)", "/SEC_A", "/SEC_B")
DRAIN = ("/D_A", "/D_B", "/TLT_OA", "/TLT_OB", "/TLT_MID")
WOUND = ("L1", "L2", "T1", "T2", "T3", "T4")
PAIRS = [("/G_A", "/G_B"), ("Net-(Q1-G)", "Net-(Q2-G)"), ("/SEC_A", "/SEC_B"), ("/D_A", "/D_B"),
         ("/TLT_OA", "/TLT_OB"), ("/OUT_A", "/OUT_B"), ("/BIAS_A", "/BIAS_B")]

out = []
counts = defaultdict(int)


def rep(status, title, *lines):
    counts[status] += 1
    out.append(f"- **{status}** {title}")
    for ln in lines:
        out.append(f"  - {ln}")


def L(v):
    """VECTOR2I -> lokalne mm."""
    return (round(TOMM(v.x) - OX, 2), round(TOMM(v.y) - OY, 2))


def ipc_dt(i, w_mm, t_um=CU_UM, external=True):
    """IPC-2221: I = k * dT^0.44 * A^0.725, A w mil^2 -> dT."""
    k = 0.048 if external else 0.024
    area = (w_mm / 0.0254) * (t_um / 25.4)
    return (i / (k * area ** 0.725)) ** (1 / 0.44)


def seg_dist(p, a, b):
    ax, ay = a
    bx, by = b
    px, py = p
    dx, dy = bx - ax, by - ay
    ll = dx * dx + dy * dy
    t = 0 if ll == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / ll))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def seg_seg(a1, a2, b1, b2):
    return min(seg_dist(a1, b1, b2), seg_dist(a2, b1, b2), seg_dist(b1, a1, a2), seg_dist(b2, a1, a2))


def in_rect(p, r, m=0.0):
    return r[0] - m <= p[0] <= r[2] + m and r[1] - m <= p[1] <= r[3] + m


def main():
    proj = sys.argv[1] if len(sys.argv) > 1 else "HF_PA_2xHT20340S"
    pcb = os.path.join(proj, os.path.basename(proj) + ".kicad_pcb")
    b = pcbnew.LoadBoard(pcb)
    netclass = {}
    for name, ni in b.GetNetsByName().items():
        n = str(name)
        if n:
            netclass[n] = ni.GetNetClassName().split(",")[0]

    tracks, vias = [], []
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            vias.append((t.GetNetname(), L(t.GetPosition()), TOMM(t.GetWidth(pcbnew.F_Cu)), TOMM(t.GetDrillValue())))
        else:
            tracks.append((t.GetNetname(), t.GetLayerName(), TOMM(t.GetWidth()), L(t.GetStart()), L(t.GetEnd())))
    pads = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            pads.append((fp.GetReference(), p.GetNumber(), p.GetNetname(), L(p.GetPosition()),
                         p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH, p.GetLayerSet().Contains(pcbnew.B_Cu),
                         TOMM(p.GetSize(pcbnew.F_Cu).x), TOMM(p.GetSize(pcbnew.F_Cu).y)))
    padmap = {(r, n): (net, pos) for r, n, net, pos, *_ in pads}

    out.append(f"# Przeglad skryptem: {os.path.basename(pcb)}\n")
    out.append(f"Sciezki: {len(tracks)}, przelotki: {len(vias)}, pady: {len(pads)}, strefy: {len(list(b.Zones()))}. "
               f"Miedz {CU_UM:.0f} um, prad galezi {I_BRANCH:.0f} A, limit dT {DT_MAX:.0f} K (IPC-2221, zewn.).\n")

    # 1. klasy sieci
    out.append("## 1. Klasy sieci")
    exp = {n: "RF_HiPwr" for n in ("/D_A", "/D_B", "/TLT_OA", "/TLT_OB", "/TLT_MID", "/OUT_A", "/OUT_B", "/RF_OUT")}
    exp["+50V"] = "Power_50V"
    off = [n for n in exp if n not in netclass]  # rev P: siec bez miedzi na plytce (RF_OUT: kabel T4 -> J2 na panelu)
    bad = [f"{n}: {netclass.get(n)} (oczekiwano {c})" for n, c in exp.items() if n in netclass and netclass.get(n) != c]
    rep("BLAD" if bad else "OK", "sieci mocy/RF w swoich klasach", *(bad or [", ".join(f"{n}={netclass.get(n)}" for n in exp if n in netclass)]),
        *([f"poza płytką (bez miedzi): {', '.join(off)}"] if off else []))

    # 2. szerokosci vs klasa i prad
    out.append("\n## 2. Szerokosci sciezek")
    for cls, wmin in CLASS_W.items():
        nets = sorted({n for n, *_ in tracks if netclass.get(n) == cls})
        rows = []
        for n in nets:
            segs = [(w, a, c) for nn, _, w, a, c in tracks if nn == n]
            narrow = [(w, a, c, math.dist(a, c)) for w, a, c in segs if w < wmin - 1e-6]
            if narrow:
                tot = sum(x[3] for x in narrow)
                wmn = min(x[0] for x in narrow)
                rows.append(f"{n}: {len(narrow)} odc. wezszych niz {wmin} mm, razem {tot:.1f} mm, min {wmn:.2f} mm "
                            f"(np. {narrow[0][1]}->{narrow[0][2]})")
        rep("UWAGA" if rows else "OK", f"klasa {cls}: zwezenia ponizej {wmin} mm",
            *(rows or [f"sieci: {', '.join(nets)}"]))
    # prad: galezie zasilania i drenow
    rows, worst = [], 0.0
    # odejscia do kondensatorow odsprzegajacych C13-C16 nie niosa pradu DC galezi
    decoup = [pos for r, nn_, net, pos, *_ in pads if r in ("C13", "C14", "C15", "C16") and net == "+50V"]
    segs = [(w, a, c) for nn, _, w, a, c in tracks if nn == "+50V"
            and not any(math.dist(e, d) < 2.0 for e in (a, c) for d in decoup)]
    w = min(s[0] for s in segs)
    dt = ipc_dt(I_BRANCH, w)
    worst = max(worst, dt)
    rows.append(f"+50V (galezie L1/L2, bez odejsc do C13-C16): najwezszy odcinek {w:.2f} mm -> dT {dt:.1f} K "
                f"przy {I_BRANCH:.0f} A")
    for n in ("/D_A", "/D_B"):
        w = min(s[2] for s in tracks if s[0] == n)
        rows.append(f"{n}: DC 10 A plynie strefa L1/L2 -> Q.D (pole {CLASS_W['RF_HiPwr']} mm+); korytarze do T2/T3 "
                    f"(min {w:.2f} mm) niosa glownie RF (ok. 6,9 A RMS przy 600 W / 12,5 ohm): "
                    f"dT ekwiwalentne DC {ipc_dt(6.9, w):.1f} K, przy efekcie naskorkowym (30 MHz) wiecej")
    # szyna J4 (20 A) - najszerszy odcinek +50V
    w50 = max((w for n, _, w, *_ in tracks if n == "+50V"), default=0)
    rows.append(f"+50V wspolny odcinek J4 (20 A): {w50:.1f} mm -> dT {ipc_dt(20, w50):.1f} K")
    rep("UWAGA" if worst > DT_MAX else "OK", "obciazalnosc pradowa (IPC-2221)", *rows)

    # 3. B.Cu tylko masa; pady THT nie-GND pod rozpraszaczem
    out.append("\n## 3. Warstwa B.Cu i rozpraszacz")
    bct = [t for t in tracks if t[1] == "B.Cu" and t[0] != "GND"]
    rep("BLAD" if bct else "OK", "na B.Cu tylko GND (sciezki)", *([f"{t}" for t in bct[:10]] or ["brak sciezek innych sieci"]))
    # plyta Cu = cala plytka: zakres z rzeczywistego obrysu Edge.Cuts (generator zamkniety, plytka zmieniana recznie)
    _bb = b.GetBoardEdgesBoundingBox()
    sp = (round(TOMM(_bb.GetX()) - OX, 2), round(TOMM(_bb.GetY()) - OY, 2),
          round(TOMM(_bb.GetRight()) - OX, 2), round(TOMM(_bb.GetBottom()) - OY, 2))
    tht_bad = [f"{r}.{n} ({net}) @ {pos}" for r, n, net, pos, pth, onb, *_ in pads
               if pth and onb and net != "GND" and in_rect(pos, sp, 2.0)]
    rep("BLAD" if tht_bad else "OK", f"brak padow THT innych sieci nad rozpraszaczem {sp} (+2 mm)",
        *(tht_bad or ["brak"]))
    # strefa GND na B.Cu: pole wypelnienia vs plytka
    # pole z rzeczywistego obrysu Edge.Cuts (z wycieciami): plytka bywa recznie zmieniana po zamknieciu generatora
    _outl = pcbnew.SHAPE_POLY_SET()
    if b.GetBoardPolygonOutlines(_outl, True) and _outl.Area() > 0:
        board_area = _outl.Area() / 1e12
    else:
        board_area = PL.BOARD_W * PL.BOARD_H - sum((w[2] - w[0]) * (w[3] - w[1]) for w in PL.WINDOWS)
    for z in b.Zones():
        if z.GetNetname() == "GND" and z.GetLayerSet().Contains(pcbnew.B_Cu):
            fa = z.GetFilledArea() / 1e12
            polys = z.GetFilledPolysList(pcbnew.B_Cu)
            nisl = polys.OutlineCount()
            rep("OK" if fa / board_area > 0.9 and nisl <= 3 else "UWAGA", "ciaglosc masy B.Cu",
                f"wypelnienie {fa:.0f} mm2 z {board_area:.0f} mm2 plytki bez okien ({100 * fa / board_area:.1f} %), "
                f"wysp: {nisl}")
    # maska B pod rozpraszaczem
    rep("UWAGA", "maska lutownicza na B.Cu pod rozpraszaczem",
        "skrypt nie znalazl otwarcia maski B.Mask w obszarze rozpraszacza - kontakt termiczny/elektryczny "
        "plytka-rozpraszacz przez maske; zdecyduj (otwarcie maski = lepsza masa RF i odprowadzenie ciepla)")
    if any(True for d in b.GetDrawings() if d.GetLayer() == pcbnew.B_Mask):
        out.pop()
        out.pop()
        counts["UWAGA"] -= 1
        rep("OK", "maska B.Cu: jest otwarcie B.Mask")

    # 4. zrodla Q1/Q2 i masa kondensatorow drenowych
    out.append("\n## 4. Masa zrodel i kondensatorow drenowych")
    gv = [p for n, p, *_ in vias if n == "GND"]
    rows = []
    for ref in ("Q1", "Q2"):
        _, pos = padmap[(ref, "2")]
        n5 = sum(1 for v in gv if math.dist(v, pos) <= 5.0)
        nmin = min(math.dist(v, pos) for v in gv)
        rows.append(f"{ref}.2 (S) @ {pos}: przelotek GND w promieniu 5 mm: {n5}, najblizsza {nmin:.1f} mm")
    for ref, pin in (("C49", "2"), ("C50", "1")):
        _, pos = padmap[(ref, pin)]
        rows.append(f"{ref}.{pin} (GND) @ {pos}: najblizsza przelotka GND {min(math.dist(v, pos) for v in gv):.1f} mm, "
                    f"w promieniu 3 mm: {sum(1 for v in gv if math.dist(v, pos) <= 3)}")
    n_src = min(sum(1 for v in gv if math.dist(v, padmap[(r, "2")][1]) <= 5.0) for r in ("Q1", "Q2"))
    dense = n_src >= 4
    rep("OK" if dense else "UWAGA",
        "masa zrodel i C49/C50 (ROUTING_RULES 2.3: gesto zszyte; kryterium skryptu: >= 4 przelotki w 5 mm od Q.S)",
        *rows)
    # gestosc zszycia
    nn = []
    for i, v in enumerate(gv):
        d = min((math.dist(v, w) for j, w in enumerate(gv) if j != i), default=0)
        nn.append(d)
    nn.sort()
    rep("OK", "przelotki zszywajace GND",
        f"liczba {len(gv)}, odleglosc do najblizszej: mediana {nn[len(nn) // 2]:.1f} mm, max {nn[-1]:.1f} mm "
        f"(lambda/20 przy 30 MHz w FR-4 ok. 250 mm)")

    # 5. symetria dlugosci
    out.append("\n## 5. Symetria A/B (suma odcinkow sciezek; bez stref - pelna kontrola w sekcji 10)")
    rows, worst = [], 0.0
    lens = defaultdict(float)
    for n, _, w, a, c in tracks:
        lens[n] += math.dist(a, c)
    for a, bb in PAIRS:
        la, lb = lens[a], lens[bb]
        d = abs(la - lb) / max(la, lb, 1e-9)
        if a not in ("/BIAS_A",):
            worst = max(worst, d)
        rows.append(f"{a} {la:.1f} | {bb} {lb:.1f} mm  ({100 * d:.1f} %)" + ("  [DC, bez znaczenia]" if "BIAS" in a else ""))
    za = {z.GetNetname(): z.GetFilledArea() / 1e12 for z in b.Zones() if z.GetNetname() in ("/D_A", "/D_B")}
    rows.append(f"strefy drenow: D_A {za.get('/D_A', 0):.1f} mm2 | D_B {za.get('/D_B', 0):.1f} mm2")
    # suma odcinkow nie widzi stref ani ksztaltu (meander liczy sie w calosci): tylko informacyjnie,
    # miarodajna jest sekcja 10 (droga po miedzi, rezystancja w kwadratach, przewezenia)
    rep("OK", f"informacyjnie, roznica max {100 * worst:.1f} % (ocena symetrii: sekcja 10)", *rows)

    # 6. odstepy sieci mocy od sieci malej mocy (geometria sciezek; DRC pilnuje minimum klasy)
    out.append("\n## 6. Bias/PTT z dala od drenow i T2/T3")
    hv = [(n, a, c, w) for n, _, w, a, c in tracks if n in DRAIN]
    rows, near = [], []
    for n, _, w, a, c in tracks:
        if n not in SMALL:
            continue
        for hn, ha, hc, hw in hv:
            d = seg_seg(a, c, ha, hc) - w / 2 - hw / 2
            near.append((d, n, hn, a))
    near.sort()
    for d, n, hn, a in near[:3]:
        rows.append(f"{n} - {hn}: krawedz-krawedz {d:.1f} mm (przy {a})")
    t23 = [(r, pos) for r, nnn, net, pos, *_ in pads if r in ("T2", "T3")]
    dmin = min((seg_dist(pos, a, c), n, r) for n, _, w, a, c in tracks if n in SMALL for r, pos in t23)
    rows.append(f"najblizej padow T2/T3: {dmin[1]} {dmin[0]:.1f} mm od {dmin[2]}")
    rep("OK" if near and near[0][0] > 10 else "UWAGA", "najmniejsze odleglosci (sciezki)", *rows)
    # C46/C47 przy bramkach
    rows = []
    for c, r in (("C46", "R8"), ("C47", "R9")):
        rows.append(f"{c}.1 - {r}.2 (BIAS): {math.dist(padmap[(c, '1')][1], padmap[(r, '2' if r == 'R8' else '1')][1]):.1f} mm")
    rep("OK", "odsprzeganie biasu przy bramkach", *rows)

    # 7. rownoleglosc bramek i drenow
    out.append("\n## 7. Sprzezenie bramka-dren (rownolegle odcinki < 5 mm)")
    rows = []
    for n, _, w, a, c in tracks:
        if n not in GATE:
            continue
        for hn, ha, hc, hw in hv:
            va = (c[0] - a[0], c[1] - a[1])
            vb = (hc[0] - ha[0], hc[1] - ha[1])
            la_, lb_ = math.hypot(*va), math.hypot(*vb)
            if la_ < 1 or lb_ < 1:
                continue
            cos = abs(va[0] * vb[0] + va[1] * vb[1]) / (la_ * lb_)
            d = seg_seg(a, c, ha, hc)
            if cos > 0.95 and d < 5:
                rows.append(f"{n} {a}->{c} || {hn} {ha}->{hc}: {d:.1f} mm")
    rep("UWAGA" if rows else "OK", "rownolegle odcinki bramka/dren", *(rows or ["brak (os < 5 mm)"]))

    # 8. sciezki pod elementami nawijanymi
    out.append("\n## 8. Sciezki obcych sieci pod T1-T4, L1, L2")
    rows = []
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        if ref not in WOUND:
            continue
        own = {p.GetNetname() for p in fp.Pads()}
        bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox() if fp.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else fp.GetBoundingBox()
        r = (TOMM(bb.GetLeft()) - OX, TOMM(bb.GetTop()) - OY, TOMM(bb.GetRight()) - OX, TOMM(bb.GetBottom()) - OY)
        foreign = defaultdict(float)
        for n, lay, w, a, c in tracks:
            if n in own or lay != "F.Cu":
                continue
            steps = max(2, int(math.dist(a, c) / 0.5))
            inside = sum(1 for k in range(steps + 1)
                         if in_rect((a[0] + (c[0] - a[0]) * k / steps, a[1] + (c[1] - a[1]) * k / steps), r))
            if inside:
                foreign[n] += math.dist(a, c) * inside / (steps + 1)
        if foreign:
            rows.append(f"{ref} {tuple(round(x, 1) for x in r)}: " + ", ".join(f"{n} {v:.1f} mm" for n, v in foreign.items()))
    rep("UWAGA" if rows else "OK", "obce sciezki w obrysie courtyardu", *(rows or ["brak"]))

    # 9. U1 tab i polaczenia stref
    out.append("\n## 9. Inne")
    u1tab = padmap[('U1', '2')][0]
    rep("BLAD" if u1tab == "GND" else "OK", "U1 (L7805CD2T, D2PAK, rev L): pad tabu = pin 2 (GND regulatora podniesiony dioda), nie GND plytki",
        f"U1.2 net = {u1tab}")
    rows = []
    for z in b.Zones():
        rows.append(f"strefa {z.GetNetname()} ({'B' if z.GetLayerSet().Contains(pcbnew.B_Cu) else 'F'}.Cu): "
                    f"polaczenie padow = {['brak', 'thermal', 'pelne', 'THT thermal/SMD pelne'][z.GetPadConnection()]}")
    rep("OK", "polaczenia stref z padami", *rows)

    # 10. symetria na rzeczywistej miedzi (strefy + sciezki + pady): dlugosc drogi, przewezenia, pole
    out.append("\n## 10. Symetria A/B na rzeczywistej miedzi F.Cu (tools/pcb_sym.py)")
    out.append("Droga = najkrotsza po miedzi od padu zrodla do padu celu; przewezenie = najwezsza szyjka na "
               "najszerszej drodze; progi: rezystancja (dreny) UWAGA >5 %, BLAD >10 %; dlugosc UWAGA >2 % i >0,5 mm, BLAD >5 % i >1 mm; przewezenie "
               "UWAGA >10 % i >0,3 mm, BLAD >25 % i >0,5 mm; pole UWAGA >5 %. Sieci DC tylko informacyjnie.")
    import pcb_sym
    rows = pcb_sym.analyze(b, (OX, OY))
    order = {"OK": 0, "INFO": 0, "UWAGA": 1, "BLAD": 2}
    for pair in dict.fromkeys(r["pair"] for r in rows):
        rr = [r for r in rows if r["pair"] == pair]
        worst = max(rr, key=lambda r: order[r["status"]])["status"]
        bad = [r for r in rr if r["status"] in ("UWAGA", "BLAD")]
        area = rr[0]
        lines = [f"pole {area['a']:.1f} | {area['b']:.1f} mm2 ({100 * area['rel']:.1f} %), {area['note']}"]
        lines += pcb_sym.format_rows(bad)
        if not bad:
            lens = [r for r in rr if r.get("metric") == "dlugosc [mm]"]
            if lens:
                mx = max(lens, key=lambda r: r["rel"])
                lines.append(f"{len(lens)} drog, najwieksza roznica {100 * mx['rel']:.1f} % ({mx['item']})")
        rep("OK" if worst == "INFO" else worst, f"{pair} ({rr[0]['kind']})", *lines)

    out.append(f"\n**Podsumowanie:** OK {counts['OK']}, UWAGA {counts['UWAGA']}, BLAD {counts['BLAD']}")
    txt = "\n".join(x for x in out if x != "  - ")
    print(txt)
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w", encoding="utf8") as f:
            f.write(txt + "\n")


if __name__ == "__main__":
    main()
