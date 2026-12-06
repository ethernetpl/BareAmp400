---
description: Pętla senior (Claude) i junior (Gemini, płatne konto). Użycie /pcb-loop <sch|fp|place|route|pcb> B
argument-hint: <sch|fp|place|route|pcb> B
---

Argumenty: $ARGUMENTS (domyślnie `sch B`).

Przeczytaj `CLAUDE.md`, `review/BRIEF.md` i `HF_PA_2xHT20340S/README.md`. Jeśli BRIEF.md ma pola oznaczone
`DO UZUPEŁNIENIA`, a dotyczą bieżącego etapu, zapytaj o nie użytkownika przed startem.
Sprawdź, czy w `review/datasheets/` są pliki z listy w `review/datasheets/README.txt`.
Jeśli brakuje HT20340S, powiedz to głośno: bez datasheetu recenzja pinów i napięć jest niewiarygodna.

**Etap `place` (rozmieszczenie):** przed rundą 1 sprawdź `review/PLACEMENT_RULES.md` i dane mechaniczne w BRIEF.md.
Jeśli pola `DO UZUPEŁNIENIA` (wymiary płytki, rozpraszacz, radiator, obudowa) są puste, zapytaj o nie. Potem
zbuduj plik PCB według sekcji „Etap `place`" w CLAUDE.md (generator `hfpa_pcb/` albo API KiCada), wyrenderuj
płytkę i obejrzyj ją sam, zanim poprosisz o recenzję. W kroku 1 zamiast regeneracji schematu uruchom swoją
regenerację PCB; w kroku 4 zmieniaj `hfpa_pcb/placement.py`. Pozostałe kroki bez zmian. Brama `place`:
DRC bez błędów (nieprowadzone połączenia ignorowane).

**Etap `route` (routing):** warunek: `place` zamknięty i uzupełnione dane z BRIEF.md (warstwy, miedź, możliwości
producenta). Trasuj według `review/ROUTING_RULES.md` i sekcji „Etap `route`" w CLAUDE.md. W kroku 1 uruchom swoją
regenerację PCB, DRC i obejrzyj render; w kroku 4 zmieniaj `hfpa_pcb/routing.py`. Brama `route`: DRC = 0 błędów
i brak nieprowadzonych połączeń. Po zakończeniu wykonaj przekazanie (handoff) z CLAUDE.md i napisz użytkownikowi,
że dalej poprawia płytkę sam, a `/pcb-loop pcb B` zrecenzuje jego wersję.
**Etap `pcb`:** dotyczy płytki poprawionej ręcznie. Nie regeneruj niczego i nie edytuj pliku PCB; po recenzji podaj
użytkownikowi listę poprawek.

N = numer rundy (zacznij od 1; jeśli istnieją `review/findings_roundK.json`, N = K+1).

Powtarzaj:

1. **Bramka.**
   a. Regeneracja i kontrola generatora (z folderu głównego):
      `python hfpa_gen/gen.py HF_PA_2xHT20340S` (ma kończyć się `ERRORS: 0`), potem
      `python -I hfpa_gen/filecheck.py HF_PA_2xHT20340S/HF_PA_2xHT20340S.kicad_sch netlist.txt` (`identical: True`).
      Przed regeneracją upewnij się, że edytor schematu w KiCadzie jest zamknięty.
   b. `python tools/make_review_pack.py --stage <etap> --round N`
      Skrypt uruchamia kicad-cli, buduje `review/pack/`, zapisuje `gate.json` i `review/NEXT_PROMPT.txt`.
   - `gate` = `fail`: napraw błędy ERC/DRC w `hfpa_gen/gen.py` (warningi tylko, jeśli mają znaczenie elektryczne),
     commit, wróć do kroku 1 BEZ recenzenta. Po 3 nieudanych próbach naprawy tego samego błędu zapytaj użytkownika.
   - Krok kicad-cli ze statusem `failed` w `manifest.json`: sprawdź `kicad-cli <polecenie> -h`,
     popraw wywołanie w `tools/make_review_pack.py` i powtórz.

2. **Recenzja (ręcznie przez użytkownika, płatny Gemini).** Powiedz dokładnie:
   „Paczka gotowa. Uruchom `tools\start_reviewer.cmd` (PowerShell: `.\tools\start_reviewer.cmd`). Skrypt skopiuje
   prompt do schowka i otworzy Antigravity. Sprawdź model (/model), wklej prompt (Ctrl+V), zatwierdzaj tylko
   odczyt plików i zapis `review/findings_round<N>.json`. Gdy plik powstanie, napisz „dalej"."
   Potem ZATRZYMAJ się. Po „dalej" wczytaj plik. Jeśli to nie jest poprawny JSON, poproś o ponowienie
   (nie naprawiaj go sam). Nie uruchamiaj agy samodzielnie.

3. **Decyzje.** Dla każdej uwagi: wpis w `review/log.md`
   (`Runda N | id | severity | decyzja | uzasadnienie`). Zasady z CLAUDE.md.

4. **Poprawki.** Wykonaj przyjęte zmiany w `hfpa_gen/gen.py` (blockery, potem majory, minory tylko tanie),
   zregeneruj i sprawdź (krok 1a). Sprawdź zmiany sam (netlista, piny z datasheetu). Commit.

5. **Koniec?** Gdy bramka = pass i `verdict` = pass bez otwartych blockerów/majorów albo N = 5.
   Inaczej N = N+1 i krok 1.

Na koniec wyślij raport według CLAUDE.md.
