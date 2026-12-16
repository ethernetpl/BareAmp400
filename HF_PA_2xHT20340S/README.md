# HF_PA_2xHT20340S – wzmacniacz KF push-pull 2× HT20340S (rev. T8)

> **Pochodzenie projektu:** płytka PCB i cały projekt powstały na bazie schematu krótkofalowca Eugene **SO6OO** (odręczny szkic `main_scheme/SO6OO_main_scheme.jpg`, schemat główny projektu).

Schemat w KiCad 10, wierne odwzorowanie odręcznego szkicu. Jedyny dodatek względem szkicu to
rezystory bramkowe 2×4,7 Ω równolegle przy każdej bramce (R10‖R11, R12‖R13).

Rev. T (2026-12-10, decyzja użytkownika; rev S z przekaźnikami porzucona na branchu `przekazniki-tr`):
* 3 gniazda JST PH 2,0 mm SMD boczne (S2B-PH-SM4-TB) na diody LED w obudowie; diod na płytce nie ma.
  Pin 1 = anoda (przez rezystor na płytce), pin 2 = GND. Wtyk: PHR-2 + styki SPH-002T-P0.5S.
* J6 + R18 4,7 kΩ 0805: zielona, +12V (za D3, ok. 2 mA).
* J7 + R19 22 kΩ 1206: zielona, +50V (ok. 2,2 mA, 105 mW = 42 % mocy rezystora).
* J8 + R20 1,8 kΩ 0805: czerwona, TX: z BIAS_RAIL (dren Q3, ok. 5,6 V tylko przy PTT). Linia PTT radia bez zmian
  (dioda z +12V do PTT podnosiłaby linię SEND radia do ok. 11 V przy RX).
* Prądy liczone dla VF ok. 2 V; przy innych diodach dobrać rezystory. Zwarcie kabla lub zamiana gniazd: najwyżej kilka mA.
* Na PCB: Update PCB from Schematic i ręczne rozmieszczenie (generator PCB zamknięty).
* PCB 228,34 × 120 mm (+ występ 1,7 × 13 mm pod J5). Po zmianach użytkownika (H6 przy Q2, H10 usunięty) przelotki GND
  uzupełnione `tools/rev_t_vias.py` (362).
* Płyta Cu 3 mm (Dwgs.User, `tools/rev_t_plate.py`, `review/plyta_cu_rev_T.dxf`): obrys = obrys PCB, naroża R3;
  12 × Ø3,4 pod śruby M3 w osiach H2–H9, H11–H14; 5 × Ø3,4 pod śruby M3 przez taby Q1/Q2 i R1–R3 (TO-247: Ø3,6
  14,78 mm nad dolną krawędzią korpusu wg biblioteki KiCada, karta HT20340S nie podaje; TO-220: karta PWR220T-20 s. 2);
  6 × Ø3 prześwitu pod kołki J3/J4/J5. **Otwory w tabach Q1/Q2 sprawdź na prawdziwym tranzystorze przed wierceniem.**
* Bryła 3D J6–J8 (`HF_PA.3dshapes/JST_PH_S2B-PH-SM4-TB.wrl`, karta `review/datasheets/JST_ePH.pdf` s. 2 i 4);
  plik .step z biblioteki KiCada nie istnieje, model dopisuje `tools/model_jst_ph.py`.
Rev. T1 (2026-12-10): tylko pola zakupowe, bez zmian elektrycznych (netlista identical, UUID bez zmian).
* Pola MPN (= numer zamówieniowy sklepu: symbol TME, gdy brak w TME – DigiKey), Producent, Sklep, Link, Zakup
  z tabeli `BUY` w `hfpa_gen/gen.py`; na PCB przepisane `tools/pcb_fields.py` (dla iBOM); arkusz
  `BOM/HF_PA_2xHT20340S_zakupy.xlsx` z `tools/make_bom_xlsx.py`.
* Do decyzji: IRF9520NSPBF (Q3) wycofany; PWR220T-20 (R1–R3) nie znaleziony w TME/DigiKey; 390 pF C0G 1210 ≥ 500 V
  (C49/C50) brak w TME; 10 Ω 3 W tylko w 2512 (footprint 2816); C1–C4, C13–C16, R4/R5, R10–R13, R20 brak na stanie TME.
Rev. T8 (2026-12-13, tylko pola zakupowe schematu; netlista identical, ERC/PCB bez zmian): tańsze zamienniki z
`review/zamienniki.xls` sprawdzone w TME/Mouser (ocena w `review/log.md`): C14/C16, C17–C40 (Yageo C0G 630 V, Mouser),
C42–C47, C49/C50 (AVX C0G 500 V), D1–D3, R14, R18, R20, U1 (onsemi MC7805CD2TG), J1 (XINYA R-807); RV1/RV2 do Mouser.
Arkusz `BOM/HF_PA_2xHT20340S_zakupy.xlsx`: jeden wiersz na część, kolumny Ilość (do zamówienia z minimum i progami
sklepu), Cena jedn., Cena i Uwaga (wysyłka / zamiennik); ceny w `tools/bom_ceny.py`. Na PCB pola zakupowe
(iBOM) zaktualizują się po Update PCB from Schematic albo `tools/pcb_fields.py`.
Rev. T7 (2026-12-12, tylko PCB, `tools/rev_t7_vias.py`, konsultacja Gemini `review/consult_vias.json`): **żadnej przelotki
w padach SMD**. Q1.2/Q2.2: 4 przelotki z padu źródła → blok 2×2 pod padem (1,7 mm od drenu), kolumna obok padu odsunięta
do 0,29 mm; R1.2, R3.2, J1.2, T1.2 – przelotki tuż za padem; J6.2 przelotka −0,2 mm. Wpływ na indukcyjność źródła
+0,03–0,04 nH (≈ 0,008 Ω przy 30 MHz; źródłem jest głównie tab na płycie Cu) – pomijalny. VIPPO niepotrzebne.

Rev. T6 (2026-12-11, tylko PCB, `tools/rev_t6_fixes.py`): uwagi rundy 5 – szersza strefa +50V do J4, przelotki przy C50,
groble maski C14/C16/C49.

