# BRIEF projektu: HF_PA_2xHT20340S rev F

Fakty poniżej pochodzą z README.md i BOM projektu. Pola `DO UZUPEŁNIENIA` wypełnij przed etapem, którego dotyczą.

- **Co robi:** wzmacniacz mocy KF push-pull, 2× HT20340S (Holto, LDMOS, TO-247-3L), ok. 600 W wyjścia przy ok. 20 W wejścia
  po tłumiku Pi −4 dB / 50 Ω. Tor: BNC → tłumik → TLT 4:1 (T1) → bramki → Q1/Q2 → TLT 1:4 Guanella (T2, T3) →
  blokada DC → balun 1:1 (T4) → wyjście 50 Ω.
- **Zakres częstotliwości:** 160m do 10m
- **Zasilanie:** +50 V DC na J4/J5 (zaciski M5, przewód ≥2,5 mm²), ok. 10 A DC na każdą gałąź dławika przy pełnej mocy; C48 470 µF/100 V przy wejściu (rev G).
  Osobno +12 V i PTT na J3. Bias: L7805 (z diodą w nóżce GND, ok. 5,6 V) → IRF9520N (przełącznik PTT) → trymery RV1/RV2 z R16/R17 (zakres do ok. 4,1 V).
  Iq całkowite ok. 1,2 A (ok. 0,6 A na tranzystor). Dopuszczalne: Vdd 50 V (max 55 V), VGS −5…+10 V.
- **Główne układy i datasheety (muszą być w `review/datasheets/`):** HT20340S, L7805CV, IRF9520NPBF, 1N4148W.
- **Interfejsy:** J1 BNC 50 Ω wejście; J2 pigtail 50 Ω wyjście (kabel PTFE do gniazda N/UHF na panelu); J3 zacisk 3-pin (+12V, PTT zwierany do masy przy TX, GND).
- **Chłodzenie:** Q1/Q2 (źródło = tył obudowy) na miedzianym rozpraszaczu z dobrą masą RF; R1–R3 (TO-220, 20 W) na radiatorze; L7805 izolowany od radiatora.
- **Środowisko pracy / EMC / wymagania prawne:** Bez badan EMC - projekt tego nie uzglednia
- **Płytka (warstwy, wymiary, grubość miedzi, materiał):**  WTBIERZ SAM
- **Producent płytek i jego możliwości (min. ścieżka/odstęp, miedź):** PCBWAY
- **Montaż:** SMD (0805/1206/1210/2512/2816) plus THT (Q1–Q3, U1, R1–R3, trymery, C48). Ręczny czy zlecony: RECZNY

## Decyzje podjęte (recenzent nie ponawia ich bez NOWEGO dowodu)
- Schemat zgodny z odręcznym szkicem użytkownika; dodano tylko R10–R13 oraz poprawki z rev. C–G.
- Brak diod Zenera na bramkach (powody w README.md, sekcja o nieujętych uwagach audytu rev. E).
- Wspólna sieć +50V: dreny są połączone DC przez T2/T3 (Guanella), więc to jest jeden zasilacz.
- L7805 bez obciążenia minimalnego; wzorzec klasy sieci `+50V` jest poprawny w KiCad 10.
- Q1 i Q2 mają identyczne piny (G=1, S=2, D=3); Q2 tylko odbity graficznie.
- Tłumik −4 dB (220/24/220 Ω) wg szkicu, sterowanie ograniczone do 12–15 W (runda 1).
- Runda 1, nie wdrażać bez nowego dowodu: sprzężenie zwrotne D–G, bezpiecznik/ochrona polaryzacji na +50V
  (po stronie zasilacza), rezystory upływowe na RF_OUT i BIAS_A/B.
- Materiał rdzeni L1/L2 i moce/MPN R4–R7 rozstrzyga etap fp, nie sch.

## Pytania otwarte, na których zależy użytkownikowi
1. (rozstrzygnięte w rundzie 1) Tłumik −4 dB zostaje, sterowanie max 12–15 W. Nie ponawiaj bez nowego dowodu.
2. Czy uzwojenia i połączenia T1–T4 oraz numeracja pinów TLT są spójne z opisem w README (sekcja „Uwagi wykonawcze")?
3. Czy dławiki L1/L2 (T106-26, ok. 7 zwojów) i kondensatory blokady DC (12×10 nF C0G 630 V na linię) mają zapas prądowy i napięciowy przy 600 W?
4. Czy łańcuch biasu (L7805 + D1 → IRF9520N → RV1/RV2 → R8/R9) jest poprawny, w tym stan wyłączony i kolejność włączania napięć?
5. Stabilność na niskich częstotliwościach (brak sprzężenia zwrotnego w schemacie, wzmocnienie rośnie poniżej 40 MHz).

## Źródło schematu
Schemat jest generowany przez `hfpa_gen/gen.py` (odtwarza pliki KiCada bajt w bajt). Poprawki schematu wprowadza
się w generatorze, a nie ręcznie w pliku `.kicad_sch`.
