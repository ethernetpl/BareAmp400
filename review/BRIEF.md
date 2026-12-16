# BRIEF projektu: HF_PA_2xHT20340S rev T1 (płytka po poprawkach użytkownika, 2026-12-10)

Fakty poniżej pochodzą z README.md i BOM projektu. Pola `DO UZUPEŁNIENIA` wypełnij przed etapem, którego dotyczą.

- **Co robi:** wzmacniacz mocy KF push-pull, 2× HT20340S (Holto, LDMOS, TO-247-3L), ok. 600 W wyjścia przy ok. 20 W wejścia
  po tłumiku Pi −4 dB / 50 Ω. Tor: BNC → tłumik → TLT 4:1 (T1) → bramki → Q1/Q2 → TLT 1:4 Guanella (T2, T3) →
  blokada DC → balun 1:1 (T4) → wyjście 50 Ω.
- **Zakres częstotliwości:** 1,8–30 MHz (160–10 m), układ szerokopasmowy (decyzja użytkownika 2026-12-08).
- **Zasilanie:** +50 V DC na J4 (gniazdo SMD AMASS XT60PT-M, 45 A; J4.1 = +50V, J4.2 = GND; rev Q), ok. 10 A DC na każdą
  gałąź dławika przy pełnej mocy (20 A razem); C48 Panasonic EEVFK1K471M 470 µF / 80 V przy wejściu.
  +12 V na J3 (drugie gniazdo XT60PT-M, przez diodę D3; rev R); PTT na J5 (jack 3,5 mm SMD SJ-3523-SMT: tip = PTT, sleeve = GND). Bias: L7805 (z diodą w nóżce GND, ok. 5,6 V) → IRF9520N (przełącznik PTT) → trymery RV1/RV2 z R16/R17 (zakres do ok. 4,1 V).
  Iq całkowite ok. 1,2 A (ok. 0,6 A na tranzystor). Dopuszczalne: Vdd 50 V (max 55 V), VGS −5…+10 V.
- **Główne układy i datasheety (muszą być w `review/datasheets/`):** HT20340S, L7805CD2T (ST, D²PAK; karta l7805cv.pdf), IRF9520NSPBF (D²PAK), PWR220T-20, T106-26, Bourns 3269, 1N4148W (Diotec), AMASS XT60PT-M (J3, J4), Same Sky SJ-352x-SMT (J5), JST ePH (J6–J8), Panasonic FK EEVFK1K471M (C48), Fair-Rite 2843000302 (T1) i 2643102002 (T2–T4) (rev K, rdzenie wg Forte 600).
  Nieużywane już karty (nie oceniaj według nich): Würth 7466005R (dawne J4/J5 M5), IRF9520NPBF w TO-220 (jest D²PAK), 3296 (jest 3269), rdzeń 2643251002.
- **Interfejsy:** J1 pola pod kabel PTFE 50 Ω do gniazda wejściowego; J2 = gniazdo wyjściowe na panelu, POZA płytką (kabel balunu T4 idzie wprost do niego);
  J3 XT60 +12 V; J4 XT60 +50 V; J5 jack 3,5 mm PTT (zwierany do masy przy TX); J6–J8 JST PH SMD na diody LED w obudowie
  (J6 + R18 4,7 kΩ: +12V; J7 + R19 22 kΩ 1206: +50V, ok. 2,2 mA; J8 + R20 1,8 kΩ: TX z BIAS_RAIL) (rev T).