Rev. T5 (2026-12-11, tylko footprint i PCB, schemat bez zmian): **polaryzacja XT60 J3/J4 odwrócona** (uwaga Gemini R4-001,
potwierdzona przez użytkownika na próbce). Footprint AMASS_XT60PT-M: pad 1 (+) = gniazdo prostokątne (u dołu przy 0°),
pad 2 (−) = ścięte narożniki. PCB (`tools/rev_t5_xt60.py`): pady i znaki +/− zamienione w J3/J4, strefa +50V w kształcie L
do nowego J4.1, przelotki GND przy J4.2/J3.2, D3 obrócona o 180°. Stara płytka (rev Q–T4) podałaby −50 V na C48 i Q1/Q2.

Rev. T4 (2026-12-11, tylko PCB, `tools/rev_t4_fixes.py`): R14/C45 poza drogą wtyku J6 (R4-002), przelotki GND poza padami
C13/C15/C47/C49/C50 (R4-004).

Rev. T3 (2026-12-11, decyzja użytkownika): R4/R5 60,4 Ω → **56 Ω** (TE CRGP2512F56R, 2 W 2512, Mouser), bo 60,4 Ω ≥ 2 W
nie ma na stanie. Obliczenie (tłumik + T1 4:1 + R4‖R5 ‖ C3–R6–R7–C4, bez Ciss): obciążenie bramek 12,1 → 11,7 Ω,
napięcie bramek −0,14 dB, szczyt VGS przy 15 W o ok. 0,1 V niższy (14 MHz: 9,0 → 8,9 V), moc w R4/R5 +4 % (15 W, 1,8 MHz:
1,53 → 1,60 W = 80 % z 2 W), WFS wejścia bez zmian (≤ 1,19). Netlista bez zmian; PCB: wartość i pola przez
`tools/pcb_fields.py` (teraz także Value), DRC 0, geometria bez zmian. Uwaga przy okazji: na 1,8 MHz reaktancja C3/C4
podnosi szczyt VGS (15 W: ok. 9,7 V; 20 W: ok. 10,7 V > +10 V), więc na 160 m sterowanie trzymać ok. 12 W.

Rev. T2 (2026-12-11): zamienniki części niedostępnych, stany sprawdzone w przeglądarce (TME, gdy brak: Mouser). Bez zmian
elektrycznych w netliście (identical True, ERC 0, DRC 0, geometria PCB bez zmian; pola zakupowe i Spec R10–R13 na PCB
przez `tools/pcb_fields.py`).
* C1–C4 Murata GRM3195C2A103JA01D; C13/C15 KEMET C1210W104KCRACTU (500 V); C14/C16 KEMET C1206C103JARACTU (TME).
* C17–C40 TDK C3225C0G2J103G125AA (2 %), C49/C50 KEMET C1210C391KDGACAUTO (390 pF C0G 1000 V 1210), T1 Fair-Rite 2843000302 (Mouser).
* Q3 Vishay IRF9520SPBF (TME) zamiast wycofanego IRF9520NSPBF: karta Vishay 91075 – VGS(th) −2,0…−4,0 V, VGS ±20 V, D²PAK G-D-S.
* R1/R3 Bourns PWR220T-20-2200J (5 %), R2 Ohmite TBH25P24R0JE 24 Ω 25 W TO-220 (Mouser): karta TBH – korpus 9,91–10,41 ×
  14,5–15,0 mm, otwór 2,65–3,05 mm od góry; przy otworze w osi śruby płyty Cu mieści się w oknie PCB (zapas ≥ 0,29 mm).
* R10–R13 Panasonic ERJ8BQF4R7V (grubowarstwowy 0,5 W; cienkowarstwowych brak na stanie), R20 KOA RK73H2ATTD1801F.
* R6/R7: 2512 3 W (Royal Ohm) na polach 2816 – końcówki 2512 (2,5–3,2 mm od środka) leżą w polu 2816 (1,0–4,0 mm).
* R4/R5: rozstrzygnięte w rev T3 (56 Ω).
* Arkusz `BOM/HF_PA_2xHT20340S_zakupy.xlsx` przebudowany; iBOM (BOM/ibom.html) do odświeżenia przez użytkownika.
Wersja A (`HF_PA_600W`: 1:9, bifilar, AO3401A, opcje z Forte) nie jest już aktualna.
Rev. C względem rev. B: kondensatory przy trymerach (C46, C47) mają 10 nF zamiast 100 nF.

Rev. G względem rev. F (runda 1 recenzji, decyzje użytkownika z 2026-12-06):
* R15 10 kΩ → 1 kΩ. Przy PTT = 0 V: VGS(Q3) = −(5,65 − 0,6) · 47/48 ≈ −4,9 V (przy VO min 4,75 V
  ok. −4,65 V). Poprzednio −4,2 V (najgorzej −3,9 V), a IRF9520N ma VGS(th) od −2,0 do −4,0 V
  (karta, ID = −250 µA). Wcześniejsza wartość „≈ −5 V” w tym README była błędna.
* C45 10 nF przepięty z bramka–masa na bramka–źródło Q3 (V_BIAS_IN). Przy C45 do masy włączenie +12 V
  otwierało Q3 na ok. 0,5 ms (τ = 47 kΩ · 10 nF) także w RX; teraz bramka nadąża za źródłem.
* C41 10 nF → 330 nF (wejście L7805, CI = 0,33 µF wg karty katalogowej).
* D3 1N4148W szeregowo w +12V (J3.1 → anoda, katoda → +12V): ochrona przed odwrotną polaryzacją.
  Prąd ok. 15 mA (U1 Iq + trymery). Parametry IF/IFSM potwierdzić w karcie 1N4148W.
* C48 100 µF → 470 µF / 100 V (Ø18 mm, raster 7,5 mm), jak C15 470 µF w płytce EVB HT20340S.
* Tłumik −4 dB zostaje (decyzja użytkownika); sterowanie ograniczyć do 12–15 W (uwaga 6 na schemacie).
* netlista: 33 sieci (nowa N$J3.1), 85 elementów.

Rev. F v2: pliki projektu są identyczne z rev. F. Paczka zawiera dodatkowo generator `hfpa_gen/`
(skrypty Python, z których powstał projekt), który odtwarza te pliki bajt w bajt. Opis jest w
`hfpa_gen/README.md`.

Rev. F względem rev. E (po audycie rev. E):
* R16/R17 390 Ω (0805) w szereg z trymerami RV1/RV2 od strony szyny BIAS. Maksymalne napięcie
  na suwaku wynosi teraz ok. 5,65 V · 1000/1390 ≈ 4,1 V zamiast pełnych 5,65 V. Dla HT20340S
  (VGS(th) do 2,9 V) to wciąż wystarcza na Iq 0,6 A, a wykluczone jest podanie na bramki napięcia
  dającego lawinowy prąd drenu, gdy trymer stoi przy pierwszym uruchomieniu w górnym położeniu;
