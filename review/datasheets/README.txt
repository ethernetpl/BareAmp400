Wrzuc tutaj datasheety (PDF). Nazwa pliku = MPN. Bez nich recenzja pinow i napiec jest niewiarygodna.

WYMAGANE (bez nich nie startuj):
  HT20340S.pdf        (Holto; TO-247-3L, VGS -5..+10 V, Vdd 50 V, VGS(th), aplikacja 40,68 MHz)
  L7805CV.pdf         (ST; pinout TO-220, dropout, zachowanie przy diodzie w nozce GND)
  IRF9520NPBF.pdf     (Infineon; pinout TO-220AB, VGS(th), VGS max)

ZALECANE:
  1N4148W.pdf
  PWR220T-20 (Bourns; moc i radiator dla R1-R3)
  3296W (Bourns; trymery RV1/RV2, moc)
  nota o rdzeniach: Fair-Rite 2843002402 / mat. 43 i 61, Micrometals T106-26 (dla L1/L2 i T1-T4)

Limit paczki: skrypt dolacza do ok. 12 MB PDF-ow. Jesli datasheet jest bardzo duzy,
wytnij tylko strony z parametrami granicznymi, pinoutem i aplikacja.

STAN (2026-12-06, przed runda 4):
  OK  HT20340S_datasheet_product Rev1.1.pdf  (Holto; obudowa s. 5-6)
  OK  l7805cv.pdf                            (ST DS0422 Rev 38; pinout TO-220: 1=IN 2=GND/tab 3=OUT, CI 0,33 uF)
  OK  IRF9520NPBF.PDF                        (Infineon)
  OK  PWR220T-20.pdf                         (Bourns; tab izolowany 2 kV AC, Rthj 6,5 C/W, wymiary s. 2)
  OK  T106-26-DataSheet.pdf                  (Micrometals; AL 93 nH/zw2, OD 27,43 max, wys. 11,73 max)
  OK  3296.pdf                               (Bourns 3296; 0,5 W @ 70 C, 1/3 = konce, 2 = suwak)
  ??  rdzen-ferrytowy-mat43-2643251002.pdf   (strona sklepu, nie karta Fair-Rite; dla ktorego elementu?)
  BRAK  1N4148W, BN-43-202 / 2843002402 (T1), rdzenie T2/T3 (mat. 61/43)

