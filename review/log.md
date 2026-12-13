# Log decyzji recenzji

Format: `Runda N | id | severity | decyzja | uzasadnienie`

## Runda 1 (etap sch, bramka ERC: pass, 0 naruszeń; werdykt recenzenta: fail)

Runda 1 | R1-001 | major | przyjęta | Potwierdzone: przy PTT=0 VGS(Q3) = −(5,65−0,6)·47/57 ≈ −4,2 V (VO min 4,75 V: −3,9 V), IRF9520N VGS(th) −2,0…−4,0 V (karta, s. 2). README podawało błędnie −5 V. Decyzja użytkownika: R15 10 k → 1 k (VGS ≈ −4,9 V, najgorzej −4,65 V). Zamiany Q3 na logic-level nie robię: zbędna po zmianie R15.
Runda 1 | R1-002 | major | przyjęta | Potwierdzone: C45 bramka–masa → impuls ok. 0,5 ms (τ = 47 k·10 n) przy włączaniu +12 V, także w RX. Decyzja użytkownika: C45 bramka–źródło (V_BIAS_IN).
Runda 1 | R1-003 | major | do użytkownika → zostaje −4 dB | Liczby dla KF potwierdzone (±6,9 V pk, szczyt +9,9 V). Teza o +10,8 V na 160 m odrzucona: recenzent pominął C1/C2 (10 nF szeregowo SEC→G). Mój rachunek przy 1,8 MHz: ok. ±5,8 V pk, mniej niż na KF. Zwiększenie C1–C4 do 100 nF odrzucone (podniosłoby napięcie bramek na 160 m). Użytkownik: −4 dB wg szkicu, sterowanie max 12–15 W (uwaga 6 na schemacie).
Runda 1 | R1-004 | major | do użytkownika → nie wdrożono | Brak sprzężenia D–G wynika ze szkicu; ryzyko było opisane w README (pomiar 160/80 m). Użytkownik nie wybrał nawet pól DNP. Rezonans L1·C13 ≈ 240 kHz to rezonans szeregowy do masy, nie pętla wzmocnienia. Do sprawdzenia pomiarem.
Runda 1 | R1-005 | major | odroczona (etap fp, potrzebna karta Micrometals) | Materiał rdzenia to sprawa BOM, nie topologii. W review/datasheets/ brak karty T106-26, więc nie weryfikuję strat rdzenia. README już nakazuje sprawdzić temperaturę i indukcyjność. Wymaga noty Micrometals przed etapem fp.
Runda 1 | R1-006 | major | częściowo przyjęta | +12V: dodana D3 1N4148W szeregowo (decyzja użytkownika). +50V: bezpiecznik i ochrona polaryzacji po stronie zasilacza (użytkownik nie wybrał wersji na płytce). Brak ochrony SWR/prądowej to świadome ryzyko: test 65:1 w karcie był przy 40 V/252 W, nie przy 50 V/600 W.
Runda 1 | R1-007 | minor | przyjęta (akcja użytkownika) | l7805cv.pdf to karta Akyga semi z 32-bajtowym nagłówkiem MIME przed %PDF, a BOM wskazuje ST. Brakuje 1N4148W (teraz D1–D3), Micrometals T106-26, Fair-Rite 43/61, PWR220T-20, 3296W. Bez zmian schematu.
Runda 1 | R1-008 | minor | przyjęta | C41 10 nF → 330 nF (CI = 0,33 µF w warunkach pomiaru w karcie L7805CV, s. 2).
Runda 1 | R1-009 | minor | przyjęta | C48 100 µF → 470 µF/100 V, Ø18 mm (EVB HT20340S: C15 470 µF, karta s. 4). Decyzja użytkownika.
Runda 1 | R1-010 | minor | odroczona (etap fp) | Moce R4/R5 (1,58 W przy 2 W) i R6/R7 (2,38 W przy 3 W) przy 20 W wejścia oraz brak MPN to kwestia BOM/footprintów. Przy sterowaniu 12–15 W zapas rośnie. Wartość „60” przy notce E96 60,4 Ω: kosmetyka.
Runda 1 | R1-011 | minor | do użytkownika → nie wdrożono | Rezystory upływowe RF_OUT/BIAS_A/B: użytkownik ich nie wybrał.

Runda 2 (sch) | R1-007, R1-010, R2-001 | minor | bez zmian | Werdykt recenzenta: pass. Minory dotyczą BOM/kart (etap fp).

## Runda 3 (etap place, bramka DRC: pass, 0 błędów; nieprowadzone połączenia ignorowane)

Notatki projektanta do recenzji rozmieszczenia (generator `hfpa_pcb/`, pozycje w `hfpa_pcb/placement.py`):
- Q1/Q2 w tej samej orientacji, połówka B = przesunięcie połówki A o 40 mm w dół (README, wariant 2).
  Symetria punktowa z jednym footprintem (bez lustrzanego) wymusza skrzyżowanie bramki z drenem jednej połówki
  (kolejność G-S-D odwraca się względem wejścia/wyjścia). Przy przesunięciu krzyżowania nie ma, a T1 (y = 68)
  i T2/T3 (y = 58) leżą na osiach, więc odległości pin–pin obu połówek są równe (raport `build.py`: różnica 0,0 mm;
  wyjątek: Q.D → L1/L2 +4,2 mm, doprowadzenie DC).
- Guanella T2/T3: z dwoma identycznymi footprintami `Coax_Line_4Pad` (porządek padów 1-2-4-3) układ połączeń
  D_A (T2.1, T3.1), D_B (T2.3, T3.3), TLT_MID (T2.4–T3.2) nie jest płaski przy żadnym ułożeniu; wersja lustrzana T3
  przenosi problem na stronę wyjść (TLT_MID a TLT_OB). Potrzebne jedno skrzyżowanie: mostek na B.Cu albo
  skrzyżowanie końcówek linii w powietrzu. Wybrane ułożenie: wyjścia w kolejności OA, MID, MID, OB (bez krzyżowania),
  skrzyżowanie D_A/D_B przy wejściach.
- +50 V: J4/C48 w prawym górnym rogu, L1 u góry, L2 u dołu. Szyna do L2 omija tor RF z prawej strony
  (J2 odsunięty od krawędzi, korytarz x > 191 mm) albo wymaga skrzyżowania toru RF; do decyzji przy routingu.
- BIAS_A (RV1 w strefie bias, R8/C46 przy G_A) musi raz przeciąć tor wejściowy (krótki mostek DC na B.Cu).
- Okna w PCB: Q1, Q2 (korpus +0,5 mm), jedno okno na R1–R3. Footprinty THT (TO-247/TO-220 TabDown) mają otwory
  nóżek nad rozpraszaczem: przy montażu w oknie potrzebne pady SMD na nóżki albo kieszenie w rozpraszaczu (etap fp).
- Ostrzeżenia DRC (49): sitodruk footprintów TO przecięty krawędzią okna, numery padów T2–T4 na obrysie. Kosmetyka.

### Decyzje rundy 3 (werdykt recenzenta: fail)
Runda 3 | R3-001 | blocker | przyjęta | Pady THT nóżek Q1/Q2, R1–R3 nad rozpraszaczem (zgłoszone też przeze mnie). Decyzja użytkownika: pady SMD. Nowe footprinty HF_PA:TO-247-3_Cutout (karta HT20340S s. 5–6: G 5,44, F 1,2/1,4, korpus 16,1×22,2 max, K 2,35 → nóżki ok. 0,45 mm nad F.Cu przy 1,6 mm) i HF_PA:TO-220-2_Cutout (geometria TO-220 KiCada; karty PWR220T-20 brak). Schemat rev H (tylko pole Footprint).
Runda 3 | R3-002 | blocker | przyjęta (z korektą dowodu) | Rozpraszacz nie obejmował C9–C12 (asymetryczny powrót masy kondensatorów drenowych). Rozpraszacz 22–106 × 4–92 mm, śruby ≥ 4 mm od krawędzi. Współrzędna H7 w uwadze błędna (98, nie 100,4).
Runda 3 | R3-003 | blocker → minor | częściowo przyjęta | Kolizji L1/H7 nie było (recenzent użył pozycji tekstu, nie otworu; luz 0,46 mm). Przyjęte: zapas ≥ 3 mm L1/L2 od H7 i C13–C16. Rozmiar footprintu toroidu: etap fp, potrzebna karta T106-26 (decyzja użytkownika).
Runda 3 | R3-004 | blocker | przyjęta | J4 (M5, +50V) przesunięty: 17 mm środek–środek od H2 (było 11,3 mm, odstęp padów 3 mm, oczko M5 groźne).
Runda 3 | R3-005 | major | przyjęta | T2/T3 przesunięte w prawo (x 116 → 122): korytarz 7,8 mm między C8 a T2.1/T3.1 na ścieżkę 5 mm; H10 przeniesiony poza korytarz D_B (65, 79).
Runda 3 | R3-006 | major | odrzucona | Otwory H1–H4 stoją symetrycznie (4,4), (196,4), (4,116), (196,116), sprawdzone w pliku PCB. Recenzent wziął pozycje tekstów referencji z drc.json. Teksty H1–H10 przeniesione na F.Fab (koniec ostrzeżeń o krawędzi).
Runda 3 | R3-007 | minor | częściowo przyjęta | C13–C16 obrócone pionowo, pady +50 V od strony szyny; J4/J5 odsunięte, korytarz x > 188 mm wolny. Osie L1/L2: zostają prostopadłe do T2–T4 (bliżej, ważniejsze); L1 i L2 równoległe, ale 70 mm od siebie.
Runda 3 | R3-008 | minor | przyjęta | Raster T2–T3 16 → 20 mm; łańcuch C3–R6–R7–C4 wycentrowany między G_A i G_B (y = 67). L1/L2: różnica doprowadzenia DC 3,8 mm (zostaje).
Runda 3 | R1-007 | minor | przyjęta (akcja użytkownika) | Brakujące karty: T106-26, rdzenie mat. 43/61, PWR220T-20, 3296W, 1N4148W; l7805cv.pdf do podmiany na ST.
Runda 3 | (własna) | major | naprawiona | Commit d4c8a46 przywrócił gen.py rev F (bez R15 1k, C45 G-S, C41 330n, D3, C48 470u); każda regeneracja cofnęłaby decyzje rundy 1. gen.py przywrócony z dad1d70 (rev G) + zmiany rev H. filecheck: 85 elementów, 33 sieci, identical: True.

