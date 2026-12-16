#!/usr/bin/env python3
"""Generates the KiCad 10 project 'HF_PA_600W' (2x MRF300 push-pull HF PA)."""
import os, sys, json, csv
sys.path.insert(0, os.path.dirname(__file__))
from kicad import Sch, U, uid, SYMS, lib_symbol_text, pretty, SYMLIB_VERSION, GEN, q
import footprints

OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'HF_PA_2xHT20340S')
PRJ = 'HF_PA_2xHT20340S'
LIB = 'HF_PA'
os.makedirs(OUT, exist_ok=True)

s = Sch('Wzmacniacz KF 2x HT20340S', PRJ, 'A3')
s.title_block = dict(title='Wzmacniacz KF push-pull 2x HT20340S (wg szkicu, TLT 1:4)', date='2026-12-13', rev='T8',
                     company='', comments=['Wg szkicu odręcznego; dodane tylko rezystory bramkowe 2x4,7 ohm',
                                           'Q1, Q2: HT20340S, identyczne wyprowadzenia (brak wersji lustrzanej)'])

def u(x, y):
    return (x * U, y * U)

# footprints
FP_TO220 = 'HF_PA:TO-220-2_Cutout'  # rev H: montaz w oknie PCB, pady SMD na nozki
FP_2816 = 'Resistor_SMD:R_2816_7142Metric'
FP_2512 = 'Resistor_SMD:R_2512_6332Metric'
FP_R1206 = 'Resistor_SMD:R_1206_3216Metric'
FP_R0805 = 'Resistor_SMD:R_0805_2012Metric'
FP_C0805 = 'Capacitor_SMD:C_0805_2012Metric'
FP_C1206 = 'Capacitor_SMD:C_1206_3216Metric'
FP_C1210 = 'Capacitor_SMD:C_1210_3225Metric'
FP_CP10 = 'Capacitor_SMD:CP_Elec_10x10.5'
FP_TO247 = 'HF_PA:TO-247-3_Cutout'  # rev H: montaz w oknie PCB, pady SMD na nozki
FP_SOD123 = 'Diode_SMD:D_SOD-123F'  # rev K: karta Diotec 1N4148W = SOD-123F
FP_SMB = 'Diode_SMD:D_SMB'
FP_POT = 'Potentiometer_SMD:Potentiometer_Bourns_3269W_Vertical'  # rev L: spod PCB na plycie Cu -> wszystko SMD
FP_M5 = LIB + ':WE_REDCUBE_7466005R'  # rev L: zacisk SMD M5 (karta Wurth 7466005R); od rev Q nieuzywany (XT60PT-M)
FP_HDR2 = 'Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical'
FP_W4S = LIB + ':Wound_4Pad_Small'
FP_W4L = LIB + ':Wound_4Pad_Large'
FP_W2 = LIB + ':Wound_2Pad_Large'
FP_COAXL = LIB + ':Coax_Line_4Pad'
FP_COAX = LIB + ':Coax_Pigtail_Pads'
FP_SLEEVE = LIB + ':Coax_Sleeve_39x22'  # rev I (nieuzywany od rev K)
# rev K: rdzenie i rezerwacje miejsca wg Forte 600 (SP6GK); karty Fair-Rite w review/datasheets/
FP_BINO = LIB + ':Binocular_4Pad_26x15'
FP_CORE = LIB + ':Coax_Core_2643102002'  # rev K-L (nieuzywany od rev M)
# rev M: konce kabli T2/T3 w pasie miedzy rdzeniami, jak na szkicu i w Forte TLT_Trafo (pady D_A nad osia,
# D_B pod osia, kable krzyzuja sie w powietrzu); T3 = lustro T2, wiec osobny footprint (pady inaczej numerowane)
# rev N (szkic decyduje): kazda linia na parze tulei 2643102002 obok siebie (jak dwuotworowy), 3 zw.
FP_CORE_G = LIB + ':Coax_Core_2x2643102002_TLT_Gorny'
FP_CORE_D = LIB + ':Coax_Core_2x2643102002_TLT_Dolny'
FP_BALUN = LIB + ':Coax_Balun_2x2643102002_Osiowy'  # rev O: rdzenie na osi plytki, wg szkicu (bylo: Coax_Balun_2x2643102002)

# ======================================================================= RF INPUT + ATTENUATOR
YA, YB, YM = 30, 46, 38


def fpos(p, ref, val, hide_val=False):
    """ref/val: (ux, uy, display_angle, just) in layout units"""
    conv = lambda a: (90 if a == 0 else 0) if p.rot in (90, 270) else a
    p.ref_pos = (ref[0] * U, ref[1] * U, conv(ref[2]), ref[3])
    p.val_pos = (val[0] * U, val[1] * U, conv(val[2]), val[3]) if val else (p.X, p.Y, conv(0), None)
    p.hide_val = hide_val


def compact(p):
    fpos(p, (p.X / U + 1.25, p.Y / U, 90, None), None, hide_val=True)


def stub_label(pt, name, dx=0, dy=0, ang=0):
    e = (pt[0] + dx * U, pt[1] + dy * U)
    s.wire(pt, e)
    s.label(name, e, ang)


J1 = s.part('Conn_Coax_R', 'J1', 'RF IN ~20W', 5, 36, fp=FP_COAX,
            Spec='rev J2: pola pod przewód do gniazda UHF (SO-239) w obudowie; 1 = żyła, 2 = ekran (kabel PTFE RG316/RG142)')
fpos(J1, (5, 32.5, 0, None), (5, 33.6, 0, None))
s.gnd(J1.p('2'))
R1 = s.part('R', 'R?', '220', 10, 37.5, fp=FP_TO220, Spec='20 W, TO-220 grubowarstwowy bezindukcyjny, na radiator; P=4,5 W przy 20 W',
            MPN='np. Bourns PWR220T-20-2200F')
R2 = s.part('R', 'R?', '24', 13.5, 36, rot=90, fp=FP_TO220, Spec='20 W, TO-220 bezindukcyjny, na radiator; P=5,7 W przy 20 W',
            MPN='np. Bourns PWR220T-20-24R0F')
R3 = s.part('R', 'R?', '220', 17, 37.5, fp=FP_TO220, Spec='20 W, TO-220 bezindukcyjny, na radiator; P=1,8 W przy 20 W',
            MPN='np. Bourns PWR220T-20-2200F')
for p in (R1, R3):
    s.gnd(p.p('2'))
s.wire(J1.p('1'), R2.p('1'))
s.label('RF_IN', (8 * U, 36 * U))
T1 = s.part('Transformer_1P_1S', 'T?', 'TLT 4:1', 26, 38, fp=FP_BINO,
            Spec='TLT 4:1 (50 -> 12,5 ohm) na rdzeniu dwuotworowym Fair-Rite 2843000302 (BN43-302, mat. 43, 13,3 x 10,3 x 7,5 mm; rdzeń wejściowy Forte 600) (rev K)',
            MPN='nawijany')
