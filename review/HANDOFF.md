# Przekazanie płytki użytkownikowi: HF_PA_2xHT20340S, stan rev P (2026-12-08)

Generator PCB (`hfpa_pcb/build.py`) jest zamknięty od tagu `handoff-to-user`. Zmiany po przekazaniu (rev M–P) Claude
wprowadził na prośbę użytkownika skryptami przez API pcbnew (`tools/tlt_rev_m.py`, `tools/rev_n.py`, `tools/rev_o.py`,
`tools/rev_p.py`), za każdym razem najpierw na kopii projektu. **Szkic `main_scheme/SO6OO_main_scheme.jpg` jest schematem
głównym i zawsze decyduje** (wyjątek: LDMOS, patrz niżej). Historia zmian: README projektu (sekcje Rev. K–P), `review/log.md`.

> **Aktualizacja 2026-12-11 (dla recenzji `pcb`, runda 4):** poniżej stan z chwili przekazania (rev P). Od tego czasu
> płytkę zmieniali użytkownik i skrypty na jego prośbę: rev Q – +50 V przez XT60PT-M (J4; dawne J4/J5 M5 usunięte,
> „J5 = GND” niżej jest nieaktualne), płytka skrócona do 228,34 × 120 mm; rev R – +12 V przez XT60 (J3) i PTT przez jack
> 3,5 mm (J5) z przodu; rev T – J6–J8 JST PH na diody LED z R18–R20, ścieżki PTT/BIAS_RAIL i otwór H6 przy Q2 (użytkownik),
> przelotki GND uzupełnione (361), otwory tabów w płycie Cu; rev T1 – tylko pola zakupowe. Szczegóły: README projektu i `log.md`.
> Aktualny przegląd skryptem: `pcb_check.md` w paczce (OK 17, UWAGA 7, BŁĄD 0).

## Stan
- Schemat rev P: 79 elementów (J2 poza płytką), 32 sieci, ERC 0.
- PCB 228,34 × 120 mm (od rev Q; stan w tym pliku jest z rev P, zmiany Q–T: README projektu), 2 warstwy, miedź 70 µm (2 oz), FR-4 1,6 mm, PCBWay; płyta Cu 3 mm pod całym spodem.
- DRC: 0 błędów, 0 nieprowadzonych połączeń. 5 ostrzeżeń sitodruku (bez wpływu) i 2 **zamierzone** ostrzeżenia zgodności
  ze schematem: „No pad found for pin 2/4” w T4 (koniec kabla balunu idzie wprost do gniazda J2 na panelu, rev P).
- `tools/pcb_check.py`: OK 19, UWAGA 5, BŁĄD 0 (`review/pcb_check_rev_P.md`).
- Bryły 3D elementów nawijanych i C48: `HF_PA.3dshapes/` (rendery `review/render_3d_rev_O*.png`, `render_3d_rev_P_wyjscie.png`).

## Układ (od wejścia do wyjścia)
- **Wejście:** J1 (pola pod kabel do gniazda UHF, rev J2) → tłumik R1–R3 w oknach (TO-220) → T1 (BN43-302) → R4‖R5,
  C1/C2, R8/R9 (bias), C3–R6–R7–C4 **ze środkiem do masy** (rev N, jak na szkicu; przelotka GND w (122; 107)).
  T1 leży 10 mm pod osią płytki (y 108 zamiast 98): decyzja użytkownika „zostaw”, tor bramek elektrycznie równy.
- **Tranzystory:** Q1/Q2 HT20340S w oknach na płycie Cu. Szkic jest dla MRF300 (wersje lustrzane), HT20340S nie ma
  wersji lustrzanej, więc **Q1 i Q2 mają ten sam footprint**; wynikła mała asymetria miedzi drenów (C49 między Q1 a osią,
  okno Q2 nad Q2, ok. 0,15 kw) jest zaakceptowana.
- **Dreny (rev M):** strefy D_A/D_B lustrzane względem osi (y 98) od drenu do padów T2/T3 w pasie między rdzeniami;
  C49/C50 390 pF C0G przy drenach; L1/L2 (T106-26, pionowo, przy krawędziach) ścieżką 3,5 mm.
- **TLT 1:4 (rev M/N, wg szkicu):** T2 (nad osią) i T3 (pod osią), każda linia 3 zw. RG316-25 przez **parę tulei**
  2643102002 obok siebie (osie prostopadle do osi płytki). Końce kabli w pasie między rdzeniami: pady D_A (pin 1 obu linii,
  żyły) nad osią, D_B (pin 3, ekrany) pod osią; końce T2 i T3 krzyżują się w powietrzu (koszulka). MID = T2.4 + T3.2
  obok siebie (7 mm). OA/OB 2,9 mm obok tulei do banków C17–C40.
