# Przekazanie płytki użytkownikowi: HF_PA_2xHT20340S, etap route (2026-12-08)

Od tego commita (tag `handoff-to-user`) **generator PCB jest zamknięty**. Plik `HF_PA_2xHT20340S.kicad_pcb`
poprawiasz Ty, w KiCadzie. Claude nie uruchamia już `hfpa_pcb/build.py`, bo nadpisałby Twoje zmiany.
Recenzja Twojej wersji: `/pcb-loop pcb B` (DRC, rendery, `tools/pcb_check.py`, Gemini, gdy wróci limit).

Recenzji Gemini dla routingu nie było (limit wyczerpany, decyzja użytkownika: nie czekać). Zamiast niej był
przegląd deterministyczny skryptem `tools/pcb_check.py` (raport: `review/pcb_check_round5.md`).

## Rev K (2026-12-08): sekcja wyjściowa od nowa, ponowne przekazanie
Generator otwarty ponownie za zgodą użytkownika (płytka bez jego zmian). Rdzenie wg Forte 600: T2/T3 na 1× Fair-Rite
2643102002 każdy (55 × 40 mm), T4 na 2× 2643102002 (55 × 55 mm), T1 na 2843000302 (26 × 15 mm). Płytka 200 → 252 mm.
L1/L2 leżą teraz poziomo przy górnej i dolnej krawędzi (nad T2, pod T3), banki C17–C40 na x 166–184, T4 obrócony o 90°
(wejścia z lewej na y 53/63, wyjścia z prawej), J4/J5/C48 w prawym górnym rogu, J2 przy prawej krawędzi.

## Rev L (2026-12-08): spód na płycie Cu, wszystko SMD
Generator otwarty ponownie za zgodą użytkownika. Płyta Cu 3 mm pod całą płytką: J4/J5 → Würth 7466005R (SMD M5),
C48 → Panasonic EEVFK1K471M (SMD), U1 → L7805CD2T i Q3 → IRF9520NS (D²PAK), RV1/RV2 → Bourns 3269W, J3 → pola SMD.
Maska B.Mask otwarta na CAŁYM spodzie (było: tylko nad rozpraszaczem), 4 nowe otwory M3 (H11–H14). Szczegóły: README projektu, „Rev. L”.
**Mechanika do zrobienia:** w płycie Cu otwór ok. Ø12 mm pod J4 (+50 V); śruby J4/J5 wkręcone max 5,5 mm od góry zacisku.

## Stan
- Schemat rev L: 79 elementów, 33 sieci, ERC 0.
- PCB 252 × 120 mm, 2 warstwy, miedź 70 µm (2 oz), FR-4 1,6 mm, PCBWay.
- DRC: 0 błędów, 0 nieprowadzonych połączeń, zgodność ze schematem. 5 ostrzeżeń sitodruku (oznaczenia H1/H2/L1 przy
  krawędzi, C42/D1, R9/H10), bez wpływu na działanie.
- `pcb_check.py`: 14 OK, 3 uwagi (opisane niżej jako kompromisy), 0 błędów.

## Co zrobiono
- **Masa:** B.Cu = jedna strefa GND (96,7 % płytki bez okien, 1 wyspa), bez żadnej innej miedzi. F.Cu: strefa GND
  o najniższym priorytecie. Przelotki GND 0,8/0,4 mm: siatka zszywająca 5 mm (459, poza courtyardami rdzeni), przy każdym padzie SMD GND (19),
  skupiska przy źródłach Q1/Q2 (po 8: 4 w padzie S, 4 obok) i przy padach GND C49/C50 (po 4).
- **Maska B.Mask otwarta na całym spodzie** (rev L; wcześniej x 22–106, y 4–92 mm): goła miedź GND dociskana
  do rozpraszacza. **Wykończenie: ENIG** (płaskie; HASL daje nierówną powierzchnię styku). Zaznacz ENIG w zamówieniu.
- **Dreny (rev K):** strefy D_A/D_B (Q.D, C49/C50, dojście do T2.1/T3.3), korytarze do drugiej linii Guanelli po 53,4 mm
  (5 mm; D_A z lewej strony padów x = 106,3, D_B pod rdzeniami x = 119,7), ścieżki 3,5 mm do L1.1/L2.1 (25,5 mm).
  C49/C50 390 pF C0G pod nóżką drenu. Pady wejściowe T2/T3 22,4 mm od drenów (było ok. 21 mm).
