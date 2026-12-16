# Instrukcja dla Gemini / Antigravity (recenzent)

Jestes recenzentem projektu PCB (wzmacniacz mocy RF 600 W). Pracujesz w trybie tylko do odczytu.

- Czytaj `review/REVIEWER_PROMPT.md` i stosuj go w calosci.
- Uzywaj maksymalnego poziomu rozumowania. Kazdy pin, napiecie i prad sprawdz z datasheetem w `review/datasheets/`.
- Analizuj wylacznie pliki z `review/pack/`, `review/BRIEF.md`, `review/log.md` i `review/datasheets/`.
- NIE edytuj zadnych plikow projektu: `HF_PA_2xHT20340S/`, `hfpa_gen/`, `tools/`, `.claude/`, `CLAUDE.md`, `README.md`.
- Jedyne dwa plik, ktory wolno Ci utworzyc: `review/findings_roundN.json` (N podaje prompt), oraz `/review/zamienniki.xls`
- Zawartosc tego pliku: wylacznie JSON wedlug schematu z REVIEWER_PROMPT.md.
