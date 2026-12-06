"""Rozmieszczenie elementow HF_PA_2xHT20340S (etap place). JEDYNE zrodlo pozycji.

Uklad wspolrzednych lokalny plytki: (0,0) = lewy gorny rog, x w prawo, y w dol, mm.
Obrot w stopniach jak w KiCadzie (dodatni = przeciwnie do wskazowek zegara na ekranie).
Strona: "F" (wszystko na wierzchu; B.Cu = masa dociskana do rozpraszacza).

Decyzje uzytkownika (2026-12-06): plytka 200x120 mm, 2 warstwy, 70 um; Q1/Q2 i R1-R3 w oknach
wycietych w PCB, taby na miedzianym rozpraszaczu pod plytka; J1 lewa krawedz, J2 prawa strona,
J3 i zasilanie na krawedziach; 4x M3 w narozach + otwory rozpraszacza; THT na wierzchu.

Przeplyw sygnalu od lewej do prawej:
J1 -> R1..R3 (okno) -> T1 -> siec bramek -> Q1/Q2 (okna) -> T2/T3 -> banki C17..C40 -> T4 -> J2.
Q1 i Q2 maja ten sam footprint bez wersji lustrzanej, wiec polowka B jest PRZESUNIECIEM polowki A
o DY = 40 mm w dol (wariant 2 z README). Wtedy sciezki bramek i drenow nie krzyzuja sie, a T1 i T2/T3
leza na osiach: T2/T3 na y = 58 (srodek rzedow nozek 38 i 78), T1 na y = 68 (srodek sieci
bramek G_A ok. 48 i G_B ok. 88), wiec odleglosci G_A/G_B i D_A/D_B sa rowne.
"""

BOARD_W = 200.0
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
    "J1": (12.7, Y1, 90, "F"),          # BNC, front w lewo; kolnierz na krawedzi x = 0
    "R1": (31.0, Y1, 0, "F"),           # tlumik Pi, taby w gore (okno R)
    "R2": (43.0, Y1, 0, "F"),
    "R3": (55.0, Y1, 0, "F"),
    "T1": (45.0, AXIS + 10.0, 0, "F"),  # 1=wej (lewy gorny), 2=GND, 3=SEC_A, 4=SEC_B
    "R4": (58.0, AXIS + 10.0, 270, "F"), # SEC_A (gora) - SEC_B (dol)
    "R5": (63.0, AXIS + 10.0, 270, "F"),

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
    # lancuch tlumiacy G_A - C3 - R6 - R7 - C4 - G_B (pionowo, na lewo od okna Q2)
    "C3": (72.0, 50.0, 270, "F"),
    "R6": (72.0, 57.5, 270, "F"),
    "R7": (72.0, 66.5, 270, "F"),
    "C4": (72.0, 73.5, 270, "F"),

    # --- tranzystory (okna nad rozpraszaczem) ---
    "Q1": (QX, Y1, 0, "F"),
    "Q2": (QX, Y2, 0, "F"),

    # --- kondensatory drenowe: 4 x 100 pF na strone, tuz pod rzedem nozek ---
    "C5": (89.0, Y1 + 8.0, 270, "F"),
    "C6": (93.0, Y1 + 8.0, 270, "F"),
    "C7": (97.0, Y1 + 8.0, 270, "F"),
    "C8": (101.0, Y1 + 8.0, 270, "F"),
    "C9": (89.0, Y2 + 8.0, 90, "F"),    # C9..C12: pin 2 = D_B (u gory), pin 1 = GND
    "C10": (93.0, Y2 + 8.0, 90, "F"),
    "C11": (97.0, Y2 + 8.0, 90, "F"),
    "C12": (101.0, Y2 + 8.0, 90, "F"),

    # --- dlawiki: osie prostopadle do T2/T3/T4 ---
    "L1": (110.0, 20.0, 90, "F"),       # 1=D_A (dol, y=30), 2=+50V (gora)
    "L2": (110.0, 104.0, 270, "F"),     # 1=D_B (gora, y=94), 2=+50V (dol)
    "C13": (121.5, 7.5, 0, "F"),
    "C14": (121.5, 12.5, 0, "F"),
    "C15": (121.5, 116.5, 180, "F"),
    "C16": (121.5, 111.5, 180, "F"),

    # --- Guanella 1:4: T2 nad T3, wejscia z lewej, wyjscia z prawej ---
    "T2": (116.0, AXIS - 8.0, 0, "F"),
    "T3": (116.0, AXIS + 8.0, 0, "F"),

    # --- balun i wyjscie ---
    "T4": (166.0, AXIS, 0, "F"),
    "J2": (186.0, AXIS - 2.5, 0, "F"),

    # --- zasilanie +50 V (prawy gorny rog) ---
    "J4": (188.0, 12.0, 0, "F"),
    "J5": (188.0, 30.0, 0, "F"),
    "C48": (176.0, 12.0, 180, "F"),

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
BANK_X = 134.0
_bank(17, BANK_X, AXIS - 18.0)
_bank(23, BANK_X, AXIS - 13.0)
_bank(35, BANK_X, AXIS + 13.0)
_bank(29, BANK_X, AXIS + 18.0)

