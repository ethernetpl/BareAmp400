"""Ceny i progi ilosciowe do arkusza zakupowego (tools/make_bom_xlsx.py).

Klucz = MPN z tabeli BUY w hfpa_gen/gen.py (albo MPN pozycji EXTRA). Ceny netto PLN/szt (kabel: PLN/m)
sprawdzone w przegladarce 2026-12-13 na stronach produktow TME i Mouser (mouser.pl, PLN).
  progi  = [(od ilu sztuk, cena jedn.), ...] jak w cenniku sklepu; pierwszy prog = minimum zamowienia
  krok   = wielokrotnosc zamowienia (TME "Wielokrotnosc")
  uwaga  = kolumna "Uwaga: wysylka / zamiennik" (ocena propozycji z review/zamienniki.xls)
Ilosc do zamowienia liczy make_bom_xlsx.py: najmniejszy koszt calkowity >= ilosc z plytki (np. ERJ8BQF4R7V: 5 szt.
taniej niz 4). Ceny sie zmieniaja: przed zamowieniem sprawdz koszyk.
"""

SPRAWDZONO = '2026-12-13'

# koszty wysylki (netto) i progi darmowej wysylki; kolumna uwagi w wierszach podsumowania
WYSYLKA = {
    'TME': (13.90, 'TME: kurier, opłata zryczałtowana 13,90 zł netto za zamówienie (tme.eu, „Sposób i koszty transportu”).'),
    'Mouser': (None, 'Mouser: darmowa wysyłka od 300 zł; poniżej dopłata widoczna dopiero w koszyku (kwoty Mouser nie '
                     'publikuje). Wysyłkę płacisz z zamiennikami czy bez, bo w obu wariantach koszyk jest poniżej 300 zł.'),
    'Andesource': (None, 'Andesource: cena i wysyłka na zapytanie (HT20340S nie ma w TME/Mouser/DigiKey).'),
}