- **Chłodzenie:** Q1/Q2 (źródło = tył obudowy) na miedzianym rozpraszaczu z dobrą masą RF; R1–R3 (TO-220, 20 W) na radiatorze; L7805 izolowany od radiatora.
- **Środowisko pracy / EMC / wymagania prawne:** DO UZUPEŁNIENIA.
- **Płytka (warstwy, wymiary, grubość miedzi, materiał):** 228,34 × 120 mm (rev Q, skrócona z 252 × 120), naroża R3, z przodu występ 1,7 × 13 mm pod J5; FR-4 1,6 mm, 2 warstwy, 70 µm (2 oz); B.Cu = masa.
- **Producent płytek i jego możliwości (min. ścieżka/odstęp, miedź):** PCBWay, 2 warstwy, 2 oz (decyzja użytkownika 2026-12-06). Reguły DRC przyjęte zachowawczo, do potwierdzenia w ofercie: ścieżka/odstęp 0,2/0,2 mm, wiertło ≥ 0,3 mm, via ≥ 0,6 mm, pierścień ≥ 0,15 mm.
- **Montaż:** od rev L wyłącznie SMD (0805/1206/1210/2512/2816, D²PAK, 3269W, XT60PT-M, jack SJ-3523, JST PH, elektrolit K16) plus Q1/Q2 i R1–R3 w oknach (nóżki lutowane płasko). Montaż ręczny (własny), decyzja użytkownika 2026-12-08.

## Decyzje podjęte (recenzent nie ponawia ich bez NOWEGO dowodu)
- **Szkic `SO6OO_main_scheme.jpg` (w paczce) jest schematem głównym i zawsze decyduje** (decyzja użytkownika 2026-12-08).
  Rozbieżność schematu, BOM, konstrukcji lub płytki ze szkicem jest błędem, chyba że jest wymieniona na tej liście.
- **Wyjątek: tranzystory.** Szkic narysowano dla MRF300 (MRF300AN/BN mają wersje lustrzane). Projekt używa HT20340S,
  który nie ma wersji lustrzanej, więc Q1 i Q2 mają ten sam symbol i ten sam footprint (G=1, S=2, D=3); Q2 jest tylko
  graficznie odbity. Wynikła mała asymetria miedzi drenów (C49 między Q1 a osią, okno korpusu nad Q2) jest zaakceptowana.
- Zatwierdzone odstępstwa od szkicu: R10–R13 (bramki 2×4,7 Ω), R16/R17 390 Ω, R15 1 kΩ, C45 bramka–źródło Q3,
  C41 330 nF, D3, C49/C50 390 pF C0G zamiast 4×100 pF, wspólna sieć +50V, C48, wszystko SMD (rev L), złącza XT60 J3/J4 i
  jack J5 (rev Q/R), sygnalizacja LED J6–J8 z R18–R20 (rev T).
- Wykonane wg szkicu (rev N): środek C3–R6–R7–C4 do masy; T2/T3 = 3 zw. kabla 25 Ω przez parę tulei 2643102002 na
  linię, końce kabli w pasie między rdzeniami (pady D_A nad osią, D_B pod osią); balun T4 3 zw.
- Wykonane wg szkicu (rev O/P): balun T4 = dwa rdzenie jeden nad drugim, wyśrodkowane na osi płytki; oba końce kabla z
  lewego czoła; kabel wyjściowy owija dolny rdzeń i biegnie **wprost do gniazda J2 na panelu** (J2 poza płytką, brak
  ścieżki RF_OUT). Dwa ostrzeżenia DRC parity „No pad found for pin 2/4” w T4 są zamierzone: nie zgłaszaj ich. H12 i C48 przesunięte.
- T1 leży 10 mm pod osią płytki (decyzja użytkownika 2026-12-08): tor bramek jest elektrycznie równy (rezystancja
  miedzi A = B), nie zgłaszaj tego jako asymetrii.
- Odstępy RF od GND (reguły w `.kicad_dru`): wyjście (RF_OUT, OUT_A/B, TLT_OA/OB, TLT_MID) ≥ 2,0 mm, dreny ≥ 1,5 mm.
- Brak diod Zenera na bramkach (powody w README.md, sekcja o nieujętych uwagach audytu rev. E).
- Wspólna sieć +50V: dreny są połączone DC przez T2/T3 (Guanella), więc to jest jeden zasilacz.
- L7805 bez obciążenia minimalnego; wzorzec klasy sieci `+50V` jest poprawny w KiCad 10.
- Tłumik wejściowy −4 dB (220/24/220 Ω) wg szkicu; sterowanie z radia ograniczone do 12–15 W (szczyt VGS ok. +8,4…+9,0 V,
  granica +10 V). Wariant −6 dB (150/37,4/150 Ω) tylko po pomiarze wzmocnienia; płytka bez zmian.