- **Balun T4 (rev O/P, wg szkicu):** 2 rdzenie 2643102002 jeden nad drugim, wyśrodkowane na osi (y 72–124), 3 zw. RG142.
  Oba końce kabla z lewego czoła: początek → pady OUT_A/OUT_B; koniec owija dolny rdzeń i biegnie za prawą krawędź
  płytki **wprost do gniazda J2 na panelu** (żyła → środek, ekran → korpus). Na płytce nie ma ścieżki RF_OUT.
- **+50 V:** J4 → rozgałęzienie 10 mm, gałęzie 6 mm do L1 (szyna górna) i L2 (pion x 257 pod rdzeniami T4, szyna dolna).
  C48 470 µF (y 61, 1,6 mm od górnego rdzenia T4). J5 = GND.
- **Masa:** B.Cu w całości GND (maska B otwarta, ENIG), F.Cu: strefa GND najniższego priorytetu, przelotki zszywające co
  ok. 5 mm (max odstęp 10 mm), skupiska przy źródłach Q1/Q2.
- **Odstępy (rev N):** reguły w `.kicad_dru`: wyjście RF (OUT_A/B, TLT_OA/OB, TLT_MID, RF_OUT) ≥ 2,0 mm od GND,
  dreny ≥ 1,5 mm; klasy `RF_HiPwr` 5 mm / 1,0 mm, `Power_50V` 6 mm / 0,8 mm.

## Kluczowe liczby (symetria A | B, rezystancja miedzi w kwadratach, `tools/pcb_sym.py`)
SEC 11,99 | 11,99; bramka→R10/R12 7,11 | 7,11; bramka→R11/R13 10,45 | 10,45; R→Q 3,25 | 3,25; króciec C3/C4 7,71 | 7,98;
dren→bliższa linia 1,73 | 1,88; dren→dalsza linia 2,06 | 2,20; dren→L1/L2 8,50 | 8,35; TLT_O 6,47 | 6,47; OUT 5,42 | 5,42.

## Kompromisy i słabe punkty
1. **+50 V do L2 pod rdzeniami T4** (ok. 59 mm szyny 6 mm). Sprawdź w TX pomiarem RF na zasilaniu.
2. **BIAS_A/BIAS_B pod T1** (14,9 | 12,8 mm). Sprawdź w TX, czy na trymerach nie ma RF.
3. **Ciasne odstępy mechaniczne** (z brył 3D): zwoje L1/L2 – pętle kabli T2/T3 ok. 1,8 mm; C48 – rdzeń T4 ok. 1,6 mm.
4. **Zwężenia klasy RF_HiPwr** (TLT 1,8–3,5 mm, OUT 3,2–4,3 mm, L1/L2 3,5 mm): prądy RF policzone, termicznie z zapasem.
5. **Przelotki w padzie źródła Q1.2/Q2.2** (otwarte): przy lutowaniu wciągają cynę; daj więcej cyny albo zamów zalane. **[rev T7: przelotki przeniesione poza pady, problem nieaktualny]**
6. **Rozpraszacz/płyta Cu:** rysunek tylko na Dwgs.User; otwory M3 (H5–H14, **H12 przeniesiony do (250; 135) w rev O**),
   otwór ok. Ø12 pod J4, grubość do potwierdzenia mechanicznie.

## Do sprawdzenia ręcznie przed zamówieniem
- Nawinięcie T2/T3 (3 zw. RG316-25 przez parę tulei) i T4 (3 zw. RG142): czy kabel mieści się w otworach Ø12,8 i w
  rezerwacjach footprintów, końce dochodzą do padów bez naprężeń; koszulki na krzyżujących się końcach T2/T3.
- Długość i prowadzenie kabla wyjściowego T4 do gniazda J2 w obudowie (mocowanie kabla przy krawędzi płytki).
- Okna Q1/Q2 i R1–R3 względem rzeczywistych obudów (luz 0,5 mm); wysokość nóżek nad padami SMD.
- Odstępy 50 V przy krawędziach okien i otworach M3.
- Oferta PCBWay: 2 oz, ENIG, min. ścieżka/odstęp 0,2/0,2 mm, wiertło 0,3 mm.
- **Obudowa:** przy 600 W ekranowanie (metalowa obudowa albo ekran) i odprowadzenie ok. 300–400 W ciepła z rozpraszacza.

Przed zamówieniem płytek zrób własny przegląd; to układ 600 W na 50 V.