fpos(T1, (26, 34.2, 0, None), (26, 42.3, 0, None))
s.wire(R2.p('2'), T1.p('1'))
s.gnd(T1.p('2'))
s.text('WEJŚCIE RF + TŁUMIK Pi -4 dB / 50 Ω', 3, 27, 1.5, True)
s.text('R1-R3: TO-220 na radiatorze\n(ok. 12 W strat przy 20 W)', 3, 42, 1.1)

# ======================================================================= GATE NETWORK
s.wire(T1.p('3'), (29 * U, YA * U))
s.wire(T1.p('4'), (29 * U, YB * U))
R4 = s.part('R', 'R?', '56', 31.5, 38, fp=FP_2512, Spec='2 W 2512 grubowarstwowy (rev T3: 56 ohm zamiast 60,4 ohm, decyzja użytkownika 2026-12-11; napięcie bramek -0,14 dB)')
R5 = s.part('R', 'R?', '56', 35, 38, fp=FP_2512, Spec='2 W 2512 grubowarstwowy (rev T3: 56 ohm zamiast 60,4 ohm, decyzja użytkownika 2026-12-11; napięcie bramek -0,14 dB)')
for p in (R4, R5):
    s.wire((p.p('1')[0], YA * U), p.p('1'))
    s.wire(p.p('2'), (p.p('2')[0], YB * U))
C2 = s.part('C', 'C?', '10n', 40.5, YA, rot=90, fp=FP_C1206, Spec='C0G 100 V (separacja DC bramek)')
C3 = s.part('C', 'C?', '10n', 40.5, YB, rot=90, fp=FP_C1206, Spec='C0G 100 V (separacja DC bramek)')
s.wire((29 * U, YA * U), C2.p('1'))
s.wire((29 * U, YB * U), C3.p('1'))
s.label('SEC_A', (29.5 * U, YA * U))
s.label('SEC_B', (29.5 * U, YB * U))
# RC chain gate-to-gate: 10n - 10R - 10R - 10n (as in sketch)
XR = 45
C4 = s.part('C', 'C?', '10n', XR, 31.5, fp=FP_C1206, Spec='C0G 100 V')
R6 = s.part('R', 'R?', '10', XR, 34.5, fp=FP_2816, Spec='3 W 2816 grubowarstwowy')
R7 = s.part('R', 'R?', '10', XR, 41.5, fp=FP_2816, Spec='3 W 2816 grubowarstwowy')
C5 = s.part('C', 'C?', '10n', XR, 44.5, fp=FP_C1206, Spec='C0G 100 V')
# rev N: srodek lancucha do masy, jak na szkicu SO6OO_main_scheme.jpg (symbol masy miedzy 10 ohm)
_rm = (R6.p('2')[0], round((R6.p('2')[1] + R7.p('1')[1]) / 2 / U) * U)
s.wire(R6.p('2'), _rm, R7.p('1'))
s.wire(_rm, (_rm[0] + 2 * U, _rm[1])); s.gnd((_rm[0] + 2 * U, _rm[1]))
# bias injection
R16 = s.part('R', 'R?', '1k', 49, 31.5, fp=FP_R0805, Spec='0,125 W 0805; izolacja RF zasilania bias')
R17 = s.part('R', 'R?', '1k', 49, 44.5, fp=FP_R0805, Spec='0,125 W 0805; izolacja RF zasilania bias')
s.wire(R16.p('2'), (49 * U, 34 * U), (50.5 * U, 34 * U)); s.label('BIAS_A', (50.5 * U, 34 * U))
s.wire(R17.p('1'), (49 * U, 42 * U), (50.5 * U, 42 * U)); s.label('BIAS_B', (50.5 * U, 42 * U))
# gate stoppers 2x4.7 ohm parallel
XS = 56.5
GS = 'rezystor bramkowy, 2x4,7 ohm równolegle; min. 0,25 W 1206 (rev T2: grubowarstwowy 0,5 W, cienkowarstwowych brak na stanie)'
R8 = s.part('R', 'R?', '4.7', XS, YA, rot=90, fp=FP_R1206, Spec=GS)
R9 = s.part('R', 'R?', '4.7', XS, YA - 2.5, rot=90, fp=FP_R1206, Spec=GS)
R10 = s.part('R', 'R?', '4.7', XS, YB, rot=90, fp=FP_R1206, Spec=GS)
R11 = s.part('R', 'R?', '4.7', XS, YB + 2.5, rot=90, fp=FP_R1206, Spec=GS)
fpos(R8, (XS - 0.8, YA + 1.1, 0, None), (XS + 0.8, YA + 1.1, 0, None))
fpos(R9, (XS - 0.8, YA - 3.6, 0, None), (XS + 0.8, YA - 3.6, 0, None))
fpos(R10, (XS - 0.8, YB - 1.1, 0, None), (XS + 0.8, YB - 1.1, 0, None))
fpos(R11, (XS - 0.8, YB + 3.6, 0, None), (XS + 0.8, YB + 3.6, 0, None))
s.wire(R8.p('1'), R9.p('1')); s.wire(R8.p('2'), R9.p('2'))
s.wire(R10.p('1'), R11.p('1')); s.wire(R10.p('2'), R11.p('2'))
s.wire(C2.p('2'), R8.p('1'))
s.wire(C3.p('2'), R10.p('1'))
s.label('G_A', (43 * U, YA * U))
s.label('G_B', (43 * U, YB * U))
s.text('OBWÓD BRAMEK\n2x60 Ω || (10n+10 Ω+10 Ω+10n) ≈ 12 Ω', 29, 10, 1.5, True)

# ======================================================================= TRANSISTORS (identical pinout, no mirror version)
XQ = 64
QS = 'TO-247-3L: 1=G 2=S 3=D, tył=źródło (na miedziany rozpraszacz); VGS -5...+10 V; Vdd 50 V (max 55 V)'
Q1 = s.part('HT20340S', 'Q?', 'HT20340S', XQ, YA, fp=FP_TO247, MPN='HOLTO HT20340S', Spec=QS,
            Datasheet='https://file01.andesource.com/dkpdf/HT20340S_datasheet_product%20Rev1.1.pdf')
Q2 = s.part('HT20340S', 'Q?', 'HT20340S', XQ, YB, mirror=True, fp=FP_TO247, MPN='HOLTO HT20340S', Spec=QS,
            Datasheet='https://file01.andesource.com/dkpdf/HT20340S_datasheet_product%20Rev1.1.pdf')
fpos(Q1, (XQ + 2, YA - 0.5, 0, 'left'), (XQ + 2, YA + 0.5, 0, 'left'))
fpos(Q2, (XQ + 2, YB - 0.5, 0, 'left'), (XQ + 2, YB + 0.5, 0, 'left'))
XD = XQ + 1
s.wire(R8.p('2'), Q1.p('1'))
s.wire(R10.p('2'), Q2.p('1'))
s.wire(Q1.p('2'), (XD * U, YM * U)); s.wire(Q2.p('2'), (XD * U, YM * U))
s.wire((XD * U, YM * U), ((XD + 2) * U, YM * U)); s.gnd(((XD + 2) * U, YM * U))
DA_Y, DB_Y = 20, 56
s.wire(Q1.p('3'), (XD * U, DA_Y * U))
s.wire(Q2.p('3'), (XD * U, DB_Y * U))
s.text('2x HT20340S PUSH-PULL\nIq Σ ≈ 1,2 A', 55, 10, 1.5, True)
s.text('Q2 = ten sam typ co Q1 (brak wersji\nlustrzanej) - symbol tylko odbity graficznie', 66, 48, 1.0)

