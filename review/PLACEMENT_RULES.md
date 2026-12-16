# Wytyczne rozmieszczenia elementów: HF_PA_2xHT20340S (od rev F, stan rev P)

> **Stan rev P (2026-12-08):** szkic `main_scheme/SO6OO_main_scheme.jpg` zawsze decyduje; zatwierdzone odstępstwa w
> `review/BRIEF.md` („Decyzje podjęte”), opis aktualnej płytki w `review/HANDOFF.md`. Poniższe wytyczne poprawiono do rev P.

Dokument dla Claude'a (rozmieszcza) i dla recenzenta Gemini (ocenia). Wytyczne wynikają z README projektu, BOM,
schematu i ogólnej praktyki dla wzmacniaczy mocy KF. To są wytyczne wyjściowe: nie są normą. Recenzent może
zakwestionować punkt, jeśli poda dowód (datasheet, obliczenie, nota aplikacyjna). Punkty oznaczone [POTWIERDŹ]
wymagają decyzji użytkownika, bo zależą od danych, których nie ma w projekcie.

## 1. Przebieg sygnału i podział płytki na strefy
Płytka ma układ liniowy: wejście → tłumik → T1 → bramki → Q1/Q2 → T2/T3 → blokada DC → T4 → wyjście.
1. **Strefa wejścia:** J1 (pola pod kabel do gniazda UHF, rev J2), tłumik R1–R3 (TO-220 na radiator), T1 (4:1), kondensatory C1/C2 i sieć bramek
   (R10–R13, R4/R5, C3/C4 wg schematu).
2. **Strefa mocy:** Q1, Q2 na miedzianym rozpraszaczu, kondensatory drenowe C49/C50 (390 pF C0G, po jednym na dren, rev J),
   dławiki L1/L2 z odsprzęganiem C13–C16, T2/T3.
3. **Strefa wyjścia:** banki blokady DC C17–C40, T4 (rdzenie na osi, rev O); kabel balunu wprost do gniazda J2 na panelu (rev P, J2 poza płytką).
4. **Strefa zasilania i biasu (spokojna, poza ścieżką RF):** J3, U1 (L7805), D1, D2, Q3, R14–R17, RV1/RV2, C41–C47;
   J4/J5 (M5) z C48 470 µF przy J4.
Wejście i wyjście RF umieść po przeciwnych krawędziach płytki, żeby sprzężenie wyjście → wejście było minimalne.

## 2. Reguły twarde (naruszenie = blocker)
1. **Symetria Q1/Q2.** Ten sam footprint, brak wersji lustrzanej. Zastosuj symetrię punktową (obrót 180°) albo
   ułożenie obok siebie z wyrównaniem długości ścieżek (README, sekcja „HT20340S"). T2/T3 i T4 leżą na osi
   symetrii; T1 leży 10 mm pod osią (decyzja użytkownika 2026-12-08, tor bramek elektrycznie równy). Obie połówki (A i B) mają tę samą geometrię: te same długości ścieżek bramek i drenów.
2. **Tył Q1/Q2 = źródło** na miedzianym rozpraszaczu z dobrą masą RF. Wymiary, grubość i sposób mocowania
   rozpraszacza [POTWIERDŹ]. Footprint `HF_PA:TO-247-3_Cutout` (okno w PCB, tab na płycie Cu, nóżki lutowane płasko); sprawdź, czy kierunek obudowy względem
   krawędzi płytki jest zgodny z mocowaniem (wyprowadzenia 1=G, 2=S, 3=D).
3. **Kondensatory drenowe C49/C50:** każdy kondensator jak najbliżej odpowiedniego drenu, masa najkrótszą drogą
   do rozpraszacza/masy Q (README: „Masy kondensatorów drenowych prowadź możliwie najkrócej").
4. **Pętla drenu:** dren Q → T2/T3 (wejścia 1 i 3 linii) → powrót przez źródło. Pole zawarte w pętli ma być
   najmniejsze możliwe; T2 i T3 blisko drenów, krótko, symetrycznie.
5. **Izolacja U1:** tab L7805 jest połączony z pinem GND podniesionym diodą D1 i NIE może dotykać uziemionego
   radiatora ani miedzi masy (BOM, README). Zachowaj odstęp i nie umieszczaj U1 na wspólnym radiatorze z masą.
6. **Odstępy i szerokości:** zgodnie z klasami sieci w `.kicad_pro`: `RF_HiPwr` (ścieżka 5 mm, odstęp 1,0 mm),
   `Power_50V` (6 mm, 0,8 mm); od rev N reguły `.kicad_dru`: wyjście RF ≥ 2,0 mm, dreny ≥ 1,5 mm od GND. Rozmieszczenie ma zostawić miejsce na te szerokości bez zwężeń.
7. **Wszystkie elementy schematu oprócz J2** (gniazdo na panelu) umieszczone w obrysie płytki (`Edge.Cuts`), bez nakładania się courtyardów.

## 3. Reguły zalecane (naruszenie = major/minor wg wpływu)
1. **Dławiki L1/L2 (nawijane, rdzeń proszkowy):** z dala od T2/T3 i T4, osie rdzeni prostopadłe względem
   siebie i względem transformatorów, żeby ograniczyć sprzężenie; odstęp od ścieżek RF [POTWIERDŹ po zmierzeniu
   rzeczywistych rdzeni: T106-26 ma ok. 27 mm średnicy].
2. **Transformatory T1–T4 i dławiki** to elementy nawijane o dużych footprintach (`HF_PA.pretty`): sprawdź
   wysokość i dostęp do nawijania, kierunek wyprowadzeń i brak kolizji z innymi elementami THT.
3. **Banki C17–C40 (12×10 nF na linię):** ułożone w regularnych rzędach (schemat używa rozstawu 6,35 mm),
   symetrycznie dla obu linii, krótkie równoległe ścieżki do wyjść T2/T3 i do T4. Prąd RF rozkłada się równo,
   gdy ścieżki do każdego kondensatora mają tę samą długość.
4. **Tłumik R1–R3:** blisko J1, na radiatorze, z dala od wyjścia; strata do ok. 6,7 W na rezystor przy 20 W
   wymaga miejsca na radiator [POTWIERDŹ rozmiar radiatora].
5. **Sieć bramek** (R10–R13, R4/R5, C3/C4, C1/C2): tuż przy pinach G obu tranzystorów, symetrycznie.
6. **Bias (RV1/RV2):** trymery dostępne z wierzchu płytki, daleko od pól RF; ścieżki biasu (R8/R9, C46/C47)
   blisko bramek, przewody biasu krótko i poza pętlami RF.
7. **C48 470 µF** przy J4, krótkie szerokie połączenie z J4 i J5; J4/J5 przy krawędzi, z miejscem na oczko M5.
8. **Punkty pomiarowe** (np. +50V, Iq, bias) opcjonalnie; jeśli dodajesz, zgłoś to użytkownikowi.
9. **Otwory montażowe:** do przykręcenia płytki i rozpraszacza w pobliżu Q1/Q2 [POTWIERDŹ rozmieszczenie wg
   obudowy].

## 4. Co Claude rozstrzyga sam, a co pyta użytkownika
- Sam: konkretne współrzędne, obroty, strona (F/B) elementów SMD, kolejność w bankach kondensatorów.
- Pyta: wymiary płytki i obudowy, rozmiar i mocowanie rozpraszacza i radiatora, położenie złączy względem
  obudowy, dodatkowe otwory, każda zmiana schematu wynikająca z rozmieszczenia.
- Nie zmienia: decyzji z `CLAUDE.md` („Decyzje użytkownika").