# Oznaczenia przeniesione z sitodruku na F.Fab (gesty bank, opis bloku na sitodruku).
HIDE_REF = {f"C{i}" for i in range(17, 41)}
BANK_LABELS = [("C17-C22 / C23-C28", BANK_X + 9.0, AXIS - 22.5),
               ("C35-C40 / C29-C34", BANK_X + 9.0, AXIS + 22.5)]

# --- obrys: okna w PCB nad rozpraszaczem (x0, y0, x1, y1) ---
# Q: korpus TO-247 w footprincie x -2.55..13.45, y -26.08..-5.03 (+0,5 mm luzu).
# R: korpus TO-220 x -2.51..7.59, y -19.51..-3.76 (+0,5 mm luzu), jedno okno na R1-R3.
WINDOWS = [
    (QX - 3.05, Y1 - 26.6, QX + 13.95, Y1 - 4.5),
    (QX - 3.05, Y2 - 26.6, QX + 13.95, Y2 - 4.5),
    (31.0 - 3.01, Y1 - 20.0, 55.0 + 8.09, Y1 - 3.3),
]

# Rozpraszacz miedziany pod plytka (tylko rysunek na Dwgs.User; B.Cu = masa dociskana).
SPREADER = (24.0, 6.0, 102.0, 77.0)

# Otwory montazowe (footprint tylko na plytce, pad = GND): naroza + sruby rozpraszacza.
HOLES = {
    "H1": (4.0, 4.0), "H2": (196.0, 4.0), "H3": (4.0, 116.0), "H4": (196.0, 116.0),
    "H5": (28.0, 12.0), "H6": (68.0, 12.0), "H7": (98.0, 12.0),
    "H8": (70.0, 32.0), "H9": (28.0, 72.0), "H10": (98.0, 74.0),
}
HOLE_FP = "MountingHole:MountingHole_3.2mm_M3_Pad_Via"

# Pary polaczen do raportu symetrii (polowka A, polowka B): odleglosc pin-pin w linii prostej.
SYM_PAIRS = [
    (("T1", "3", "C1", "1"), ("T1", "4", "C2", "1")),
    (("C1", "2", "R10", "1"), ("C2", "2", "R12", "1")),
    (("R10", "2", "Q1", "1"), ("R12", "2", "Q2", "1")),
    (("R11", "2", "Q1", "1"), ("R13", "2", "Q2", "1")),
    (("R8", "1", "C1", "2"), ("R9", "2", "C2", "2")),
    (("Q1", "3", "C5", "1"), ("Q2", "3", "C9", "2")),
    (("Q1", "3", "C8", "1"), ("Q2", "3", "C12", "2")),
    (("Q1", "3", "T2", "1"), ("Q2", "3", "T3", "3")),
    (("Q1", "3", "T3", "1"), ("Q2", "3", "T2", "3")),
    (("Q1", "3", "L1", "1"), ("Q2", "3", "L2", "1")),
    (("T2", "2", "C17", "1"), ("T3", "4", "C29", "2")),
    (("C22", "2", "T4", "1"), ("C34", "1", "T4", "3")),
]
