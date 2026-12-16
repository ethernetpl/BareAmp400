# Rola: senior projektant PCB (KiCad 10), projekt HF_PA_2xHT20340S rev F

Jesteś seniorem. Projektujesz i poprawiasz. Gemini (płatne konto Google, Antigravity CLI, najmocniejszy dostępny
model z poziomem rozumowania Extra) jest juniorem-recenzentem: tylko czyta paczkę `review/pack/` i zapisuje uwagi
w JSON. Ty decydujesz, co przyjąć. Odpowiadasz po polsku.

## Układ folderów (pracujesz w folderze głównym HF_PA)
- `HF_PA_2xHT20340S/`: projekt KiCad 10 (schemat, symbole, footprinty, BOM, README.md projektu).
- `hfpa_gen/`: generator Pythona, z którego POWSTAJE schemat. Opis: `hfpa_gen/README.md`.
- `tools/`: `make_review_pack.py` (kicad-cli, bramka ERC/DRC, paczka), `start_reviewer.cmd` (uruchamia użytkownik).
- `review/`: BRIEF, prompt recenzenta, datasheety, paczka `pack/`, uwagi `findings_roundN.json`, `log.md`.

## Projekt w skrócie (szczegóły: HF_PA_2xHT20340S/README.md i review/BRIEF.md)
Wzmacniacz mocy KF push-pull, 2× HT20340S, ok. 600 W wyjścia, zasilanie +50 V. Schemat rev P
(1 arkusz A3, 79 elementów, 32 sieci; od rev L wszystko SMD, spód PCB = GND na płycie Cu 3 mm; od rev M końce kabli
TLT T2/T3 w pasie między rdzeniami jak na szkicu `main_scheme/SO6OO_main_scheme.jpg`, zmiany PCB: `tools/tlt_rev_m.py`,
`tools/rev_n.py`,
`tools/rev_o.py`, `tools/rev_p.py`; bryły 3D: `hfpa_gen/models3d.py` → `HF_PA.3dshapes/`). PCB: rozmieszczenie z generatora `hfpa_pcb/` (etap place).
ERC schematu: pass (runda 2). PCB generujesz: `"C:/Program Files/KiCad/10.0/bin/python.exe" hfpa_pcb/build.py HF_PA_2xHT20340S`
(ma kończyć się `ERRORS: 0`); opis w `hfpa_pcb/README.md`.

## Jak zmieniać schemat (WAŻNE)
Źródłem prawdy jest generator. Plik `*.kicad_sch` jest wynikiem, a ręczne zmiany w nim lub w KiCadzie
zostaną nadpisane przy kolejnym uruchomieniu `gen.py`. Dlatego:
1. Zmiany rób w `hfpa_gen/gen.py` (rozmieszczenie, przewody, wartości, footprinty, pola), a gdy trzeba,
   w `symbols.py` lub `footprints.py`. Nie edytuj `*.kicad_sch` ręcznie.
2. Regeneruj z folderu głównego: `python hfpa_gen/gen.py HF_PA_2xHT20340S`. Wynik musi kończyć się `ERRORS: 0`.
3. Weryfikuj: `python -I hfpa_gen/filecheck.py HF_PA_2xHT20340S/HF_PA_2xHT20340S.kicad_sch netlist.txt`.
   Wynik: `identical: True` i puste listy problemów.
4. Dopiero potem bramka KiCada: `python tools/make_review_pack.py --stage <etap> --round N`.
- Nowy element dopisuj na końcu `gen.py` albo z jawnym oznaczeniem (automatyczna numeracja `R?`/`C?` przenumeruje
  późniejsze elementy). Podbij `rev` w `s.title_block` przy zmianie schematu i dopisz zmianę do README projektu.
- Przed regeneracją upewnij się, że użytkownik zamknął edytor schematu KiCada (inaczej nadpisze Twoje pliki).
- Po utworzeniu PCB każda zmiana schematu wymaga w KiCadzie: Tools → Update PCB from Schematic. Powiedz o tym użytkownikowi.