* C48 100 µF / 100 V (elektrolit THT, Ø12,5 mm) przy J4, między +50V a GND. Bez rezystora
  szeregowego: ESR zwykłego elektrolitu (ok. 0,1–0,3 Ω) wystarcza do wytłumienia rezonansu
  ceramiki z indukcyjnością przewodów. Rezystor 2,2–3,3 Ω odebrałby kondensatorowi zdolność
  dostarczania impulsów prądu 15–20 A;
* etykiety BIAS_A, BIAS_B i PTT na krótkich poziomych odcinkach (nie nachodzą na R8/R9/D2);
  TLT_OA i TLT_OB na końcach magistral banków (nie nachodzą na C17/C29); odsunięte PWR_FLAG od +12V
  i od +50V/GND;
* netlista: 32 sieci, 84 elementy, wszystkie z footprintem.

Rev. E względem rev. D (po audycie końcowym):
* sieci +50V_A i +50V_B połączone we wspólną sieć **+50V**. Oba dławiki (L1 „A”, L2 „B”) zostają osobne,
  każdy z własnym odsprzęganiem, ale zasilanie jest jedno. Wejście zasilania to J4 (+50V) i J5 (GND),
  dawne trzy zaciski zastąpiono dwoma. Na schemacie przy TLT i przy zaciskach są ramki ostrzegawcze;
* uzupełnione moce rezystorów w BOM (R8, R9, R14, R15, RV1, RV2);
* netlista: 30 sieci, wszystkie elementy mają przypisany footprint.

Rev. D względem rev. C (po recenzji), netlista bez zmian, 31 sieci:
* jedna flaga PWR_FLAG na GND (przy J6); usunięta druga przy J3;
* cały rysunek przesunięty o 7,62 mm w prawo, tak że nagłówki, J1 i J3 mieszczą się w ramce A3;
* etykiety BIAS_A, BIAS_B i PTT na końcach pionowych przewodów obrócone wzdłuż przewodu;
  pola J3 przeniesione nad złącze;
* banki kondensatorów (C5–C12, C17–C40) w rozstawie 6,35 mm, oznaczenia w odstępach między elementami;
* nowy footprint `HF_PA:Coax_Line_4Pad` dla T2, T3 i T4: na każdym końcu kabla żyła i ekran na
  sąsiednich polach (5 mm), bez rozplatania ekranu. `Wound_4Pad_Large` usunięty.

## Pliki

| Plik | Opis |
|---|---|
| `HF_PA_2xHT20340S.kicad_pro` | projekt: otwórz w KiCad 10 |
| `HF_PA_2xHT20340S.kicad_sch` | schemat, 1 arkusz A3 |
| `HF_PA.kicad_sym`, `sym-lib-table` | symbole projektu (HT20340S, TLT, L7805, IRF9520N …) |
| `HF_PA.3dshapes/` | bryły 3D (VRML) elementów nawijanych i C48, z `hfpa_gen/models3d.py` (rev O) |
| `HF_PA.pretty/`, `fp-lib-table` | footprinty: T1 (`Binocular_4Pad_26x15`), linie TLT T2–T3 (rev N: `Coax_Core_2x2643102002_TLT_Gorny` / `_Dolny`; `Coax_Core_2643102002` nieużywany), balun T4 (rev O: `Coax_Balun_2x2643102002_Osiowy`; `Coax_Balun_2x2643102002` nieużywany), dławiki L1/L2 (`Wound_2Pad_Large`), pigtail wejścia/wyjścia (`Coax_Pigtail_Pads`); rev L: J4/J5 (`WE_REDCUBE_7466005R`), C48 (`CP_Elec_18x16.5_Panasonic_K16`), J3 (`Wire_Pads_3x_SMD`); od rev K nieużywane: `Wound_4Pad_Small`, `Coax_Line_4Pad`, `Coax_Sleeve_39x22` |
| `HF_PA_2xHT20340S_BOM.csv` | BOM (separator `;`): wartość, footprint, specyfikacja, przykładowy MPN |
| `podglad_schematu.png` | podgląd poglądowy (własny render, nie eksport z KiCad) |


## Rev. R (2026-12-09, +12 V przez XT60 i PTT przez jack 3,5 mm na przodzie płytki)
- **J3**: dawne pola SMD 3× (+12V/PTT/GND) zastąpione gniazdem SMD XT60PT-M (jak J4): 1 = +12V (dalej przez diodę D3),
  2 = GND. Na PCB czoło 5 mm poza lewą (przednią) krawędzią, jak J4 z tyłu.
- **J5** (nowy): gniazdo jack 3,5 mm SMD Same Sky (CUI) SJ-3523-SMT-TR (TME: SJ3523SMTTR, karta w `review/datasheets/`):
  tip = PTT (zwierany do masy przy TX), sleeve = GND, ring niepodłączony (wtyk mono zwiera ring z sleeve – bez skutków).
  Footprint `HF_PA:Jack_3.5mm_SJ-3523-SMT_Edge` = pola 1:1 z biblioteki KiCad (CUI SJ-3523-SMT), sitodruk przycięty do PCB.
- PCB: czoło nosa J5 też 5 mm poza obrysem. Pole S (sleeve) leży 2,4 mm za czołem korpusu, więc obrys ma pod J5 występ
  1,75 mm × 13 mm (krawędź 0,5 mm przed polem S); występ wychodzi 0,9 mm poza rysunek płyty Cu (bez wpływu na chłodzenie).
- D3 i C41 przesunięte między J3 a U1; ścieżki +12V, D3-A i PTT poprowadzone od nowa; usunięta stara reguła DRU zacisków M5.

## Rev. Q (2026-12-09, zasilanie 50 V przez gniazdo SMD XT60)
* J4 + J5 (zaciski M5 Würth 7466005R) zastąpione jednym gniazdem **AMASS XT60PT-M** (męskie, SMD, poziome; 45 A / 500 V DC,
  karta V1.2 w `review/datasheets/Amass_XT60PT-M.pdf`). J4.1 = +50V, J4.2 = GND; J5 usunięty.
