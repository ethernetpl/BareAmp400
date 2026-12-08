"""Rozmieszczenie elementow HF_PA_2xHT20340S (etap place). JEDYNE zrodlo pozycji.

Uklad wspolrzednych lokalny plytki: (0,0) = lewy gorny rog, x w prawo, y w dol, mm.
Obrot w stopniach jak w KiCadzie (dodatni = przeciwnie do wskazowek zegara na ekranie).
Strona: "F" (wszystko na wierzchu; B.Cu = masa dociskana do rozpraszacza).

Decyzje uzytkownika (2026-12-06): plytka 200x120 mm (rev K, 2026-12-08: 252x120 mm, rdzenie wg Forte 600), 2 warstwy, 70 um; Q1/Q2 i R1-R3 w oknach
wycietych w PCB, taby na miedzianym rozpraszaczu pod plytka; J1 lewa krawedz, J2 prawa strona,
J3 i zasilanie na krawedziach; 4x M3 w narozach + otwory rozpraszacza.
rev L (2026-12-08): plyta Cu 3 mm pod CALA plytka + radiator -> wszystko SMD, na B.Cu tylko GND, maska B otwarta wszedzie.

Przeplyw sygnalu od lewej do prawej:
J1 -> R1..R3 (okno) -> T1 -> siec bramek -> Q1/Q2 (okna) -> T2/T3 -> banki C17..C40 -> T4 -> J2.
rev K: T2/T3 na y = 38 / 78 (lustro wzgledem 58, nie 48 / 68 jak nizej w opisie wariantu z rev H).
Q1 i Q2 maja ten sam footprint bez wersji lustrzanej, wiec polowka B jest PRZESUNIECIEM polowki A
o DY = 40 mm w dol (wariant 2 z README). Wtedy sciezki bramek i drenow nie krzyzuja sie, a T1 i T2/T3
leza na osiach: T2/T3 na y = 58 (srodek rzedow nozek 38 i 78), T1 na y = 68 (srodek sieci
bramek G_A ok. 48 i G_B ok. 88), wiec odleglosci G_A/G_B i D_A/D_B sa rowne.
"""

BOARD_W = 252.0            # rev K: 200 -> 252 mm (rdzenie i rezerwacje wg Forte 600)
BOARD_H = 120.0
ORIGIN = (50.0, 40.0)      # polozenie lewego gornego rogu plytki na arkuszu KiCada
CORNER_R = 3.0             # promien zaokraglenia naroznikow obrysu

QX = 80.0                  # x pinu 1 (G) Q1 i Q2
Y1 = 38.0                  # rzad nozek Q1
DY = 40.0                  # przesuniecie polowki B
Y2 = Y1 + DY               # rzad nozek Q2
AXIS = (Y1 + Y2) / 2       # os T1 / T2 / T3

