# Przekazanie płytki użytkownikowi: HF_PA_2xHT20340S, etap route (2026-12-08)

Od tego commita (tag `handoff-to-user`) **generator PCB jest zamknięty**. Plik `HF_PA_2xHT20340S.kicad_pcb`
poprawiasz Ty, w KiCadzie. Claude nie uruchamia już `hfpa_pcb/build.py`, bo nadpisałby Twoje zmiany.
Recenzja Twojej wersji: `/pcb-loop pcb B` (DRC, rendery, `tools/pcb_check.py`, Gemini, gdy wróci limit).

Recenzji Gemini dla routingu nie było (limit wyczerpany, decyzja użytkownika: nie czekać). Zamiast niej był
przegląd deterministyczny skryptem `tools/pcb_check.py` (raport: `review/pcb_check_round5.md`).

## Stan
- Schemat rev J2: 79 elementów, 33 sieci, ERC 0.
- PCB 200 × 120 mm, 2 warstwy, miedź 70 µm (2 oz), FR-4 1,6 mm, PCBWay.
- DRC: 0 błędów, 0 nieprowadzonych połączeń, zgodność ze schematem. 12 ostrzeżeń sitodruku (H1/H2 przy krawędzi,
  numery padów T2/T3), bez wpływu na działanie.
- `pcb_check.py`: 14 OK, 3 uwagi (opisane niżej jako kompromisy), 0 błędów.

## Co zrobiono
- **Masa:** B.Cu = jedna strefa GND (96,7 % płytki bez okien, 1 wyspa), bez żadnej innej miedzi. F.Cu: strefa GND
  o najniższym priorytecie. Przelotki GND 0,8/0,4 mm: siatka zszywająca 5 mm (453), przy każdym padzie SMD GND (19),
  skupiska przy źródłach Q1/Q2 (po 8: 4 w padzie S, 4 obok) i przy padach GND C49/C50 (po 4).
- **Maska B.Mask otwarta nad całym rozpraszaczem** (x 22–106, y 4–92 mm, współrzędne płytki): goła miedź GND dociskana
  do rozpraszacza. **Wykończenie: ENIG** (płaskie; HASL daje nierówną powierzchnię styku). Zaznacz ENIG w zamówieniu.
- **Dreny:** strefy D_A/D_B (Q.D, C49/C50, mostek do L1.1/L2.1, zejście na T2/T3), korytarze do drugiej linii Guanelli
  po 31,2 mm (5 mm). C49/C50 390 pF C0G pod nóżką drenu.
- **+50 V:** J4 → rozgałęzienie 10 mm (20 A, ΔT ≈ 9 K wg IPC-2221), gałęzie do L1/L2 6 mm (10 A, ΔT ≈ 4,3 K).
- **Wyjście:** szyny TLT_OA/OB 1,8 mm na rzędach banków C17–C40, OUT_A/B 3,2 mm w środku bloku i 4,3 mm do T4
  (3,0 mm na ostatnich 2,5 mm, bo pady T4.1/T4.3 są 5 mm od siebie).
- **Bias/PTT/+12V:** router A*, tylko F.Cu, 0,5 mm.
- **Wejście/wyjście RF (rev J2):** J1 i J2 to pola pod przewód (żyła w środku, ekran na dwa pola po bokach), gniazda UHF
  w obudowie. Przewód PTFE (RG316 na wejściu, RG142/RG400 na wyjściu), możliwie krótki, ekran lutowany do obu pól.

## Kluczowe liczby (symetria A | B, suma odcinków ścieżek)
SEC 33,6 | 33,6; G 27,6 | 28,0 (1,5 %); Q-G 11,0 | 11,0; korytarze D 31,2 | 31,2; TLT 51,8 | 51,8; OUT 35,1 | 35,1;
strefy drenów 368,5 | 368,5 mm²; BIAS 89,5 | 101,9 (DC, bez znaczenia). Źródła Q1/Q2: po 8 przelotek w 5 mm.

## Kompromisy i słabe punkty
1. **Skos żyła–ekran na wejściu linii Guanelli:** 31,2 mm (0,13° przy 1,8 MHz, 2,1° przy 30 MHz). Uważam za pomijalny.
2. **+50 V pod tuleją T4** (ok. 40 mm ścieżki 6 mm między padami tulei). Sprawdź pomiarem w TX (sprzężenie RF na zasilanie).
3. **BIAS_A/BIAS_B pod T1 i R4/R5.** Sprawdź w TX, czy na trymerach nie ma RF.
4. **Zwężenia klasy RF_HiPwr** (TLT 1,8 mm, OUT 3,0–4,3 mm, odejścia drenów 3,5 mm): prąd RF na kondensator banku
   ok. 0,6 A RMS, OUT ok. 3,5 A RMS. Termicznie z zapasem; klasa 5 mm jest domyślną, nie minimalną szerokością.
5. **Przelotki w padzie źródła Q1.2/Q2.2** (4 × 0,4 mm, otwarte): przy lutowaniu wciągają cynę. Daj więcej cyny albo
   zamów przelotki zalane/zakryte (PCBWay: „via in pad / plugged”, droższe).
6. **Rozpraszacz:** rysunek tylko na Dwgs.User; wymiary, gwinty M3 (H5–H10) i grubość do potwierdzenia mechanicznie.

## Do sprawdzenia ręcznie przed zamówieniem
- Courtyard i mocowanie tulei T4 (ok. 40 mm) oraz dławików L1/L2 (T106-26, pion).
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
