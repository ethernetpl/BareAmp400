# Wytyczne routingu: HF_PA_2xHT20340S (od rev F, stan rev P)

> **Stan rev P (2026-12-08):** szkic `main_scheme/SO6OO_main_scheme.jpg` zawsze decyduje; zatwierdzone odstępstwa w
> `review/BRIEF.md` („Decyzje podjęte”), opis aktualnej płytki w `review/HANDOFF.md`. Poniższe wytyczne poprawiono do rev P.

Dokument dla Claude'a (trasuje) i dla recenzenta Gemini (ocenia). Wynikają z README, BOM, klas sieci w
`.kicad_pro` i ogólnej praktyki dla wzmacniaczy mocy KF. To wytyczne wyjściowe, nie norma. Punkty `[POTWIERDŹ]`
wymagają decyzji użytkownika. Recenzent może zakwestionować punkt, jeśli poda dowód.

## 1. Założenia, które trzeba potwierdzić przed routingiem
- **Warstwy:** propozycja: 2 warstwy, B.Cu jako ciągła płaszczyzna masy (RF + powrót prądu), F.Cu sygnały i zasilanie.
  Liczba warstw, grubość miedzi (35 µm czy 70 µm) i materiał [POTWIERDŹ]. Miedź 35 µm przy 10 A wymaga
  szerokości i poligonów z dużym zapasem; Claude liczy to na podstawie przyjętej grubości i pokazuje obliczenie.
- **Możliwości producenta** (min. ścieżka/odstęp, min. wiertło, via): z BRIEF.md [POTWIERDŹ].
- **Klasy sieci z `.kicad_pro`:** `RF_HiPwr` (ścieżka 5 mm, odstęp 1,0 mm, via 1,0/0,5 mm): sieci `/D_A`, `/D_B`, `/TLT_*`,
  `/OUT_*`, `/RF_OUT` (nazwy w PCB mają prefiks arkusza `/`); `Power_50V` (6 mm, odstęp 0,8 mm): `+50V`. Reszta w klasie domyślnej.
  Od rev N reguły w `.kicad_dru`: wyjście RF (RF_OUT, OUT_A/B, TLT_OA/OB, TLT_MID) ≥ 2,0 mm od GND, dreny ≥ 1,5 mm od GND.
  Od rev P sieć RF_OUT nie ma miedzi na płytce (kabel balunu T4 wprost do gniazda J2).

## 2. Reguły twarde (naruszenie = blocker)
1. **Zero nieprowadzonych połączeń, zero błędów DRC** (po wypełnieniu stref), zgodność ze schematem.
2. **Symetria połówek A i B:** ścieżki bramek (G_A/G_B) i drenów (D_A/D_B) mają tę samą długość i geometrię
   (tolerancja do uzgodnienia, domyślnie ≤ 5%). Claude podaje zmierzone długości w logu.
3. **Źródła Q1/Q2** (tył obudowy i pin 2) do masy RF najkrótszą drogą: szeroka miedź/poligon, gęste przelotki
   zszywające pod i wokół rozpraszacza. Kondensatory drenowe C49/C50: krótkie połączenia masy do tej samej strefy.
4. **Pętla drenu** (D → C49/C50 → T2/T3 → powrót): najmniejsza możliwa powierzchnia; brak zwężeń poniżej
   szerokości klasy `RF_HiPwr` bez uzasadnienia (krótki odcinek przy padzie wolno zwęzić do szerokości pada).
5. **Prąd 10 A DC** na gałąź zasilania (L1/L2 → +50V): szerokość/poligon z zapasem prądowym (obliczenie w logu);
   wejście zasilania J4/J5 z C48 przy J4; powroty masy szeroko.
6. **Odstępy 50 V:** nie mniejsze niż klasa sieci; w pobliżu pól drenów trzymaj odstęp do sąsiednich sieci.
7. **U1 (L7805):** tab (pin GND podniesiony diodą D1) bez kontaktu z masą/poligonem masy.
8. **Bias i PTT** (V_BIAS_IN, BIAS, PTT, wyjścia RV1/RV2) poza pętlami RF, krótkie, z dala od drenów i T2/T3;
   odsprzęganie C46/C47 przy bramkach.

## 3. Reguły zalecane (naruszenie = major/minor wg wpływu)
1. **Płaszczyzna masy** bez przerw pod ścieżkami RF; unikaj cięcia płaszczyzny ścieżkami; powrót prądu pod
   ścieżką sygnału.
2. **Przelotki zszywające** masę wzdłuż ścieżek RF i wokół stref mocy, w regularnym rozstawie (wartość z BRIEF
   lub propozycja z uzasadnieniem).
3. **Banki C17–C40:** wiązka krótkich równoległych ścieżek o równej długości do kondensatorów każdej linii;
   symetrycznie dla obu linii; bez „pętli" między bankami.
4. **Transformatory T1–T4 i dławiki L1/L2:** wyprowadzenia łączone krótko; brak ścieżek pod rdzeniami nawijanymi,
   które mogłyby być sprzężone (ścieżki prostopadle, nie równolegle do osi dławików).
5. **Sieć bramek:** blisko pinów G; ścieżki bramek nie biegną równolegle do ścieżek drenów (sprzężenie
   wyjście → wejście).
6. **Poligony i izolacja cieplna:** wypełnienia strefy GND/+50V z połączeniem do padów (thermal relief tylko tam,
   gdzie lutowanie ręczne tego wymaga; pady mocy łączone pełną miedzią, jeśli producent/montaż na to pozwala).
7. **Etykiety i silkscreen:** polaryzacja, J1/J2, +50V/GND, oznaczenia trymerów RV1/RV2 i punkty regulacji.

## 4. Zakres automatyzacji (co Claude robi sam)
- Ścieżki i poligony dla klas `RF_HiPwr` i `Power_50V`: generuje deterministycznie z pozycji padów (jawne segmenty,
  prostokąty i strefy), nie autorouterem.
- Masa: strefa GND na B.Cu, przelotki zszywające, połączenia źródeł.
- Sieci małej mocy (bias, PTT, odsprzęganie): proste ścieżki Manhattan; autorouter (np. Freerouting) tylko dla tej
  grupy, jeśli da się go uruchomić, nigdy dla sieci RF/mocy.
- Wynik zawsze trafia do recenzji Gemini i do Ciebie (przekazanie, sekcja 5 poniżej).

## 5. Przekazanie użytkownikowi (handoff)
Na końcu etapu `route` Claude zapisuje `review/HANDOFF.md`: co zrobiono, długości i szerokości kluczowych sieci,
obliczenia prądowe, kompromisy, miejsca do ręcznego sprawdzenia i znane słabe punkty. Od tej chwili generator PCB
jest zamknięty i to Ty poprawiasz płytkę w KiCadzie.