# rev J (decyzja użytkownika 2026-12-08): 1 kondensator 390 pF C0G na dren zamiast 4x100 pF.
# Stałe oznaczenia C49 (D_A) / C50 (D_B); licznik 'C?' przesunięty o 8 (dawne C5-C12), żeby C13-C48 się nie przenumerowały.
DCS = 'C0G 390 pF, min. 500 V, 1210 (rev J: zamiast 4x100 pF C0G 1 kV)'
c = s.part('C', 'C49', '390p', XD + 3, DA_Y + 1.5, fp=FP_C1210, Spec=DCS, MPN='do dobrania (C0G/NP0, >= 500 V, 1210)')
compact(c); s.gnd(c.p('2'))
c = s.part('C', 'C50', '390p', XD + 3, DB_Y - 1.5, fp=FP_C1210, Spec=DCS, MPN='do dobrania (C0G/NP0, >= 500 V, 1210)')
compact(c); s.gnd(c.p('1'), rot=180)
s._refn['C'] = s._refn.get('C', 0) + 8
s.text('C49, C50: 390 pF C0G >= 500 V (1/dren)', XD + 2.5, 16.2, 1.0)

# ======================================================================= DRAIN FEED: separate chokes A / B, common +50V
s.label('D_A', ((XD + 12.5) * U, DA_Y * U))
s.label('D_B', ((XD + 12.5) * U, DB_Y * U))
LS = ('dławik zasilania drenu, 10 A DC; 7 zw. drutu 1,5 mm2 na Micrometals T106-26 (AL 93 nH/zw2: 4,56 uH, przy 10 A ok. 92 % = 4,2 uH wg karty); montaż pionowy, rdzeń OD 27,4 x 11,7 mm; straty rdzenia przy KF do sprawdzenia')
for lref, net, y, side in (('L1', '+50V', DA_Y, 1), ('L2', '+50V', DB_Y, -1)):
    L = s.part('L', 'L?', 'Dławik ' + ('A' if side > 0 else 'B'), 81.5, y, rot=90, fp=FP_W2, Spec=LS, MPN='nawijany')
    if side > 0:
        fpos(L, (81.5, y - 2.6, 0, None), (81.5, y - 1.5, 0, None))
    else:
        fpos(L, (81.5, y + 1.5, 0, None), (81.5, y + 2.6, 0, None))
    s.wire((XD * U, y * U), L.p('1'))
    s.wire(L.p('2'), (91 * U, y * U))
    for i, (v, fp, sp) in enumerate((('100n', FP_C1210, 'X7R 250 V'), ('10n', FP_C1206, 'X7R 250 V'))):
        x = 85 + 3 * i
        if side > 0:
            c = s.part('C', 'C?', v, x, y + 1.5, fp=fp, Spec=sp); s.gnd(c.p('2'))
        else:
            c = s.part('C', 'C?', v, x, y - 1.5, fp=fp, Spec=sp); s.gnd(c.p('1'), rot=180)
    s.power(net, (91 * U, y * U))
s.text('ZASILANIE DRENÓW: wspólne +50 V\n(osobne dławiki „A” / „B”)', 76, 10, 1.5, True)

# power entry
# rev Q: jedno gniazdo SMD XT60PT-M (AMASS, karta V1.2 w review/datasheets/) zamiast zaciskow M5 J4/J5.
# Pin 1 (+) = gniazdo prostokatne (patrzac na czolo, plytka na dole: lewe), pin 2 = GND = gniazdo ze scietymi naroznikami.
# (rev T5 2026-12-11: sprawdzone przez uzytkownika na probce, uwaga Gemini R4-001; wczesniej odwrotnie.)
import kicad as _k
_cnt0 = _k._cnt[0]
J4 = s.part('Conn_XT60', 'J4', 'XT60PT-M', 92, 59, fp=LIB + ':AMASS_XT60PT-M', MPN='AMASS XT60PT-M',
            Spec='rev Q: gniazdo SMD XT60 meskie, 45 A / 500 V (karta V1.2); 1 = +50V, 2 = GND; przewod >= 2,5 mm2')
fpos(J4, (89.5, 58.5, 0, None), (89.5, 63.6, 0, None))
for pin, net, y in (('1', '+50V', 59), ('2', 'GND', 62)):
    s.wire(J4.p(pin), (101 * U, y * U))
    if net == 'GND':
        s.gnd((97 * U, y * U))
    else:
        s.power(net, (97 * U, y * U))
    s.power('PWR_FLAG', (101 * U, y * U))
# UUID-y z licznika: dawny blok J4+J5 zuzywal 6 numerow; wyrownanie zachowuje UUID-y dalszych elementow
# (powiazanie z recznie edytowana plytka).
assert _k._cnt[0] <= _cnt0 + 6
_k._cnt[0] = _cnt0 + 6

s.text('UWAGA: tylko JEDEN zasilacz 50 V.\nDreny Q1/Q2 są zwarte DC przez T2/T3.', 88, 64, 1.1, True)

# ======================================================================= OUTPUT TLT 1:4 (Guanella, 2 lines)
XT = 110
T2 = s.part('TLT_Line', 'T?', 'TLT 1:4 linia 1', XT, 26, fp=FP_CORE_G,
            Spec='3 zw. kabla 25 ohm PTFE (RG316-25) przez parę rdzeni Fair-Rite 2643102002 (mat. 43, OD 25,9 x dł. 28,6 mm) obok siebie, jak dwuotworowy; wg szkicu SO6OO_main_scheme.jpg (rev N); Guanella 1:4: wejścia równolegle, wyjścia szeregowo',
            MPN='nawijany')
T3 = s.part('TLT_Line', 'T?', 'TLT 1:4 linia 2', XT, 50, fp=FP_CORE_D, Spec='jak T2', MPN='nawijany')
fpos(T3, (XT, 47.4, 0, None), (XT, 53.4, 0, None))
for T in (T2, T3):
    stub_label(T.p('1'), 'D_A', dx=-2, ang=180)
    stub_label(T.p('3'), 'D_B', dx=-2, ang=180)
s.wire(T2.p('4'), T3.p('2'))
s.label('TLT_MID', (113 * U, 38 * U))
s.text('UWAGA: zwarcie DC drenów\nD_A → T3 → TLT_MID → T2 → D_B\n→ wspólne +50V (nie rozdzielać)', 100.5, 34.5, 1.0, True)
s.text('TLT WYJŚCIOWY 1:4 (Guanella, 2 linie, 5 zw.)\n12,5 Ω d-d → 50 Ω sym.', 101, 10, 1.5, True)

# DC blocking banks 12 x 10n each, 2 rows of 6
XB0 = 117
bank = []
for y0 in (26.5, 29.5, 49.5, 46.5):
    for i in range(6):
        c = s.part('C', 'C?', '10n', XB0 + 2.5 * i, y0, fp=FP_C1210,
                   Spec='C0G 630 V 1210 (blokada DC, 12x10n na linię)', MPN='np. TDK C3225C0G2J103J')
        compact(c); bank.append(c.ref)