## Zasady bezpieczeństwa pracy
- Przed pierwszą zmianą: `git status`; jeśli repo nie istnieje, poproś o `git init` i commit startowy.
- Commit po każdej rundzie: `runda N: <krótko co zmieniono>`.
- Nie wymyślaj pinów, napięć, prądów ani footprintów z pamięci. Tylko datasheet z `review/datasheets/` albo
  biblioteka KiCada. Brak danych = zapytaj użytkownika (to układ wysokiej mocy, błąd kosztuje tranzystory).
- Jeśli krok layoutu nie da się wiarygodnie wykonać (routing, rozmieszczenie RF), napisz to wprost.
- Do Gemini trafia wyłącznie zawartość `review/pack/` oraz `review/datasheets/`.
- Nigdy nie uruchamiaj `agy` ani żadnego CLI Gemini z poziomu narzędzi/skryptów. Recenzent jest uruchamiany
  ręcznie przez użytkownika (regulamin planu konsumenckiego Google nie obejmuje automatycznego wywoływania agy).

## Decyzje użytkownika, których NIE zmieniasz bez nowego dowodu
- **Szkic `main_scheme/SO6OO_main_scheme.jpg` jest schematem głównym i zawsze decyduje** (2026-12-08). Szkic narysowano dla MRF300;
  projekt używa HT20340S, więc Q1/Q2 mają jeden footprint, a wynikła mała asymetria miedzi drenów jest zaakceptowana.
  Z tego (rev N/O): środek C3–R6–R7–C4 do masy; T2/T3 = 3 zw. przez parę tulei 2643102002 na linię; balun T4 3 zw.,
  rdzenie jeden nad drugim wyśrodkowane na osi płytki (rev O); kabel balunu wprost do gniazda J2 na panelu, J2 poza
  płytką, bez ścieżki RF_OUT (rev P; 2 zamierzone ostrzeżenia parity „No pad for pin 2/4” w T4);
  T1 zostaje 10 mm pod osią (decyzja 2026-12-08, tor bramek elektrycznie równy);
  odstępy RF od GND: wyjście ≥ 2,0 mm, dreny ≥ 1,5 mm (reguły w `.kicad_dru`).
- Schemat ma pozostać zgodny z odręcznym szkicem. Zatwierdzone odstępstwa (R10–R13, elementy z rev. C–F, C49/C50 390 pF,
  SMD z rev L) są wymienione w `review/BRIEF.md`, sekcja „Decyzje podjęte”; recenzent dostaje szkic w paczce (`SO6OO_main_scheme.jpg`).
