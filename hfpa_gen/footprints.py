# Project footprints for wound parts (off-board magnetics soldered to pads) and coax pigtail
import os
from kicad import uid, q, pretty

FP_VERSION = '20241229'


def _fp(name, descr, tags, pads, body, crt, ref_y, val_y, notes=(), fab=(), silk=True, raw=(), attr='smd', models=()):
    o = ['(footprint %s (version %s) (generator "hfpa_gen") (generator_version "1.0") (layer "F.Cu")' % (q(name), FP_VERSION),
         '(descr %s) (tags %s)' % (q(descr), q(tags))]
    ef = '(effects (font (size 1 1) (thickness 0.15)))'
    o.append('(property "Reference" "REF**" (at 0 %s 0) (layer "F.SilkS") (uuid %s) %s)' % (ref_y, q(uid('fp')), ef))
    o.append('(property "Value" %s (at 0 %s 0) (layer "F.Fab") (uuid %s) %s)' % (q(name), val_y, q(uid('fp')), ef))
    for k in ('Datasheet', 'Description'):
        o.append('(property %s "" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid %s) %s)' % (q(k), q(uid('fp')), ef))
    o.append('(attr %s)' % attr)
    x1, y1, x2, y2 = body
    if silk is True:
        o.append('(fp_rect (start %s %s) (end %s %s) (stroke (width 0.12) (type solid)) (fill no) (layer "F.SilkS") (uuid %s))' % (
            x1, y1, x2, y2, q(uid('fp'))))
    for (lx1, ly1, lx2, ly2) in (silk if isinstance(silk, (list, tuple)) else ()):
        o.append('(fp_line (start %s %s) (end %s %s) (stroke (width 0.12) (type solid)) (layer "F.SilkS") (uuid %s))' % (
            lx1, ly1, lx2, ly2, q(uid('fp'))))
    o.append('(fp_rect (start %s %s) (end %s %s) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab") (uuid %s))' % (
        x1, y1, x2, y2, q(uid('fp'))))
    for (fx1, fy1, fx2, fy2) in fab:
        o.append('(fp_rect (start %s %s) (end %s %s) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab") (uuid %s))' % (
            fx1, fy1, fx2, fy2, q(uid('fp'))))
    cx1, cy1, cx2, cy2 = crt
    o.append('(fp_rect (start %s %s) (end %s %s) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd") (uuid %s))' % (
        cx1, cy1, cx2, cy2, q(uid('fp'))))
    o.append('(fp_text user "${REFERENCE}" (at 0 0 0) (layer "F.Fab") (uuid %s) %s)' % (q(uid('fp')), ef))
    for t, x, y in notes:
        o.append('(fp_text user %s (at %s %s 0) (layer "F.SilkS") (uuid %s) (effects (font (size 0.8 0.8) (thickness 0.12))))' % (
            q(t), x, y, q(uid('fp'))))
    for num, x, y, w, h in pads:
        o.append('(pad %s smd roundrect (at %s %s) (size %s %s) (layers "F.Cu" "F.Mask") (roundrect_rratio 0.2) (uuid %s))' % (
            q(num), x, y, w, h, q(uid('pad'))))
    for r in raw:
        o.append(r % q(uid('pad')))
    for m in models:  # rev O: bryly 3D z hfpa_gen/models3d.py
        o.append('(model %s (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))' % q('${KIPRJMOD}/HF_PA.3dshapes/%s.wrl' % m))
    o.append('(embedded_fonts no))')
    return pretty('\n'.join(o))