XE = XB0 + 12.5
XC = 132  # bus corner towards balun
s.wire(T2.p('2'), (131 * U, 25 * U))
s.wire((115 * U, 25 * U), (115 * U, 31 * U), (XE * U, 31 * U))
s.wire((XB0 * U, 28 * U), (XC * U, 28 * U), (XC * U, 37 * U))
s.wire(T3.p('4'), (131 * U, 51 * U))
s.wire((115 * U, 51 * U), (115 * U, 45 * U), (XE * U, 45 * U))
s.wire((XB0 * U, 48 * U), (XC * U, 48 * U), (XC * U, 39 * U))
s.label('TLT_OA', (131 * U, 25 * U))
s.label('TLT_OB', (131 * U, 51 * U))
s.label('OUT_A', (XC * U, 32 * U))
s.label('OUT_B', (XC * U, 44 * U))
s.text('BLOKADA DC\n%s-%s, %s-%s:\n10 nF C0G 630 V' % (bank[0], bank[11], bank[12], bank[23]), 117, 19, 1.1, True)

T4 = s.part('TLT_Line', 'T?', 'Balun 1:1', 137, 38, fp=FP_BALUN,
            Spec='3 zw. kabla koncentrycznego PTFE 50 ohm (RG142/RG303) przez 2 rdzenie Fair-Rite 2643102002 (mat. 43) jeden nad drugim; wg szkicu SO6OO_main_scheme.jpg (rev N-P; Forte: 2 zw.); wyjście (piny 2/4) kablem wprost do gniazda J2 na panelu', MPN='nawijany')
fpos(T4, (137, 34.6, 0, None), (137, 41.6, 0, None))
s.wire((XC * U, 37 * U), T4.p('1'))
s.wire((XC * U, 39 * U), T4.p('3'))
# rev P (szkic decyduje): kabel balunu T4 idzie wprost do gniazda wyjściowego, bez pól i ścieżki RF_OUT na płytce
J2 = s.part('Conn_Coax_L', 'J2', 'RF OUT 600W', 148, 37, fp='', board=False,
            Spec='rev P: gniazdo UHF (SO-239) na panelu obudowy, POZA PŁYTKĄ; koniec kabla balunu T4 (RG142) lutowany wprost: żyła -> środek gniazda, ekran -> korpus gniazda (masa obudowy), jak na szkicu')
fpos(J2, (148, 33.5, 0, None), (148, 34.6, 0, None))
s.wire(T4.p('2'), J2.p('1'))
s.gnd(J2.p('2'))
s.gnd(T4.p('4'))
s.label('RF_OUT', (141 * U, 37 * U))
s.text('BALUN 1:1 (3 zw.) → 50 Ω', 134, 24, 1.5, True)

# ======================================================================= BIAS + PTT
# rev R: +12V z gniazda SMD XT60PT-M (jak J4), PTT z gniazda jack 3,5 mm J5 (dopisane na koncu); dawne pola 3x SMD usuniete
J3 = s.part('Conn_XT60', 'J3', 'XT60PT-M', 5, 73, fp=LIB + ':AMASS_XT60PT-M', MPN='AMASS XT60PT-M',
            Spec='rev R: gniazdo SMD XT60 meskie (karta V1.2); 1 = +12V (przez diode D3), 2 = GND')
fpos(J3, (4.5, 70.2, 0, None), (4.5, 71.4, 0, None))
s.wire(J3.p('1'), (10 * U, 73 * U), (10 * U, 70 * U), (11 * U, 70 * U))  # rev G: D3 (polaryzacja) 11..14, dodana na końcu
s.wire((14 * U, 70 * U), (24 * U, 70 * U))
s.power('+12V', (15 * U, 70 * U)); s.power('PWR_FLAG', (21.5 * U, 70 * U))
s.wire(J3.p('2'), (9 * U, 76 * U), (9 * U, 77 * U))
s.gnd((9 * U, 77 * U))
C9 = s.part('C', 'C?', '330n', 19, 71.5, fp=FP_C0805, Spec='X7R 50 V; wejście L7805, CI = 0,33 uF wg karty (rev G)')
s.gnd(C9.p('2'))
U1 = s.part('L7805_TO220', 'U?', 'L7805CD2T', 27, 70, fp='Package_TO_SOT_SMD:TO-263-2', MPN='ST L7805CD2T-TR',
            Spec='rev L: D2PAK (karta ST s. 3: 1=IN, tab=GND, 3=OUT); tab = pin GND podniesiony diodą - pole tabu bez połączenia z masą')
fpos(U1, (27, 66.6, 0, None), (27, 67.8, 0, None))
D2 = s.part('D', 'D?', '1N4148W', 27, 74.5, rot=270, fp=FP_SOD123, MPN='Diotec 1N4148W (SOD-123F)',
            Spec='dioda w nóżce GND stabilizatora (Vout ok. 5,6 V)')
fpos(D2, (25.8, 74, 0, 'right'), (25.8, 75.2, 0, 'right'))
C10 = s.part('C', 'C?', '10n', 30, 74.5, fp=FP_C0805, Spec='X7R 50 V')
s.wire(U1.p('2'), D2.p('2'))
s.wire(U1.p('2'), (30 * U, 72 * U), C10.p('1'))
s.gnd(D2.p('1')); s.gnd(C10.p('2'))
C11 = s.part('C', 'C?', '10n', 34, 71.5, fp=FP_C0805, Spec='X7R 50 V')
C12 = s.part('C', 'C?', '10u', 37, 71.5, fp=FP_C1206, Spec='X7R 25 V 1206')
s.gnd(C11.p('2')); s.gnd(C12.p('2'))
Q3 = s.part('Q_PMOS_GDS', 'Q?', 'IRF9520NS', 48, 71, rot=90, fp='Package_TO_SOT_SMD:TO-263-2', MPN='Infineon IRF9520NSPBF',
            Spec='rev L: P-MOSFET D2PAK (karta s. 8: 1=G, 2/tab=D, 3=S); prąd obciążenia ok. 12 mA')