# ref: (x, y, obrot, strona)
P = {
    # --- wejscie ---
    "J1": (6.0, Y1, 0, "F"),            # rev J2: pola pod przewod do gniazda UHF w obudowie (zyla x = 6, ekran y +-6)
    "R1": (31.0, Y1, 0, "F"),           # tlumik Pi, taby w gore (okno R)
    "R2": (43.0, Y1, 0, "F"),
    "R3": (55.0, Y1, 0, "F"),
    "T1": (45.0, AXIS + 10.0, 0, "F"),  # 1=wej (lewy gorny), 2=GND, 3=SEC_A, 4=SEC_B; rev K: pady x -+10
    "R4": (60.0, AXIS + 10.0, 270, "F"), # SEC_A (gora) - SEC_B (dol); rev K: +2 mm (T1 26 x 15 mm)
    "R5": (65.0, AXIS + 10.0, 270, "F"),

    # --- siec bramek A (przy Q1) i B (przesuniecie o DY) ---
    "C1": (64.0, Y1 + 10.0, 0, "F"),
    "C2": (64.0, Y2 + 10.0, 0, "F"),
    "R8": (67.0, Y1 + 6.0, 180, "F"),   # 1=G_A (prawy), 2=BIAS_A
    "R9": (67.0, Y2 + 6.0, 0, "F"),     # 1=BIAS_B (lewy), 2=G_B
    "C46": (61.0, Y1 + 6.0, 180, "F"),
    "C47": (61.0, Y2 + 6.0, 180, "F"),
    "R10": (QX - 2.5, Y1 + 7.5, 90, "F"),
    "R11": (QX + 2.5, Y1 + 7.5, 90, "F"),
    "R12": (QX - 2.5, Y2 + 7.5, 90, "F"),
    "R13": (QX + 2.5, Y2 + 7.5, 90, "F"),
    # lancuch tlumiacy G_A - C3 - R6 - R7 - C4 - G_B (pionowo, na lewo od okna Q2), srodek y = 67
    # (polowa miedzy siecia G_A ok. 47 i G_B ok. 87): C3.1-R10.1 i C4.2-R12.1 maja te sama dlugosc (R3-008)
    "C3": (72.0, 55.0, 270, "F"),
    "R6": (72.0, 62.5, 270, "F"),
    "R7": (72.0, 71.5, 270, "F"),
    "C4": (72.0, 78.5, 270, "F"),

    # --- tranzystory (okna nad rozpraszaczem) ---
    "Q1": (QX, Y1, 0, "F"),
    "Q2": (QX, Y2, 0, "F"),

    # --- kondensatory drenowe (rev J): 1 x 390 pF C0G 1210 na strone, pod nozka drenu (Q.3, x = QX + 10,9) ---
    "C49": (91.0, Y1 + 8.0, 270, "F"),   # pin 1 = D_A (u gory), pin 2 = GND
    "C50": (91.0, Y2 + 8.0, 90, "F"),    # pin 2 = D_B (u gory), pin 1 = GND

    # --- rev K: sekcja wyjsciowa od nowa (rdzenie Fair-Rite 2643102002, rezerwacje jak Forte 600) ---
    # Dlawiki poziomo przy gornej / dolnej krawedzi (lustro wzgledem y = 58), pin 1 (dren) z lewej:
    # L1.1 = (108, 9) -> sciezka w dol do D_A; L2.1 = (108, 107) -> w gore do D_B.
    "L1": (118.0, 9.0, 0, "F"),          # courtyard 102..134 x 0,5..17,5 (H7 x <= 101,5; T2 od y = 18)
    "L2": (118.0, 107.0, 0, "F"),        # courtyard y 98,5..115,5 (T3 do y = 98)
    "C13": (137.0, 15.5, 0, "F"),        # 1 = +50V (lewy), 2 = GND
    "C14": (143.0, 15.5, 0, "F"),
    "C15": (137.0, 100.5, 180, "F"),     # 2 = +50V (lewy), 1 = GND (lustro C13/C14)
    "C16": (143.0, 100.5, 180, "F"),

    # --- Guanella 1:4: T2 nad T3 (Coax_Core_2643102002, courtyard 55 x 40), wejscia z lewej (x = 113),
    # wyjscia z prawej (x = 157); T2/T3 lustrzane wzgledem y = 58 (pady 1/3 na y -+3,5 od srodka) ---
    "T2": (135.0, AXIS - 20.0, 0, "F"),  # 38: courtyard 107,5..162,5 x 18..58
    "T3": (135.0, AXIS + 20.0, 0, "F"),  # 78: courtyard y 58..98

    # --- balun i wyjscie ---
    # T4: Coax_Balun_2x2643102002 (55 x 55), obrot 90: wejscia 1 (OUT_A) i 3 (OUT_B) po lewej, x = 195,
    # y = 53 / 63 (symetrycznie wzgledem 58); wyjscia 2 (RF_OUT) i 4 (GND) po prawej, x = 233.
    # Rdzenie (ok. 52 x 29 mm) w dolnej czesci courtyardu: y 68..97.
    "T4": (214.0, AXIS + 18.0, 90, "F"),
    "J2": (247.0, AXIS - 5.0, 0, "F"),   # J2.1 (zyla) na y = 53, naprzeciw T4.2

    # --- zasilanie +50 V (prawy gorny rog) ---
    "J4": (236.0, 9.0, 0, "F"),
    "J5": (236.0, 26.0, 0, "F"),
    "C48": (213.95, 24.0, 0, "F"),       # rev L: SMD K16, pin 1 (+) x = 207 na pionowej szynie +50V, pin 2 (GND) x = 220,9

    # --- bias i PTT (lewy dolny rog, poza rozpraszaczem) ---
    "J3": (16.0, 113.0, 0, "F"),
    "D3": (16.0, 103.0, 270, "F"),
    "C41": (26.0, 103.0, 0, "F"),
    "U1": (36.0, 113.0, 0, "F"),
    "D1": (38.5, 102.0, 270, "F"),
    "C42": (42.5, 103.0, 90, "F"),
    "C43": (46.5, 103.0, 90, "F"),
    "C44": (50.5, 103.0, 90, "F"),
    "D2": (44.0, 95.0, 0, "F"),
    "R15": (52.0, 95.0, 180, "F"),
    "Q3": (60.0, 113.0, 0, "F"),
    "R14": (57.0, 103.0, 90, "F"),
    "C45": (61.0, 103.0, 90, "F"),
    "R16": (70.0, 103.0, 0, "F"),
    "R17": (84.0, 103.0, 0, "F"),
    "RV1": (78.0, 112.0, 0, "F"),
    "RV2": (92.0, 112.0, 0, "F"),
}