## Runda 4 (etap place, bramka DRC: pass, 0 błędów, 19 ostrzeżeń sitodruku)
Weryfikacja nowych kart (przed recenzją rundy 4):
- PWR220T-20 (s. 1–2): rezystor izolowany od taba (2 kV AC), montaż R1–R3 na rozpraszaczu masy poprawny. Rthj 6,5 °C/W: R2 5,7 W → ok. +37 K. Napięcie robocze √(P·R) ≤ 250 V: R1 220 Ω przy 4,5 W → 31 V. Footprint TO-220-2_Cutout: opis i rysunek Fab wg karty (nóżka 0,72, korpus 10,1 × 14,63); okno bez zmian (biblioteczny TO-220 jest większy).
- T106-26: AL 93 nH/zw² → 7 zw. = 4,56 µH; przy 10 A H = 13,6 Oe, %µ = 92 % (wzór z karty) → 4,2 µH, XL(1,8 MHz) = 47 Ω. Footprint Wound_2Pad_Large powiększony do 32 × 17 mm (OD 27,43 po powłoce + drut). R1-005 (nasycenie): zamknięte.
- T106-26 (do użytkownika, R1-005 część 2): wzór strat z karty (człon wiroprądowy d·B²·f²) przy napięciu na dławiku ok. 32 V rms (pełne wahanie drenu w push-pull z osobnymi dławikami) daje ok. 20 W na rdzeń, niezależnie od pasma (przy 20 V rms ok. 8 W). Karta pokazuje dane do 500 kHz, więc to ekstrapolacja, ale wskazuje ryzyko przegrzania mix-26 na KF. Wymaga decyzji: pomiar temperatury przy CW albo inny materiał.
- 3296: 0,5 W @ 70 °C, 300 V; pin 2 = suwak, zgodnie ze schematem (RV.2 = BIAS_A/B).
- L7805CV: karta ST DS0422 Rev 38; pinout TO-220 1 = IN, 2 = GND (tab), 3 = OUT, zgodny z symbolem; CI = 0,33 µF zgodne z C41. R1-007: zamknięte poza 1N4148W i kartami rdzeni T1–T4.
- rdzen-ferrytowy-mat43-2643251002.pdf: strona sklepu (tuleja mat. 43, Ø39 × 22 mm, otwór 16,5 mm), nie karta producenta; nie wiadomo, do którego elementu (T4?). Footprint Coax_Line_4Pad (27 × 15 mm) jest za mały na taką tuleję: do użytkownika.
Prośba użytkownika (bez recenzenta, limit Gemini): symetria połączeń do LDMOS i rdzeni, bez przesunięcia fazy.
- L2 i C15/C16 ustawione jako lustro L1 i C13/C14 względem osi T2/T3 (y = 58): Q1.D–L1.1 = Q2.D–L2.1 = 23,5 mm (było 23,5/27,3).
- Punkty rozdziału drenów FEED_A/FEED_B (placement.py) w korytarzu x = 106: Q.D → rozdział 32,6/32,6 mm, rozdział → T2 i → T3 po 16,0 mm w obu połówkach. Każda linia Guanelli dostaje D_A i D_B z tym samym opóźnieniem.
- build.py zgłasza błąd przy asymetrii drenów > 0,05 mm. Wszystkie pary A/B: różnica 0,0 mm.
- Jedyne skrzyżowanie (gałąź D_A do T3.1 z gałęzią D_B do T2.3) wykonać przy routingu mostkiem o tej samej długości.

## Zamknięcie etapu place (2026-12-06, decyzja użytkownika)
Runda 4 przyjęta jako końcowa bez recenzji Gemini (limit). Bramka: DRC 0 błędów, zgodność ze schematem, symetria A/B 0,0 mm.

## Runda 5 (etap route, bez recenzenta; prośba użytkownika)
Decyzje użytkownika przed routingiem: producent PCBWay, 2 warstwy, 2 oz (70 µm); T4 na 1 tulei mat. 43 OD 39 × 22 mm
(otwór 16,5 mm), leżącej.
Zmiany przed routingiem:
- Schemat rev I: T4 → nowy footprint `HF_PA:Coax_Sleeve_39x22` (korpus 22 × 39 mm, pady 13,5 mm od środka). T4 x = 174,
  J2 x = 195 (krawędź), banki C17–C40 x = 138. Spec T4: „przez 1 tuleję” zamiast „2 tulejki”.
- BŁĄD z etapu place (własny): wzorce klas sieci `D_A`, `TLT_*`, `OUT_*`, `RF_OUT` nie łapały sieci (w PCB nazwy mają
  prefiks arkusza `/D_A`), więc tory RF były w klasie Default (odstęp 0,2 mm). Poprawione na `/D_A` itd. w gen.py i .kicad_pro;
  DRC po zmianie: 0 błędów. gen.py nie nadpisuje już całego .kicad_pro (tylko net_settings i sheets).
- Reguły DRC (PCBWay 2 oz, zachowawczo, do potwierdzenia w ofercie): ścieżka/odstęp 0,2/0,2, wiertło ≥ 0,3, via ≥ 0,6,
  pierścień ≥ 0,15, otwór–otwór 0,5, miedź–krawędź 0,5. Przelotki GND 0,8/0,4.

Routing (generator `hfpa_pcb/routing.py`, wywoływany z build.py; `--place-only` pomija routing):
- Masa: B.Cu = jedna strefa GND bez żadnej innej miedzi (B.Cu dociskana do rozpraszacza: mostek sygnałowy na B.Cu groziłby
  zwarciem przez maskę). F.Cu: strefa GND o najniższym priorytecie, pady SMD pełnym połączeniem. 27 przelotek przy padach GND
  (każdy pad SMD GND), 451 zszywających w siatce 5 mm.
- Dreny: strefy F.Cu D_A/D_B (Q.D + C5–C8 / C9–C12 + mostek do L1.1/L2.1 + zejście na T2.1/T3.3). Połączenie z drugą linią
  Guanelli bez skrzyżowania: D_A → T3.1 korytarzem po lewej stronie padów (x = 106,4), D_B → T2.3 korytarzem pod korpusami
  T2/T3 (x = 117,6). Planarne, więc bez mostka. Oba korytarze 31,2 mm (5 mm, odejścia 3,5 mm = wysokość padu).
- KOMPROMIS (do wiadomości użytkownika): wcześniejszy plan „punktów rozdziału” FEED_A/FEED_B (po 16 mm do T2 i T3) był
  geometrycznie niewykonalny: punkty 5 mm od siebie przy ścieżkach 5 mm i odstępie 1 mm. Teraz połówki A i B są identyczne
  (Q1→T2.1 = Q2→T3.3, Q1→T3.1 = Q2→T2.3), ale na wejściu każdej linii jest skos 31,2 mm między żyłą a ekranem:
  0,13° przy 1,8 MHz, 0,98° przy 14 MHz, 2,1° przy 30 MHz (ε_eff ≈ 3,5). Uważam to za pomijalne wobec długości samych linii.
- +50 V: J4 → rozgałęzienie 10 mm (20 A, ΔT ≈ 9 K wg IPC-2221, zewnętrzna, 70 µm), szyna górna do L1 6 mm (10 A, ΔT ≈ 4 K,
  2,5 mΩ), szyna do L2 6 mm pod korpusem tulei T4, między jej padami (10 A, ΔT ≈ 4 K, 6,9 mΩ, spadek 69 mV). Odstęp klasy 0,8 mm.
- Wyjście: TLT_OA/OB obejmują zewnętrzne rzędy banków, OUT_A/OB środek bloku; T4 → J2 3,5 mm; T4.4 (ekran) → J2.2 3 mm.
- Wejście i bramki (szer. 1,5–2 mm): RF_IN objeżdża pad R1.2 od dołu; SEC_A/SEC_B lustrzane względem osi T1.
- Bias/PTT/+12V: router A* po siatce 0,2 mm, tylko F.Cu, 0,5 mm. Tor RF J1→J2 dzieli płytkę na dwie części, więc BIAS_A/BIAS_B
  przechodzą pod korpusem T1 (między kolumnami padów), BIAS_B dalej pod korpusami R4/R5 (2512, przerwa 4,7 mm). Router
  nie przechodzi między padami elementów o przerwie < 3 mm (np. C2).
Długości (suma odcinków, mm, A | B): SEC 33,6 | 33,6; G 27,6 | 28,0 (1,4 %, stub C3/C4); Q-G 11,0 | 11,0;
korytarze D 31,2 | 31,2; TLT 51,8 | 51,8; OUT 35,1 | 35,1; BIAS 89,5 | 101,9 (DC, bez znaczenia).
Brama route: DRC 0 błędów, 0 nieprowadzonych połączeń, zgodność ze schematem; 15 ostrzeżeń sitodruku (jak w place).
Do sprawdzenia ręcznie: maska na B.Cu pod rozpraszaczem (otwarcie maski = lepszy kontakt), mocowanie tulei T4 (ok. 40 mm),
sprzężenie BIAS_A/B z SEC pod T1/R4/R5 (pomiar w TX), +50 V pod tuleją T4.


## 2026-12-08: rev J, ręczne zmiany schematu użytkownika (poza rundami Gemini)
Przegląd ręcznie zmienionego `.kicad_sch` (PCB na dysku bez zmian): ERC 3 błędy. Krytyczne: brak wejścia +12 V (J3 2-pin,
bez D3), brak J4/J5 (+50 V/GND), usunięty C48 470 µF, R15 10 kΩ (VGS Q3 ≈ −3,6 V). Poważne: C48/C49 400 pF X7R na drenach,
usunięte R10–R13, C45 bramka–masa, utracone etykiety sieci (D_A i TLT_* wypadały z RF_HiPwr).
Decyzje użytkownika: J3 3-pin – przywrócić; J4/J5/470 µF – przywrócić; R15 1 kΩ; R10–R13 przywrócić; dreny 1×390 pF C0G
(C49/C50); C45 bramka–masa zostaje. Wdrożono w `gen.py` (rev J) i `placement.py`; ERC 0, filecheck identical, build ERRORS 0,
DRC 0 błędów / 0 nieprowadzonych / parity 0, 15 ostrzeżeń sitodruku (jak w rundzie 5).
Rev J1 (2026-12-08): C45 z powrotem bramka–źródło Q3 (decyzja użytkownika po wyjaśnieniu impulsu biasu przy włączaniu).
ERC 0, filecheck identical, build ERRORS 0, DRC 0 błędów / 0 nieprowadzonych / parity 0.