fpos(Q3, (48, 66.9, 0, None), (48, 68.0, 0, None))
s.wire(U1.p('3'), Q3.p('3'))
R14 = s.part('R', 'R?', '47k', 41, 71.5, fp=FP_R0805, Spec='0,125 W 0805; S-G, domyślnie wyłączony')
C13 = s.part('C', 'C?', '10n', 45, 74.5, fp=FP_C0805, Spec='X7R 50 V, bramka-źródło Q3 (rev J1: bez impulsu biasu przy włączaniu +12V)')
s.wire(R14.p('2'), Q3.p('1'))
s.wire(C13.p('2'), (45 * U, 77.5 * U)); s.label('V_BIAS_IN', (45 * U, 77.5 * U))  # rev J1: C45 G-S (jak rev G), decyzja użytkownika 2026-12-08
R15 = s.part('R', 'R?', '1k', 48, 74.5, fp=FP_R0805, Spec='0,125 W 0805; rev G: 1k (VGS Q3 ok. -4,9 V przy PTT, VGS(th) max -4 V)')
D3 = s.part('D', 'D?', '1N4148W', 48, 78.5, rot=270, fp=FP_SOD123, MPN='Diotec 1N4148W (SOD-123F)', Spec='blokuje napięcie z linii PTT')
fpos(D3, (49.2, 78, 0, 'left'), (49.2, 79.2, 0, 'left'))
s.wire(R15.p('2'), D3.p('2'))
s.wire(D3.p('1'), (48 * U, 81 * U), (49.5 * U, 81 * U)); s.label('PTT', (49.5 * U, 81 * U))
s.label('V_BIAS_IN', (31 * U, 70 * U))
XRV = (57, 70)
s.wire(Q3.p('2'), (XRV[1] * U, 70 * U))
s.label('BIAS_RAIL', (51 * U, 70 * U))
for side, x0 in (('A', XRV[0]), ('B', XRV[1])):
    RL = s.part('R', 'R?', '390', x0, 71.5, fp=FP_R0805,
                Spec='0,125 W 0805; ogranicza max napięcie na suwaku do ok. 4,1 V (zabezpieczenie przy uruchomieniu)')
    RV = s.part('R_Pot_Trim', 'RV?', '1k', x0, 74.5, fp=FP_POT, MPN='Bourns 3269W-1-102GLF',
                Spec='rev L: SMD 0,25 W (85 °C) cermet 12 obr.; straty ok. 16 mW; ustawienie Iq ok. 0,6 A / tranzystor; zakres 0...4,1 V')
    fpos(RV, (x0 - 0.8, 74, 0, 'right'), (x0 - 0.8, 75.2, 0, 'right'))
    s.gnd(RV.p('3'))
    w = RV.p('2')
    end = ((x0 + 5.5) * U, w[1])
    s.wire(w, end)
    s.label('BIAS_' + side, end)
    C = s.part('C', 'C?', '10n', x0 + 3.5, 76, fp=FP_C0805, Spec='X7R 50 V (blokada RF, "0,01" wg konwencji szkicu)')
    s.gnd(C.p('2'))
s.text('POLARYZACJA (BIAS) + PTT', 3, 63.5, 1.5, True)
s.text('PTT zwarte do masy → %s załącza ok. 5,6 V na trymery RV1/RV2 → bramki przez %s/%s (1 kΩ).\n'
       'Iq bez sterowania: oba trymery na minimum, potem RV1 (Q1) i RV2 (Q2); suma ok. 1,2 A.\n'
       '390 Ω nad trymerami ogranicza napięcie bramek do ok. 4,1 V (zabezpieczenie przy pierwszym uruchomieniu).' % (Q3.ref, R16.ref, R17.ref), 3, 84, 1.1)

CB = s.part('C_Polarized', 'C?', '470u', 99, 60.5, fp=LIB + ':CP_Elec_18x16.5_Panasonic_K16',
            Spec='rev L: elektrolit SMD 470 uF 80 V (FK, K16 Ø18 x 16,5), 105 °C 2000 h, 917 mA; 55 V max = 69 % (jak C15 470 uF w EVB HT20340S); ESR tłumi rezonans z przewodami',
            MPN='Panasonic EEVFK1K471M')
# rev G: dioda zabezpieczająca przed odwrotną polaryzacją +12V (J3.1 -> anoda, katoda -> +12V)
DP = s.part('D', 'D3', '1N4148W', 12.5, 70, rot=0, fp=FP_SOD123, MPN='Diotec 1N4148W (SOD-123F)',
            Spec='rev G: ochrona przed odwrotną polaryzacją +12V (prąd ok. 15 mA); karta Diotec: IFAV 150 mA, VRRM 100 V')
fpos(DP, (12.5, 68.4, 0, None), (12.5, 71.8, 0, None))
fpos(CB, (98.2, 60.1, 0, 'right'), (98.2, 61.3, 0, 'right'))
# rev R: gniazdo PTT jack 3,5 mm SMD (Same Sky SJ-3523-SMT-TR, karta w review/datasheets/): T = PTT, S = GND, R wolny
J5 = s.part('Conn_Jack_TRS', 'J5', 'PTT jack 3,5 mm', 5, 79,
            fp=LIB + ':Jack_3.5mm_SJ-3523-SMT_Edge', MPN='Same Sky SJ-3523-SMT-TR (TME: SJ3523SMTTR)',
            Spec='rev R: jack 3,5 mm SMD; tip = PTT (zwierany do masy przy TX), sleeve = GND, ring niepodlaczony (wtyk mono zwiera R z S)')
fpos(J5, (3.5, 79.5, 0, 'right'), (3.5, 80.7, 0, 'right'))
s.wire(J5.p('T'), (9 * U, 79 * U)); s.label('PTT', (9 * U, 79 * U))
s.nc(J5.p('R'))
s.wire(J5.p('S'), (9 * U, 81 * U), (9 * U, 82 * U))
s.gnd((9 * U, 82 * U))
# ======================================================================= LED (rev T)
# rev T (decyzja użytkownika 2026-12-10): 3 gniazda JST PH 2-pin SMD na diody LED w obudowie (diody poza płytką),
# rezystory na płytce: zwarcie kabla lub zamiana gniazd = najwyżej kilka mA. Pin 1 = anoda, pin 2 = GND.
# PTT: czerwona dioda z BIAS_RAIL (dren Q3, ok. 5,6 V tylko przy TX) - linia PTT radia bez zmian.
FP_JSTPH2 = 'Connector_JST:JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal'
s.text('SYGNALIZACJA LED (diody w obudowie, na płytce tylko gniazda JST PH)', 3, 89, 1.5, True)
for i, (jref, net, rv, rfp, rspec, use) in enumerate((
        ('J6', '+12V', '4.7k', FP_R0805, '0,125 W 0805; LED zielona +12V, ok. 2 mA przy VF ok. 2 V (dobrać do diody)',
         'LED +12V (zielona)'),
        ('J7', '+50V', '22k', FP_R1206, '0,25 W 1206; LED zielona +50V, ok. 2,2 mA, straty ok. 105 mW (42 %)',
         'LED +50V (zielona)'),
        ('J8', 'BIAS_RAIL', '1.8k', FP_R0805, '0,125 W 0805; LED czerwona TX: BIAS_RAIL ok. 5,6 V tylko przy PTT, ok. 2 mA',
         'LED PTT/TX (czerwona)'))):
    x0 = 8 + 16 * i
    R = s.part('R', 'R?', rv, x0, 94.5, fp=rfp, Spec=rspec)
    if net == 'BIAS_RAIL':
        s.wire(R.p('1'), (x0 * U, 92 * U), ((x0 - 1) * U, 92 * U))
        s.label(net, ((x0 - 1) * U, 92 * U), 180)
    else:
        s.wire(R.p('1'), (x0 * U, 92 * U))
        s.power(net, (x0 * U, 92 * U))
    J = s.part('Conn_01x02_L', jref, use, x0 + 5, 98, fp=FP_JSTPH2,
               MPN='JST S2B-PH-SM4-TB(LF)(SN); wtyk: obudowa PHR-2 + styki SPH-002T-P0.5S',
               Spec='rev T: gniazdo JST PH 2,0 mm SMD boczne; 1 = anoda LED (przez rezystor), 2 = GND; dioda na panelu')
    s.wire(R.p('2'), (x0 * U, 98 * U), J.p('1'))
    s.wire(J.p('2'), ((x0 + 2) * U, 99 * U), ((x0 + 2) * U, 100.5 * U))
    s.gnd(((x0 + 2) * U, 100.5 * U))
    s.nc(J.p('MP'))  # pola mocujace JST bez polaczenia (inaczej ostrzezenie "no pin MP" przy Update PCB)