* Polaryzacja (rev T5, sprawdzona przez użytkownika na próbce 2026-12-11): patrząc na czoło gniazda, płytka na dole, + po LEWEJ = gniazdo prostokątne; − = gniazdo ze ściętymi narożnikami. (Rev Q–T4 miały to odwrotnie: błąd wykryty w recenzji Gemini R4-001.)
* Footprint `HF_PA:AMASS_XT60PT-M`: karta nie podaje land patternu; pola lutownicze zmierzone ze skali rysunku
  (zgodność z wymiarami karty ok. 1 %), pady 7,1 × 4,4 mm co 7,2 mm; zatrzaski w szczelinach NPTH 1,8 × 0,8 mm
  (wystają 1,5 mm, płytka 1,6 mm, nie wychodzą na spód). **Przed zamówieniem płytek przyłożyć próbkę do wydruku 1:1.**
* PCB (edycja pliku użytkownika przez pcbnew API, UUID J4 zachowany): gniazdo czołem do prawej krawędzi, środek (256,35; 56);
  strefa +50V 242–254 × 44–55; usunięta strefa zakazu Ø12 po zacisku M5; 9 przelotek pod nowymi padami usuniętych,
  5 przelotek GND dodanych przy padzie GND (prąd powrotny ok. 20 A do płyty Cu).
* Generator: licznik UUID wyrównany po bloku zasilania (dawne J4+J5 zużywały 6 numerów), więc pozostałe elementy mają
  te same UUID co w rev P.

## Rev. P (2026-12-08, wyjście jak na szkicu: kabel balunu wprost do gniazda)
* Szkic: kabel balunu idzie wprost do gniazda wyjściowego „600 W OUT”. Dotąd: pady T4.2/T4.4 → 14 mm ścieżki RF_OUT
  (ok. 245 V szczytu) → pola J2 → przewód do gniazda. Teraz **koniec kabla T4 (RG142) owija dolny rdzeń i biegnie za
  prawą krawędź płytki wprost do gniazda UHF J2 na panelu** (żyła → środek, ekran → korpus = masa obudowy).
* Schemat: J2 = gniazdo UHF SO-239 na panelu, poza płytką (`on_board` = no, w BOM zostaje); połączenia bez zmian
  (netlista identyczna). Generator: nowy parametr `board` w `hfpa_gen/kicad.py` (element poza płytką).
* Footprint T4 `Coax_Balun_2x2643102002_Osiowy`: tylko pady 1/3 (OUT_A/OUT_B); przebieg kabla wyjściowego na F.Fab.
  PCB (`tools/rev_p.py`): usunięte J2 (pola), ścieżka RF_OUT i ścieżki GND T4.4–J2 (przelotki GND zostają).
* DRC: 0 błędów; 2 **zamierzone** ostrzeżenia zgodności: „No pad found for pin 2/4” w T4 (piny wychodzą kablem z płytki).
* Decyzja użytkownika: **T1 zostaje 10 mm pod osią** (y 108): tor bramek jest elektrycznie równy (rezystancja miedzi
  SEC 11,99 | 11,99 kw, bramki 7,11 | 7,11 i 10,45 | 10,45 kw).
* Dokumenty recenzenta zaktualizowane do rev P: `review/HANDOFF.md` (przepisany), `PLACEMENT_RULES.md`, `ROUTING_RULES.md`.

## Rev. O (2026-12-08, balun T4 wg szkicu + bryły 3D)
* **T4 jak na szkicu:** dwa rdzenie 2643102002 jeden nad drugim, osie wzdłuż płytki, środek footprintu na osi
  (y 72,1–123,9; długi bok wzdłuż krótszego boku płytki). Wcześniej oba rdzenie leżały pod osią (y 107–138), obok banku
  OB, a daleko od OA. Footprint `Coax_Balun_2x2643102002_Osiowy`, pady w tych samych miejscach (OUT_A/OUT_B po lewej,
  RF_OUT/GND po prawej), ścieżki bez zmian. **Montaż:** 3 zw. RG142, oba końce z lewego czoła: początek (górny otwór)
  → pady 1 (żyła) / 3 (ekran); koniec (dolny otwór) → kabel owija dolny rdzeń → pady 2 (żyła) / 4 (ekran), jak wygięty
  kabel wyjściowy na szkicu. Kable doprowadzić do padów w ekranie, rozplot dopiero przy padzie.
* Przeniesione (kolizja z górnym rdzeniem): otwór H12 (płyta Cu) (250; 81) → (250; 135), C48 o 3 mm w górę (y 61).
* **Bryły 3D** (`HF_PA.3dshapes/`, generator `hfpa_gen/models3d.py`): rdzenie T1–T4 i L1/L2 z wymiarów kart
  katalogowych, uproszczone zwoje kabli i drutu (średnice kabli orientacyjne), C48. Rendery: `review/render_3d_rev_O*.png`.
  Dodane po rev P: Q1/Q2 (HT20340S TO-247-3L, karta s. 5–6) i R1–R3 (Bourns PWR220T-20, karta s. 2) w oknach na płycie Cu
  (spód obudowy 1,6 mm pod F.Cu); otwór TO-247 Ø3,6 orientacyjnie (karta nie podaje). `tools/modele_3d.py` przeładowuje
  footprinty z biblioteki. Rendery: `review/render_3d_rev_P.png`, `review/render_3d_wejscie_ldmos.png`.
  T1: uzwojenia jak w Forte (praca s. 23: pierwotne 2 zw., wtórne 1 zw.), średnice przewodów orientacyjne. RV1/RV2:
  bryła 3269W (karta Bourns) dopisana na płytce skryptem `tools/model_3269w.py` (KiCad 10 nie ma pliku .step z biblioteki;
  po „Update footprints from library” uruchom skrypt ponownie). Render: `review/render_3d_wejscie_bias.png`.
* Zmiany PCB: `tools/rev_o.py`. ERC 0, DRC 0 błędów, parity 0, pcb_check bez błędów (`review/pcb_check_rev_O.md`).

## Rev. N (2026-12-08, decyzje użytkownika: szkic `main_scheme/SO6OO_main_scheme.jpg` zawsze decyduje)
Szkic narysowano dla MRF300; projekt używa HT20340S z jednym footprintem dla Q1/Q2 (bez wersji lustrzanej), więc
niewielka asymetria miedzi drenów przy C49/C50 i oknie Q2 jest zaakceptowana.
* **Środek łańcucha C3–R6–R7–C4 do masy**, jak na szkicu (symbol masy między 10 Ω, ten sam co przy źródłach).
  Daje tłumienie wspólne na bramkach (każda bramka: 10 nF + 10 Ω do masy). Netlista: R6.2, R7.1 → GND (32 sieci).
  PCB: węzeł w strefie GND + przelotka (122; 107).
