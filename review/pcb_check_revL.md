# Przeglad skryptem: HF_PA_2xHT20340S.kicad_pcb

Sciezki: 157, przelotki: 486, pady: 309, strefy: 5. Miedz 70 um, prad galezi 10 A, limit dT 10 K (IPC-2221, zewn.).

## 1. Klasy sieci
- **OK** sieci mocy/RF w swoich klasach
  - /D_A=RF_HiPwr, /D_B=RF_HiPwr, /TLT_OA=RF_HiPwr, /TLT_OB=RF_HiPwr, /TLT_MID=RF_HiPwr, /OUT_A=RF_HiPwr, /OUT_B=RF_HiPwr, /RF_OUT=RF_HiPwr, +50V=Power_50V

## 2. Szerokosci sciezek
- **UWAGA** klasa RF_HiPwr: zwezenia ponizej 5.0 mm
  - /D_A: 3 odc. wezszych niz 5.0 mm, razem 38.9 mm, min 3.50 mm (np. (106.3, 74.5)->(113.0, 74.5))
  - /D_B: 3 odc. wezszych niz 5.0 mm, razem 38.9 mm, min 3.50 mm (np. (108.0, 81.5)->(108.0, 107.0))
  - /OUT_A: 3 odc. wezszych niz 5.0 mm, razem 49.1 mm, min 3.20 mm (np. (189.0, 32.5)->(189.0, 53.0))
  - /OUT_B: 3 odc. wezszych niz 5.0 mm, razem 49.1 mm, min 3.20 mm (np. (166.4, 83.5)->(189.0, 83.5))
  - /RF_OUT: 1 odc. wezszych niz 5.0 mm, razem 14.0 mm, min 3.50 mm (np. (233.0, 53.0)->(247.0, 53.0))
  - /TLT_MID: 1 odc. wezszych niz 5.0 mm, razem 33.0 mm, min 3.50 mm (np. (157.0, 41.5)->(157.0, 74.5))
  - /TLT_OA: 5 odc. wezszych niz 5.0 mm, razem 57.2 mm, min 1.80 mm (np. (162.4, 28.2)->(162.4, 36.8))
  - /TLT_OB: 5 odc. wezszych niz 5.0 mm, razem 57.2 mm, min 1.80 mm (np. (160.6, 81.5)->(162.4, 81.5))
- **UWAGA** klasa Power_50V: zwezenia ponizej 6.0 mm
  - +50V: 4 odc. wezszych niz 6.0 mm, razem 18.0 mm, min 2.00 mm (np. (141.53, 105.0)->(141.53, 100.5))
- **OK** obciazalnosc pradowa (IPC-2221)
  - +50V (galezie L1/L2, bez odejsc do C13-C16): najwezszy odcinek 6.00 mm -> dT 4.3 K przy 10 A
  - /D_A: DC 10 A plynie strefa L1/L2 -> Q.D (pole 5.0 mm+); korytarze do T2/T3 (min 3.50 mm) niosa glownie RF (ok. 6,9 A RMS przy 600 W / 12,5 ohm): dT ekwiwalentne DC 4.5 K, przy efekcie naskorkowym (30 MHz) wiecej
  - /D_B: DC 10 A plynie strefa L1/L2 -> Q.D (pole 5.0 mm+); korytarze do T2/T3 (min 3.50 mm) niosa glownie RF (ok. 6,9 A RMS przy 600 W / 12,5 ohm): dT ekwiwalentne DC 4.5 K, przy efekcie naskorkowym (30 MHz) wiecej
  - +50V wspolny odcinek J4 (20 A): 10.0 mm -> dT 9.0 K

## 3. Warstwa B.Cu i rozpraszacz
- **OK** na B.Cu tylko GND (sciezki)
  - brak sciezek innych sieci
- **OK** brak padow THT innych sieci nad rozpraszaczem (0.0, 0.0, 252.0, 120.0) (+2 mm)
  - brak
- **OK** ciaglosc masy B.Cu
  - wypelnienie 28288 mm2 z 28860 mm2 plytki bez okien (98.0 %), wysp: 1