# ======================================================================= NOTES
s.text('UWAGI (szczegóły: README.md)', 86, 70, 1.5, True)
s.text('1. HT20340S nie ma wersji lustrzanej: Q1 i Q2 mają identyczne wyprowadzenia (1=G 2=S 3=D). Na PCB ułożyć je\n'
       '    obrócone o 180° względem siebie (symetria punktowa) albo obok siebie z równymi ścieżkami bramek i drenów.\n'
       '2. HT20340S: VGS -5...+10 V (ostrzej niż MRF300 po stronie ujemnej), Vdd 50 V (max 55 V), wzmocnienie ok. 32 dB\n'
       '    przy 40 MHz (karta katalogowa). Charakteryzowany od 10 MHz - sprawdzić pasma 160/80 m.\n'
       '3. TLT 1:4 przy 50 V: ok. 12,5 Ω d-d, moc nasycenia rzędu 340-370 W.\n'
       '4. Dreny Q1/Q2 są zwarte DC przez linie TLT (T3 → TLT_MID → T2) - oba dławiki zasilane ze wspólnej sieci +50V.\n'
       '5. Tab L7805 (D2PAK) = pin GND, podniesiony diodą %s - pole tabu bez połączenia z masą. Spód PCB: tylko GND (płyta Cu).\n'
       '6. Tłumik -4 dB (decyzja użytkownika): sterowanie max 12-15 W. Przy 20 W szczyt na bramce ok. +9,9 V (limit +10 V).' % D2.ref, 86, 73, 1.1)

# ======================================================================= finalize & write
s.shift(3 * U, 0)
s.finalize()

# ----------------------------------------------------------------------- dane zakupowe (rev T1 2026-12-10, rev T2 2026-12-11, rev T8 2026-12-13: zamienniki, ceny w tools/bom_ceny.py)
# MPN = numer zamowieniowy sklepu (TME: symbol TME; Mouser: numer producenta), Producent = producent + jego numer czesci,
# Sklep, Link = strona produktu (TME /details/, Mouser wyszukiwanie po numerze -> strona produktu), Zakup = stan / uwaga.
# Rev T2: stany sprawdzone w przegladarce 2026-12-11 (TME, gdy brak: Mouser). Te same pola czyta tools/make_bom_xlsx.py
# (arkusz zakupowy) i iBOM (po Update PCB albo tools/pcb_fields.py).
_T = 'https://www.tme.eu/pl/details/'
_M = 'https://www.mouser.pl/c/?q='
_D = ' 2026-12-11'
_D2 = ' 2026-12-13'


def _tme(sym):
    return _T + sym.lower() + '/'