* **T2/T3 wg szkicu:** każda linia 3 zw. kabla 25 Ω przez **parę tulei** 2643102002 obok siebie (jak rdzeń
  dwuotworowy), osie tulei prostopadle do osi płytki; oba końce kabla z bliższego czoła, pętle na dalszym.
  Footprinty `Coax_Core_2x2643102002_TLT_Gorny` / `_Dolny` (pady bez zmian względem rev M). Razem 4 tuleje na TLT.
  OA/OB poprowadzone obok tulei (x 212,1), nie pod rdzeniem. **T4 (balun): 3 zw.** wg szkicu (Forte: 2 zw.).
* **Odstępy RF od masy** (reguły w `HF_PA_2xHT20340S.kicad_dru`): RF_OUT, OUT_A/B, TLT_OA/OB, TLT_MID ≥ 2,0 mm
  (ok. 245 V szczytu przy 600 W / 50 Ω, odkryte pady), D_A/D_B ≥ 1,5 mm (było 1,0 mm). J1/J2 (`Coax_Pigtail_Pads`):
  odstęp żyła–ekran 1,5 → 2,5 mm. Usunięte 4 przelotki GND zbyt blisko sieci wyjściowych.
* Zmiany PCB: `tools/rev_n.py` (generator PCB zamknięty). ERC 0, DRC 0 błędów, parity 0, pcb_check bez błędów
  (`review/pcb_check_rev_N.md`). Symetria drenów jak w rev M (dalsza linia 2,06 | 2,20 kw).

## Rev. M (2026-12-08, TLT 1:4 wykonany jak na szkicu i w Forte 600)
Schemat elektrycznie bez zmian (netlista identyczna, ERC 0). Zmienione tylko footprinty T2/T3 i sekcja drenów na PCB.
* Szkic `main_scheme/SO6OO_main_scheme.jpg` i Forte (`TLT_Trafo`: jeden pad na dren po obu stronach osi, rys. 2.35d pracy
  „Optimization HF amplifier TLT”) prowadzą końce kabli obu linii do środka, między rdzenie. Rev K–L miały pady na
  środku każdego rdzenia (40 mm od siebie): kolejność A, B, A, B wymuszała obejście padu T3.3 przez gałąź D_B i
  asymetrię dróg drenowych (13 kw | 8 kw miedzi, potem objazd D_A, wariant C).
* T2 `Coax_Core_2643102002_TLT_Gorny`, T3 `Coax_Core_2643102002_TLT_Dolny` (lustro): rdzenie bez zmian (T2 nad osią,
  T3 pod), pady 5 × 5 mm w pasie między rdzeniami (y 92–104). Wejście: D_A = T2.1 + T3.1 nad osią, D_B = T3.3 + T2.3
  pod osią. Wyjście: OA = T2.2 (góra), OB = T3.4 (dół), MID = T2.4 + T3.2 obok siebie (7 mm zamiast 33 mm).
* **Montaż T2/T3:** żyła (pin 1) obu linii na pady D_A, ekran (pin 3) obu linii na pady D_B, więc końce kabli T2 i T3
  krzyżują się nad płytką (koszulka na żyłę). Na wyjściu: żyła T2 → OA, ekran T2 → MID, żyła T3 → MID, ekran T3 → OB.
  Przebieg końców narysowany na warstwie F.Fab footprintów. Kable wyprowadzić z rdzenia od strony środka płytki.
* PCB (przez API, `tools/tlt_rev_m.py`, generator PCB zamknięty): strefy D_A/D_B lustrzane od drenu do padów,
  usunięte korytarze i objazd D_A. Rezystancja miedzi Q1→T2.1 | Q2→T3.3 1,73 | 1,88 kw, Q1→T3.1 | Q2→T2.3
  2,06 | 2,20 kw (było 13,0 | 13,0 kw), Q→L1/L2 8,50 | 8,35 kw. Resztkowa różnica ok. 0,15 kw: Q1/Q2 mają ten sam
  footprint (decyzja), C49 leży między Q1 a osią, a nad Q2 jest okno pod korpus. Raport: `review/pcb_check_rev_M.md`.

## Rev. L (2026-12-08, spód PCB na płycie Cu: wszystko SMD)
Decyzja użytkownika: płyta miedziana 3 mm pod CAŁĄ płytką (252 × 120 mm), przez termopastę na dużym radiatorze. Spód
PCB jest więc płaski i w całości GND (B.Cu tylko masa, maska B otwarta na całym spodzie, ENIG). Wszystkie elementy
THT innych sieci przeszły na SMD (karty w `review/datasheets/`, wyprowadzenia sprawdzone z rysunków kart):
* J4/J5: Würth 7466005R (REDCUBE SMT, gwint M5 przelotowy, 70 A, 2,2 N·m), footprint `WE_REDCUBE_7466005R`: pole Cu Ø10
  z otworem NPTH Ø6,2 na kołnierz (1 mm, nie wystaje pod PCB 1,6 mm). **Śruba wkręcona max 5,5 mm od góry zacisku**;
  pod J4 (+50 V) w płycie Cu otwór ok. Ø12 mm. Reguła DRC w `HF_PA_2xHT20340S.kicad_dru`: otwór NPTH leży w polu
  (odstęp 0 zamierzony). J5 (powrót 20 A) ma 24 przelotki GND w dwóch pierścieniach.
* C48: Panasonic EEVFK1K471M (FK, 470 µF / 80 V, Ø18 × 16,5, 917 mA), footprint `CP_Elec_18x16.5_Panasonic_K16`
  (pola wg karty FK s. 2: 7,9 × 2,5 mm, przerwa 6,0). 55 V max / 80 V = 69 %. Alternatywa 100 V: EEVFK2A331M (330 µF).
