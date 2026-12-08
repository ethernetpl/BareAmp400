# Przeglad skryptem: HF_PA_2xHT20340S.kicad_pcb

Sciezki: 141, przelotki: 476, pady: 264, strefy: 4. Miedz 70 um, prad galezi 10 A, limit dT 10 K (IPC-2221, zewn.).

## 1. Klasy sieci
- **OK** sieci mocy/RF w swoich klasach
  - /D_A=RF_HiPwr, /D_B=RF_HiPwr, /TLT_OA=RF_HiPwr, /TLT_OB=RF_HiPwr, /TLT_MID=RF_HiPwr, /OUT_A=RF_HiPwr, /OUT_B=RF_HiPwr, /RF_OUT=RF_HiPwr, +50V=Power_50V

## 2. Szerokosci sciezek
- **UWAGA** klasa RF_HiPwr: zwezenia ponizej 5.0 mm
  - /D_A: 2 odc. wezszych niz 5.0 mm, razem 11.2 mm, min 3.50 mm (np. (106.4, 65.5)->(112.0, 65.5))
  - /D_B: 2 odc. wezszych niz 5.0 mm, razem 11.2 mm, min 3.50 mm (np. (112.0, 70.5)->(117.6, 70.5))
  - /OUT_A: 2 odc. wezszych niz 5.0 mm, razem 35.1 mm, min 3.00 mm (np. (160.5, 42.5)->(160.5, 55.5))
  - /OUT_B: 2 odc. wezszych niz 5.0 mm, razem 35.1 mm, min 3.00 mm (np. (160.5, 73.5)->(160.5, 60.5))
  - /RF_OUT: 1 odc. wezszych niz 5.0 mm, razem 7.5 mm, min 3.50 mm (np. (187.5, 55.5)->(195.0, 55.5))
  - /TLT_MID: 1 odc. wezszych niz 5.0 mm, razem 15.0 mm, min 3.50 mm (np. (132.0, 50.5)->(132.0, 65.5))
  - /TLT_OA: 3 odc. wezszych niz 5.0 mm, razem 51.8 mm, min 1.80 mm (np. (134.4, 46.8)->(156.0, 46.8))
  - /TLT_OB: 3 odc. wezszych niz 5.0 mm, razem 51.8 mm, min 1.80 mm (np. (134.4, 77.8)->(156.0, 77.8))
- **UWAGA** klasa Power_50V: zwezenia ponizej 6.0 mm
  - +50V: 4 odc. wezszych niz 6.0 mm, razem 20.5 mm, min 2.00 mm (np. (127.0, 106.0)->(127.0, 101.47))
- **OK** obciazalnosc pradowa (IPC-2221)
  - +50V (galezie L1/L2, bez odejsc do C13-C16): najwezszy odcinek 6.00 mm -> dT 4.3 K przy 10 A
  - /D_A: DC 10 A plynie strefa L1/L2 -> Q.D (pole 5.0 mm+); korytarze do T2/T3 (min 3.50 mm) niosa glownie RF (ok. 6,9 A RMS przy 600 W / 12,5 ohm): dT ekwiwalentne DC 4.5 K, przy efekcie naskorkowym (30 MHz) wiecej
  - /D_B: DC 10 A plynie strefa L1/L2 -> Q.D (pole 5.0 mm+); korytarze do T2/T3 (min 3.50 mm) niosa glownie RF (ok. 6,9 A RMS przy 600 W / 12,5 ohm): dT ekwiwalentne DC 4.5 K, przy efekcie naskorkowym (30 MHz) wiecej
  - +50V wspolny odcinek J4 (20 A): 10.0 mm -> dT 9.0 K

## 3. Warstwa B.Cu i rozpraszacz
- **OK** na B.Cu tylko GND (sciezki)
  - brak sciezek innych sieci
- **OK** brak padow THT innych sieci nad rozpraszaczem (22.0, 4.0, 106.0, 92.0) (+2 mm)
  - brak
- **OK** ciaglosc masy B.Cu
  - wypelnienie 21866 mm2 z 22620 mm2 plytki bez okien (96.7 %), wysp: 1