## Pytania otwarte, na których zależy użytkownikowi
1. (zamknięte, patrz decyzje wyżej: tłumik −4 dB i sterowanie 12–15 W)
2. Czy uzwojenia i połączenia T1–T4 oraz numeracja pinów TLT są spójne z opisem w README (sekcja „Uwagi wykonawcze")?
3. Czy dławiki L1/L2 (T106-26, ok. 7 zwojów) i kondensatory blokady DC (12×10 nF C0G 630 V na linię) mają zapas prądowy i napięciowy przy 600 W?
4. Czy łańcuch biasu (L7805 + D1 → IRF9520N → RV1/RV2 → R8/R9) jest poprawny, w tym stan wyłączony i kolejność włączania napięć?
5. Stabilność na niskich częstotliwościach (brak sprzężenia zwrotnego w schemacie, wzmocnienie rośnie poniżej 40 MHz).

## Źródło schematu
Schemat jest generowany przez `hfpa_gen/gen.py` (odtwarza pliki KiCada bajt w bajt). Poprawki schematu wprowadza
się w generatorze, a nie ręcznie w pliku `.kicad_sch`.

## Dane mechaniczne do rozmieszczenia (decyzje użytkownika 2026-12-06)
- **Płytka:** 228,34 × 120 mm (rev Q, skrócona z 252 × 120; występ 1,7 × 13 mm pod J5), FR-4 1,6 mm, 2 warstwy, miedź 70 µm (2 oz). B.Cu = masa.
- **Q1/Q2:** montaż w OKNACH wyciętych w PCB; tab (źródło) bezpośrednio na miedzianym rozpraszaczu pod płytką.
  (Wariant „tab na płytce + przelotki” odrzucony: Rth(j-c) 0,5 °C/W, ok. 160–200 W strat na tranzystor,
  przez FR-4 z przelotkami ok. 1,5–2 K/W → +250–350 K.) Rozpraszacz (decyzja użytkownika 2026-12-08): płyta
  miedziana 3 mm pod CAŁĄ płytką PCB (228,34 × 120 mm, naroża R3, rev T), przykręcona przez termopastę do dużego radiatora na całej
  długości. Konsekwencja: spód PCB musi być płaski i w całości GND, więc wszystkie elementy THT innych sieci
  (J4/J5 M5, C48, J3, U1, Q3, RV1/RV2) przechodzą na SMD (decyzja użytkownika, jak w Forte 600); maska B.Mask
  otwarta na całym spodzie; dodatkowe otwory M3 PCB → płyta → radiator dla równego docisku (część prawa).
  Wdrożone w rev L (H11–H14 w prawej części; pod J4 otwór ok. Ø12 w płycie Cu).
  Rev Q (2026-12-09): J4/J5 M5 zastąpione gniazdem SMD XT60PT-M (czoło 5 mm poza obrysem PCB) – otwór Ø12 w płycie Cu
  pod J4 NIE jest już potrzebny. Płytka skrócona przez użytkownika z lewej strony do 228,3 × 120 mm (H1 usunięty).
  Rev R (2026-12-09): z przodu (lewa krawędź) +12 V przez XT60PT-M (J3) i PTT przez jack 3,5 mm SMD (J5); oba czołami
  5 mm poza obrysem jak J4; pod J5 występ obrysu 1,7 × 13 mm (1,7 mm poza płytą Cu od rev T, bez wpływu na chłodzenie).
  Rev T (2026-12-10): 3× JST PH SMD (J6–J8) na diody LED w obudowie (+12V, +50V, TX z BIAS_RAIL) z rezystorami
  R18–R20 na płytce; przekaźniki RX/TX (rev S) porzucone decyzją użytkownika.
- **R1–R3:** w oknie nad tym samym rozpraszaczem. Tab PWR220T-20 izolowany (karta: 2 kV AC, Rthj 6,5 °C/W); przy R2 5,7 W ok. +37 K złącze–tab.
- **U1 (L7805CD2T, D²PAK):** pole tabu na F.Cu = pin GND regulatora podniesiony diodą D1 (nie masa płytki); straty ok. 0,1 W.
- **Złącza:** J1 pola pod przewód PTFE (lewa krawędź); J2 poza płytką (rev P). J4 XT60 (+50 V) czołem 5 mm poza prawą
  krawędzią, C48 obok w prawym górnym rogu; J3 XT60 (+12 V) i J5 jack PTT czołami 5 mm poza lewą (przednią) krawędzią;
  J6–J8 JST PH rozmieszczone przez użytkownika (rev T).
- **Rdzenie (rev K, wg Forte 600 / SP6GK):** T2/T3 po 1× Fair-Rite 2643102002 (rezerwacja 55 × 40 mm każdy), T4 2× 2643102002
  (55 × 55 mm, obrót 90°), T1 2843000302 (26 × 15 mm). L1/L2 (T106-26, pion) poziomo przy górnej/dolnej krawędzi.
  Szyna +50 V do L2 biegnie pionowo przez środek T4 (między padami, pod rdzeniami), x = 207 mm.
- **Otwory (rev T):** 12 × M3 PCB → płyta → radiator: H2–H5 w narożnikach, H6–H9 i H11–H14 docisku (H1 i H10 usunięte),
  pad = GND. W płycie Cu: 12 × Ø3,4 pod H, 5 × Ø3,4 pod śruby M3 przez taby Q1/Q2/R1–R3, 6 × Ø3 prześwitu pod kołki
  J3/J4/J5. Rysunek: Dwgs.User (`tools/rev_t_plate.py`), `review/plyta_cu_rev_T.dxf` / `.pdf`.
- **Strona elementów:** wszystkie elementy (SMD i nawijane) na wierzchu; spód = tylko GND (rev L).

## Dane do routingu (DO UZUPEŁNIENIA przed etapem `route`)
- **Liczba warstw i stackup (propozycja: 2 warstwy, B.Cu = masa):** 2 warstwy, B.Cu = masa (decyzja użytkownika).
- **Grubość miedzi (35 / 70 µm) i materiał laminatu:** 70 µm, FR-4 1,6 mm.
- **Możliwości producenta:** PCBWay 2 oz, jak wyżej (do potwierdzenia w ofercie).
- **Dopuszczalny przyrost temperatury ścieżek przy 10 A (np. 20 K):** propozycja Claude'a ≤ 10 K (wynik: 4 K przy 10 A, 9 K przy 20 A); do potwierdzenia.
- **Rozstaw przelotek zszywających (jeśli masz preferencję):** propozycja Claude'a: siatka 5 mm (λ/20 przy 30 MHz to ok. 250 mm, więc z dużym zapasem).
- **Montaż:** ręczny (decyzja użytkownika 2026-12-08); pady mocy SMD pełne połączenie, THT GND z thermal relief na F.Cu:

## Etap `pcb`, runda 5 (ostatnia): płytka rev T5 (dla recenzenta)
Od rundy 4 (płytka rev T1) zmieniono tylko to, co poniżej (opis w `log.md`, sekcje „PCB rev T4” i „PCB rev T5”).
Sprawdź, czy poprawki są poprawne i czy nie wprowadziły nowych błędów; uwag z rundy 4 nie powtarzaj.
- **R4-001 przyjęta (rev T5):** polaryzacja XT60 sprawdzona przez użytkownika na próbce: **+ = gniazdo prostokątne,
  − = gniazdo ze ściętymi narożnikami**. Footprint `AMASS_XT60PT-M`: pad 1 (+) na lokalnym y = +3,6, pad 2 (−) na −3,6,
  znaki sitodruku zamienione. J4: pad 1 (+50V) na (254,9; 59,6), pad 2 (GND) na (254,9; 52,4); strefa +50V F.Cu
  w kształcie L (242–249,5 × 44–56,2 oraz 242–259 × 56,2–62,6) od ścieżki 10 mm do J4.1. J3: pad 1 (Net-(D3-A)) na
  (52,76; 139,4), pad 2 (GND) na (52,76; 146,6); D3 obrócona o 180°. Nowe przelotki GND przy J4.2 i J3.2.
  Do oceny: szyjka strefy +50V przy J4 (ok. 6–7,5 mm szerokości przy 20 A) i odstępy 50 V wokół J4.
- **R4-002 przyjęta (rev T4):** R14/C45 przeniesione na (102,6; 141,5/143,5), 6,5 mm od courtyardu J6 (więcej się
  nie da: V_BIAS_IN przechodzi szczeliną 2,15 mm między bramką a tabem Q3). V_BIAS_IN nową ścieżką do źródła Q3.
- **R4-003 przyjęta informacyjnie:** bez zmian na płytce (dobór śrub/podkładek przy montażu).
- **R4-004 przyjęta (rev T4):** przelotki GND wyjęte z padów C13/C15/C47/C49/C50; użytkownik ręcznie poprawił
  przelotki przy C50. Przelotki w dużych padach Q1/Q2 (źródła), R1/R3 (taby), J1, T1 zostają celowo
  (zamówienie: przelotki zalane i zakryte albo montaż ręczny) – nie zgłaszaj ich ponownie.
- `pcb_check.md` = raport skryptu dla rev T5 (OK 17, UWAGA 7, BŁĄD 0; fałszywy alarm +50V 0,25 mm jak niżej).

## Etap `pcb`, runda 4: płytka rev T1 po poprawkach użytkownika (dla recenzenta)
- Oceniasz płytkę w obecnym stanie (rev T1). `HANDOFF.md` opisuje stan z przekazania (rev P); zmiany Q–T1 są w
  `project_notes.md` (początek pliku i sekcje Rev. Q, R) oraz na końcu `log.md`. Przy sprzeczności decyduje ten BRIEF.
- Rundy 1–3 (`log.md`) dotyczyły schematu i rozmieszczenia; ich odrzucone uwagi nie wracają bez nowego dowodu.
- `pcb_check.md` = deterministyczny przegląd skryptem `tools/pcb_check.py` tej samej płytki (OK 17, UWAGA 7, BŁĄD 0).
  Znany fałszywy alarm: „+50V najwęższy odcinek 0,25 mm → ΔT 809 K przy 10 A” to ścieżka do R19 (dioda LED +50V,
  ok. 2,2 mA), nie gałąź dławika. Odcinki 2 mm +50V to odejścia do C13–C16.
- `drc.json`: oczekiwane są 2 ostrzeżenia parity „No pad found for pin 2/4” w T4 (decyzja rev P) i ostrzeżenia sitodruku.
- `plyta_cu_rev_T.pdf`: rysunek płyty miedzianej 3 mm pod PCB (otwory M3, otwory tabów Q1/Q2/R1–R3; współrzędne arkusza KiCada).
- `HF_PA_2xHT20340S.kicad_dru`: reguły odstępów RF/50 V; `HF_PA_2xHT20340S.kicad_pcb`: plik płytki (tekst S-expression),
  wolno go czytać, żeby sprawdzić geometrię, ale liczby mierzalne weryfikuje DRC.
- Współrzędne: `pcb_check.md` używa lokalnych współrzędnych płytki (0,0 = lewy górny róg); plik PCB i `placement.csv`
  współrzędnych arkusza (lewy górny róg płytki = (50; 40)).
- `board_bottom.png` jest widokiem od spodu, więc lustrzanym (lewa i prawa strona zamienione); spód = cała GND, białe
  prostokąty to okna Q1/Q2 i R1–R3 w PCB.
- Najbardziej interesuje użytkownika: pętle prądowe drenów i masa źródeł Q1/Q2; szyna +50 V do L2 pod rdzeniami T4;
  BIAS_A/BIAS_B pod T1; nowe elementy rev T (J6–J8, R18–R20, ścieżki PTT/BIAS_RAIL) i ich odstęp od sieci RF;
  zgodność footprintów XT60/jack/JST z kartami; odstępy 50 V przy oknach i otworach M3.
