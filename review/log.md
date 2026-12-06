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