## Runda 5: przegląd skryptem `tools/pcb_check.py` (bez Gemini, limit wyczerpany; raport: review/pcb_check_round5.md)
Wynik: OK 12, UWAGA 5, BŁĄD 0. Moja ocena uwag:
Runda 5 | S-1 | major | do poprawy (propozycja) | Masa źródeł: Q1.2/Q2.2 mają po 1 przelotce GND 0,8/0,4 mm (w padzie), następna 9,7 mm; C49.2/C50.1 po 1 przelotce (1 mm), następna 3,5 mm. ROUTING_RULES 2.3 wymaga gęstego zszycia. Propozycja: +2 przelotki w padzie S, 3–4 pod padem S, 3 przy padzie GND C49/C50 (symetrycznie A/B).
Runda 5 | S-2 | do użytkownika | B.Mask | Brak otwarcia maski na B.Cu pod rozpraszaczem (22–106 × 4–92 mm). Taby Q1/Q2 leżą na rozpraszaczu przez okna, więc dotyczy to masy RF płytka–rozpraszacz i ciepła C49/C50/R. Otwarcie maski wymaga decyzji o wykończeniu (HASL/ENIG) i montażu.
Runda 5 | S-3 | minor | przyjęte jako kompromis | Zwężenia klasy RF_HiPwr: TLT_OA/OB 1,8 mm (szyny rzędów banku, 6 kondensatorów równolegle, ok. 0,6 A RMS na kondensator), OUT_A/B 3,0 mm (ok. 3,5 A RMS), korytarze D 3,5 mm (odcinki 5,6 mm przy padach T2/T3), TLT_MID/RF_OUT 3,5 mm. DRC 0 błędów (klasa = szerokość domyślna, nie minimum). Opcjonalnie: OUT_A/B do 4–5 mm.
Runda 5 | S-4 | OK | prąd | +50V gałęzie 6 mm: ΔT 4,3 K przy 10 A; wspólny odcinek J4 10 mm: 9,0 K przy 20 A; DC drenów płynie strefami D_A/D_B.
Runda 5 | S-5 | znany kompromis | courtyard | +50V pod tuleją T4 (39,9 mm), BIAS_A/B pod T1 (14,4/11,8 mm): opisane w rundzie 5, do sprawdzenia pomiarem w TX.
Pozostałe OK: klasy sieci, B.Cu tylko GND (1 wyspa, 96,7 %), brak padów THT innych sieci nad rozpraszaczem, symetria A/B ≤ 1,5 %, bias ≥ 35 mm od drenów, brak równoległych odcinków bramka/dren < 5 mm, U1.2 ≠ GND.
Poprawki po przeglądzie skryptem (decyzja użytkownika 2026-12-08: wprowadzić wszystkie, nie czekać na Gemini):
- S-1 przyjęta: skupiska przelotek GND (routing.py `CLUSTERS`): po 8 przy Q1.2/Q2.2 (4 w padzie, 4 obok), po 4 przy C49.2/C50.1;
  symetria A/B wymuszona (przelotka tylko, gdy miejsce wolne w obu połówkach). Siatka zszywająca i przelotki przy padach
  omijają teraz istniejące przelotki GND (wcześniej 2 ostrzeżenia hole_to_hole).
- S-2 przyjęta: otwarcie B.Mask nad rozpraszaczem (22–106 × 4–92 mm), wykończenie ENIG (moja rekomendacja, płaska powierzchnia).
- S-3 przyjęta częściowo: OUT_A/B do T4 3,0 → 4,3 mm (4,4 mm dawało 0,95 mm od padów banku); ostatnie 2,5 mm przy T4 3,0 mm
  (pady T4.1/T4.3 5 mm od siebie; przy 4,3 mm odstęp OUT_A–OUT_B 0,7 mm).
Wynik: DRC 0 błędów, 0 nieprowadzonych, parity 0, 15 ostrzeżeń sitodruku; pcb_check 14 OK / 3 uwagi (kompromisy) / 0 błędów.
Zamknięcie etapu route bez recenzji Gemini (decyzja użytkownika). Przekazanie: review/HANDOFF.md, tag handoff-to-user.

2026-12-08: gniazdo jack 2,5 mm na PTT - rezygnacja (decyzja użytkownika). PTT przez J3 (pin 2 = PTT, pin 3 = GND), przewód/zworka; bez zmian w schemacie i PCB.
Rev J2 (2026-12-08, generator otwarty ponownie za zgodą użytkownika; płytka bez jego zmian): J1 BNC -> pola pod przewód
(Coax_Pigtail_Pads, x = 6), gniazda UHF w obudowie plastikowej. HT20340S zostają z rzędem nóżek G-S-D wzdłuż przepływu
sygnału (obrót o 90° postawiłby G i D po stronie wyjścia: sprzężenie, utrata symetrii przesunięcia). DRC 0 błędów,
0 nieprowadzonych, parity 0, 12 ostrzeżeń sitodruku. Ponowne przekazanie (tag handoff-to-user przesunięty).

Rev K (2026-12-08, polecenie użytkownika: dobrać brakujące rdzenie/elementy z knowledge_base/Forte-600; gdy rezerwacja
miejsca w Forte jest większa, przyjąć ją; nie zmieniać przekładni 1:4 na 1:9):
- T1: Fair-Rite 2843000302 (BN43-302, Forte); poprawiony błędny numer 2843002402 (karta: 7 × 6,2 × 4 mm, nie BN-43-202).
  Rezerwacja 26 × 15 mm (Forte) zamiast 18 × 15.
- T2/T3: 5 zw. RG316-25 na 1× 2643102002 na linię (wariant 1:4 zmierzony w pracy SP6GK, rozdz. 4.4.3); 55 × 40 mm na linię.
- T4: 2 zw. RG142/RG303 na 2× 2643102002 (balun Forte, praca rozdz. 2.4); 55 × 55 mm. Zmienia decyzję z rev I (tuleja
  39 × 22 mm): ta nie miała karty producenta, a polecenie użytkownika każe przyjąć rdzenie i miejsce z Forte.
- D1–D3: Diotec 1N4148W SOD-123F (karta od użytkownika) -> footprint D_SOD-123F.
- Nie zmieniono: L1/L2. Forte ma 5 zw. na 2643102002 na dren, ale to ferryt bez szczeliny przy ok. 10 A DC bez kompensacji
  (szac. H ≈ 5·10 A / 61 mm ≈ 820 A/m, le z geometrii, nie z karty): ryzyko nasycenia. Do decyzji użytkownika (R1-005).
- Brak numerów części w Forte dla C48, C49/C50, R4–R7: zostają „do dobrania”.
- PCB: generator zamknięty, płytka nie zmieniana. Sekcja wyjściowa wymaga nowego rozmieszczenia (T2+T3 55 × 80, T4 55 × 55;
  kolizja z L1/L2, obrys 200 mm za mały). ERC 0, filecheck identical.

Rev K, PCB (2026-12-08, generator otwarty ponownie za zgodą użytkownika; płytka bez jego zmian od przekazania J2):
- Płytka 252 × 120 mm. T2 (135, 38), T3 (135, 78): pady wejściowe x = 113 (22,4 mm od Q.D), wyjściowe x = 157.
  Korytarze drenów XL = 106,3 / XR = 119,7 (po 53,4 mm, 1,2 mm od padów). L1/L2 poziomo (118, 9) / (118, 107),
  pin 1 -> D_A/D_B ścieżką 3,5 mm (25,5 mm), C13/C14 i C15/C16 obok L1.2/L2.2. Banki x 166–184 (wiersze 30/35 i 81/86).
  T4 (214, 76) obrót 90°: OUT_A/OUT_B na y 53/63, RF_OUT/GND do J2 (247, 53). +50 V: J4 (236, 9) -> 10 mm do x = 207,
  szyna górna 6 mm do L1.2, pion 6 mm x = 207 (C48.1, pod rdzeniami T4) i szyna dolna y = 107 do L2.2.
- Wejście: T1 (26 × 15 mm) nachodził na R4 -> R4/R5 x 60/65 (+2 mm), pion SEC x = 58 (jak rev J), dojście do T1.1 x = 35.
- Pierwsze przebiegi: router nie mieścił BIAS_B (R5 zbyt blisko łańcucha C3–C4, przy R5 x = 67); DRC: TLT_OA 0,58 mm
  od C23.1 (OUT_A) i pion SEC_B na padzie GND C47 -> poprawione.
- Wynik: build ERRORS 0, DRC 0 błędów / 0 nieprowadzonych / parity 0, 5 ostrzeżeń sitodruku; pcb_check 14 OK / 3 uwagi
  (zwężenia RF, BIAS pod T1, +50 V pod T4 55 mm) / 0 błędów. Ponowne przekazanie (tag handoff-to-user przesunięty).

2026-12-08: tłumik wejściowy −4 dB (sterowanie 12–15 W) - decyzja zamknięta (potwierdzenie użytkownika); CLAUDE.md i BRIEF.md poprawione.

2026-12-08 (decyzja użytkownika): rozpraszacz = płyta Cu 3 mm pod całym PCB + termopasta + radiator na całej długości.
Pady/nóżki THT innych sieci niż GND na spodzie zwierałyby się z płytą: J4 (+50V, M5), C48 (+50V), J3 (+12V, PTT),
U1, Q3, RV1, RV2. Decyzja: wszystko SMD (jak Forte 600). Wymaga zmiany footprintów (schemat rev L) i ponownego
otwarcia generatora PCB (do potwierdzenia przy wdrożeniu). Brakujące karty: Bourns 3269, IRF9520NS (D2PAK), zacisk
M5 SMD (wybór użytkownika), elektrolit SMD 470 uF/100 V (wybór). L7805CD2T: karta ST (l7805cv.pdf) obejmuje D2PAK.
Runda 4 (Gemini) wstrzymana do czasu wdrożenia (recenzja płytki, która się zmieni, zużyje limit).
2026-12-08: karty do przejścia na SMD sprawdzone. J4/J5 = Würth 7466005R (M5, 70 A, kołnierz 1 mm w NPTH Ø6,2, nie wystaje
pod PCB; ryzyko: za długa śruba dosięga płyty Cu 0,6 mm pod końcem gwintu -> limit wkręcenia 5,5 mm i otwór Ø12 w płycie
pod J4). C48 = Panasonic EEVFK1K471M 470 µF / 80 V K16 (decyzja użytkownika: Panasonic; 55 V max / 80 V = 69 %).
RV1/RV2 = Bourns 3269W, Q3 = IRF9520NS (D2PAK), U1 = L7805CD2T (D2PAK), J3 = pola SMD pod przewody.
2026-12-08: rev L wdrożona (zgoda użytkownika na regenerację schematu i otwarcie generatora PCB). Wszystko SMD, spód = GND
na płycie Cu 3 mm; wyprowadzenia D²PAK (ST s. 3, IRF s. 8) i 3269W (Bourns s. 1) sprawdzone z kart. Nowa reguła DRC
`HF_PA_2xHT20340S.kicad_dru` (NPTH w polu J4/J5). DRC 0 / unconnected 0 / parity 0; pcb_check: 14 OK, 3 uwagi, 0 błędów.