- **OK** maska B.Cu: jest otwarcie B.Mask

## 4. Masa zrodel i kondensatorow drenowych
- **OK** masa zrodel i C49/C50 (ROUTING_RULES 2.3: gesto zszyte; kryterium skryptu: >= 4 przelotki w 5 mm od Q.S)
  - Q1.2 (S) @ (85.44, 38.0): przelotek GND w promieniu 5 mm: 8, najblizsza 0.6 mm
  - Q2.2 (S) @ (85.44, 78.0): przelotek GND w promieniu 5 mm: 8, najblizsza 0.6 mm
  - C49.2 (GND) @ (91.0, 47.47): najblizsza przelotka GND 0.6 mm, w promieniu 3 mm: 3
  - C50.1 (GND) @ (91.0, 87.47): najblizsza przelotka GND 0.6 mm, w promieniu 3 mm: 3
- **OK** przelotki zszywajace GND
  - liczba 486, odleglosc do najblizszej: mediana 5.0 mm, max 10.0 mm (lambda/20 przy 30 MHz w FR-4 ok. 250 mm)

## 5. Symetria A/B (suma odcinkow sciezek)
- **OK** tolerancja 5 % (sieci RF)
  - /G_A 27.6 | /G_B 28.0 mm  (1.5 %)
  - Net-(Q1-G) 11.0 | Net-(Q2-G) 11.0 mm  (0.0 %)
  - /SEC_A 31.6 | /SEC_B 31.6 mm  (0.0 %)
  - /D_A 78.9 | /D_B 78.9 mm  (0.0 %)
  - /TLT_OA 57.2 | /TLT_OB 57.2 mm  (0.0 %)
  - /OUT_A 49.1 | /OUT_B 49.1 mm  (0.0 %)
  - /BIAS_A 90.5 | /BIAS_B 102.1 mm  (11.4 %)  [DC, bez znaczenia]
  - strefy drenow: D_A 220.4 mm2 | D_B 220.4 mm2

## 6. Bias/PTT z dala od drenow i T2/T3
- **OK** najmniejsze odleglosci (sciezki)
  - Net-(R17-~-Pad2) - /D_B: krawedz-krawedz 11.9 mm (przy (94.2, 108.4))
  - /BIAS_RAIL - /D_B: krawedz-krawedz 13.1 mm (przy (87.6, 104.4))
  - /BIAS_RAIL - /D_B: krawedz-krawedz 13.1 mm (przy (93.2, 110.0))
  - najblizej padow T2/T3: Net-(R17-~-Pad2) 32.3 mm od T3
- **OK** odsprzeganie biasu przy bramkach
  - C46.1 - R8.2 (BIAS): 4.1 mm
  - C47.1 - R9.2 (BIAS): 4.1 mm

## 7. Sprzezenie bramka-dren (rownolegle odcinki < 5 mm)
- **OK** rownolegle odcinki bramka/dren
  - brak (os < 5 mm)

## 8. Sciezki obcych sieci pod T1-T4, L1, L2
- **UWAGA** obce sciezki w obrysie courtyardu
  - T4 (186.5, 48.5, 241.5, 103.5): +50V 55.2 mm
  - T1 (32.0, 60.5, 58.0, 75.5): /BIAS_A 14.9 mm, /BIAS_B 12.8 mm

## 9. Inne
- **OK** U1 (L7805CD2T, D2PAK, rev L): pad tabu = pin 2 (GND regulatora podniesiony dioda), nie GND plytki
  - U1.2 net = Net-(D1-A)
- **OK** polaczenia stref z padami
  - strefa /D_A (F.Cu): polaczenie padow = pelne
  - strefa GND (F.Cu): polaczenie padow = THT thermal/SMD pelne
  - strefa +50V (F.Cu): polaczenie padow = pelne
  - strefa /D_B (F.Cu): polaczenie padow = pelne
  - strefa GND (B.Cu): polaczenie padow = THT thermal/SMD pelne

**Podsumowanie:** OK 14, UWAGA 3, BLAD 0