- **+50 V:** J4 → rozgałęzienie 10 mm (20 A, ΔT ≈ 9 K wg IPC-2221), gałęzie do L1/L2 6 mm (10 A, ΔT ≈ 4,3 K).
  Gałąź L2: pion x = 207 (przez C48.1, między padami T4, pod jego rdzeniami) i szyna dolna y = 107, ok. 177 mm
  (ok. 7 mΩ, spadek ok. 70 mV przy 10 A).
- **Wyjście:** T2.2/T3.4 → spięcie rzędów 3,5/2,3 mm, szyny TLT_OA/OB 1,8 mm na rzędach banków C17–C40, OUT_A/B 3,2 mm
  w środku bloku i 4,3 mm do T4 (pady T4.1/T4.3 7 × 10 mm, 3 mm od siebie). TLT_MID (T2.4–T3.2) 33 mm, 3,5 mm.
- **Bias/PTT/+12V:** router A*, tylko F.Cu, 0,5 mm.
- **Wejście/wyjście RF (rev J2):** J1 i J2 to pola pod przewód (żyła w środku, ekran na dwa pola po bokach), gniazda UHF
  w obudowie. Przewód PTFE (RG316 na wejściu, RG142/RG400 na wyjściu), możliwie krótki, ekran lutowany do obu pól.

## Kluczowe liczby (symetria A | B, suma odcinków ścieżek)
SEC 31,6 | 31,6; G 27,6 | 28,0 (1,5 %); Q-G 11,0 | 11,0; D (ścieżki) 78,9 | 78,9; TLT 57,2 | 57,2; OUT 49,1 | 49,1;
strefy drenów 220,4 | 220,4 mm²; BIAS 86,9 | 98,8 (DC, bez znaczenia). Źródła Q1/Q2: po 8 przelotek w 5 mm.

## Kompromisy i słabe punkty
1. **Skos żyła–ekran na wejściu linii Guanelli:** 53,4 mm (ok. 3,6° przy 30 MHz w FR-4). Mały, ale większy niż w rev J.
2. **+50 V pod rdzeniami T4** (ok. 55 mm ścieżki 6 mm między padami T4). Sprawdź pomiarem w TX (sprzężenie RF na zasilanie).
3. **BIAS_A/BIAS_B pod T1 i R4/R5.** Sprawdź w TX, czy na trymerach nie ma RF.
4. **Zwężenia klasy RF_HiPwr** (TLT 1,8 mm, OUT 3,0–4,3 mm, odejścia drenów 3,5 mm): prąd RF na kondensator banku
   ok. 0,6 A RMS, OUT ok. 3,5 A RMS. Termicznie z zapasem; klasa 5 mm jest domyślną, nie minimalną szerokością.
5. **Przelotki w padzie źródła Q1.2/Q2.2** (4 × 0,4 mm, otwarte): przy lutowaniu wciągają cynę. Daj więcej cyny albo
   zamów przelotki zalane/zakryte (PCBWay: „via in pad / plugged”, droższe).
6. **Rozpraszacz:** rysunek tylko na Dwgs.User; wymiary, gwinty M3 (H5–H10) i grubość do potwierdzenia mechanicznie.

## Do sprawdzenia ręcznie przed zamówieniem
- Mocowanie rdzeni T2/T3 (po 1, leżą osią wzdłuż X) i T4 (2 obok siebie), dławików L1/L2 (T106-26, pion, przy krawędzi);
  czy kabel 5 zw. RG316-25 i 2 zw. RG142 mieści się w rezerwacji i dochodzi do padów bez naprężeń.
- Okna Q1/Q2 i R1–R3 względem rzeczywistych obudów (luz 0,5 mm); wysokość nóżek nad padami SMD.
- Otwarcie maski na B.Cu: czy rozpraszacz nie dotyka niczego poza GND (sprawdzone skryptem: brak padów THT innych
  sieci w obszarze + 2 mm).
- Odstępy 50 V przy krawędziach okien i otworach M3.
- Oferta PCBWay: 2 oz, ENIG, min. ścieżka/odstęp 0,2/0,2 mm, wiertło 0,3 mm.
- Ostrzeżenia sitodruku (opcjonalnie przesuń teksty).
- **Obudowa plastikowa:** brak ekranowania przy 600 W (promieniowanie, RF na przewodach PTT/zasilania, zakłócenia
  odbiornika) i ok. 300–400 W ciepła z rozpraszacza do odprowadzenia na zewnątrz. Rozważ metalową ściankę/ekran albo
  przynajmniej metalową płytę pod rozpraszaczem połączoną z masą gniazd UHF.

Przed zamówieniem płytek zrób własny przegląd; to układ 600 W na 50 V.