* U1: ST L7805CD2T-TR (D²PAK, `TO-263-2`): 1 = IN, tab = GND regulatora (podniesiony diodą D1, nie masa płytki), 3 = OUT.
* Q3: Infineon IRF9520NSPBF (D²PAK, `TO-263-2`): 1 = G, tab = D, 3 = S (karta s. 8).
* RV1/RV2: Bourns 3269W-1-102GLF (SMD, 0,25 W przy 85 °C; straty ok. 16 mW), `Potentiometer_Bourns_3269W_Vertical`.
* J3: pola SMD pod 3 przewody (`Wire_Pads_3x_SMD`, 1 = +12V, 2 = PTT, 3 = GND); przewody odciążyć.
* Netlista bez zmian (33 sieci, identical), ERC 0. PCB (generator otwarty za zgodą użytkownika): +4 otwory M3 docisku
  w prawej części (H11–H14), szyna +50 V kończy się 0,4 mm przed otworem J4 i łączy z polem strefą 10 mm.
  DRC 0 błędów / 0 nieprowadzonych / parity 0, 5 ostrzeżeń sitodruku (jak w rev K); `review/pcb_check_revL.md`: 14 OK, 3 uwagi, 0 błędów.

## Rev. K (2026-12-08, rdzenie wg Forte 600)
Rdzenie i rezerwacje miejsca przyjęte z projektu Forte 600 (SP6GK, `knowledge_base/Forte-600-HF-RF-Amplifier`, praca
„Optimization HF amplifier TLT”, rozdz. 2.3–2.4 i 4.4.3). Przekładnie bez zmian: wejście 4:1, wyjście 1:4 (nie 1:9 jak w Forte).
Wymiary rdzeni z kart Fair-Rite (`review/datasheets/FairRite_*.pdf`).
* T1: Fair-Rite 2843000302 (BN43-302, mat. 43, 13,3 × 10,3 × 7,5 mm), jak transformator wejściowy Forte. Poprawka błędu:
  dawny opis „2843002402 / BN-43-202” był sprzeczny: 2843002402 to rdzeń 7 × 6,2 × 4 mm (karta Fair-Rite).
  Footprint `Binocular_4Pad_26x15` (26 × 15 mm jak Forte `Binocular_trafo_small`, było 18 × 15).
* T2, T3: każda linia 5 zw. kabla 25 Ω PTFE (RG316-25) na 1 rdzeniu Fair-Rite 2643102002 (mat. 43, Ø25,9 × Ø12,8 × 28,6 mm),
  jak wariant 1:4 zmierzony w Forte (było: 3 zw. na rdzeniu dwuotworowym mat. 61/43, bez numeru). Footprint
  `Coax_Core_2643102002` 55 × 40 mm na linię, T2 + T3 = 55 × 80 mm jak Forte `TLT_Trafo` (było 27 × 15 mm na linię).
* T4: 2 zw. kabla PTFE 50 Ω (RG142/RG303) przez 2 rdzenie 2643102002 obok siebie, jak balun Forte (wersja użyta przy pełnej
  mocy; 5 zw. RG316 daje lepsze tłumienie wspólne na 160/80 m, ale cieńszy kabel). Zastępuje tuleję 39 × 22 mm ze strony
  sklepu (brak karty producenta). Footprint `Coax_Balun_2x2643102002` 55 × 55 mm jak Forte (było 32 × 40 mm).
* D1–D3: karta Diotec 1N4148W (SOD-123F): footprint `D_SOD-123F` (było `D_SOD-123`); IFAV 150 mA, VRRM 100 V, D3 przy
  ok. 15 mA ma duży zapas.
* Bez zmian: L1/L2 (T106-26), C48, C49/C50, R4–R7 (Forte nie podaje dla nich numerów części).
* PCB (generator otwarty ponownie za zgodą użytkownika): płytka 252 × 120 mm (było 200 × 120), sekcja wyjściowa od nowa:
  T2/T3 na y = 38 / 78, L1/L2 poziomo przy krawędziach, banki C17–C40 na x 166–184, T4 obrócony o 90°, J4/J5/C48
  w prawym górnym rogu; R4/R5 +2 mm (większy T1). ERC 0, filecheck identical, DRC 0 błędów / 0 nieprowadzonych /
  parity 0, 5 ostrzeżeń sitodruku; symetria A/B dren, TLT, OUT 0,0 mm. Szczegóły: `review/HANDOFF.md`.

## Rev. J2 (2026-12-08)
- J1 (wejście RF): BNC na płytce zastąpione polami `HF_PA:Coax_Pigtail_Pads` (żyła 3×5 mm, ekran 2× 6×4 mm po obu stronach),
  jak J2. Gniazda UHF (SO-239) w obudowie, połączone krótkim przewodem PTFE (decyzja użytkownika: na TME brak kątowych
  SO-239 do druku). J1 przy lewej krawędzi (x = 6 mm), J2 przy prawej (x = 195 mm). DRC 0 błędów, parity 0.

## Rev. J1 (2026-12-08)
- C45 (10 nF) wraca na bramka–źródło Q3 (jak rev G), decyzja użytkownika. Kondensator trzyma U_GS = 0 przy narastaniu
  wyjścia L7805, więc po włączeniu +12 V Q3 nie podaje impulsu biasu bez PTT (przy C45 do masy: ok. 0,5 ms, τ = R14·C45).
  Filtracja RF bez zmian: źródło Q3 jest zwarte dla RF przez C43/C44. ERC 0, DRC 0 błędów, parity 0.