def _bank(first, x0, y, pitch=3.6, rot=270):
    """Rzad 6 kondensatorow pionowo (pin 1 u gory przy rot 270)."""
    for i in range(6):
        P[f"C{first + i}"] = (x0 + i * pitch, y, rot, "F")


# Banki blokady DC (12 x 10 nF na linie). Wspolna szyna OUT w srodku bloku, TLT na zewnatrz.
# OA: wiersz C17-C22 (1=TLT_OA u gory), wiersz C23-C28 (1=OUT_A u gory).
# OB: wiersz C35-C40 (1=TLT_OB u gory), wiersz C29-C34 (1=OUT_B u gory).
BANK_X = 166.0  # rev K: za T2/T3 (courtyard do x = 162,5), przed T4 (od x = 186,5)
BANK_Y = 30.0   # gorny wiersz banku A; TLT_OA (T2.2, y = 34,5) miedzy wierszami
_bank(17, BANK_X, BANK_Y)
_bank(23, BANK_X, BANK_Y + 5.0)
_bank(35, BANK_X, 2 * AXIS - BANK_Y - 5.0)
_bank(29, BANK_X, 2 * AXIS - BANK_Y)

# Oznaczenia przeniesione z sitodruku na F.Fab (gesty bank, opis bloku na sitodruku).
HIDE_REF = {f"C{i}" for i in range(17, 41)} | {f"H{i}" for i in range(1, 21)}
BANK_LABELS = [("C17-C22 / C23-C28", BANK_X + 9.0, BANK_Y - 4.5),
               ("C35-C40 / C29-C34", BANK_X + 9.0, 2 * AXIS - BANK_Y + 4.5)]

# --- obrys: okna w PCB nad rozpraszaczem (x0, y0, x1, y1) ---
# Q: korpus TO-247 (HF_PA:TO-247-3_Cutout, max wg karty) x -2.61..13.49, y -27.23..-5.03 (+0,5 mm luzu).
# R: korpus TO-220 x -2.51..7.59, y -19.51..-3.76 (+0,5 mm luzu), jedno okno na R1-R3.
WINDOWS = [
    (QX - 3.11, Y1 - 27.73, QX + 13.99, Y1 - 4.53),
    (QX - 3.11, Y2 - 27.73, QX + 13.99, Y2 - 4.53),
    (31.0 - 3.01, Y1 - 20.0, 55.0 + 8.09, Y1 - 3.3),
]