CENY = {
    # ---------------------------------------------------------------- kondensatory
    'GRM3195C2A103JA01D': dict(progi=[(1, 2.04), (10, 1.088), (50, 0.8922)],
        uwaga='Zamiennik odrzucony: ta sama część w DigiKey 1,60 zł/szt (oszczędność 1,76 zł), ale DigiKey to osobna '
              'wysyłka; nic innego z DigiKey nie zamawiamy.'),
    'C1210W104KCRAC': dict(progi=[(1, 1.55), (10, 1.418)],
        uwaga='Brak tańszego zamiennika (recenzent i sprawdzenie TME).'),
    'CC1206KKX7RB103': dict(progi=[(1, 0.5688), (5, 0.3068), (10, 0.2875)],
        uwaga='Zamiennik przyjęty (było KEMET C1206C103JARACTU 250 V: 2 × 0,81 = 1,62 zł). 500 V zamiast 250 V, '
              '±10 % zamiast ±5 % w odsprzęganiu bez znaczenia. Ten sam sklep.'),
    'CC1210JKNPOZBN103': dict(progi=[(1, 3.63), (10, 1.86), (100, 1.65)],
        uwaga='Zamiennik przyjęty (było TDK C3225C0G2J103G125AA: 24 × 3,76 = 90,24 zł; oszczędność 45,60 zł). '
              'C0G/NP0, 630 V, 1210 jak w schemacie; ±5 % zamiast ±2 % bez znaczenia w blokadzie DC. Ten sam sklep (Mouser).'),
    'CC0805KKX7R9BB334': dict(progi=[(1, 0.344), (10, 0.2051)],
        uwaga='Brak tańszego zamiennika.'),
    'GRM216R71H103KA01D': dict(progi=[(1, 0.14), (500, 0.09)],
        uwaga='Zamiennik przyjęty (było Yageo CC0805KRX7R9BB103: 5 × 0,353 = 1,77 zł). Te same parametry. Ten sam sklep.'),
    'GRM31CR71E106MA12L': dict(progi=[(1, 1.70), (5, 1.062)],
        uwaga='Zamiennik przyjęty (było GRM31CR71E106KA12L 2,01 zł). ±20 % zamiast ±10 % na wyjściu 7805 bez znaczenia.'),
    'EEVFK1K471M': dict(progi=[(1, 10.03), (5, 8.78)],
        uwaga='Brak tańszego zamiennika. Stan TME tylko 21 szt.: nie zwlekaj z zamówieniem.'),
    '12107A391JAT2A': dict(progi=[(1, 7.22), (10, 4.88)],
        uwaga='Zamiennik przyjęty (było KEMET C1210C391KDGACAUTO 1000 V: 2 × 9,59 = 19,18 zł). C0G 390 pF 500 V 1210 '
              'spełnia schemat (min. 500 V). Ten sam sklep (Mouser).'),
    # ---------------------------------------------------------------- polprzewodniki
    '1N4148W-AQ-DIO': dict(progi=[(1, 0.2759), (25, 0.1608)],
        uwaga='Zamiennik przyjęty (było 1N4148W-DIO: 3 × 0,383 = 1,15 zł). Ta sama obudowa SOD-123F, 100 V, 150 mA.'),
    'IRF9520SPBF': dict(progi=[(1, 7.88), (10, 6.45)],
        uwaga='Brak tańszego zamiennika.'),
    'MC7805CD2TG': dict(progi=[(1, 2.069), (10, 1.617)],
        uwaga='Zamiennik przyjęty (było ST L7805CD2T-TR 3,21 zł). D2PAK, pinout 1=IN, 2/tab=GND, 3=OUT jak L7805; '
              '1 A zamiast 1,5 A przy obciążeniu ok. 15 mA bez znaczenia.'),
    # ---------------------------------------------------------------- zlacza
    'R-807': dict(progi=[(1, 5.70), (25, 5.00)],
        uwaga='Zamiennik przyjęty tylko dla J1 (wejście ok. 20 W). Izolacja z polistyrenu: lutować krótko. '
              'Oszczędność 7,03 zł względem UHF-202.'),
    'UHF-202': dict(progi=[(1, 12.73), (5, 10.17)],
        uwaga='J2 (wyjście 600 W) zostaje na droższym gnieździe, tak jak radził recenzent. TME nie podaje materiału '
              'izolacji: sprawdź przed montażem (PTFE zalecane).'),
    'XT60PT-M': dict(progi=[(1, 4.50), (20, 4.09)], uwaga='Brak tańszego zamiennika SMD.'),
    'SJ3523SMTTR': dict(progi=[(1, 3.459), (4, 3.075)], uwaga='Brak tańszego zamiennika.'),
    'S2B-PH-SM4-TB': dict(progi=[(1, 1.577), (10, 1.344)],
        uwaga='Brak tańszego zamiennika (THT S2B-PH-K-S odpada: spód PCB na płycie Cu).'),
    'PHR-2': dict(progi=[(1, 0.266), (10, 0.2042), (25, 0.1451)], uwaga='Brak tańszego zamiennika.'),
    'SPH-002T-P0.5S': dict(progi=[(1, 0.3081), (10, 0.1263), (25, 0.1156)],
        uwaga='10 szt. (1,26 zł) taniej niż potrzebne 6 szt. (1,85 zł). Brak tańszego zamiennika.'),
    # ---------------------------------------------------------------- rdzenie
    'T106-26': dict(progi=[(1, 6.12), (5, 5.14)], uwaga='Brak zamiennika.'),
    '2843000302': dict(progi=[(1, 2.46), (10, 1.73)], uwaga='Brak tańszego zamiennika; w TME 0 szt.'),
    '2643102002': dict(progi=[(1, 11.74), (2, 11.08), (10, 8.35)], uwaga='Brak tańszego zamiennika.'),
    # ---------------------------------------------------------------- rezystory
    'PWR220T-20-2200J': dict(progi=[(1, 14.87), (10, 9.94)], uwaga='Brak tańszego zamiennika.'),
    'TBH25P24R0JE': dict(progi=[(1, 26.62), (10, 19.40)],
        uwaga='Zamiennik Ohmite TCH35P24R0JE (25,30 zł) odrzucony: oszczędność 1,32 zł, a położenia otworu względem '
              'okna PCB nie sprawdziłem w karcie (TBH25 sprawdzony, zapas ≥ 0,29 mm).'),
    'CRGP2512F56R': dict(progi=[(1, 2.07), (10, 1.46)], uwaga='Brak tańszego zamiennika.'),
    'SP123WJ0100T2E': dict(progi=[(5, 1.409), (25, 0.959)], krok=5,
        uwaga='Minimum i wielokrotność 5 szt. (potrzeba 2). Brak tańszego zamiennika ≥ 3 W.'),
    'RC0805FR-071K': dict(progi=[(1, 0.2535), (10, 0.09137)], uwaga='Brak tańszego zamiennika przy 3 szt.'),
    'ERJ8BQF4R7V': dict(progi=[(1, 1.203), (5, 0.8796), (10, 0.7144)],
        uwaga='5 szt. (4,40 zł) taniej niż 4 szt. (4,81 zł). Zamiennik Yageo RC1206FR-074R7 (1,42 zł) odrzucony: '
              '0,25 W zamiast 0,5 W, a szacunkowo ok. 0,2 W na rezystor przy 30 MHz, czyli bez zapasu.'),
    'CRCW080547K0FKTABC': dict(progi=[(1, 0.03959), (100, 0.03493)],
        uwaga='Zamiennik przyjęty (było Yageo RC0805FR-0747KL 0,27 zł). Te same parametry.'),
    'RC0805FR-07390R': dict(progi=[(1, 0.27925), (10, 0.09795)], uwaga='Brak tańszego zamiennika przy 2 szt.'),
    'CRCW08054K70FKTABC': dict(progi=[(1, 0.05151), (100, 0.04103)],
        uwaga='Zamiennik przyjęty (było Yageo RC0805FR-074K7L 0,20 zł). Te same parametry.'),
    'RC1206FR-0722K': dict(progi=[(1, 0.14802), (10, 0.08926)], uwaga='Brak tańszego zamiennika.'),
    'ERA6AEB182V': dict(progi=[(1, 0.3337), (50, 0.2884)],
        uwaga='Zamiennik przyjęty (było KOA RK73H2ATTD1801F, minimum 10 szt. = 1,12 zł). 0,125 W wystarcza (LED ok. 2 mA).'),
    '3269W-1-102GLF': dict(progi=[(1, 16.41), (10, 13.77)],
        uwaga='Przeniesione z TME do Mouser: w TME tylko zamówienie specjalne, min. 27 szt. = 334,53 zł. Zamiennik '
              'SR Passives 1806WSMD-1K (TME 2 × 4,86 = 9,72 zł) odrzucony: rozstaw nóżek 6,7 mm zamiast 4,83 mm '
              'nie pasuje do footprintu 3269W.'),
    # ---------------------------------------------------------------- poza schematem
    'L01000B0007': dict(progi=[(1, 96.70), (10, 79.10)],
        uwaga='Zamiennik McGill RG142 z DigiKey Marketplace (28,71 zł/m) odrzucony: osobna wysyłka od sprzedawcy '
              'Marketplace (koszt nieznany) i osobne zamówienie. Warto go rozważyć, jeśli i tak zamawiasz w DigiKey.'),
    'FLRY-B1.50-BK/1': dict(progi=[(1, 5.39)],
        uwaga='Zamiennik przyjęty zamiast szpuli drutu nawojowego 0,2 kg (45,17 zł wg recenzenta). Linka Cu 1,5 mm² w PVC, Ø 2,2–2,4 mm, '
              '105 °C. Izolacja nominalnie 60 V przy +50 V DC: sprawdź temperaturę dławików pod pełną mocą. '
              'Helukabel silikonowy odpada (Ø 8,5 mm, 7 zw. nie zmieści się w T106).'),
}