STAN (2026-12-08, rev K, rdzenie wg Forte 600 / SP6GK):
  OK  1n4148w.pdf                (Diotec 1N4148W, SOD-123F; IFAV 150 mA, VRRM 100 V) -> D1-D3, footprint D_SOD-123F
  OK  FairRite_2843000302.pdf    (rysunek: 13,3 x 10,3 x 7,5 mm, otwory 2x 3,8 mm) -> T1 (BN43-302)
                                 strona produktu: mat. 43, 2,6 g, Z typ. 110 ohm @25 MHz, 161 ohm @100 MHz
  OK  FairRite_2643102002.pdf    (rysunek: OD 25,9 x ID 12,8 x dl. 28,6 mm) -> T2, T3 (po 1 rdzeniu), T4 (2 rdzenie)
                                 strona produktu: mat. 43, 55 g, Z typ. 87 ohm @10 MHz, 135 @25 MHz, 204 @100 MHz
  --  rdzen-ferrytowy-mat43-2643251002.pdf  nieuzywany od rev K (T4 juz nie na tulei 39 x 22)
  Uwaga: karty "part-models" Fair-Rite to tylko rysunek wymiarowy; AL/Ae/le nie sa w nich podane
  (dane materialu 43: https://fair-rite.com, "43 Material Data Sheet").
  BRAK (opcjonalnie): C48 (elektrolit 470u/100V), C49/C50 (390p C0G >=500V 1210), R4-R7 (2512/2816), TDK C3225C0G2J103J.

STAN (2026-12-08, przejscie spodu PCB na SMD - plyta Cu pod calym PCB):
  OK  Bourns_3269.pdf     (3269 1/4" SMD trimmer; 0,25 W @ 85 C; wersja W pionowa) -> RV1/RV2 zamiast 3296W
  OK  IRF9520NSPBF.pdf    (IRF9520NS/L PbF, D2Pak i TO-262; tabele elektryczne jako obrazy) -> Q3 zamiast TO-220
  OK  l7805cv.pdf         obejmuje D2PAK (L7805CD2T-TR) -> U1
  OK  Wurth_7466005R.pdf  (WP-SMBU REDCUBE SMT, rev 001.004, 2022-02-09) -> J4/J5: korpus O9 x 5 mm + kolnierz O6 x 1 mm
                          w otworze NPTH O6,2; pole Cu O10; gwint M5 przelotowy (6 mm); 70 A; 2,2 N*m
                          UWAGA: kolnierz 1 mm < PCB 1,6 mm (koniec gwintu 0,6 mm nad plyta Cu). Sruba: wkrecenie
                          <= 5,5 mm od gory zacisku (dlugosc sruby <= grubosc oczka + podkladki + 5,5 mm).
  OK  Panasonic_FK_EEVFK1K471M.pdf  (FK series catalog, 10-Feb-26) -> C48: EEVFK1K471M 470 uF / 80 V, O18 x 16,5 (K16),
                          ripple 917 mA (100 kHz, 105 C), Z 0,153 ohm, 2000 h; pola wg karty s. 2: a = 6,0, b = 7,9, c = 2,5 mm
                          (KiCad CP_Elec_18x17.5 to Vishay, inne pola -> wlasny footprint). Alternatywa 100 V: EEVFK2A331M 330 uF.

STAN (2026-12-09, rev Q - zasilanie 50 V przez XT60):
  OK  Amass_XT60PT-M.pdf  (AMASS XT60PT-M, karta V1.2, zrodlo: TME) -> J4 (zamiast J4/J5 Wurth 7466005R, nieuzywane od rev Q)
                          gniazdo XT60 meskie SMD poziome; 45 A ciagle / 60 A chwilowo, 500 V DC, 0,5 mOhm; korpus 22,7 x 15,5 x 8,4;
                          styki co 7,2; zatrzaski 2 x 0,5 x 1,6 mm, wystaja 1,5 mm, rozstaw 13,4, 10,35 od czola.
                          UWAGA: karta NIE podaje land patternu - pola lutownicze zmierzone ze skali rysunku (sprawdzic z probka).
                          Polaryzacja (rev T5, sprawdzona na probce): + = gniazdo prostokatne (patrzac na czolo, plytka na dole: lewe), - = sciete narozniki.

STAN (2026-12-09, rev R - +12 V przez XT60, PTT przez jack 3,5 mm):
  OK  Amass_XT60PT-M.pdf  -> takze J3 (+12V), ta sama karta co J4.
  OK  SameSky_SJ-352x-SMT.pdf  (Same Sky / CUI SJ-352X-SMT, 04/2025, zrodlo: sameskydevices.com, link z TME SJ3523SMTTR) -> J5 PTT
                          jack 3,5 mm stereo SMD, 1 A / 12 V DC; korpus 6 x 14,5 x 5, nos O5 dl. 2,5; piny 1 = sleeve, 2 = tip,
                          3 = ring (SJ-3523: bez pinu 4). Pola z biblioteki KiCad Jack_3.5mm_CUI_SJ-3523-SMT_Horizontal,
                          zgodne z "Recommended PCB Layout" karty (obrot 180 st.).

STAN (2026-12-11, rev T2 - zamienniki czesci niedostepnych):
  OK  Vishay_IRF9520SPBF.pdf          (Vishay 91075, S11-1050 Rev. C) -> Q3: VGS(th) -2,0...-4,0 V, VGS +-20 V, D2PAK G-D(tab)-S
  OK  Murata_GRM3195C2A103JA01D.pdf   (karta czesci Murata) -> C1-C4 10 nF C0G 100 V 1206
  OK  (pobrane przez uzytkownika 2026-12-11):
  OK  KEMET_C1210W104KCRACTU.pdf      (karta czesci) -> C13/C15: 100 nF X7R 500 V 1210, ArcShield FlexTerm, 3,3 x 2,6 x 2,1 mm
  OK  KEMET_C1034_X7R_HV_ArcShield.pdf (karta serii C13/C15)
  OK  KEMET_C1002_X7R_C1206C103JARACTU.pdf (seria KEMET X7R) -> C14/C16
  OK  TDK_MLCC_midvoltage_C3225C0G2J103G125AA.pdf (katalog TDK mid-voltage) -> C17-C40
  OK  KEMET_C1080_C0G_HV_AUTO_C1210C391KDGACAUTO.pdf (C1080, 2/25/2025) -> C49/C50; kod s. 2: 1210, 391 = 390 pF, K = 10 %,
      D = 1000 V, G = C0G, C = matowa cyna
  OK  Ohmite_TBH25.pdf                (TBH, 25 W TO-220; wymiary s. 2) -> R2
  OK  TE_CRGP_CRGP2512F56R.pdf        (9-1773463-9 Rev. B 02/2025) -> R4/R5: CRGP2512 2 W @ 70 C (liniowo do 0 przy 155 C),
      500 V, 6,35 x 3,20 x 0,55 mm. Przy 15 W sterowania (1,6 W = 80 %) otoczenie R4/R5 <= ok. 87 C; przy 12 W (1,28 W) <= ok. 100 C
  OK  Panasonic_ERJ8BQ.pdf            -> R10-R13
  OK  KOA_RK73H.pdf                   -> R20
