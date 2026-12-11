# Przeglad skryptem: HF_PA_2xHT20340S.kicad_pcb

Sciezki: 171, przelotki: 366, pady: 310, strefy: 5. Miedz 70 um, prad galezi 10 A, limit dT 10 K (IPC-2221, zewn.).

## 1. Klasy sieci
- **OK** sieci mocy/RF w swoich klasach
  - /D_A=RF_HiPwr, /D_B=RF_HiPwr, /TLT_OA=RF_HiPwr, /TLT_OB=RF_HiPwr, /TLT_MID=RF_HiPwr, /OUT_A=RF_HiPwr, /OUT_B=RF_HiPwr, +50V=Power_50V
  - poza płytką (bez miedzi): /RF_OUT

## 2. Szerokosci sciezek
- **UWAGA** klasa RF_HiPwr: zwezenia ponizej 5.0 mm
  - /D_A: 1 odc. wezszych niz 5.0 mm, razem 25.5 mm, min 3.50 mm (np. (74.0, 9.0)->(74.0, 34.5))
  - /D_B: 1 odc. wezszych niz 5.0 mm, razem 25.5 mm, min 3.50 mm (np. (74.0, 81.5)->(74.0, 107.0))
  - /OUT_A: 3 odc. wezszych niz 5.0 mm, razem 49.1 mm, min 3.20 mm (np. (155.0, 32.5)->(155.0, 53.0))
  - /OUT_B: 3 odc. wezszych niz 5.0 mm, razem 49.1 mm, min 3.20 mm (np. (132.4, 83.5)->(155.0, 83.5))
  - /TLT_OA: 5 odc. wezszych niz 5.0 mm, razem 72.6 mm, min 1.80 mm (np. (128.4, 28.2)->(128.4, 36.8))
  - /TLT_OB: 5 odc. wezszych niz 5.0 mm, razem 72.6 mm, min 1.80 mm (np. (125.0, 61.5)->(128.1, 61.5))
- **UWAGA** klasa Power_50V: zwezenia ponizej 6.0 mm
  - +50V: 6 odc. wezszych niz 6.0 mm, razem 26.8 mm, min 0.25 mm (np. (107.53, 105.0)->(107.53, 100.5))
- **UWAGA** obciazalnosc pradowa (IPC-2221)
  - +50V (galezie L1/L2, bez odejsc do C13-C16): najwezszy odcinek 0.25 mm -> dT 809.3 K przy 10 A
  - /D_A: DC 10 A plynie strefa L1/L2 -> Q.D (pole 5.0 mm+); korytarze do T2/T3 (min 3.50 mm) niosa glownie RF (ok. 6,9 A RMS przy 600 W / 12,5 ohm): dT ekwiwalentne DC 4.5 K, przy efekcie naskorkowym (30 MHz) wiecej
  - /D_B: DC 10 A plynie strefa L1/L2 -> Q.D (pole 5.0 mm+); korytarze do T2/T3 (min 3.50 mm) niosa glownie RF (ok. 6,9 A RMS przy 600 W / 12,5 ohm): dT ekwiwalentne DC 4.5 K, przy efekcie naskorkowym (30 MHz) wiecej
  - +50V wspolny odcinek J4 (20 A): 10.0 mm -> dT 9.0 K

## 3. Warstwa B.Cu i rozpraszacz
- **OK** na B.Cu tylko GND (sciezki)
  - brak sciezek innych sieci
- **OK** brak padow THT innych sieci nad rozpraszaczem (-12.09, -0.05, 218.05, 120.05) (+2 mm)
  - brak
- **OK** ciaglosc masy B.Cu
  - wypelnienie 25525 mm2 z 26036 mm2 plytki bez okien (98.0 %), wysp: 1
- **OK** maska B.Cu: jest otwarcie B.Mask

## 4. Masa zrodel i kondensatorow drenowych
- **OK** masa zrodel i C49/C50 (ROUTING_RULES 2.3: gesto zszyte; kryterium skryptu: >= 4 przelotki w 5 mm od Q.S)
  - Q1.2 (S) @ (51.44, 38.0): przelotek GND w promieniu 5 mm: 8, najblizsza 0.6 mm
  - Q2.2 (S) @ (51.44, 78.0): przelotek GND w promieniu 5 mm: 8, najblizsza 0.6 mm
  - C49.2 (GND) @ (57.0, 47.47): najblizsza przelotka GND 1.2 mm, w promieniu 3 mm: 3
  - C50.1 (GND) @ (57.0, 87.47): najblizsza przelotka GND 1.2 mm, w promieniu 3 mm: 3
- **OK** przelotki zszywajace GND
  - liczba 366, odleglosc do najblizszej: mediana 5.0 mm, max 10.0 mm (lambda/20 przy 30 MHz w FR-4 ok. 250 mm)