# Rozpraszacz miedziany pod plytka (tylko rysunek na Dwgs.User; B.Cu = masa dociskana).
SPREADER = (0.0, 0.0, BOARD_W, BOARD_H)  # rev L: plyta Cu 3 mm pod cala plytka (decyzja uzytkownika 2026-12-08)

# Otwory montazowe (footprint tylko na plytce, pad = GND): naroza + sruby rozpraszacza.
HOLES = {
    "H1": (4.0, 4.0), "H2": (BOARD_W - 4.0, 4.0), "H3": (4.0, 116.0), "H4": (BOARD_W - 4.0, 116.0),
    "H5": (28.0, 12.0), "H6": (68.0, 12.0), "H7": (98.0, 12.0),
    "H8": (70.0, 32.0), "H9": (28.0, 72.0), "H10": (65.0, 79.0),  # H10 poza korytarzem D_B (R3-005)
    # rev L: docisk plyty Cu takze w prawej czesci plytki (miedzy T2/T3 a T4, pod bankami, przy krawedziach)
    "H11": (175.0, AXIS), "H12": (200.0, 41.0), "H13": (225.0, 111.0), "H14": (150.0, 114.5),
}
HOLE_FP = "MountingHole:MountingHole_3.2mm_M3_Pad_Via"

# Pary polaczen do raportu symetrii (polowka A, polowka B): odleglosc pin-pin w linii prostej.
SYM_PAIRS = [
    (("T1", "3", "C1", "1"), ("T1", "4", "C2", "1")),
    (("C1", "2", "R10", "1"), ("C2", "2", "R12", "1")),
    (("R10", "2", "Q1", "1"), ("R12", "2", "Q2", "1")),
    (("R11", "2", "Q1", "1"), ("R13", "2", "Q2", "1")),
    (("R8", "1", "C1", "2"), ("R9", "2", "C2", "2")),
    (("Q1", "3", "C49", "1"), ("Q2", "3", "C50", "2")),
    (("Q1", "3", "T2", "1"), ("Q2", "3", "T3", "3")),
    (("Q1", "3", "T3", "1"), ("Q2", "3", "T2", "3")),
    (("Q1", "3", "L1", "1"), ("Q2", "3", "L2", "1")),
    (("L1", "2", "C13", "1"), ("L2", "2", "C15", "2")),
    (("L1", "2", "C14", "1"), ("L2", "2", "C16", "2")),
    (("T2", "1", "T3", "1"), ("T2", "3", "T3", "3")),
    (("T2", "2", "C17", "1"), ("T3", "4", "C29", "2")),
    (("C22", "2", "T4", "1"), ("C34", "1", "T4", "3")),
]

# UWAGA (runda 5): ponizsze punkty rozdzialu zostaly z etapu place tylko dla raportu w build.py. Byly geometrycznie
# niewykonalne (5 mm od siebie przy sciezkach 5 mm). Faktyczne polaczenia: routing.py, korytarze XL/XR (po 31,2 mm).
# Punkty rozdzialu drenow na dwie linie Guanella (dla routingu, bez przesuniecia fazy):
# D_A: Q1.D -> FEED_A -> T2.1 i T3.1 (galezie rowne, po 10 mm); D_B: Q2.D -> FEED_B -> T2.3 i T3.3.
# FEED_A/FEED_B leza symetrycznie wzgledem osi y = 58, wiec Q1.D-FEED_A = Q2.D-FEED_B.
# Jedno skrzyzowanie (galaz D_A do T3.1 z galezia D_B do T2.3) jest nieuniknione: mostek na B.Cu
# o tej samej dlugosci co galaz na F.Cu.
_t2 = P["T2"]
_t3 = P["T3"]
FEED_X = _t2[0] - 22.0 - 6.0   # rev K: pady wejsciowe Coax_Core_2643102002 na x -22, y -+3,5
FEED_A = (FEED_X, (_t2[1] - 3.5 + _t3[1] - 3.5) / 2)
FEED_B = (FEED_X, (_t2[1] + 3.5 + _t3[1] + 3.5) / 2)