## Rev. J (2026-12-08, decyzje użytkownika po ręcznej edycji schematu)
Użytkownik ręcznie zmienił schemat (commit „Manual scheme changes"). Przegląd netlisty wykazał 3 błędy ERC i usunięte
złącza zasilania, więc zmiany przeniesiono do `gen.py` zgodnie z decyzjami użytkownika:
- Kondensatory drenowe: zamiast 4×100 pF C0G 1 kV (C5–C12) jeden kondensator na dren: **C49 (D_A), C50 (D_B) 390 pF C0G,
  min. 500 V, 1210** (użytkownik chciał 400 pF X7R; X7R odrzucony z powodu strat i zależności pojemności od napięcia RF).
  Oznaczenia C13–C48 bez zmian (licznik przesunięty o 8).
- C45 (10 nF): bramka Q3 – masa (było bramka–źródło z rev G). Cofnięte w rev J1.
- Przywrócone (ręczne usunięcie było niezamierzone lub odrzucone przez użytkownika): J3 3-pinowe (+12V/PTT/GND) z D3,
  J4/J5 (+50 V/GND, M5), C48 470 µF/100 V, R10–R13 (2×4,7 Ω na bramkę), R15 = 1 kΩ (przy 10 kΩ VGS Q3 ≈ −3,6 V,
  poniżej |VGS(th) max| = 4 V), etykiety sieci (D_A, TLT_OA/OB, PTT, BIAS_RAIL, V_BIAS_IN) dla klas sieci.
- Schemat 79 elementów, 33 sieci, ERC 0. PCB z generatora: C49/C50 pod nóżką drenu (x = 91), DRC 0 błędów,
  0 nieprowadzonych, zgodność ze schematem, symetria A/B bez zmian.

## Rev. I (2026-12-06, etap route)
* T4 (balun 1:1): jedna tuleja ferrytowa mat. 43 OD 39 × 22 mm (otwór 16,5 mm), leżąca; nowy footprint
  `HF_PA:Coax_Sleeve_39x22` (korpus 22 × 39 mm, wysokość ok. 40 mm, tuleję przymocować). Opis T4: „przez 1 tuleję”.
* Wzorce klas sieci w `.kicad_pro`: `/D_A`, `/D_B`, `/TLT_*`, `/OUT_*`, `/RF_OUT` (wcześniej bez prefiksu `/`, nie łapały sieci).

## Rev. H (2026-12-06, etap place)
* Q1/Q2 i R1–R3 montowane w oknach wyciętych w PCB, taby na miedzianym rozpraszaczu pod płytką.
  Footprinty: `HF_PA:TO-247-3_Cutout` i `HF_PA:TO-220-2_Cutout`, pady SMD na F.Cu, bez otworów (nóżki przycięte
  do ok. 7,5 mm i lutowane płasko; oś nóżek HT20340S jest ok. 0,45 mm nad F.Cu przy płytce 1,6 mm).
* Geometria TO-220-2 wzięta z biblioteki KiCada: przed zamówieniem sprawdź w karcie PWR220T-20 nóżki i izolację taba.

## Tor zgodny ze szkicem

* **Wejście:** J1 (pola pod kabel, rev J2) → tłumik Pi −4 dB / 50 Ω: R1 220 Ω, R2 24 Ω, R3 220 Ω (TO-220 20 W, na radiator).
  Przy 20 W straty wynoszą 4,5 W, 5,7 W i 1,8 W.
* **T1:** TLT 4:1 (50 → 12,5 Ω).
* **Bramki:** R4‖R5 2×60 Ω 2 W (w szeregu E96 jest 60,4 Ω), C1/C2 10 nF (separacja DC), łańcuch
  bramka–bramka C3 10 nF – R6 10 Ω – R7 10 Ω – C4 10 nF. Polaryzacja przez R8/R9 1 kΩ,
  odsprzęgnięta C46/C47 (10 nF) i podawana z trymerów RV1/RV2 1 kΩ (zakres ograniczony do ok. 4,1 V
  rezystorami R16/R17 390 Ω).
* **Q1, Q2:** HT20340S. Dren → 390 pF C0G do masy na każdą stronę (rev J; szkic: 4×100 pF = 400 pF).
* **Zasilanie:** osobne dławiki L1 („A”) i L2 („B”) z odsprzęganiem 100 nF + 10 nF → wspólna sieć +50V (J4 +50V, J5 GND, C48 470 µF przy wejściu).
* **Wyjście:** TLT 1:4 (T2, T3: Guanella, 2 linie, każda 3 zwoje przez parę tulei) → blokada DC 2×(12×10 nF) → balun 1:1 T4 (3 zwoje) → kabel balunu wprost do gniazda J2 na panelu (rev P).
* **Bias i PTT:** +12V (J3.1 → D3) → L7805 (dioda D1 w nóżce GND, Vout ≈ 5,6 V, C41 330 nF, C42–C44) → IRF9520N (R14 47 kΩ S–G,
  C45 10 nF G–S, R15 1 kΩ + D2 do PTT) → szyna BIAS → RV1/RV2.

## HT20340S – co to zmienia

Według karty katalogowej: TO-247-3L, wyprowadzenia 1 = G, 2 = S, 3 = D, tył obudowy = źródło.
VGS od −5 do +10 V, Vdd 50 V (max 55 V), VGS(th) 1,5–2,9 V, w aplikacji producenta Idq 250 mA przy 2,9 V.
Wzmocnienie ok. 32 dB przy 40,68 MHz, pasmo specyfikowane 10–300 MHz.

* **Brak wersji lustrzanej.** Q1 i Q2 to ten sam symbol i ten sam footprint z identycznymi numerami pinów.
  Q2 jest na schemacie tylko graficznie odbity (`mirror x`), żeby rysunek wyglądał jak push-pull.
  Na PCB są dwa sensowne ułożenia:
  1. **Obrót o 180° (symetria punktowa).** Tranzystory leżą „nogami do siebie” albo „plecami do siebie”.
     Kolejność wyprowadzeń jest wtedy G-S-D oraz D-S-G, więc ścieżki bramek i drenów obu połówek mają
     tę samą długość. Transformatory T2/T3 i T4 leżą na osi symetrii; T1 10 mm pod osią (decyzja użytkownika rev P,
     tor bramek elektrycznie równy).
  2. **Obok siebie w tej samej orientacji.** Jest prościej mechanicznie, ale ścieżki bramka/dren są
     asymetryczne. Wyrównaj ich długości, a połączenia krzyżowe prowadź po przeciwnej warstwie.
* **VGS −5…+10 V (MRF300: −6…+10 V).** Przy biasie ok. 3 V amplituda RF na bramce może wynosić
  najwyżej ok. 7 V szczytowo. Przy 20 W − 4 dB = 8 W na sieci bramek o impedancji ok. 12 Ω wypada ok. ±7 V
  na bramkę, czyli dokładnie na granicy.
* **Tłumik a margines VGS (rozstrzygnięte: −4 dB, sterowanie max 12–15 W).** Według szkicu tłumik ma −4 dB (220/24/220 Ω).
  Przy 20 W daje to 7,9 W na bramkach, ok. ±6,9 V na bramkę, czyli szczytowo ok. +9,9 V przy biasie 3 V.
  To granica +10 V z karty katalogowej. Są dwie możliwości:
  * tłumik −6 dB: R1 = R3 = 150 Ω, R2 = 37,4 Ω (E96). Przy 20 W straty wynoszą 6,7 / 6,7 / 1,7 W
    (TO-220 20 W wystarczą), na bramki trafia 5 W, ok. ±5,5 V;
  * tłumik bez zmian i ograniczenie sterowania do 12–15 W.
  Decyzja użytkownika (2026-12-06): tłumik −4 dB wg szkicu, sterowanie ograniczone do 12–15 W
  (przy 15 W szczyt ok. +9,0 V, przy 12 W ok. +8,4 V przy biasie 3 V).
* **Wzmocnienie ok. 32 dB (wąskopasmowo, 40 MHz).** W szerokopasmowym układzie z obciążeniem bramek
  ok. 12 Ω będzie niższe, ale prawdopodobnie wyższe niż przy MRF300. Zacznij od małego sterowania.
* **Charakterystyka od 10 MHz.** Pasma 160 m i 80 m sprawdź pomiarem. Niżej rośnie wzmocnienie i ryzyko
  niestabilności.
* **Iq:** ustaw oba trymery na minimum, potem RV1 dla Q1 i RV2 dla Q2, razem ok. 1,2 A. Producent podaje
  2,9 V dla 250 mA, więc 0,6 A na tranzystor będzie wymagało nieco ponad 3 V. Zakres 0–5,6 V z trymerów
  1 kΩ to obejmuje.

## Uwagi wykonawcze (bez zmian w schemacie)

* **TLT 1:4 Guanella:** każda linia ma Z0 = 25 Ω (kabel 25 Ω albo 2× 50 Ω równolegle). Połączenia:
  T2: 1=D_A, 3=D_B, 2=wyjście A, 4=środek. T3: 1=D_A, 3=D_B, 2=środek, 4=wyjście B.
  Przy 50 V i 12,5 Ω między drenami moc nasycenia wynosi ok. 340–370 W.
* W TLT 1:4 Guanella (dwie linie, wejścia równolegle, wyjścia szeregowo, blokada DC tylko na dwóch
  wyjściach) dreny są połączone dla prądu stałego: D_A → T3 (1→2) → TLT_MID → T2 (4→3) → D_B.
  Wynika to z samej topologii, dlatego oba dławiki są zasilane ze wspólnej sieci +50V z jednego zasilacza.
  Pełną separację DC drenów dałby dopiero trzeci zestaw kondensatorów
  blokujących w punkcie TLT_MID (między T2.4 a T3.2). Na szkicu go nie ma, więc go nie dodano.
* **L1 i L2** przenoszą po ok. 10 A DC przy pełnej mocy. Ferryt 43/61 bez szczeliny się nasyci, dlatego
  zaproponowano rdzeń proszkowy (np. T106-26, ok. 7 zwojów drutu 1,5 mm², 4–5 µH). Sprawdź temperaturę
  i spadek indukcyjności pod obciążeniem.
* **Pomiar Iq:** zworki pomiarowe w gałęziach L1/L2 nie zmierzą prądu każdego tranzystora osobno, bo
  dreny są połączone przez linie TLT o rezystancji rzędu miliomów i prąd rozpływa się między gałęziami.
  Iq ustawiaj więc z prądu całkowitego z zasilacza, jak opisano wyżej: najpierw RV1 przy RV2 na minimum,
  potem RV2.
* **L7805 w TO-220:** tab jest połączony z pinem GND, który podnosi dioda D1. Nie przykręcaj go do
  uziemionego radiatora bez podkładki izolacyjnej.
* **IRF9520N:** przełącza ok. 8 mA (2 × 5,65 V / 1390 Ω). Od rev. G przy PTT VGS ≈ −4,9 V (R15 1 kΩ),
  powyżej |VGS(th)| max = 4,0 V z karty.
* **Kondensatory drenów i blokady DC:** C0G, napięcie ≥ 500 V (w BOM: 100 pF 1 kV, 10 nF 630 V).
* Tył HT20340S to źródło, więc montaż na miedzianym rozpraszaczu z bardzo dobrą masą RF.
  Masy kondensatorów drenowych prowadź możliwie najkrócej.

## Weryfikacja

Netlistę sprawdzono osobnym skryptem czytającym tylko plik `.kicad_sch`: 32 sieci, zgodne z założeniami,
brak niepodłączonych pinów i wiszących przewodów. Skrypt sprawdza też typy pinów zasilania: na każdej sieci
jest jeden sterownik `power_out` (+12V, +50V, GND: PWR_FLAG; V_BIAS_IN: wyjście U1), a każdy pin
`power_in` ma sterownik. W środowisku generowania nie było KiCad, więc pełnego ERC nie uruchomiono.

Nowe linie w tekstach są zapisane jako sekwencja `\n` (ukośnik + n). Tak zapisuje je sam KiCad, a po
otwarciu wyświetla jako przejście do nowej linii. Jeśli w podglądzie pliku widać samo „n”, to podgląd
zgubił ukośnik. Po otwarciu zrób *Inspect → ERC*. Numery MPN to przykłady do sprawdzenia dostępności.

## Uwagi audytu rev. E, których nie wdrożono (uzasadnienie)

* **Minimalne obciążenie L7805.** Wymóg minimalnego prądu obciążenia dotyczy stabilizatorów regulowanych
  (np. LM317), a nie 78xx. L7805 stabilizuje bez obciążenia, a jego prąd spoczynkowy (ok. 4–6 mA) i tak
  płynie przez nóżkę GND i diodę D1. Napięcie na C43/C44 nie wzrośnie do 10–11 V.
* **Zenery 8,2/9,1 V na bramkach.** Pojedyncza dioda Zenera bramka–masa przewodzi w kierunku
  przewodzenia już przy −0,7 V. Ucięłaby więc ujemną połówkę sygnału, która przy biasie ok. 3 V schodzi
  normalnie do ok. −4 V. Wprowadziłaby też kilkaset pF pojemności na bramce. Proponowane miejsce
  „równolegle do R4/R5” jest błędne: R4/R5 są połączone bramka–bramka (SEC_A–SEC_B), a nie bramka–masa.
  Ochronę bramek usunięto wcześniej na Twoje życzenie.
* **Wzorzec klasy sieci `+50V`.** W KiCad 10 (common/eda_pattern_match.cpp, kontekst CTX_NETCLASS)
  wzorzec jest dopasowywany zarówno jako wyrażenie regularne, jak i jako maska z `*`/`?`. W masce znak `+`
  jest traktowany dosłownie, więc `+50V` trafia w sieć +50V. Zmiana na `\+50V` nie jest potrzebna.