2026-12-08: kontrola symetrii na rzeczywistej miedzi (tools/pcb_sym.py, sekcja 10 w tools/pcb_check.py; prośba użytkownika).
Wcześniejsza kontrola (sekcja 5, „0,0 mm") sumowała tylko odcinki ścieżek, bez stref. Nowa liczy drogę po miedzi
(pady + ścieżki + wypełnione strefy) od padu do padu, najwęższe przewężenie i pole/objętość miedzi każdej pary A/B.
Wynik na pliku z 14:40 (do poprawienia przez użytkownika w KiCadzie, generator zamknięty):
- BLAD D_A: szyjka strefy przy (102,2; 36,0) lok. ok. 1,9 mm (D_B 4,9 mm); przez nią płynie cały prąd drenu Q1 (10 A DC + RF).
- BLAD Q1.D→T3.1 = 53,7 mm, Q2.D→T2.3 = 67,5 mm (+13,8 mm, 20 %): korytarz D_B obchodzi pad T3.3 (x 119,7 lok.),
  korytarz D_A startuje wewnątrz strefy (x 106,3). Ok. 2,6 nH różnicy, ok. 0,5 Ω i 0,9° przy 30 MHz (ε_eff ≈ 3,6). do użytkownika.
- UWAGA G: C1.2→C3.1 11,8 | 12,4 mm (stub C3/C4, znany). Reszta (Q-G, SEC, TLT_O, OUT): różnice ≤ 0,4 %, przewężenia równe.
- Q1.D→L1.1 39,97 | Q2.D→L2.1 39,60 mm (0,9 %): OK.
2026-12-08 (zgoda użytkownika: „popraw sam płytkę"; zmiana przez API pcbnew, bez build.py): strefa D_A, prawa krawędź
lewej części x 152,6 → 154,0 (y 77–85,3); strefa zlewa się z korytarzem D_A (ścieżka 5 mm, x 153,8–158,8).
Przewężenie Q1.D→T2.1 1,9 → 4,9 mm (= D_B), Q1.D→L1.1 3,5 = 3,5 mm. Wariant odrzucony: wierzchołki (149,5; 72–75),
szyjka tylko 3,5 mm, i zabiera miedź GND F.Cu przy źródle Q1 (przelotka zszywająca 147,5; 72,5).
Koszt: Q1.D→T3.1 53,7 → 47,3 mm, asymetria korytarzy 13,8 → 20,2 mm (Q2.D→T2.3 67,5 mm bez zmian), ok. 3,8 nH,
1,3° przy 30 MHz. DRC: 0 błędów (5 ostrzeżeń sitodruku jak wcześniej), 0 nieprowadzonych, parity 0. Korytarze: do użytkownika.
2026-12-08: review/asymetria_drenow.png (przed/po, miedź F.Cu i drogi prądu z pcb_sym). Analiza wariantu „inne ułożenie
T2/T3 (pary wejściowe w poprzek osi)": niewykonalny na jednej warstwie, dowód w odpowiedzi do użytkownika i poniżej.
Lustro A↔B przeprowadza zestaw sieci T2 {D_A, D_B, OA, MID} w zestaw T3 {D_B, D_A, OB, MID}, więc T2 i T3 leżą
w przeciwnych połówkach. Pad D_B na T2 leży wtedy w połówce Q1, sieć D_B musi przeciąć oś w punkcie P, a jej lustro
(D_A) przecina oś w tym samym P: zwarcie. Nie zależy od obrotu LDMOS ani od rozmiaru płytki. Symetria punktowa
(obrót o 180°) wymaga MID między końcami T2 i T3 o długości ≥ 88 mm (prąd obciążenia): gorsze niż obecna asymetria.
Wniosek: dokładna symetria tylko z przejściem (dwa jednakowe mostki); równe długości bez mostka tylko objazdem D_A (c).

2026-12-08, gałąź exp/c-objazd-DA (wariant c na prośbę użytkownika; master bez zmian):
- Objazd korytarza D_A: odcinek 5 mm x 156,3 skrócony do y 88,6, dalej 4 odcinki 4,5 mm (y 88,6 / 95,1 / 101,6 / 108,1,
  od x 156,3 do x 147,65, odstęp 2 mm), zejście x 156,3 do y 114,5 (stary odcinek 3,5 mm do T3.1 bez zmian).
  Usunięte przelotki GND (147,5; 87,5…107,5), 5 szt.; najdalsza przelotka od sąsiadki 10 → 12,7 mm.
- Strojenie na rezystancję miedzi w kwadratach (pcb_sym.squares, Laplace): Q1.D→T3.1 13,00 | Q2.D→T2.3 13,04 kw
  (master 8,28 | 13,04). Droga środkiem 75,9 | 74,1 mm. Najkrótsza droga 56,4 | 67,5 mm (ścina narożniki meandra,
  dla meandra niemiarodajna). Pierwsza próba strojona na najkrótszą drogę dała 20,1 | 13,0 kw: odrzucona.
- Błąd po drodze (mój): zapis przez pcbnew z kopii w katalogu tymczasowym nadpisał .kicad_pro domyślnymi klasami
  sieci; wykryte przez pcb_check (sekcja 1), plik przywrócony z gita, wariant zbudowany ponownie na właściwym projekcie.
- DRC: 0 błędów (5 ostrzeżeń sitodruku jak na master), 0 nieprowadzonych, parity 0. pcb_check: OK 19, UWAGA 4, BLAD 1
  (pole miedzi D_A +117 mm², ok. +2,9 pF do masy, ok. 1,8 kΩ przy 30 MHz: pomijalne). Uwaga istniejąca też na master:
  bliższa gałąź Q1→T2.1 2,35 | Q2→T3.3 2,70 kw (13 %, ok. 0,3 nH).
- pcb_sym: nowa miara rezystancji w kwadratach dla dróg drenowych; pcb_check sekcja 5 (suma odcinków) informacyjnie.
- Rysunek: review/wariant_c_objazd.png. Raport: review/pcb_check_wariant_c.md. Decyzja o scaleniu: użytkownik.

2026-12-08, gałąź exp/tlt-wg-szkicu: rev M (prośba użytkownika: TLT jak na main_scheme.jpg).
- Szkic: dwa rdzenie (nad i pod osią), oba kable biegną środkiem, końce na osi, dreny dochodzą z góry i z dołu. Forte
  (TLT_Trafo.kicad_mod, Forte_PA_Deck-F_Cu.pdf, praca rys. 2.32 i 2.35d): jeden pad na dren po obu stronach osi, końce
  kabli lutowane na nich, połączenia jak nasz schemat (pin 1 = żyła = D_A w obu liniach, pin 3 = ekran = D_B).
  Rev K–L odeszły od tego (pady na środku rdzeni) i stąd asymetria; moja wcześniejsza „niemożliwość bez mostka” dotyczyła
  tylko miedzi PCB, mostkiem są końce kabli.
- Zmiany: footprinty Coax_Core_2643102002_TLT_Gorny/_Dolny (hfpa_gen/footprints.py), pola Footprint T2/T3 w gen.py,
  rev M; netlista identyczna z rev L, ERC 0, filecheck identical. PCB przez tools/tlt_rev_m.py (zbudowane i sprawdzone
  najpierw na kopii projektu): strefy D_A/D_B od drenów do padów, OA/OB 3,5 mm do banków, MID 5 mm (7 mm długości),
  usunięte stare korytarze/objazd, 1 przelotka GND (147,5; 112,5).
- Wynik: DRC 0 błędów (5 ostrzeżeń sitodruku jak wcześniej), 0 nieprowadzonych, parity 0; pcb_check OK 19, UWAGA 5,
  BLAD 0. Rezystancja miedzi: bliższa linia 1,73 | 1,88 kw, dalsza 2,06 | 2,20 kw (było 13,0 | 13,0), L1/L2 8,50 | 8,35.
  Najkrótsza droga dalsza 31,7 | 31,7 mm, środkiem 34,1 | 34,1 mm. Pole D_A | D_B 701 | 739 mm² (ok. 1 pF różnicy).
  Resztka ok. 0,15 kw: C49 między Q1 a osią, okno Q2 nad Q2 (ten sam footprint Q1/Q2, decyzja użytkownika).
- Problemy po drodze: BOARD.Remove w pętli psuł typy SWIG (zamiana na BOARD.Delete); generator nadpisuje .kicad_pro
  (te same klasy, inny zapis) i UUID innych footprintów: przywrócone z gita.
- Rysunek: review/rev_m_tlt.png. Raport: review/pcb_check_rev_M.md. Scalenie do master: decyzja użytkownika.

2026-12-08: przegląd rev M względem main_scheme.jpg (polecenie użytkownika: szkic jest schematem głównym). Bez zmian w plikach.
- ERC 0, DRC 0 błędów / 0 nieprowadzonych / parity 0, pcb_check OK 19 UWAGA 5 BLAD 0 (review/pcb_check_rev_M.md).
- Zgodne ze szkicem (lub zmienione decyzją użytkownika): tłumik 220/24/220, T1 4:1, R4‖R5, C1/C2, bias R8/R9 + C46/C47 +
  RV1/RV2 (+R16/R17 rev F), Q3 + R14 + C45 (rev G G-S) + R15 1k (rev G) + D2 do PTT, U1 + D1/C42 w masie + C43/C44,
  D3 (rev G), C49/C50 390 pF (rev J), L1/L2 + C13–C16, TLT 1:4, 2×12×10 nF, balun, R10–R13.
- do użytkownika: węzeł R6–R7 (N$R6.2) nie jest połączony z masą; na szkicu środek dwóch 10 Ω ma symbol masy „⊢”
  (ten sam co przy źródłach Q1/Q2). W dokumentach brak decyzji o tym.
- do użytkownika: konstrukcja TLT/balunu: szkic = para tulei na linię, 3 zw. (balun 3 zw.); BOM = 1 tuleja 2643102002,
  5 zw. (balun 2 zw.), wg Forte (rev K, polecenie użytkownika).
- do użytkownika: odstęp miedzi sieci wyjściowych od GND 1,0 mm (klasa RF_HiPwr) przy odkrytych padach; RF_OUT ok. 245 V
  szczytu przy 600 W/50 Ω, więcej przy SWR. Wartości IPC-2221B do sprawdzenia w normie (brak w review/datasheets).
- znane/pozostałe: szyna +50V do L2 pod rdzeniami T4; BIAS_A/B pod T1 (14,9 | 12,8 mm); resztka asymetrii drenów 0,15 kw
  (C49/C50, okno Q2); króciec C3/C4 4,8 %; README nieaktualne (tytuł rev. F, J1 BNC, 4×100 pF, „3 zwoje”).

2026-12-08: rev N (decyzje użytkownika do przeglądu: 1 tak, 2 szkic zawsze decyduje, 3 popraw, 4 szkic dla MRF300 - ten sam
footprint Q1/Q2). Zbudowane i sprawdzone najpierw na kopii projektu, potem w projekcie.
- Schemat: środek C3–R6–R7–C4 → GND (netlista: R6.2, R7.1 w GND, 32 sieci); T2/T3 footprint para tulei
  Coax_Core_2x2643102002_TLT_Gorny/_Dolny, Spec 3 zw.; T4 Spec 3 zw.; rev N. ERC 0, filecheck identical.
- Footprinty: para tulei (osie ⟂ do osi płytki, końce kabla z bliższego czoła); Coax_Pigtail_Pads ekran ±7 (odstęp 2,5 mm).
  Usunięte nieużywane Coax_Core_2643102002_TLT_Gorny/_Dolny (rev M).
- .kicad_dru: HV_wyjscie_RF_do_GND 2,0 mm, HV_dreny_do_GND 1,5 mm.
- PCB (tools/rev_n.py): T2/T3/J1/J2 podmienione, węzeł R6–R7 w GND + przelotka (122; 107), OA/OB pion x 212,1 (2,9 mm)
  obok tulei, usunięte 4 przelotki GND (287,5; 87,5), (237,5; 67,5), (282,5; 87,5), (247,5; 87,5).
- Wynik: DRC 0 błędów (5 ostrzeżeń sitodruku jak wcześniej), 0 nieprowadzonych, parity 0; pcb_check OK 19 UWAGA 5 BLAD 0
  (review/pcb_check_rev_N.md). Odstępy zmierzone: wyjście ok. 2,0 mm, dreny ok. 1,5 mm od GND. Symetria jak rev M.
- README: rev N, poprawione nieaktualne opisy (tytuł, J1, 390 pF, zwoje). CLAUDE.md: decyzja „szkic decyduje”.

2026-12-08: rev O (pytanie użytkownika: T4 na środku jak na szkicu; zgoda na przeniesienie H12 i C48; prośba o render 3D).
- T4: footprint Coax_Balun_2x2643102002_Osiowy w (264; 98), obrót 0: rdzenie jeden nad drugim, y 72,1–123,9 (środek na
  osi), pady bez zmian. Schemat: tylko pole Footprint T4, rev O; netlista bez zmian, ERC 0.
- H12 (250; 81) → (250; 135), C48 (263,9; 64) → (263,9; 61). Odstęp C48–górny rdzeń ok. 1,6 mm (bryły 3D).
- Bryły 3D: hfpa_gen/models3d.py (VRML, jednostka 0,1 cala, oś y odbita: odwrócona kolejność wierzchołków przy zapisie),
  modele podpięte w footprints.py (parametr models). Pętle kabli w rezerwacjach footprintów (pierwsza wersja wychodziła
  1,8 mm poza obrys TLT w stronę L2: poprawione).
- Wynik: DRC 0 błędów, 0 nieprowadzonych, parity 0; pcb_check OK 19 UWAGA 5 BLAD 0 (review/pcb_check_rev_O.md).
  OUT_A | OUT_B: 12 dróg, max 0,2 %. Szyna +50V dalej pod T4 (bez zmian). Rendery review/render_3d_rev_O*.png.

2026-12-08: przegląd rev O względem main_scheme.jpg (bez zmian w projekcie).
- ERC 0, DRC 0 błędów / 0 nieprowadzonych / parity 0. Netlista zgodna ze szkicem; odstępstwa tylko z listy w BRIEF.md.
- Symetria miedzi (kw, A | B): SEC 11,99 | 11,99; G→R10/R12 7,11 | 7,11; G→R11/R13 10,45 | 10,45; Q-G 3,25 | 3,25;
  G→C3/C4 7,71 | 7,98 (-3,3 %, znany króciec); TLT_O 6,47 | 6,47; OUT 5,42 | 5,42; dreny jak rev M (0,15 kw, zaakceptowane).
- Środki padów na osi y 98: T2, T3, T4; T1 na y 108 (10 mm pod osią; tor bramek elektrycznie równy), J2 na y 93.
- do użytkownika: dokumenty nieaktualne: HANDOFF.md (rev K: korytarze 53,4 mm, T4 obrócony, 5/2 zw.),
  PLACEMENT_RULES.md i ROUTING_RULES.md (C5–C12 4×100 pF, odstęp 1,0 mm), README „T1 na osi symetrii”.
- znane: szyna +50V do L2 pod T4; BIAS_A/B pod T1; ciasne odstępy mechaniczne z brył 3D: zwoje L1/L2 – pętle T2/T3
  ok. 1,8 mm, C48 – rdzeń T4 ok. 1,6 mm. Szkic: kabel balunu idzie wprost do gniazda wyjściowego (u nas pady T4.2/4 +
  14 mm ścieżki RF_OUT + J2) - opcja.

2026-12-08: rev P (decyzje użytkownika po przeglądzie rev O: 1 popraw dokumenty, 2 T1 zostaw, 3 wyjście jak na szkicu).
- Wyjście: kabel balunu T4 wprost do gniazda J2 na panelu. J2 poza płytką (on_board = no; nowy parametr `board` w
  hfpa_gen/kicad.py), footprint T4 tylko z padami 1/3, usunięte: J2 (pola), ścieżka RF_OUT, ścieżki GND T4.4–J2.
  Netlista identyczna, ERC 0. DRC 0 błędów, 0 nieprowadzonych; 2 zamierzone ostrzeżenia parity „No pad found for pin 2/4”
  w T4 (bramka paczki liczy tylko błędy). pcb_check: OK 19 UWAGA 5 BLAD 0 (sekcja 1: RF_OUT „poza płytką”).
- T1 10 mm pod osią: zostaje (decyzja), zapisane w README, CLAUDE.md, BRIEF, PLACEMENT_RULES.
- Dokumenty: HANDOFF.md przepisany na stan rev P; PLACEMENT_RULES/ROUTING_RULES poprawione (C49/C50 zamiast C5–C12,
  J1/J2, T1, odstępy HV, C48 470 µF, footprint TO-247); BRIEF: T4/J2 i T1 na liście decyzji.
- Po drodze: pozostałe ścieżki GND do dawnych padów T4.4/J2 (6 odcinków) wykryte przez pcb_check (obce ścieżki pod T4).

2026-12-08: bryły 3D Q1/Q2 (HT20340S TO-247-3L, karta s. 5–6: A 15,8, B 21,0, H 5,0, J 2,0, K 2,35, F 1,2, L 0,6, G 5,44;
otwór Ø3,6 orientacyjnie) i R1–R3 (PWR220T-20, karta s. 2: 10,1 × 6,0 + 8,63, grubość 4,0, tab 1,23, otwór Ø3,6,
nóżki 0,72/5,08, oś 2,25). Footprinty TO-247-3_Cutout / TO-220-2_Cutout z modelami; na płytce przeładowane skryptem
tools/modele_3d.py (pozycje bez zmian). Schemat bez zmian; DRC jak w rev P (0 błędów, 2 zamierzone ostrzeżenia T4).

2026-12-08: bryły 3D: T1 z uzwojeniami (wg Forte, praca s. 23: 2 zw. pierwotne, 1 zw. wtórne; średnice orientacyjne) i
RV1/RV2 Bourns 3269W (karta: 6,35 × 6,35 × 4,32, wyprowadzenia 1,02, na padach footprintu KiCada). Model 3269W dopisany
na płytce (tools/model_3269w.py), bo biblioteczny .step nie istnieje w KiCad 10; DRC bez nowych ostrzeżeń.
Uwaga: Spec T1 w BOM nie podaje liczby zwojów (tylko rdzeń); Forte: 2:1, wtórne = ekran RG142. Do decyzji użytkownika.

## 2026-12-09: poprawki DRC po ręcznej edycji płytki przez użytkownika (etap pcb)
Użytkownik przesunął elementy o -34 mm i skrócił płytkę z lewej strony (lewa krawędź usunięta, obrys otwarty).
Na prośbę użytkownika poprawione (pcbnew API, bez generatora):
- obrys domknięty: lewa krawędź x = 39,66 mm, narożniki R3 jak po prawej (płytka 228,3 × 120 mm);
- usunięte 12 przelotek siatki zszywającej, które po przesunięciu kolidowały: 3 w wycięciu przy R1–R3 (wiszące, brak połączenia GND),
  5 w otworach H3/H5/H8, 1 GND za blisko /BIAS_RAIL (0,075 mm), 3 dawne GND wchłonięte przez pady (J1 → /RF_IN, tab Q3 → /BIAS_RAIL);
- usunięty zdublowany wiszący odcinek Net-(Q3-G) przy C45;
- przesunięte oznaczenia H2, L1, H3 (sitodruk poza krawędzią / na J3).
Wynik: DRC (z wypełnieniem stref) 0 naruszeń, 0 niepołączonych; parity: tylko 2 zamierzone ostrzeżenia T4 (rev P).
tools/pcb_check.py: BŁĄD 0, UWAGA 7 (te same kompromisy co przy przekazaniu).

## 2026-12-09: maska B.Mask otwarta na całym spodzie (decyzja z BRIEF 2026-12-08, dotąd niewdrożona)
- B.Mask: wypełniony prostokąt na cały obrys = goła miedź GND pod płytą Cu 3 mm (kontakt termiczny i masa RF).
- Sprawdzone: na B.Cu tylko GND (brak padów/przelotek innych sieci; J4/J5 mają otwory NPTH Ø6,2 bez miedzi).
- Dodana strefa zakazu miedzi B.Cu Ø12 wokół otworu J4 (+50 V, śruba M5), zgodna z otworem Ø12 w płycie Cu;
  wcześniej masa dochodziła do krawędzi otworu (0,6 mm od gwintu).
- DRC: 0 naruszeń, 0 niepołączonych; parity: 2 zamierzone ostrzeżenia T4.

## 2026-12-09: rev Q – zasilanie 50 V przez XT60PT-M (SMD)
- Decyzja użytkownika: gniazdo XT60 SMD, męskie; + po prawej patrząc na czoło (= styk przy ściętych narożnikach).
- Schemat: J4 = XT60PT-M (1 = +50V, 2 = GND), J5 usunięty; gen ERRORS 0, filecheck identical True, ERC 0.
- Footprint ze skali rysunku karty AMASS V1.2 (brak land patternu w karcie) – do sprawdzenia z próbką.
- PCB: DRC 0 / niepołączone 0; parity: 2 zamierzone ostrzeżenia T4; pcb_check BŁĄD 0.

## 2026-12-09: J4 (XT60PT-M) przesunięty, czoło 5 mm poza obrysem (do obudowy)
- Środek korpusu (261,65; 56), czoło x = 273 (krawędź 268); szczeliny zatrzasków x = 262,65 (na płytce).
- Strefa +50V 242–259,5 × 44–55; 5 przelotek GND pod nowym położeniem padów usuniętych, 4 dodane przy padzie GND.
- Sitodruk footprintu skrócony do krawędzi; oznaczenie J4 na lewo od gniazda. Karta XT60PT-F usunięta.
- DRC 0 / niepołączone 0; parity: 2 zamierzone ostrzeżenia T4; pcb_check BŁĄD 0 (szyna +50V 10 mm, dT 9 K).

## 2026-12-09: przegląd własny płytki po ręcznych zmianach użytkownika (bez Gemini)
- DRC (wypełnienie stref, wszystkie poziomy, z wykluczeniami): 0 naruszeń, 0 niepołączonych; parity: 2 zamierzone T4.
- Symetria RF bez zmian względem przekazania: SEC, Q-G, TLT_O, OUT 0,0–0,4 %; pin-pin 14 par identyczne (0,00 mm);
  Q1/Q2, T2/T3, L1/L2, C13–C16 na osi y = 98 (przesunięcie/lustro 0,00 mm). Znane z przekazania: D_A/D_B pole 5,2 %
  (ten sam footprint Q1/Q2, decyzja), G_A/G_B króciec C3/C4 4,8 % (w HANDOFF 7,71 | 7,98 kw.).
- Zmienione przez użytkownika: blok bias/regulatora (U1, Q3, D1–D3, C41–C45, R14/R15, J3), RV1/RV2, R16/R17, R1–R3
  (+7,96 mm, wycięcie przesunięte razem – obudowy w oknie), J1, H3/H5/H8/H10, H1 usunięty. C46 obrócony:
  C46–R8 6,3 mm vs C47–R9 4,1 mm (odsprzęganie biasu, drobna asymetria).
- Ciągłość masy B.Cu: 98,1 %, 1 wyspa (skrypt liczył pole ze stałych generatora 252 mm – poprawione w tools/pcb_check.py).
- BRIEF: otwór Ø12 w płycie Cu pod J4 już niepotrzebny (XT60 SMD).

## 2026-12-09 rev R: +12 V XT60 i PTT jack 3,5 mm z przodu (prośba użytkownika)
- Schemat (generator): J3 = Conn_XT60 / AMASS_XT60PT-M (1 = +12V przez D3, 2 = GND); J5 = Conn_Jack_TRS /
  Jack_3.5mm_SJ-3523-SMT_Edge (T = PTT, S = GND, R = no-connect). Rev R. gen.py ERRORS 0, filecheck identical, ERC 0.
  UUID symboli bez zmian (J3 ten sam licznik; J5 dopisany na końcu).
- Część: Same Sky SJ-3523-SMT-TR (TME SJ3523SMTTR, 426 szt.); Lumberg 1503 02 odrzucony: pola bliżej czoła, mniejszy wysięg.
- PCB (pcbnew, KiCad zamknięty): J3 rot 180 w (46,01; 143), J5 rot 90 w (43,16; 125); czoła obu w x = 34,66 (5 mm przed
  krawędzią 39,66, jak J4). Występ obrysu pod J5 do x = 37,96 (y 118,5–131,5). D3 → (59,16; 144,2), C41 → (61,4; 139,6) rot 90.
  Nowe ścieżki: D3-A 1 mm, +12V 0,5 mm, PTT 0,5 mm (y = 133,4 do D2). Usunięte 4 przelotki GND pod J5.
  Maska B.Mask rozszerzona na występ. Usunięta reguła DRU REDCUBE (J4/J5 M5, nieaktualna od rev Q).
- DRC (refill, wszystkie poziomy): 0 naruszeń, 0 niepołączonych; parity: tylko 2 zamierzone ostrzeżenia T4.
  pcb_check: OK 19, UWAGA 5, BLAD 0 (bez zmian). Symetria toru RF nietknięta (zmiany tylko w części DC z przodu).

## 2026-12-09 decyzja użytkownika: dwa dławiki L1/L2 zostają
- Pytanie o jeden dławik na +50 V. Jeden zwykły dławik odrzucony: cały prąd drugiego drenu płynąłby przez linie TLT
  (D_A → T3 → TLT_MID → T2 → D_B), ok. 30 A·zw na tulejach 2643102002 (ferryt 43) → nasycenie, utrata symetrii, ok. 20 A
  w jednym dławiku. Wariant z dławikiem bifilarnym (DC strumienie się znoszą) omówiony, nie wdrożony (odstępstwo od szkicu).
- Decyzja: zostają osobne L1 i L2 wg szkicu. Uwagi recenzenta o zastąpieniu ich jednym dławikiem odrzucać bez nowego dowodu.

## 2026-12-09 symetria: C46 i otwory dociskowe przy Q2 (prośba użytkownika)
- C46 ustawiony jak C47 (obrót 180°, przesunięcie −40 mm w y jak Q1/Q2, R8/R9): (77; 84). BIAS_A poprowadzona od dołu
  (y = 85,6, 0,8 mm) do pola C46; odstęp do pola GND 0,47 mm.
- H8 → (83; 92,8): lewy górny róg okna Q2 jak H6 przy Q1 (84; 52), 1,7 mm od dokładnego przesunięcia (C3, ścieżka G_A).
- H10 → (114; 98): prawa strona Q2 na osi między strefami D_A/D_B (pozycja jak H7, (114; 92), leżałaby w miedzi D_A).
  Obie strefy drenów tracą po 21,4 mm² (698,5→677,1 | 736,4→715,0; różnica 5,2 → 5,3 %). Usunięta 1 przelotka GND pod H8.
- DRC: 0 / 0, parity: 2 zamierzone ostrzeżenia T4; pcb_check OK 19, UWAGA 5, BLAD 0; B.Cu 98,0 %, 1 wyspa.
- Mechanika: otwory H8 i H10 w płycie Cu w nowych miejscach.

## 2026-12-10 rev T: sygnalizacja LED (prośba użytkownika)
- Rev S (przekaźniki RX/TX, branch `przekazniki-tr`) porzucona przez użytkownika; powrót na master (rev R).
- Dodane J6–J8 JST PH S2B-PH-SM4-TB (footprint z biblioteki KiCada) i R18 4,7k (+12V), R19 22k 1206 (+50V), R20 1,8k (BIAS_RAIL).
- gen.py ERRORS 0; filecheck identical True; ERC KiCad 0 naruszeń; UUID istniejących symboli bez zmian (Update PCB bezpieczny).
- PCB: użytkownik robi Update PCB from Schematic i rozmieszcza J6–J8, R18–R20 sam (generator PCB zamknięty).
- Poprawka: symbol Conn_01x02_L z pinem MP (pola mocujace JST) oznaczonym jako niepodlaczony; usuwa 6 ostrzezen "no pin MP" przy Update PCB. Bledy T4 pad 2/4 przy Update = zamierzone (rev P).
- Uwaga: footprinty PCB mialy sciezki do UUID symboli z rev L (64 z 78 niezgodnych, zmiany rev M-R robione skryptami po ref). Update PCB tylko z opcja "Re-link footprints ... reference designators".

## 2026-12-10 rev T: przegląd rozmieszczenia użytkownika + naprawa przelotek GND
- Zmiany użytkownika (porównanie z commitem 0995cc7): nowe J6 (39,2; 102,0), J7 (193,8; 99,7), J8 (61,0; 93,9), R18–R20;
  przesunięte C42–C45, D1, Q3, R14 (blok U1/Q3), H6, H7, H8, H12, H13, H14; **H10 usunięty**. Usunięte 38 przelotek GND
  (głównie x 17–64, y 92–118 oraz 3 przy J7), dodane 11 (przy padach GND nowych elementów).
- DRC (refill): 0 naruszeń, 0 niepołączonych, parity tylko 2 zamierzone ostrzeżenia T4.
- Naprawa przelotek (`tools/rev_t_vias.py`, pcbnew, KiCad zamknięty, najpierw na kopii): w obszarach zmienionych przez
  użytkownika przywrócone usunięte przelotki tam, gdzie nadal mieszczą się w wypełnieniu GND F.Cu i B.Cu (z zapasem
  0,15 mm), poza courtyardami (+0,3 mm) i ≥ 0,5 mm od otworów; luki > 6 mm dopełnione siatką 5 mm. Dodano 20 przelotek
  (342 → 362). DRC po zmianie: 0 / 0; pcb_check OK 17, UWAGA 7, BŁĄD 0 (`review/pcb_check_rev_T.md`).
- Do użytkownika: brak H10 (docisk Q2 ma tylko H8, Q1 ma H6+H7); +50V do R19 ścieżką 0,25 mm (prąd ok. 2 mA, poprawne,
  pcb_check zgłasza ją fałszywie jako zwężenie gałęzi L1/L2); nowe położenia otworów trzeba przenieść na rysunek płyty Cu.

## 2026-12-10 rev T (2): ścieżki PTT/BIAS_RAIL i H6 (użytkownik), przelotki, rysunek płyty Cu
- Zmiany użytkownika: PTT poprowadzony y = 94,41 (zamiast 93,4), BIAS_RAIL do R20/J8 inną drogą; H6 (25,58; 8,06) →
  (29,47; 77,46) pod oknem Q2. Usunięte 5 przelotek GND, dodane 3. DRC wersji użytkownika: 0 / 0.
- `tools/rev_t_vias.py` przerobiony: porównuje z wersją odniesienia (ostatni commit) i sam wyznacza zakres naprawy.
  Przywrócone 2 przelotki: (17,5; 99,74), (24,5; 97,84); razem 362.
- `tools/rev_t_plate.py`: rysunek płyty Cu na Dwgs.User od nowa. Obrys = główny obrys PCB 228,34 × 120 mm, naroża R3
  (stary prostokąt wystawał 0,8 mm w lewo i miał ostre naroża, bez otworów). 12 × Ø3,4 przelotowe pod M3 w osiach
  H2–H9, H11–H14 (H1 i H10 nie istnieją); 6 × Ø3,0 prześwit pod kołki NPTH J3/J4/J5. Eksport: `review/plyta_cu_rev_T.dxf`,
  `review/plyta_cu_rev_T.pdf` (Dwgs.User, współrzędne arkusza KiCada).
- DRC: 0 / 0, parity 2 zamierzone T4; pcb_check OK 17, UWAGA 7, BŁĄD 0.
- Do użytkownika: przy Q1 został tylko H7 (H6 przeszedł do Q2; Q2 ma H8 + H6, oba z lewej). Brak otworów pod śruby
  przez taby Q1/Q2/R1–R3: jeśli tranzystory/rezystory mają być przykręcone do płyty, trzeba dopisać gwinty w płycie.

## 2026-12-10 rev T (3): otwory tabów w płycie Cu, wymiary, bryła 3D JST (prośba użytkownika)
- Decyzja użytkownika: Q1/Q2 i R1–R3 przykręcone do płyty Cu. `tools/rev_t_plate.py`: 5 × Ø3,4 pod M3 przez taby.
  R1–R3: karta PWR220T-20 s. 2 (Ø3,6, środek 2,5 mm od górnej krawędzi tabu, tab + korpus 14,63) → (2,54; −15,89)
  w układzie footprintu. Q1/Q2: karta HT20340S (s. 5–6) nie podaje otworu; wzięty z biblioteki KiCada
  TO-247-3_Horizontal_TabDown (Ø3,6, 14,78 nad dolną krawędzią korpusu 15,9 × 20,95, zgodnego z kartą A/B) → (5,44; −19,81).
  Skrypt sprawdza, że każdy otwór leży w oknie PCB. **Do sprawdzenia na prawdziwym HT20340S przed wierceniem płyty.**
  Bryła TO-247-3L_HT20340S.wrl: otwór przesunięty na to samo miejsce (było „orientacyjnie” 5,5 od góry).
- Wymiary 252 → 228,34 × 120 mm w BRIEF, HANDOFF, README; pcb_check bierze zakres płyty z Edge.Cuts zamiast z generatora.
- J6–J8: footprint biblioteczny wskazuje na nieistniejący .step (brak w instalacji i w kicad-packages3D). Własna bryła
  `JST_PH_S2B-PH-SM4-TB.wrl` z `hfpa_gen/models3d.py` (karta JST ePH s. 4: B 7,9, głębokość 6, wysokość 5,5,
  końcówki 2,6; s. 2 rozstaw), dopisana skryptem `tools/model_jst_ph.py`. Karta zapisana: `review/datasheets/JST_ePH.pdf`.
- DRC 0 / 0, parity 2 zamierzone T4; pcb_check OK 17, UWAGA 7, BŁĄD 0.

## 2026-12-10 BOM zakupowy (prośba użytkownika)
- `BOM/HF_PA_2xHT20340S_zakupy.xlsx` z `tools/make_bom_xlsx.py` (netlista XML ze schematu): arkusz Elementy (85 oznaczeń,
  link do sklepu w każdym wierszu), Zamówienie (37 pozycji, ilości formułą SUMIF + kolumna zapasu), Legenda.
- 13 części ze stronami produktów TME (adresy widziane w wynikach wyszukiwania TME 2026-12-10, bez stanu i ceny);
  IRF9520NSPBF i PWR220T-20 nie ma w TME → wyszukiwanie Mouser (niesprawdzone); HT20340S → Andesource (z karty);
  pasywne bez MPN → wyszukiwanie TME po wartości i obudowie (wybór części po stronie użytkownika).
- iBOM (InteractiveHtmlBom) nie wygenerowany: uruchomienie pobranego kodu wtyczki zablokowane w sesji; do zrobienia przez
  użytkownika (KiCad Plugin and Content Manager albo polecenie z odpowiedzi).

## 2026-12-10 rev T1: części pasywne i pola zakupowe (prośba użytkownika)
- Tabela `BUY` w `hfpa_gen/gen.py` (po finalize): MPN = numer zamówieniowy sklepu, Producent, Sklep, Link, Zakup dla
  wszystkich 85 symboli (brak wpisu = błąd generatora). gen ERRORS 0, filecheck identical True, ERC 0, 640 UUID bez zmian.
  Zmiany UUID w HF_PA.pretty i kolejność kluczy w .kicad_pro po regeneracji cofnięte (bez treści).
- PCB: `tools/pcb_fields.py` przepisuje 5 pól na footprinty (ukryte, F.Fab), 420 wartości; DRC 0/0, parity tylko 2 T4.
- Wybór części (TME, strony produktów czytane 2026-12-10): 0805/1206 Yageo RC (na stanie, R20 brak), C41/C42–C47/C44
  na stanie. Brak na stanie: C1–C4 KEMET C1206C103J1GACTU, C13/C15 Murata GRM32DR72E104KW01L, C14/C16 Walsin
  1206B103K251CT, R4/R5 Viking CRP12FL4--60R4 (MOQ 4000), R10–R13 Littelfuse TFR1206BFG4R70NR (MOQ 5000).
- Do użytkownika: C49/C50 390 pF C0G 1210 ≥ 500 V – nie ma w TME; R6/R7 10 Ω 3 W tylko 2512 (Royal Ohm SP123WJ0100T2E)
  na polach 2816; Q3 IRF9520NSPBF wycofany (zamiennik Vishay IRF9520SPBF wymaga sprawdzenia karty); PWR220T-20 nie
  znaleziony w TME ani DigiKey; Mouser nie odpowiadał (brak numerów Mouser).
- `BOM/HF_PA_2xHT20340S_zakupy.xlsx` przebudowany z pól schematu. iBOM użytkownika (BOM/ibom.html) do odświeżenia.

## 2026-12-11 etap pcb, runda 4: paczka recenzji Gemini (płytka rev T1 użytkownika)
- Bez regeneracji (generator PCB zamknięty). filecheck: identical True (39 sieci; pojedyncze piny J5.R i J6–J8.MP
  zamierzone). Bramka: ERC 0, DRC 0 błędów, 2 ostrzeżenia = zamierzone parity T4; gate pass.
- `tools/pcb_check.py` → `review/pcb_check_rev_T1.md`: OK 17, UWAGA 7, BŁĄD 0 (361 przelotek). „+50V 0,25 mm → ΔT 809 K”
  to ścieżka do R19 (LED +50V, ok. 2,2 mA), fałszywy alarm skryptu; odcinki 2 mm to odejścia do C13–C16.
- Uzupełniona informacja dla recenzenta: BRIEF (rev T1: XT60 J3/J4, jack J5, J6–J8, C48 470 µF/80 V, nieużywane karty,
  sekcja „Etap pcb, runda 4”), nota w HANDOFF o zmianach Q–T1, REVIEWER_PROMPT (wejście etapu pcb), tytuł README.
- `make_review_pack.py`: dołącza najnowszy pcb_check, `.kicad_dru`, `.kicad_pcb`, rysunek płyty Cu; tylko footprinty
  obecne na PCB; pomija karty nieużywanych elementów; rendery 2700 × 1800.

## 2026-12-11 rev T2: zamienniki części niedostępnych (prośba użytkownika; sklepy: TME, potem Mouser/DigiKey/Farnell)
- Stany czytane w przeglądarce (Claude in Chrome) 2026-12-11. Zmiany tylko w tabeli `BUY` w `hfpa_gen/gen.py` i w Spec
  R10–R13; gen ERRORS 0, filecheck identical True, ERC 0. UUID-owe zmiany w HF_PA.pretty i format .kicad_pro cofnięte.
- PCB (zgoda użytkownika): `tools/pcb_fields.py` (teraz także pole Spec) – DRC 0/0, parity tylko 2 zamierzone T4,
  ścieżki/strefy/pozycje bez zmian (porównanie z kopią sprzed zmiany).
- Zamienniki: C1–C4 GRM3195C2A103JA01D, C13/C15 C1210W104KCRACTU, C14/C16 C1206C103JARACTU, R10–R13 ERJ8BQF4R7V,
  R20 RK73H2ATTD1801F, Q3 IRF9520SPBF (TME); C17–C40 C3225C0G2J103G125AA, C49/C50 C1210C391KDGACAUTO, T1 2843000302,
  R1/R3 PWR220T-20-2200J, R2 TBH25P24R0JE (Mouser). Kontrole: Q3 karta Vishay 91075 s. 1–2; R2 karta Ohmite TBH s. 2
  vs okno PCB (ramka okna R1–R3 względem R2: y −20,05…−3,25; korpus TBH przy otworze (2,54; −15,89): −18,94…−3,54
  w najgorszym razie); R6/R7 2512 na polach 2816 (pole 1,0–4,0 mm od środka).
- Odrzucone: PWR221T-30-24R0J (karta: 16,26 mm, otwór 3,18 od góry – korpus wychodzi 0,44 mm poza okno), KOA WK73R
  60,4 Ω 3 W (obudowa odwrócona 1225), Knowles 390 pF 630 V (obudowa 1111, zakończenie Ag).
- Do użytkownika: R4/R5 60,4 Ω ≥ 2 W 2512 brak na stanie (TME, Mouser); na stanie TE CRGP2512F56R 56 Ω 2 W = zmiana wartości.
  RG316-25 nieszukany. Karty nowych części nie są zapisane w review/datasheets/ (pobieranie wymaga zgody).

## 2026-12-11 rev T3: R4/R5 56 Ω (decyzja użytkownika)
- Obliczenie wpływu 60,4 → 56 Ω (README rev T3): napięcie bramek −0,14 dB, VGS szczyt −0,1 V, moc R4/R5 +4 %, WFS bez zmian.
- Zgłoszone użytkownikowi przy okazji: na 1,8 MHz szczyt VGS przy 15 W ok. 9,7 V, przy 20 W > 10 V (reaktancja C3/C4 10 nF).
- gen ERRORS 0, filecheck identical True, ERC 0; `tools/pcb_fields.py` synchronizuje teraz też Value; DRC 0/0, parity 2 T4,
  geometria PCB bez zmian. Arkusz xlsx: przebudowa po zamknięciu pliku przez użytkownika (był otwarty).

## Runda 4 (etap pcb, Gemini, płytka rev T1) – verdict fail, 4 uwagi
Runda 4 | R4-001 | blocker | do użytkownika | Polaryzacja XT60 J3/J4. Gemini (rzut z karty Amass s. 1): „+” = gniazdo prostokątne, ścięte narożniki = „−”, czyli odwrotnie niż decyzja użytkownika z rev Q („+” przy ściętych narożnikach). Karta V1.2 ma tylko rysunek bez oznaczeń styków na widoku czołowym; znak „+” jest na widoku bocznym, którego przypisanie do styku zależy od interpretacji rzutu – nie rozstrzygam. Skutek pomyłki na J4: −50 V na C48 i Q1/Q2 (brak zabezpieczenia), na J3 blokuje D3. Sprawdzić fizycznie: gotowy przewód XT60 (czerwony = +) przyłożony do gniazda / oznaczenia na obudowie próbki; dopiero potem ewentualna zamiana padów w footprincie (+ przeróbka strefy +50 V i GND przy J4, J3).
Runda 4 | R4-002 | major | przyjęta (do poprawy przez użytkownika) | J6 (JST PH boczny): courtyard J6 kończy się na x = 94,32, R14/C45 zaczynają się na x = 96,61 (2,3 mm); wtyk PHR-2 wystaje ok. 3,6 mm (karta JST ePH s. 2, 4: głębokość 6,0, z wtykiem 9,6) + wyjście przewodów. Przesunąć R14/C45 (np. bliżej Q3.G) albo obrócić/przesunąć J6, ≥ 8 mm wolnego przed gniazdem.
Runda 4 | R4-003 | minor | przyjęta (informacyjnie) | J7: 3,9 mm od czoła wtyku do pola H13 na wyjście przewodów; H2/H3 ok. 4,2 mm od obudów XT60 (podkładka M3 7 mm zostawia ok. 0,75 mm). Przy montażu: śruby z łbem walcowym bez szerokich podkładek albo przesunąć J7 o kilka mm w lewo.
Runda 4 | R4-004 | minor | przyjęta (szerzej) | Przelotki GND 0,4 mm w padach SMD: środek w padzie C15.1, C49.2, C50.1, J1.2, T1.2, R3.2 (oraz znane Q1.2/Q2.2 – HANDOFF p. 5); na krawędzi padu R1.2, C13.2, C47.2, C49.2/C50.1 (druga przelotka). Montaż ręczny łagodzi problem, ale dla C49/C50 (RF dren): przesunąć przelotki 0,3–0,5 mm poza pad albo zamówić przelotki zalane i zakryte (PCBWay: via filled + capped).

## PCB rev T4 (2026-12-11, zgoda użytkownika, skrypt tools/rev_t4_fixes.py, pcbnew API)
- R4-002 wdrożone: R14 (obrót 180°) na (102,6; 141,5), C45 (obrót 0°) na (102,6; 143,5), na prawo od pionu bramki Q3 (x = 99,44). V_BIAS_IN nową ścieżką 0,25 mm: prawe pady → x = 105,5 → w dół między padem bramki a tabem Q3 → pad źródła Q3 (102,2; 153,87). Przelotka GND (102,5; 144,74) → (102,5; 145,6). Odstęp courtyardów J6 → R14/C45: 6,5 mm (wcześniej 2,3); dalej w prawo się nie da (pion V_BIAS_IN w szczelinie 2,15 mm między bramką a tabem Q3).
- R4-004 wdrożone dla kondensatorów: przelotki GND poza pady (grobla maski 0,25 mm), z dociągniętym odcinkiem: C13.2 → (154,47; 57,50), C15.1 → (154,47; 142,50) (w dół, bo w prawo ścieżka +50 V 2 mm), C47.2 → (76,55; 125,38), C49.2 → (107,20; 88,70) i (105,00; 88,00), C50.1 → (107,20; 128,70) i (105,00; 128,00).
- Bez zmian (świadomie): przelotki w dużych padach GND Q1/Q2 (źródła, HANDOFF p. 5), R1/R3 (tab PWR220T, odprowadzanie ciepła), J1, T1 – duże pady, ryzyko nagrobkowania nie dotyczy; przy zamówieniu: przelotki zalane i zakryte albo lutowanie ręczne.
- Strefy wypełnione ponownie. DRC: 0 naruszeń, 0 niepołączonych, parity tylko T4 pin 2/4.

## PCB rev T5 (2026-12-11): R4-001 XT60 – PRZYJĘTA
Użytkownik sprawdził próbkę: Gemini miał rację (+ = gniazdo prostokątne, − = ścięte narożniki). Footprint (hfpa_gen/footprints.py, gen.py: ERRORS 0, filecheck identical True, schemat bez zmian): pad 1 (+) na lokalne y = +3,6, pad 2 (−) na −3,6, znaki +/− zamienione. PCB (`tools/rev_t5_xt60.py`): J3/J4 pady i znaki zamienione; strefa +50V: L (242–249,5 × 44–56,2, potem 242–259 × 56,2–62,6) do J4.1 (254,9; 59,6); usunięte przelotki GND (243,5; 57,5), (244,3; 59,6), (243,5; 62,5); nowe GND: (260,3; 50,6/52,4/54,2), (252/254/256; 48,4) przy J4.2 i (50/53/56; 151,2) przy J3.2; D3 obrócona o 180° (anoda 59,16; 142,8), D3-A 1 mm z J3.1, +12V 0,5 mm z katody do (63,35; 144,15). DRC: 0 naruszeń, 0 niepołączonych, parity tylko T4. Wcześniej zapisano ręczną zmianę użytkownika przy C50 (commit c405d57).

## Runda 5 (etap pcb, Gemini, płytka rev T5) – verdict PASS, gate pass, 3 uwagi minor; pętla zakończona
Runda 5 | R5-001 | minor | przyjęta (do wykonania po zgodzie użytkownika) | Szyjka strefy +50V do J4.1: 7,5 mm (pion) i 6,2 mm (poziom, wcięcia od przelotek GND y = 63,6); IPC-2221 ΔT ok. 14–20 K przy 20 A na odcinku kilku mm (wobec 9 K na ścieżce 10 mm). Odcinek krótki, nad płytą Cu, ale tanio poprawić: poszerzyć pion do x = 250,4 i przesunąć rząd przelotek GND z y = 63,6 niżej, poziom do ok. 8 mm.
Runda 5 | R5-002 | minor | do użytkownika | C50.1 bez przelotek GND w promieniu 3 mm (najbliższa 3,56 mm) po ręcznej zmianie użytkownika (commit c405d57: usunięte przelotki (107,2; 128,7), (108,8; 128), (104; 128)); C49.2 ma 3. Asymetria masy kondensatorów drenowych A/B. Zapytać, dlaczego usunięte; jeśli bez powodu – przywrócić 2–3 przelotki poza padem jak przy C49.
Runda 5 | R5-003 | minor | przyjęta (tania) | Przelotki GND 0,025–0,05 mm od krawędzi padów C14.2, C16.1 (161,475; 55,5 / 140,5) i C49.2 (108,8; 88) – stan sprzed rev T4. Przesunąć o +0,3 mm w x (161,78) i +0,25 mm (109,05), grobla maski ≥ 0,25 mm.

## PCB rev T6 (2026-12-11, zgoda użytkownika, `tools/rev_t6_fixes.py`): uwagi rundy 5 wdrożone
- R5-001: strefa +50V do J4.1: pion 242–250,4, poziom 55,4–64,0 (wcześniej 242–249,5 / 56,2–62,6); rząd przelotek GND (248–256; 63,6) → y = 65,2.
- R5-002: użytkownik usunął przelotki przy C50 bez powodu; przywrócone (104; 128), (105; 128), (107,2; 128,7), (109,05; 128) – układ jak przy C49. pcb_check: C49.2 i C50.1 po 3 przelotki w 3 mm, najbliższa 1,2 mm (symetria).
- R5-003: przelotki (161,475 → 161,78; 55,5 i 140,5) przy C14.2/C16.1 i (108,8 → 109,05; 88) przy C49.2, odcinki dociągnięte.
- DRC: 0 naruszeń, 0 niepołączonych, parity tylko T4. pcb_check_rev_T6.md: OK 17, UWAGA 7, BŁĄD 0.

## Konsultacja Gemini (2026-12-12): przelotki GND poza padami (`review/consult_vias.json`, wariant `tools/variant_vias_out.py`)
Gemini: rekomendacja A (przenieść wszystkie 13, także Q1/Q2), zgadza się z oszacowaniem Claude'a. Indukcyjność macierzy 8 przelotek przy źródle Q1/Q2: Claude 0,18 → 0,21 nH, Gemini (ze sprzężeniem wzajemnym) 0,25 → 0,29 nH; przyrost 0,03–0,04 nH ≈ 0,008 Ω przy 30 MHz; tab = źródło na płycie Cu (karta HT20340S s. 1), pin 2 równoległy z kilkoma nH nóżki – pomijalne. R1/R3/J1/T1: bez znaczenia elektrycznego.
V-001 | minor | przyjęta | blok 2×2 pod Q1.2/Q2.2 miał 1,501 mm do /D_A,/D_B (zapas 0,001) → x 100,4/101,6, y 81,45/82,65 (+40 dla Q2): 1,70 mm.
V-002 | minor | przyjęta | kolumna x = 99,6 przy Q1.2/Q2.2 0,19 mm od padu → x = 99,5 (0,29 mm), 1,85 mm do bramki.
V-003 | minor | przyjęta | wiertła na linii sitodruku: blok j.w., R1/R3/J1 o +0,25 mm dalej od padów.
V-004 | minor | częściowo | (85; 140) przy J6.2 → (85; 139,8), tanio. (88; 107) między R6.2/R7.1 zostaje: to celowe uziemienie środka C3–R6–R7–C4 (szkic), przelotka zakryta maską (tenting F = yes), nie leży w padzie.

## PCB rev T7 (2026-12-12, zgoda użytkownika, `tools/rev_t7_vias.py`): przelotki poza padami (rekomendacja A + V-001..V-004)
22 przelotki przesunięte: Q1.2/Q2.2 blok 2×2 (100,4/101,6; 81,45/82,65 i +40), kolumna x 99,6 → 99,5, R1.2 (61,94; 77,65), R3.2 (85,94; 77,05/78,25), J1.2 (43,5; 95,4), T1.2 (54,15; 112), J6.2 (85; 139,8). DRC 0 / niepołączone 0 / parity tylko T4; brak przelotek w padach SMD; pcb_check_rev_T7.md: OK 17, UWAGA 7, BŁĄD 0 (Q.S: 8 przelotek w 5 mm, najbliższa 2,0 mm).

## Zamienniki BOM (2026-12-13, `review/zamienniki.xls` od Gemini): ocena, schemat rev T8 (tylko pola zakupowe)
Ceny i stany sprawdzone w przeglądarce (TME, Mouser), zasada użytkownika: tańszy zamiennik zostaje główną pozycją,
jeśli jest technicznie równy lub lepszy; koszty wysyłki brane pod uwagę. Ceny: `tools/bom_ceny.py`.
- przyjęta | C14/C16 Yageo CC1206KKX7RBBB103 500 V (1,14 zamiast 1,62 zł).
- przyjęta | C17–C40 Yageo CC1210JKNPOZBN103 C0G 630 V 1210 5 % (Mouser 44,64 zamiast 90,24 zł).
- przyjęta | C42/C43/C45–C47 Murata GRM216R71H103KA01D (0,70 zamiast 1,77 zł); C44 GRM31CR71E106MA12L ±20 % (1,70 zamiast 2,01 zł).
- przyjęta | C49/C50 KYOCERA AVX 12107A391JAT2A C0G 500 V 1210 (Mouser 14,44 zamiast 19,18 zł; schemat: min. 500 V).
- przyjęta | D1–D3 Diotec 1N4148W-AQ SOD-123F; R14/R18 Vishay CRCW0805; R20 Panasonic ERA6AEB182V (bez minimum 10 szt.).
- przyjęta | U1 onsemi MC7805CD2TG (D2PAK 1=IN, 2/tab=GND, 3=OUT jak L7805; 1 A przy ok. 15 mA). Wartość symbolu zostaje L7805CD2T.
- przyjęta | J1 XINYA R-807 (izolacja PS, wejście ok. 20 W); J2 zostaje YIZN UHF-202 (600 W).
- przyjęta | linka FLRY-B 1,5 mm² na L1/L2 zamiast szpuli drutu (izolacja 60 V nominalnie: sprawdzić temperaturę dławików).
- odrzucona | C1–C4 z DigiKey: oszczędność 1,76 zł, osobna wysyłka.
- odrzucona | R2 Ohmite TCH35P24R0JE: oszczędność 1,32 zł, położenie otworu nie sprawdzone w karcie.
- odrzucona | R10–R13 Yageo RC1206FR-074R7 0,25 W: gorzej niż 0,5 W, a szacunkowo ok. 0,2 W na rezystor przy 30 MHz.
- odrzucona | RV1/RV2 SR Passives 1806WSMD-1K: rozstaw nóżek 6,7 mm zamiast 4,83 mm (footprint 3269W). Bourns 3269W
  przeniesiony do Mouser (TME: tylko zamówienie specjalne, minimum 27 szt. = 334,53 zł).
- odrzucona | RG142 McGill z DigiKey Marketplace: osobna wysyłka, koszt nieznany; zostaje Telegärtner z TME.
- do użytkownika | kabel 25 Ω T2/T3 jako 2× RG316 równolegle: zmiana budowy linii TLT 600 W.
- bez zmian (recenzent: brak tańszego, potwierdzone ceną) | C13/C15, C41, C48, J3–J8, L1/L2, Q3, R1/R3, R4–R9, R15–R17, R19, T1–T4.