BUY = [
    ('C1 C2 C3 C4', 'GRM3195C2A103JA01D', 'TME', 'Murata GRM3195C2A103JA01D (10nF C0G 100V 5% 1206)',
     _tme('GRM3195C2A103JA01D'), 'TME: 385 szt.' + _D + ' (zamiast KEMET C1206C103J1GACTU, brak)'),
    ('C13 C15', 'C1210W104KCRAC', 'TME', 'KEMET C1210W104KCRACTU (100nF X7R 500V 10% 1210)',
     _tme('C1210W104KCRAC'), 'TME: 4409 szt.' + _D + ' (zamiast Murata 250 V, brak; 500 V = mniejszy spadek C przy 50 V DC)'),
    ('C14 C16', 'CC1206KKX7RB103', 'TME', 'Yageo CC1206KKX7RBBB103 (10nF X7R 500V 10% 1206)',
     _tme('CC1206KKX7RB103'), 'TME: 49520 szt.' + _D2 + ' (rev T8 zamiast KEMET C1206C103JARACTU 250 V: taniej, 500 V)'),
    (' '.join('C%d' % i for i in range(17, 41)), 'CC1210JKNPOZBN103', 'Mouser', 'Yageo CC1210JKNPOZBN103 (10nF C0G/NP0 630V 5% 1210)',
     _M + 'CC1210JKNPOZBN103', 'Mouser: 7675 szt.' + _D2 + ' (rev T8 zamiast TDK C3225C0G2J103G125AA 2 %: ten sam C0G 630 V 1210, '
     '5 % bez znaczenia w blokadzie DC 12x10 nF); w TME 10nF C0G 630V 1210 brak'),
    ('C41', 'CC0805KKX7R9BB334', 'TME', 'Yageo CC0805KKX7R9BB334 (330nF X7R 50V 10% 0805)',
     _T + 'cc0805kkx7r9bb334/kondensatory-mlcc-smd/yageo/', 'na stanie TME 2026-12-10'),
    ('C42 C43 C45 C46 C47', 'GRM216R71H103KA01D', 'TME', 'Murata GRM216R71H103KA01D (10nF X7R 50V 10% 0805)',
     _tme('GRM216R71H103KA01D'), 'TME: 15915 szt.' + _D2 + ' (rev T8 zamiast Yageo CC0805KRX7R9BB103: te same parametry)'),
    ('C44', 'GRM31CR71E106MA12L', 'TME', 'Murata GRM31CR71E106MA12L (10uF X7R 25V 20% 1206)',
     _tme('GRM31CR71E106MA12L'), 'TME: 3672 szt.' + _D2 + ' (rev T8 zamiast ...KA12L 10 %: tolerancja bez znaczenia na wyjściu 7805)'),
    ('C48', 'EEVFK1K471M', 'TME', 'Panasonic EEVFK1K471M', _T + 'eevfk1k471m/kondensatory-elektrolityczne-smd/panasonic/',
     'TME: 21 szt.' + _D),
    ('C49 C50', '12107A391JAT2A', 'Mouser', 'KYOCERA AVX 12107A391JAT2A (390pF C0G 500V 5% 1210)',
     _M + '12107A391JAT2A', 'Mouser: 1535 szt.' + _D2 + ' (rev T8 zamiast KEMET C1210C391KDGACAUTO 1000 V: spec. schematu '
     'min. 500 V spełniona); w TME 390 pF C0G 1210 >= 500 V brak'),
    ('D1 D2 D3', '1N4148W-AQ-DIO', 'TME', 'Diotec 1N4148W-AQ (SOD-123F, 100 V, 150 mA, AEC-Q101)', _tme('1N4148W-AQ-DIO'),
     'TME: 15452 szt.' + _D2 + ' (rev T8 zamiast 1N4148W-DIO: ta sama obudowa SOD-123F; IFSM 1 A zamiast 4 A bez znaczenia)'),
    ('J1', 'R-807', 'TME', 'XINYA R-807 (gniazdo UHF SO-239 na panel, izolacja PS)', _T + 'r-807/zlacza-uhf-i-mini-uhf/xinya-electronics/',
     'TME: 2618 szt.' + _D2 + '; wejście ok. 20 W; izolacja z polistyrenu - lutować krótko'),
    ('J2', 'UHF-202', 'TME', 'YIZN H3411 COPPER / UHF-202 (gniazdo UHF SO-239 na panel)', _T + 'uhf-202/zlacza-uhf-i-mini-uhf/yizn/h3411-copper/',
     'TME: 2376 szt.' + _D2 + '; wyjście 600 W: materiału izolacji TME nie podaje - sprawdź (PTFE zalecane)'),
    ('J3 J4', 'XT60PT-M', 'TME', 'AMASS XT60PT-M', _T + 'xt60pt-m/zlacza-dc/amass/', 'TME: 1355 szt.' + _D),
    ('J5', 'SJ3523SMTTR', 'TME', 'Same Sky SJ-3523-SMT-TR', _T + 'sj3523smttr/zlacza-jack/same-sky-r/sj-3523-smt-tr/',
     'TME: 195 szt.' + _D),
    ('J6 J7 J8', 'S2B-PH-SM4-TB', 'TME', 'JST S2B-PH-SM4-TB(LF)(SN); wtyk: PHR-2 + 2x SPH-002T-P0.5S (TME)',
     _T + 's2b-ph-sm4-tb/zlacza-sygnalowe-raster-2-00mm/jst/s2b-ph-sm4-tb-lf-sn/', 'TME: 13273 szt.' + _D),
    ('L1 L2', 'T106-26', 'TME', 'Micrometals T106-26 (rdzeń; drut 1,5 mm2 osobno)', _T + 't106-26/ferryty-pierscieniowe/micrometals/',
     'TME: 686 szt.' + _D + '; nie T106-26A/26B'),
    ('Q1 Q2', '', 'Andesource', 'HOLTO HT20340S', 'https://www.andesource.com/', 'dystrybutor z karty katalogowej; brak w TME'),
    ('Q3', 'IRF9520SPBF', 'TME', 'Vishay IRF9520SPBF (P-MOSFET -100V D2PAK)', _tme('IRF9520SPBF'),
     'TME: 441 szt.' + _D + '; zamiast Infineon IRF9520NSPBF (wycofany). Karta Vishay 91075 s. 1-2: VGS(th) -2,0...-4,0 V '
     '(jak IRF9520N), VGS +-20 V, D2PAK G-D(tab)-S jak footprint'),
    ('R1 R3', 'PWR220T-20-2200J', 'Mouser', 'Bourns PWR220T-20-2200J (220 ohm 20 W 5% TO-220)', _M + 'PWR220T-20-2200J',
     'Mouser: 289 szt.' + _D + '; wersja 1% (2200F) niedostępna; 5% w tłumiku: błąd tłumienia ok. 0,1 dB'),
    ('R2', 'TBH25P24R0JE', 'Mouser', 'Ohmite TBH25P24R0JE (24 ohm 25 W 5% TO-220, bezindukcyjny, izolowany tab)', _M + 'TBH25P24R0JE',
     'Mouser: 295 szt.' + _D + '; PWR220T-20-24R0 niedostępny w Mouser/TME/Farnell. Karta TBH: 9,91-10,41 x 14,5-15,0 mm, '
     'otwór O3,55-3,95 2,65-3,05 od góry, raster 4,83-5,33: mieści się w oknie PCB przy otworze M3 płyty (zapas >= 0,29 mm)'),
    ('R4 R5', 'CRGP2512F56R', 'Mouser', 'TE Connectivity CRGP2512F56R (56 ohm 2 W 1% 2512)', _M + 'CRGP2512F56R',
     'Mouser: 5238 szt.' + _D + '; 60,4 ohm 2512 >= 2 W brak na stanie (TME, Mouser) -> 56 ohm, decyzja użytkownika 2026-12-11'),
    ('R6 R7', 'SP123WJ0100T2E', 'TME', 'Royal Ohm SP123WJ0100T2E (10 ohm 3 W 5% 2512)', _T + 'sp123wj0100t2e/rezystory-smd/royalohm/',
     'na stanie TME 2026-12-10; 2512 na polach 2816 pasuje (końcówki 2,5-3,2 mm od środka, pole 1,0-4,0 mm); 2816 brak w TME/Mouser'),
    ('R8 R9 R15', 'RC0805FR-071K', 'TME', 'Yageo RC0805FR-071KL (1k 1% 0,125 W 0805)', _T + 'rc0805fr-071k/rezystory-smd/yageo/rc0805fr-071kl/',
     'na stanie TME 2026-12-10'),
    ('R10 R11 R12 R13', 'ERJ8BQF4R7V', 'TME', 'Panasonic ERJ8BQF4R7V (4,7 ohm grubowarstwowy 0,5 W 1% 1206)', _tme('ERJ8BQF4R7V'),
     'TME: 1087 szt.' + _D + '; cienkowarstwowych 4,7 ohm 1206 brak na stanie (Littelfuse TFR: min. 5000 szt.)'),
    ('R14', 'CRCW080547K0FKTABC', 'TME', 'Vishay CRCW080547K0FKTABC (47k 1% 0,125 W 0805)', _tme('CRCW080547K0FKTABC'),
     'TME: 109883 szt.' + _D2 + ' (rev T8 zamiast Yageo RC0805FR-0747KL: te same parametry)'),
    ('R16 R17', 'RC0805FR-07390R', 'TME', 'Yageo RC0805FR-07390RL (390 ohm 1% 0,125 W 0805)', _T + 'rc0805fr-07390rl/rezystory-smd/yageo/',
     'na stanie TME 2026-12-10'),
    ('R18', 'CRCW08054K70FKTABC', 'TME', 'Vishay CRCW08054K70FKTABC (4,7k 1% 0,125 W 0805)', _tme('CRCW08054K70FKTABC'),
     'TME: 216917 szt.' + _D2 + ' (rev T8 zamiast Yageo RC0805FR-074K7L: te same parametry)'),
    ('R19', 'RC1206FR-0722K', 'TME', 'Yageo RC1206FR-0722KL (22k 1% 0,25 W 1206)', _T + 'rc1206fr-0722k/rezystory-smd/yageo/rc1206fr-0722kl/',
     'na stanie TME 2026-12-10'),
    ('R20', 'ERA6AEB182V', 'TME', 'Panasonic ERA6AEB182V (1,8k 0,1% 0,125 W 0805, cienkowarstwowy)', _tme('ERA6AEB182V'),
     'TME: 1762 szt.' + _D2 + ' (rev T8 zamiast KOA RK73H2ATTD1801F, min. 10 szt.; spec. 0,125 W, LED ok. 2 mA)'),
    ('RV1 RV2', '3269W-1-102GLF', 'Mouser', 'Bourns 3269W-1-102GLF', _M + '3269W-1-102GLF',
     'Mouser: 1386 szt.' + _D2 + ' (rev T8: w TME tylko zamówienie specjalne, min. 27 szt. = 334,53 zł)'),
    ('T1', '2843000302', 'Mouser', 'Fair-Rite 2843000302 (rdzeń)', _M + '2843000302', 'Mouser: 17464 szt.' + _D + '; w TME 0 szt.'),
    ('T2 T3 T4', '2643102002', 'TME', 'Fair-Rite 2643102002 (2 rdzenie na element; kabel osobno)', _T + '2643102002/ferryty-walcowe/fair-rite/',
     'TME: 346 szt.' + _D + '; 2 szt. na element'),
    ('U1', 'MC7805CD2TG', 'TME', 'onsemi MC7805CD2TG (7805, 1 A, D2PAK: 1=IN, 2/tab=GND, 3=OUT)', _tme('MC7805CD2TG'),
     'TME: 909 szt.' + _D2 + ' (rev T8 zamiast ST L7805CD2T-TR 1,5 A: ten sam D2PAK i pinout, obciążenie ok. 15 mA)'),
]
_byref = {p.ref: p for p in s.parts if not p.sym['power']}
for refs_, mpn_, shop_, maker_, link_, note_ in BUY:
    for r_ in refs_.split():
        p_ = _byref.pop(r_)  # KeyError = brak elementu w schemacie
        p_.fields['MPN'] = mpn_ or '-'
        p_.fields['Producent'] = maker_
        p_.fields['Sklep'] = shop_ or '-'
        p_.fields['Link'] = link_ or '-'
        p_.fields['Zakup'] = note_