def write_all(d):
    os.makedirs(d, exist_ok=True)
    fps = {
        'Wound_4Pad_Small': _fp(
            'Wound_4Pad_Small', 'Pola lutownicze pod mały transformator/TLT na rdzeniu dwuotworowym (np. BN-43-202). '
            'Piny 1-2 = uzwojenie/przewodnik pierwszy, 3-4 = drugi', 'transformer binocular tlt pads',
            [('1', -6, -4, 3.5, 4), ('2', -6, 4, 3.5, 4), ('3', 6, -4, 3.5, 4), ('4', 6, 4, 3.5, 4)],
            (-8.5, -7, 8.5, 7), (-9, -7.5, 9, 7.5), -8.5, 8.5,
            notes=[('1', -9.6, -4), ('2', -9.6, 4), ('3', 9.6, -4), ('4', 9.6, 4)]),
        'Coax_Line_4Pad': _fp(
            'Coax_Line_4Pad', 'Linia koncentryczna na tulejkach ferrytowych (TLT / balun): na każdym końcu kabla '
            'żyła i ekran na sąsiednich polach (5 mm), bez rozplatania ekranu. 1/3 = początek (kropka), 2/4 = koniec; '
            '1-2 = żyła, 3-4 = ekran', 'coax tlt balun pads',
            [('1', -10, -2.5, 4, 3.5), ('3', -10, 2.5, 4, 3.5), ('2', 10, -2.5, 4, 3.5), ('4', 10, 2.5, 4, 3.5)],
            (-13, -7, 13, 7), (-13.5, -7.5, 13.5, 7.5), -8.5, 8.5,
            notes=[('1', -13.2, -2.5), ('3', -13.2, 2.5), ('2', 13.2, -2.5), ('4', 13.2, 2.5)]),
        # rev I: balun T4 na jednej tulei mat. 43 OD 39 x dl. 22 mm (otwor 16,5 mm), lezacej osia wzdluz X;
        # kabel wychodzi z otworu na czolach, pola tuz za czolami (2,5 mm). Wysokosc ok. 40 mm nad plytka.
        'Coax_Sleeve_39x22': _fp(
            'Coax_Sleeve_39x22', 'Linia koncentryczna (balun) na jednej tulei ferrytowej OD 39 x 22 mm (otwór 16,5 mm), '
            'tuleja leży osią wzdłuż X, wysokość ok. 40 mm. Na każdym końcu kabla żyła i ekran na sąsiednich polach (5 mm). '
            '1/3 = początek (kropka), 2/4 = koniec; 1-2 = żyła, 3-4 = ekran. Tuleję przymocować (klej/opaska)',
            'coax balun sleeve ferrite pads',
            [('1', -13.5, -2.5, 4, 3.5), ('3', -13.5, 2.5, 4, 3.5), ('2', 13.5, -2.5, 4, 3.5), ('4', 13.5, 2.5, 4, 3.5)],
            (-11, -19.5, 11, 19.5), (-16, -20, 16, 20), -21, 21,
            notes=[('1', -13.5, -5.2), ('3', -13.5, 5.2), ('2', 13.5, -5.2), ('4', 13.5, 5.2)]),
        # rev K: rezerwacje miejsca jak w Forte 600 (SP6GK, knowledge_base/Forte-600-HF-RF-Amplifier, Forte_PA_lib.pretty),
        # numeracja padow nasza (bez zmian w schemacie). Wymiary rdzeni: karty Fair-Rite w review/datasheets/.
        # T1: Fair-Rite 2843000302 (BN43-302) 13,3 x 10,3 (dl. otworow) x 7,5 mm; obrys jak Forte Binocular_trafo_small 26 x 15.
        'Binocular_4Pad_26x15': _fp(
            'Binocular_4Pad_26x15', 'Transformator/TLT na rdzeniu dwuotworowym Fair-Rite 2843000302 (BN43-302, 13,3 x 10,3 x 7,5 mm), '
            'otwory wzdłuż X. Rezerwacja 26 x 15 mm jak Forte 600 (Binocular_trafo_small). '
            'Piny 1-2 = uzwojenie/przewodnik pierwszy, 3-4 = drugi', 'transformer binocular tlt pads BN43-302 2843000302',
            [('1', -10, -4, 5, 4.5), ('2', -10, 4, 5, 4.5), ('3', 10, -4, 5, 4.5), ('4', 10, 4, 5, 4.5)],
            (-12.8, -7.3, 12.8, 7.3), (-13, -7.5, 13, 7.5), -8.8, 8.8,
            notes=[('1', -6.6, -4), ('2', -6.6, 4), ('3', 6.6, -4), ('4', 6.6, 4)],
            fab=[(-5.15, -6.65, 5.15, 6.65)], models=['Binocular_BN43-302']),
        # T2/T3: jedna linia na 1 rdzeniu Fair-Rite 2643102002 (OD 25,9 x ID 12,8 x dl. 28,6 mm), rdzen lezy osia wzdluz X.
        # Forte TLT_Trafo rezerwuje 55 x 80 mm na dwie linie -> 55 x 40 mm na linie (T2 + T3 obok siebie = 55 x 80).
        'Coax_Core_2643102002': _fp(
            'Coax_Core_2643102002', 'Linia koncentryczna TLT na jednym rdzeniu Fair-Rite 2643102002 (mat. 43, OD 25,9 x ID 12,8 x '
            'dł. 28,6 mm), rdzeń leży osią wzdłuż X. Rezerwacja 55 x 40 mm (połowa Forte 600 TLT_Trafo 55 x 80). '
            'Na każdym końcu kabla żyła i ekran na sąsiednich polach. 1/3 = początek (kropka), 2/4 = koniec; 1-2 = żyła, 3-4 = ekran',
            'coax tlt ferrite core pads 2643102002',
            [('1', -22, -3.5, 6, 5), ('3', -22, 3.5, 6, 5), ('2', 22, -3.5, 6, 5), ('4', 22, 3.5, 6, 5)],
            (-17, -15.5, 17, 15.5), (-27.5, -20, 27.5, 20), -17.5, 17.5,
            notes=[('1', -22, -7.2), ('3', -22, 7.2), ('2', 22, -7.2), ('4', 22, 7.2)],
            fab=[(-14.3, -12.95, 14.3, 12.95)]),
        # rev N (szkic decyduje): T2/T3 - kazda linia przez PARE tulei Fair-Rite 2643102002 (OD 25,9 x dl. 28,6 mm)
        # obok siebie jak rdzen dwuotworowy, 3 zw. (szkic SO6OO_main_scheme.jpg). Osie tulei prostopadle do osi plytki (Y),
        # oba konce kabla wychodza z blizszego czola (od strony osi plytki): wejscie z lewego otworu, wyjscie z prawego;
        # petle na dalszym czole. Pady jak w rev M (pas miedzy T2 i T3): D_A nad osia, D_B pod osia, konce kabli T2 i T3
        # krzyzuja sie w powietrzu. Gorny = T2 (tuleje nad osia), dolny = T3 (lustro, 1<->3 i 2<->4 zamienione).
        **{n: _fp(
            n, 'Linia koncentryczna TLT 1:4 (Guanella): 3 zw. przez parę tulei Fair-Rite 2643102002 (mat. 43, OD 25,9 x '
            'ID 12,8 x dł. 28,6 mm) obok siebie, jak rdzeń dwuotworowy, osie tulei prostopadle do osi płytki (szkic '
            'SO6OO_main_scheme.jpg, rev N). Oba końce kabla z bliższego czoła: wejście z lewego otworu, wyjście z prawego; '
            'pętle na dalszym czole (rezerwacja 4,4 mm). Pady D_A (pin 1 obu linii) nad osią, D_B (pin 3) pod osią, '
            'końce kabli T2 i T3 krzyżują się w powietrzu (koszulka). 1-2 = żyła, 3-4 = ekran. ' + d,
            'coax tlt guanella binocular ferrite cores pads 2643102002',
            [(k, x, y, 5, 5) for k, (x, y) in P.items()],
            (-26.2, min(-15.9 * sg, 13.3 * sg), 26.2, max(-15.9 * sg, 13.3 * sg)),
            (-26.5, min(-20 * sg, 13.5 * sg), 26.5, max(-20 * sg, 13.5 * sg)), -18 * sg, -8 * sg,
            notes=[(k, x + (-3.4 if x < 0 else 3.4), y) for k, (x, y) in P.items()],
            fab=[(-25.9, min(-15.6 * sg, 13 * sg), 0, max(-15.6 * sg, 13 * sg)),
                 (0, min(-15.6 * sg, 13 * sg), 25.9, max(-15.6 * sg, 13 * sg))],
            raw=['(fp_line (start %s %s) (end %s %s) (stroke (width 0.1) (type dash)) (layer "F.Fab") (uuid %%s))' % (
                -12.95 if k in ('1', '3') else 12.95, 13 * sg, x, y) for k, (x, y) in P.items()] +
                ['(fp_circle (center %s %s) (end %s %s) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab") '
                 '(uuid %%s))' % (cx, 13 * sg, cx + 6.4, 13 * sg) for cx in (-12.95, 12.95)],
            models=['TLT_Para_2643102002_' + ('Gorny' if sg > 0 else 'Dolny')])
           for n, sg, d, P in (
               ('Coax_Core_2x2643102002_TLT_Gorny', 1, 'Wersja górna (T2, tuleje nad osią).',
                {'1': (-23.5, 16.5), '3': (-17, 23.5), '2': (24, 16.5), '4': (17, 23.5)}),
               ('Coax_Core_2x2643102002_TLT_Dolny', -1, 'Wersja dolna (T3, lustro górnej).',
                {'1': (-17, -23.5), '3': (-23.5, -16.5), '2': (17, -23.5), '4': (24, -16.5)}))},
        # T4: balun na 2 rdzeniach Fair-Rite 2643102002 obok siebie (jak dwuotworowy), osie wzdluz X; oba konce kabla
        # wychodza z prawego czola: poczatek z gornego rdzenia, koniec z dolnego. Pady i obrys jak Forte Trafo_623-2661102002.
        'Coax_Balun_2x2643102002': _fp(
            'Coax_Balun_2x2643102002', 'Balun 1:1: kabel koncentryczny przez 2 rdzenie Fair-Rite 2643102002 (mat. 43, OD 25,9 x '
            'dł. 28,6 mm) leżące obok siebie, osie wzdłuż X. Rezerwacja 55 x 55 mm, pady jak Forte 600 (Trafo_623-2661102002). '
            '1/3 = początek (kropka), 2/4 = koniec; 1-2 = żyła, 3-4 = ekran. Rdzenie przymocować (klej/opaska)',
            'coax balun ferrite cores pads 2643102002',
            [('1', 23, -19, 7, 10), ('3', 13, -19, 7, 10), ('2', 23, 19, 7, 10), ('4', 13, 19, 7, 10)],
            (-22, -26.5, 8.6, 26.5), (-27.5, -27.5, 27.5, 27.5), -24, 24,
            notes=[('1', 23, -25.5), ('3', 13, -25.5), ('2', 23, 25.5), ('4', 13, 25.5)],
            fab=[(-21, -25.9, 7.6, 0), (-21, 0, 7.6, 25.9)]),
        # rev O (szkic decyduje, decyzja uzytkownika 2026-12-08): balun T4 jak na szkicu - dwa rdzenie 2643102002 jeden nad
        # drugim, srodek footprintu na osi plytki, osie rdzeni wzdluz X (dlugi bok 51,8 mm wzdluz krotszego boku plytki).
        # 3 zw. RG142; oba konce kabla z lewego czola: poczatek (gorny otwor) -> pady 1/3 po lewej (OUT_A/OUT_B, symetrycznie
        # wokol osi), koniec (dolny otwor) -> kabel owija dolny rdzen i idzie wprost do gniazda J2 (rev P, jak na szkicu).
        'Coax_Balun_2x2643102002_Osiowy': _fp(
            'Coax_Balun_2x2643102002_Osiowy', 'Balun 1:1 wg szkicu SO6OO_main_scheme.jpg: 3 zw. kabla PTFE 50 ohm (RG142/RG303) przez '
            '2 rdzenie Fair-Rite 2643102002 (mat. 43, OD 25,9 x dł. 28,6 mm) jeden nad drugim, osie wzdłuż X, środek na osi '
            'płytki. Oba końce kabla z lewego czoła: początek z górnego otworu -> pady 1 (żyła) / 3 (ekran) po lewej; koniec '
            'z dolnego otworu (piny 2/4) -> kabel owija dolny rdzeń (rezerwacja do y +32) i biegnie do prawej krawędzi płytki, '
            'wprost do gniazda J2 na panelu (rev P, jak na szkicu; brak pól 2/4 na płytce). Rdzenie i kabel przymocować',
            'coax balun ferrite cores pads 2643102002 axial',
            [('1', -19, -5, 8, 7), ('3', -19, 5, 8, 7)],
            (-14.6, -26.2, 14.6, 26.2), (-24, -26.1, 24, 32.5), -28, 0,
            notes=[('1', -19, -9.6), ('3', -19, 9.6), ('WY -> J2 (panel)', 24, 34.5)],
            fab=[(-14.3, -25.9, 14.3, 0), (-14.3, 0, 14.3, 25.9)],
            raw=['(fp_line (start %s %s) (end %s %s) (stroke (width 0.1) (type dash)) (layer "F.Fab") (uuid %%s))' % seg
                 for seg in ((-14.3, 12.95, -21.3, 29.5), (-21.3, 29.5, 38, 29.5))],
            models=['Balun_2x2643102002_Osiowy']),
        'Wound_4Pad_Large_UNUSED': _fp(
            'Wound_4Pad_Large', 'Pola lutownicze (6x6 mm) pod TLT/balun/dławik bifilarny wysokiej mocy. '
            'Piny 1-2 = przewodnik 1 (kropka przy 1), 3-4 = przewodnik 2 (kropka przy 3)', 'tlt balun choke pads high power',
            [('1', -12, -8, 6, 6), ('2', 12, -8, 6, 6), ('3', -12, 8, 6, 6), ('4', 12, 8, 6, 6)],
            (-16, -12, 16, 12), (-16.5, -12.5, 16.5, 12.5), -13.5, 13.5,
            notes=[('1', -12, -12.2), ('2', 12, -12.2), ('3', -12, 12.2), ('4', 12, 12.2)]),
        'Wound_2Pad_Large': _fp(
            'Wound_2Pad_Large', 'Pola lutownicze (6x6 mm) pod dławik nawijany (toroid) wysokoprądowy, montaż pionowy. '
            'Obrys: Micrometals T106-26 po powłoce OD 27,43 x wys. 11,73 mm max + drut 1,5 mm2 -> ok. 30,5 x 15 mm',
            'choke toroid pads',
            [('1', -10, 0, 6, 6), ('2', 10, 0, 6, 6)],
            (-15.5, -8, 15.5, 8), (-16, -8.5, 16, 8.5), -9.5, 9.5,
            notes=[('1', -10, -4.2), ('2', 10, -4.2)], models=['Dlawik_T106-26_pionowo']),
        # Montaz w oknie PCB (rev H): tab na rozpraszaczu pod plytka, nozki przyciete i lutowane plasko na F.Cu.
        # TO-247-3L wg karty HT20340S s. 5-6: raster G 5,44; nozka F 1,2 (max 1,4); korpus A 16,1 x B 22,2 max.
        # Okno w PCB rysuje generator plytki (hfpa_pcb/placement.py): korpus + 0,5 mm.
        'TO-247-3_Cutout': _fp(
            'TO-247-3_Cutout', 'TO-247-3L w oknie PCB, tab (zrodlo) na rozpraszaczu pod plytka; nozki przyciete do ok. 7,5 mm '
            'i lutowane plasko na polach SMD (os nozek K = 2,35 mm nad spodem obudowy, czyli ok. 0,45 mm nad F.Cu przy '
            'plytce 1,6 mm). 1=G 2=S 3=D. Wymiary: karta HT20340S Rev1.1 s. 5-6', 'TO-247 cutout heatsink smd leads',
            [('1', 0, 0, 2.5, 5), ('2', 5.44, 0, 2.5, 5), ('3', 10.88, 0, 2.5, 5)],
            (-1.75, -3.0, 12.63, 3.0), (-3.0, -27.6, 13.9, 3.3), 4.3, -16,
            fab=[(-2.61, -27.23, 13.49, -5.03), (-0.6, -5.03, 0.6, 2.5), (4.84, -5.03, 6.04, 2.5), (10.28, -5.03, 11.48, 2.5)],
            models=['TO-247-3L_HT20340S']),
        # TO-220-2 (R1-R3, Bourns PWR220T-20, karta s. 2): raster 5,08; nozka 0,72; korpus 10,1 x 14,63
        # (tab 6,0 + obudowa 8,63), grubosc 4,0; os nozek ok. 2,25 mm od tylu; tab izolowany (2 kV AC).
        'TO-220-2_Cutout': _fp(
            'TO-220-2_Cutout', 'TO-220-2 (Bourns PWR220T-20) w oknie PCB, tab izolowany na rozpraszaczu pod plytka; nozki '
            '(0,72 mm, raster 5,08) przyciete i lutowane plasko na polach SMD (os nozek ok. 0,65 mm nad F.Cu). '
            'Wymiary: karta PWR220T-20 s. 2',
            'TO-220 cutout heatsink smd leads',
            [('1', 0, 0, 2.0, 4.0), ('2', 5.08, 0, 2.0, 4.0)],
            (-1.5, -2.5, 6.58, 2.5), (-2.9, -19.9, 8.0, 2.8), 3.8, -12,
            fab=[(-2.51, -18.39, 7.59, -3.76), (-0.36, -3.76, 0.36, 2.0), (4.72, -3.76, 5.44, 2.0)],
            models=['TO-220-2_PWR220T-20']),
        # rev L (spod PCB na plycie Cu 3 mm: zero miedzi innej niz GND na B.Cu, wszystko SMD).
        # J4/J5: Wurth 7466005R (WP-SMBU REDCUBE SMT, gwint M5 przelotowy, 70 A), karta rev 001.004 s. 1:
        # korpus O9 x 5 mm + kolnierz O6 x 1 mm w otworze NPTH O6,2; pole Cu O10 (pierscien 6,2..10).
        'WE_REDCUBE_7466005R': _fp(
            'WE_REDCUBE_7466005R', 'Zacisk SMD Wurth 7466005R (REDCUBE SMT, gwint M5 przelotowy, 70 A, 2,2 N*m). Pole Cu O10 '
            'z otworem niemetalizowanym O6,2 na kolnierz (1 mm, nie wystaje pod PCB 1,6 mm). Sruba: wkrecenie max 5,5 mm '
            'od gory zacisku (plyta Cu pod PCB). Wymiary: karta Wurth 7466005R rev 001.004 s. 1',
            'wurth redcube smt m5 terminal power',
            [], (-5.6, -5.6, 5.6, 5.6), (-5.75, -5.75, 5.75, 5.75), -6.8, 6.8,
            fab=[(-4.5, -4.5, 4.5, 4.5)], attr='smd allow_soldermask_bridges',
            raw=['(pad "1" smd circle (at 0 0) (size 10 10) (layers "F.Cu" "F.Mask") (uuid %s))',
                 '(pad "" np_thru_hole circle (at 0 0) (size 6.2 6.2) (drill 6.2) (layers "*.Cu") (uuid %s))']),
        # C48: Panasonic EEVFK1K471M (FK, K16: O18 x 16,5, A = B = 19,0), pola wg karty FK (10-Feb-26) s. 2,
        # "Standard products", K16: a = 6,0 (przerwa), b = 7,9 (dlugosc), c = 2,5 (szerokosc). Pin 1 = (+).
        'CP_Elec_18x16.5_Panasonic_K16': _fp(
            'CP_Elec_18x16.5_Panasonic_K16', 'Elektrolit SMD Panasonic FK, rozmiar K16 (O18 x 16,5 mm, podstawa 19 x 19). '
            'Pola wg karty FK s. 2: a = 6,0, b = 7,9, c = 2,5 mm. Pin 1 = (+)',
            'capacitor electrolytic smd panasonic fk K16',
            [('1', -6.95, 0, 7.9, 2.5), ('2', 6.95, 0, 7.9, 2.5)],
            (-9.5, -9.5, 9.5, 9.5), (-11.4, -10.0, 11.4, 10.0), -10.8, 10.8,
            notes=[('+', -10.6, -2.6)],
            fab=[(-9.0, -9.0, 9.0, 9.0)],
            silk=[(-9.6, -9.6, 9.6, -9.6), (-9.6, 9.6, 9.6, 9.6), (-9.6, -9.6, -9.6, -1.9), (-9.6, 1.9, -9.6, 9.6),
                  (9.6, -9.6, 9.6, -1.9), (9.6, 1.9, 9.6, 9.6), (-9.6, -6.0, -6.0, -9.6)],
            models=['CP_Panasonic_FK_K16']),
        # J3: pola pod przewody (+12V, PTT, GND) zamiast zacisku THT; przewod odciazony (opaska/klej).
        'Wire_Pads_3x_SMD': _fp(
            'Wire_Pads_3x_SMD', 'Pola SMD pod przylutowanie 3 przewodow (1 = +12V, 2 = PTT, 3 = GND), raster 5,08 mm; '
            'przewody odciazyc (opaska/klej)', 'wire pads smd',
            [('1', -5.08, 0, 3.0, 5.0), ('2', 0, 0, 3.0, 5.0), ('3', 5.08, 0, 3.0, 5.0)],
            (-7.0, -3.0, 7.0, 3.0), (-7.5, -5.2, 7.5, 3.5), 4.6, 4.6,
            notes=[('+12', -5.08, -4.0), ('PTT', 0, -4.0), ('GND', 5.08, -4.0)]),
        # rev Q: J4 = AMASS XT60PT-M (gniazdo XT60 meskie SMD, poziome), karta AMASS V1.2 (review/datasheets/Amass_XT60PT-M.pdf).
        # Wymiarowane w karcie: korpus 22,7 x 15,5 x 8,4; styki co 7,2; zatrzaski 2 x 0,5 x 1,6, wystaja 1,5 mm,
        # rozstaw 13,4, 10,35 od czola; pola lutownicze styków od 20,8 od czola. Karta NIE podaje land patternu:
        # obrys pol lutowniczych (ok. 5,7 x 3,5 mm) zmierzony ze skali rysunku (31,7 px/mm, sprawdzone na 5 wymiarach,
        # zgodnosc ok. 1 %); pady SMD z zapasem ok. 0,6 mm na strone. Zatrzaski: szczeliny NPTH (plyta 1,6 > 1,5 mm,
        # nie wychodza na spod). Orientacja 0 st.: czolo (wtyk) w strone +x; pad 2 (-, gniazdo ze scietymi naroznikami) u gory,
        # pad 1 (+, gniazdo prostokatne) u dolu. Rev T4 (2026-12-11): zamienione 1<->2 po sprawdzeniu probki przez uzytkownika
        # (uwaga Gemini R4-001); wczesniej (rev Q) bylo odwrotnie i +50 V trafialo na styk '-' wtyku.
        # Na PCB czolo wystaje 5 mm poza obrys (do obudowy); sitodruk konczy sie 5,75 mm przed czolem.
        'AMASS_XT60PT-M': _fp(
            'AMASS_XT60PT-M', 'Gniazdo XT60 meskie SMD AMASS XT60PT-M (45 A, 500 V DC). 1 = + (u dolu, gniazdo prostokatne), 2 = - (u gory, sciete narozniki). Czolo w strone +x. '
            'Pola lutownicze ze skali rysunku karty V1.2 (karta nie podaje land patternu): sprawdzic z probka przed zamowieniem',
            'xt60 amass connector power smd',
            [('1', -6.75, 3.6, 7.1, 4.4), ('2', -6.75, -3.6, 7.1, 4.4)],
            (-11.35, -7.75, 11.35, 7.75), (-11.6, -8.0, 11.6, 8.0), -9.0, 9.0,
            notes=[('+', -12.6, 3.6), ('-', -12.6, -3.6)],
            fab=[(-9.45, -5.35, -3.7, -1.9), (-9.45, 1.9, -3.7, 5.35)],
            silk=[(-11.5, -7.9, -11.5, 7.9), (-11.5, -7.9, 5.6, -7.9), (-11.5, 7.9, 5.6, 7.9)],  # do krawedzi PCB (czolo 5 mm za obrysem)
            raw=['(pad "" np_thru_hole oval (at 1.0 -6.7) (size 1.8 0.8) (drill oval 1.8 0.8) (layers "*.Cu" "*.Mask") (uuid %s))',
                 '(pad "" np_thru_hole oval (at 1.0 6.7) (size 1.8 0.8) (drill oval 1.8 0.8) (layers "*.Cu" "*.Mask") (uuid %s))'],
            models=['XT60PT-M_AMASS']),
        # rev R: J5 PTT, Same Sky (CUI) SJ-3523-SMT-TR. Pola i otwory 1:1 z biblioteki KiCad
        # Connector_Audio:Jack_3.5mm_CUI_SJ-3523-SMT_Horizontal (zgodne z karta SJ-352X-SMT 04/2025, widok obrocony o 180 st.).
        # Nos O5 (2,5 mm) w strone -y. Na PCB czolo nosa 5 mm poza obrysem, plytka ma wystep do y = -5,2 (0,5 mm przed polem S);
        # sitodruk tylko na plytce (y >= -4,3).
        'Jack_3.5mm_SJ-3523-SMT_Edge': _fp(
            'Jack_3.5mm_SJ-3523-SMT_Edge', 'Gniazdo jack 3,5 mm stereo SMD Same Sky SJ-3523-SMT-TR (T = tip, R = ring, '
            'S = sleeve). Geometria pol z biblioteki KiCad Jack_3.5mm_CUI_SJ-3523-SMT_Horizontal; nos w strone -y, '
            'krawedz PCB w y = -5,2', '3.5mm audio jack stereo smd same sky cui',
            [], (-3.0, -6.0, 3.0, 8.5), (-5.6, -9.0, 5.6, 9.0), 10.0, 11.2,
            fab=[(-2.5, -8.5, 2.5, -6.0)],
            silk=[(-3.1, -2.3, -3.1, 4.2), (-3.1, 7.4, -3.1, 8.6), (-3.1, 8.6, 3.1, 8.6), (3.1, -0.3, 3.1, 8.6),
                  (3.1, -4.3, 3.1, -2.9)],
            raw=['(pad "" np_thru_hole circle (at 0 -2.5) (size 1.7 1.7) (drill 1.7) (layers "*.Cu" "*.Mask") (uuid %s))',
                 '(pad "" np_thru_hole circle (at 0 4.5) (size 1.7 1.7) (drill 1.7) (layers "*.Cu" "*.Mask") (uuid %s))',
                 '(pad "R" smd rect (at 3.7 -1.6) (size 2.8 2.2) (layers "F.Cu" "F.Mask" "F.Paste") (uuid %s))',
                 '(pad "S" smd rect (at -3.7 -3.6) (size 2.8 2.2) (layers "F.Cu" "F.Mask" "F.Paste") (uuid %s))',
                 '(pad "T" smd rect (at -3.7 5.8) (size 2.8 2.8) (layers "F.Cu" "F.Mask" "F.Paste") (uuid %s))'],
            models=['Jack_3.5mm_SJ-3523-SMT']),
        'Coax_Pigtail_Pads': _fp(
            'Coax_Pigtail_Pads', 'Pola pod przylutowanie kabla koncentrycznego: 1 = żyła, 2 = ekran (dwa pola), odstęp 2,5 mm',
            'coax pigtail',
            [('1', 0, 0, 3, 5), ('2', 0, -7, 6, 4), ('2', 0, 7, 6, 4)],  # rev N: odstep zyla-ekran 2,5 mm (RF 245 V)
            (-4, -9.5, 4, 9.5), (-4.5, -10, 4.5, 10), -11, 11),
    }
    for n, t in fps.items():
        if n.endswith('_UNUSED'):
            continue
        open(os.path.join(d, n + '.kicad_mod'), 'w', encoding='utf-8').write(t)