- **UWAGA** maska lutownicza na B.Cu pod rozpraszaczem
  - skrypt nie znalazl otwarcia maski B.Mask w obszarze rozpraszacza - kontakt termiczny/elektryczny plytka-rozpraszacz przez maske; zdecyduj (otwarcie maski = lepsza masa RF i odprowadzenie ciepla)

## 4. Masa zrodel i kondensatorow drenowych
- **UWAGA** masa zrodel i C49/C50 (ROUTING_RULES 2.3: gesto zszyte; kryterium skryptu: >= 4 przelotki w 5 mm od Q.S)
  - Q1.2 (S) @ (85.44, 38.0): przelotek GND w promieniu 5 mm: 1, najblizsza 1.0 mm
  - Q2.2 (S) @ (85.44, 78.0): przelotek GND w promieniu 5 mm: 1, najblizsza 1.0 mm
  - C49.2 (GND) @ (91.0, 47.47): najblizsza przelotka GND 1.0 mm, w promieniu 3 mm: 1
  - C50.1 (GND) @ (91.0, 87.47): najblizsza przelotka GND 1.0 mm, w promieniu 3 mm: 1
- **OK** przelotki zszywajace GND
  - liczba 476, odleglosc do najblizszej: mediana 5.0 mm, max 10.0 mm (lambda/20 przy 30 MHz w FR-4 ok. 250 mm)

## 5. Symetria A/B (suma odcinkow sciezek)
- **OK** tolerancja 5 % (sieci RF)
  - /G_A 27.6 | /G_B 28.0 mm  (1.5 %)
  - Net-(Q1-G) 11.0 | Net-(Q2-G) 11.0 mm  (0.0 %)
  - /SEC_A 33.6 | /SEC_B 33.6 mm  (0.0 %)
  - /D_A 31.2 | /D_B 31.2 mm  (0.0 %)
  - /TLT_OA 51.8 | /TLT_OB 51.8 mm  (0.0 %)
  - /OUT_A 35.1 | /OUT_B 35.1 mm  (0.0 %)
  - /BIAS_A 89.5 | /BIAS_B 101.9 mm  (12.2 %)  [DC, bez znaczenia]
  - strefy drenow: D_A 368.5 mm2 | D_B 368.5 mm2

## 6. Bias/PTT z dala od drenow i T2/T3
- **OK** najmniejsze odleglosci (sciezki)
  - /BIAS_B - /D_A: krawedz-krawedz 35.5 mm (przy (64.8, 69.2))
  - /BIAS_B - /D_A: krawedz-krawedz 35.5 mm (przy (69.0, 73.4))
  - /BIAS_B - /D_A: krawedz-krawedz 36.2 mm (przy (64.8, 69.2))
  - najblizej padow T2/T3: /BIAS_RAIL 40.5 mm od T3
- **OK** odsprzeganie biasu przy bramkach
  - C46.1 - R8.2 (BIAS): 4.1 mm
  - C47.1 - R9.2 (BIAS): 4.1 mm

## 7. Sprzezenie bramka-dren (rownolegle odcinki < 5 mm)
- **OK** rownolegle odcinki bramka/dren
  - brak (os < 5 mm)

## 8. Sciezki obcych sieci pod T1-T4, L1, L2
- **UWAGA** obce sciezki w obrysie courtyardu
  - T4 (158.0, 38.0, 190.0, 78.0): +50V 39.9 mm
  - T1 (36.0, 60.5, 54.0, 75.5): /BIAS_A 14.4 mm, /BIAS_B 11.8 mm

## 9. Inne
- **OK** U1 (L7805) TO-220 pionowy: tab nie ma padu na PCB; pin 2 = Net-(D1-A), nie GND
  - U1.2 net = Net-(D1-A)
- **OK** polaczenia stref z padami
  - strefa GND (F.Cu): polaczenie padow = THT thermal/SMD pelne
  - strefa /D_B (F.Cu): polaczenie padow = pelne
  - strefa /D_A (F.Cu): polaczenie padow = pelne
  - strefa GND (B.Cu): polaczenie padow = THT thermal/SMD pelne

**Podsumowanie:** OK 12, UWAGA 5, BLAD 0