if _byref:
    errs_buy = sorted(_byref)
    raise SystemExit('brak danych zakupowych dla: ' + ' '.join(errs_buy))
errs = s.check()
nets = s.netlist()
s.write(os.path.join(OUT, PRJ + '.kicad_sch'), LIB)

# symbol library file
used = sorted(set(p.lib for p in s.parts))
lib = ['(kicad_symbol_lib (version %s) (generator %s) (generator_version "1.0")' % (SYMLIB_VERSION, q(GEN))]
for name in used:
    lib.append(lib_symbol_text(SYMS[name]))
lib.append(')')
open(os.path.join(OUT, LIB + '.kicad_sym'), 'w', encoding='utf-8').write(pretty('\n'.join(lib)))

open(os.path.join(OUT, 'sym-lib-table'), 'w').write(
    '(sym_lib_table\n\t(version 7)\n\t(lib (name "%s") (type "KiCad") (uri "${KIPRJMOD}/%s.kicad_sym") (options "") (descr "Symbole projektu HF PA"))\n)\n' % (LIB, LIB))
open(os.path.join(OUT, 'fp-lib-table'), 'w').write(
    '(fp_lib_table\n\t(version 7)\n\t(lib (name "%s") (type "KiCad") (uri "${KIPRJMOD}/%s.pretty") (options "") (descr "Footprinty elementów nawijanych HF PA"))\n)\n' % (LIB, LIB))
footprints.write_all(os.path.join(OUT, LIB + '.pretty'))
import models3d  # rev O: bryly 3D elementow nawijanych (T1-T4, L1/L2)
models3d.write_all(os.path.join(OUT, LIB + '.3dshapes'))

pro = {
    "meta": {"filename": PRJ + ".kicad_pro", "version": 3},
    "board": {"design_settings": {"defaults": {}, "rules": {}}},
    "boards": [],
    "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []},
    "net_settings": {"classes": [
        {"name": "Default", "clearance": 0.2, "track_width": 0.25, "via_diameter": 0.6, "via_drill": 0.3,
         "wire_width": 6, "bus_width": 12, "line_style": 0, "schematic_color": "rgba(0, 0, 0, 0.000)",
         "pcb_color": "rgba(0, 0, 0, 0.000)", "priority": 2147483647},
        {"name": "RF_HiPwr", "clearance": 1.0, "track_width": 5.0, "via_diameter": 1.0, "via_drill": 0.5,
         "wire_width": 6, "bus_width": 12, "line_style": 0, "schematic_color": "rgba(0, 0, 0, 0.000)",
         "pcb_color": "rgba(0, 0, 0, 0.000)", "priority": 0},
        {"name": "Power_50V", "clearance": 0.8, "track_width": 6.0, "via_diameter": 1.0, "via_drill": 0.5,
         "wire_width": 6, "bus_width": 12, "line_style": 0, "schematic_color": "rgba(0, 0, 0, 0.000)",
         "pcb_color": "rgba(0, 0, 0, 0.000)", "priority": 1}],
        "meta": {"version": 4},
        "netclass_patterns": [
            # rev I: nazwy sieci lokalnych w PCB maja prefiks arkusza "/" (np. /D_A); bez niego wzorzec nie lapal sieci
            {"netclass": "RF_HiPwr", "pattern": "/D_A"}, {"netclass": "RF_HiPwr", "pattern": "/D_B"},
            {"netclass": "RF_HiPwr", "pattern": "/TLT_*"}, {"netclass": "RF_HiPwr", "pattern": "/OUT_*"}, {"netclass": "RF_HiPwr", "pattern": "/RF_OUT"},
            {"netclass": "Power_50V", "pattern": "+50V"}]},
    "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
    "sheets": [[s.root, "Root"]],
    "text_variables": {}
}
_pro_path = os.path.join(OUT, PRJ + '.kicad_pro')
if os.path.exists(_pro_path):  # rev I: zachowaj ustawienia plytki zapisane przez KiCad/hfpa_pcb (reguly DRC itd.)
    _old = json.load(open(_pro_path, encoding='utf-8'))
    for _k in ('net_settings', 'sheets'):
        _old[_k] = pro[_k]
    pro = _old
json.dump(pro, open(_pro_path, 'w'), indent=2)

# BOM
rows = {}
for p in s.parts:
    if p.sym['power']:
        continue
    key = (p.value, p.fp, p.fields.get('Spec', ''), p.fields.get('MPN', ''), p.dnp)
    rows.setdefault(key, []).append(p.ref)
import re
def natkey(r):
    m = re.match(r'([A-Z]+)(\d+)', r)
    return (m.group(1), int(m.group(2)))
bom = sorted(rows.items(), key=lambda kv: natkey(sorted(kv[1], key=natkey)[0]))
with open(os.path.join(OUT, PRJ + '_BOM.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, delimiter=';')
    w.writerow(['Oznaczenia', 'Ilość', 'Wartość', 'Footprint', 'Specyfikacja / uwagi', 'MPN (nr zamówieniowy sklepu)', 'Montaż'])
    for (v, fp, spec, mpn, dnp), refs_ in bom:
        refs_ = sorted(refs_, key=natkey)
        w.writerow([', '.join(refs_), len(refs_), v, fp, spec, mpn, 'DNP (opcja)' if dnp else 'TAK'])

with open(os.path.join(os.path.dirname(OUT), 'netlist.txt'), 'w') as fh:
    for n in sorted(nets):
        fh.write('%-12s %s\n' % (n, ' '.join(nets[n])))
print('parts', len([p for p in s.parts if not p.sym['power']]), 'wires', len(s.wires), 'junctions', len(s.junctions))
print('ERRORS:', len(errs))
for e in errs:
    print('  ', e)
import pickle
pickle.dump(s, open(os.path.join(os.path.dirname(OUT), 'sch.pkl'), 'wb'))