## 5. Symetria A/B (suma odcinkow sciezek; bez stref - pelna kontrola w sekcji 10)
- **OK** informacyjnie, roznica max 1.5 % (ocena symetrii: sekcja 10)
  - /G_A 27.6 | /G_B 28.0 mm  (1.5 %)
  - Net-(Q1-G) 11.0 | Net-(Q2-G) 11.0 mm  (0.0 %)
  - /SEC_A 31.6 | /SEC_B 31.6 mm  (0.0 %)
  - /D_A 25.5 | /D_B 25.5 mm  (0.0 %)
  - /TLT_OA 72.6 | /TLT_OB 72.6 mm  (0.0 %)
  - /OUT_A 49.1 | /OUT_B 49.1 mm  (0.0 %)
  - /BIAS_A 50.5 | /BIAS_B 47.3 mm  (6.2 %)  [DC, bez znaczenia]
  - strefy drenow: D_A 583.4 mm2 | D_B 621.4 mm2

## 6. Bias/PTT z dala od drenow i T2/T3
- **UWAGA** najmniejsze odleglosci (sciezki)
  - /BIAS_RAIL - /D_B: krawedz-krawedz 6.5 mm (przy (65.47, 102.24))
  - /BIAS_RAIL - /D_B: krawedz-krawedz 6.5 mm (przy (65.47, 107.21))
  - /BIAS_RAIL - /D_B: krawedz-krawedz 6.7 mm (przy (61.35, 111.33))
  - najblizej padow T2/T3: /BIAS_RAIL 40.9 mm od T3
- **OK** odsprzeganie biasu przy bramkach
  - C46.1 - R8.2 (BIAS): 4.1 mm
  - C47.1 - R9.2 (BIAS): 4.1 mm

## 7. Sprzezenie bramka-dren (rownolegle odcinki < 5 mm)
- **OK** rownolegle odcinki bramka/dren
  - brak (os < 5 mm)

## 8. Sciezki obcych sieci pod T1-T4, L1, L2
- **UWAGA** obce sciezki w obrysie courtyardu
  - T4 (156.0, 31.9, 204.0, 90.5): +50V 58.7 mm
  - T1 (-2.0, 60.5, 24.0, 75.5): /BIAS_A 14.9 mm, /BIAS_B 13.1 mm

## 9. Inne
- **OK** U1 (L7805CD2T, D2PAK, rev L): pad tabu = pin 2 (GND regulatora podniesiony dioda), nie GND plytki
  - U1.2 net = Net-(D1-A)
- **OK** polaczenia stref z padami
  - strefa /D_A (F.Cu): polaczenie padow = pelne
  - strefa GND (F.Cu): polaczenie padow = THT thermal/SMD pelne
  - strefa +50V (F.Cu): polaczenie padow = pelne
  - strefa /D_B (F.Cu): polaczenie padow = pelne
  - strefa GND (B.Cu): polaczenie padow = THT thermal/SMD pelne

## 10. Symetria A/B na rzeczywistej miedzi F.Cu (tools/pcb_sym.py)
Droga = najkrotsza po miedzi od padu zrodla do padu celu; przewezenie = najwezsza szyjka na najszerszej drodze; progi: rezystancja (dreny) UWAGA >5 %, BLAD >10 %; dlugosc UWAGA >2 % i >0,5 mm, BLAD >5 % i >1 mm; przewezenie UWAGA >10 % i >0,3 mm, BLAD >25 % i >0,5 mm; pole UWAGA >5 %. Sieci DC tylko informacyjnie.
- **UWAGA** /D_A|/D_B (RF/DC)
  - pole 698.5 | 736.4 mm2 (5.2 %), objetosc 48.9 | 51.6 mm3
  - [UWAGA] /D_A|/D_B pole miedzi F.Cu [mm2]: 698.49 | 736.43 (5.2 %) objetosc 48.9 | 51.6 mm3
- **OK** Net-(Q1-G)|Net-(Q2-G) (RF)
  - pole 24.7 | 24.7 mm2 (0.0 %), objetosc 1.7 | 1.7 mm3
  - 2 drog, najwieksza roznica 0.0 % (Q1.1->R10.2 | Q2.1->R12.2)
- **UWAGA** /G_A|/G_B (RF)
  - pole 41.8 | 42.4 mm2 (1.4 %), objetosc 2.9 | 3.0 mm3
  - [UWAGA] /G_A|/G_B C1.2->C3.1 | C2.2->C4.2 dlugosc [mm]: 11.79 | 12.38 (4.8 %) 
- **OK** /SEC_A|/SEC_B (RF)
  - pole 67.1 | 67.1 mm2 (0.0 %), objetosc 4.7 | 4.7 mm3
  - 3 drog, najwieksza roznica 0.4 % (T1.3->R4.1 | T1.4->R4.2)
- **OK** /TLT_OA|/TLT_OB (RF)
  - pole 175.8 | 175.8 mm2 (0.0 %), objetosc 12.3 | 12.3 mm3
  - 12 drog, najwieksza roznica 0.4 % (T2.2->C23.2 | T3.4->C35.1)
- **OK** /OUT_A|/OUT_B (RF)
  - pole 228.5 | 228.5 mm2 (0.0 %), objetosc 16.0 | 16.0 mm3
  - 12 drog, najwieksza roznica 0.2 % (T4.1->C28.1 | T4.3->C40.2)
- **OK** /BIAS_A|/BIAS_B (DC)
  - pole 43.3 | 28.4 mm2 (34.5 %), objetosc 3.0 | 2.0 mm3
  - 2 drog, najwieksza roznica 11.4 % (R8.2->RV1.2 | R9.1->RV2.2)

**Podsumowanie:** OK 17, UWAGA 7, BLAD 0