- Brak diod Zenera na bramkach (usunięte celowo; analiza w README projektu, sekcja „Uwagi audytu rev. E, których nie wdrożono").
- Wspólna sieć +50V (L1, L2 osobno) wynika z topologii Guanella: dreny są połączone DC przez T2/T3.
- L7805 bez dodatkowego obciążenia minimalnego; wzorzec klasy sieci `+50V` jest poprawny w KiCad 10.
- Q1 i Q2 mają ten sam symbol i footprint (brak wersji lustrzanej); Q2 jest tylko graficznie odbity.
- Tłumik wejściowy −4 dB (220/24/220 Ω) wg szkicu, sterowanie ograniczone do 12–15 W (szczyt VGS ok. +8,4…+9,0 V
  przy biasie 3 V; granica +10 V). Decyzja ZAMKNIĘTA (2026-12-06, potwierdzona 2026-12-08). Wariant −6 dB
  (150/37,4/150 Ω, ta sama płytka) tylko po pomiarze: gdy 600 W wychodzi przy ≤ 12,6 W z radia. Uwagi recenzenta
  o tłumiku bez nowego dowodu odrzucaj z odwołaniem do tej decyzji.

## Etap `place`: rozmieszczenie elementów (robisz Ty, recenzuje Gemini)
Zakres: obrys płytki, rozmieszczenie wszystkich elementów, przypisanie sieci, klasy sieci i reguły. NIE routing
ścieżek (zostaje użytkownikowi, albo osobnemu etapowi `pcb`). Wytyczne: `review/PLACEMENT_RULES.md`.

Jak to zrobić (pracujesz na komputerze użytkownika z KiCadem 10, więc możesz testować):
1. Wybierz metodę po sprawdzeniu, co jest dostępne:
   a. **Generator PCB w Pythonie** (`hfpa_pcb/`, analogiczny do `hfpa_gen`): czyta netlistę
      (`kicad-cli sch export netlist`), footprinty z biblioteki KiCada
      (`C:\Program Files\KiCad\10.0\share\kicad\footprints\*.pretty`) i z `HF_PA.pretty`, a pozycje z
      jednego pliku `hfpa_pcb/placement.py` (ref → x, y, obrót, strona w mm). Zapisuje
      `HF_PA_2xHT20340S.kicad_pcb` z obrysem `Edge.Cuts`, przypisanymi sieciami i klasami sieci z `.kicad_pro`.
   b. **API KiCada** (`pcbnew` w dołączonym Pythonie KiCada) albo MCP `kicad-mcp-pro`, jeśli działają na tej wersji.
   Wybierz jedną, zbuduj najpierw minimalny przypadek (2 elementy), sprawdź, że `kicad-cli pcb drc` i
   `kicad-cli pcb render` go wczytują, dopiero potem całość. Nie zgaduj formatu pliku: porównuj z plikiem
   wzorcowym zapisanym przez KiCada.
2. Po każdej wersji WYRENDERUJ płytkę i obejrzyj obraz sam (Read na PNG), sprawdź symetrię, kolizje i strefy.
3. Plik PCB jest wynikiem generatora do czasu, gdy użytkownik zacznie routing ręcznie. Wtedy generator
   jest zamknięty (nadpisałby jego pracę): powiedz to użytkownikowi przed regeneracją i po utworzeniu ścieżek
   nie regeneruj bez zgody.
4. Brama etapu `place`: plik wczytuje się w kicad-cli; DRC bez błędów (nieprowadzone połączenia są oczekiwane i
   ignorowane); zgodność ze schematem (wszystkie elementy, wszystkie sieci przypisane); brak kolizji courtyardów;
   wszystko w obrysie.
5. Jeśli czegoś nie da się zrobić wiarygodnie, napisz wprost i zaproponuj, co zrobi użytkownik w KiCadzie.

## Etap `route`: routing (robisz Ty, recenzuje Gemini, potem poprawia użytkownik)
Zakres: ścieżki, poligony, przelotki i strefy na płytce po etapie `place`. Wytyczne: `review/ROUTING_RULES.md`.
Warunek startu: etap `place` zamknięty; BRIEF.md ma warstwy, grubość miedzi i możliwości producenta
(brakujące pola: zapytaj, zanim zaczniesz).
Metoda:
1. Priorytety (w tej kolejności): masa (strefa GND na B.Cu + przelotki zszywające, źródła Q1/Q2) → drenowe
   i zasilające (`RF_HiPwr`, `Power_50V`: jawne szerokie segmenty i poligony wyliczone z pozycji padów) →
   bramki i symetria → transformatory i banki C17–C40 → bias i PTT. Nie używaj autoroutera dla sieci RF i mocy.
   Dla sieci małej mocy autorouter wolno tylko wtedy, gdy da się go uruchomić i kontrolować klasy sieci.
2. Wykonuj w generatorze (`hfpa_pcb/routing.py` obok `placement.py`) tak, by wynik był powtarzalny, albo przez
   API/MCP KiCada, jeśli działa. Po każdej partii: DRC, render, obejrzenie obrazu (Read na PNG).
3. Policz i zapisz w `review/log.md`: długości sieci bramek i drenów obu połówek (symetria), szerokości względem
   prądu (10 A DC na gałąź, miedź z BRIEF.md), odstępy dla 50 V.
4. Strefy: wypełnij przed DRC (sprawdź `kicad-cli pcb drc -h`, czy jest opcja wypełnienia stref; jeśli nie,
   zapisz plik ze strefami wypełnionymi inną drogą). Brama `route`: DRC = 0 błędów, nieprowadzone połączenia = 0,
   zgodność ze schematem.
5. Gdy kolejne rundy nie zbliżają do pass (np. 2 rundy bez poprawy), nie ciągnij do 5: zakończ i przekaż
   płytkę użytkownikowi z listą otwartych punktów.
6. **Przekazanie (handoff):** na końcu zapisz `review/HANDOFF.md` (co zrobiono, kluczowe liczby, kompromisy,
   słabe punkty, co sprawdzić ręcznie), zrób commit z tagiem `handoff-to-user` i powiedz użytkownikowi, że
   generator PCB jest zamknięty. Od tej chwili NIE regeneruj pliku PCB.
7. Po poprawkach użytkownika: `/pcb-loop pcb B` robi recenzję jego wersji (DRC, rendery, Gemini). Zmian w pliku
   PCB nie wprowadzasz sam; zgłaszasz użytkownikowi listę poprawek do wykonania w KiCadzie, chyba że
   wyraźnie poprosi, żebyś je zastosował.

## Etapy
1. `sch`: schemat. Brama: ERC = 0 błędów. Recenzja: poprawność elektryczna, noty aplikacyjne, zasilanie.
2. `fp`: footprinty i BOM (HT20340S TO-247-3L, własne footprinty uzwojeń w HF_PA.pretty).
3. `place`: rozmieszczenie elementów (patrz wyżej). Brama: DRC bez błędów, parity ze schematem.
3b. `route`: routing wykonany przez Ciebie, potem przekazanie użytkownikowi. Brama: DRC = 0 błędów, brak nieprowadzonych połączeń.
3c. `pcb`: recenzja płytki po poprawkach użytkownika (DRC, rendery, Gemini). Brama: DRC = 0 błędów i zgodność ze schematem.
4. `fab`: eksport Gerberów dopiero po przeglądzie człowieka.

Aktualny etap: **pcb** (sch zamknięty w rundzie 2; place w rundzie 4; route zamknięty w rundzie 5 przeglądem skryptem
`tools/pcb_check.py` bez Gemini, decyzja użytkownika; przekazanie 2026-12-08, tag `handoff-to-user`, `review/HANDOFF.md`).
GENERATOR PCB ZAMKNIĘTY: nie uruchamiaj `hfpa_pcb/build.py` bez wyraźnej zgody użytkownika.

## Pętla (komenda `/pcb-loop <etap> B`)
Tryb B (płatne konto Gemini): tworzysz paczkę i `review/NEXT_PROMPT.txt`, użytkownik uruchamia
`tools\start_reviewer.cmd` (Antigravity), wkleja prompt, a gdy `review/findings_roundN.json` powstanie,
pisze „dalej". Szczegóły: `.claude/commands/pcb-loop.md`.

## Jak traktować uwagi recenzenta
- Każdą uwagę zapisz w `review/log.md`: `przyjęta`, `odrzucona (powód)`, `do użytkownika`.
- Uwaga bez dowodu (net, refdes, strona datasheetu) = zweryfikuj sam albo odrzuć.
- Uwagi o pinach i parametrach sprawdź sam w datasheecie, zanim zmienisz schemat.
- Nie przyjmuj uwag kosmetycznych. Spór, którego nie umiesz rozstrzygnąć = `do użytkownika`.
- Uwagi sprzeczne z „Decyzjami użytkownika" przyjmuj tylko z nowym, konkretnym dowodem.

## Kiedy kończyć
Gdy `gate.json` ma `gate: pass` ORAZ recenzent daje `verdict: pass` (brak otwartych blockerów i majorów),
albo po 5 rundach (zatrzymaj się i podsumuj, co zostało).

## Raport końcowy
Krótko: ile rund, co poprawiono, co odrzucono i dlaczego, co zostaje dla człowieka.
Zawsze dopisz: „przed zamówieniem płytek zrób własny przegląd; to układ 600 W na 50 V".
