# hfpa_gen – generator projektu KiCad 10 `HF_PA_2xHT20340S`

Skrypty w Pythonie, które tworzą od zera cały projekt KiCad: schemat, bibliotekę symboli, footprinty,
plik projektu i BOM. Generator z tej paczki odtwarza pliki rev. F bajt w bajt, bo identyfikatory UUID
są deterministyczne (uuid5), więc kolejne uruchomienia dają identyczne pliki i czytelne `diff`.

## Wymagania

* Python 3.8+ (testowane na 3.13), bez dodatkowych pakietów do generowania i weryfikacji.
* `matplotlib` – tylko dla `render.py` (podgląd PNG).
* KiCad do generowania nie jest potrzebny.

## Użycie

```bash
# z katalogu nadrzędnego wobec hfpa_gen/
python3 hfpa_gen/gen.py HF_PA_2xHT20340S          # tworzy/nadpisuje projekt w ./HF_PA_2xHT20340S
python3 -I hfpa_gen/filecheck.py HF_PA_2xHT20340S/HF_PA_2xHT20340S.kicad_sch netlist.txt
PKL=sch.pkl DPI=200 python3 hfpa_gen/render.py podglad.png            # cały arkusz
PKL=sch.pkl python3 hfpa_gen/render.py fragment.png 0,160,270,225      # wycinek x0,y0,x1,y1 [mm]
```

`gen.py` zapisuje też obok katalogu projektu dwa pliki robocze:
* `netlist.txt` – oczekiwana netlista (z modelu w pamięci);
* `sch.pkl` – model schematu dla `render.py`.

`gen.py` wypisuje `ERRORS: 0`, jeśli kontrola geometryczna nie znalazła problemów: wiszących końców
przewodów, niepodłączonych pinów, etykiet poza przewodem, punktów poza siatką 1,27 mm ani zdublowanych
oznaczeń.

## Pliki

| Plik | Rola |
|---|---|
| `gen.py` | **opis układu**: rozmieszczenie elementów, przewody, etykiety, wartości, footprinty, pola `Spec`/`MPN`, teksty na arkuszu, klasy sieci, BOM. Tu wprowadza się zmiany w schemacie. |
| `symbols.py` | definicje symboli biblioteki `HF_PA` (R, C, L, TLT, HT20340S, IRF9520N, L7805, złącza, symbole zasilania). |
| `kicad.py` | zapis formatu KiCad 10 (`.kicad_sch` wersja `20260306`, `.kicad_sym` `20251024`): transformacje obrotu i lustra, automatyczne dzielenie przewodów i węzły, automatyczna numeracja `R?`/`C?`, kontrola geometryczna, netlista. |
| `footprints.py` | footprinty projektu `HF_PA.pretty` (`Wound_4Pad_Small`, `Wound_2Pad_Large`, `Coax_Line_4Pad`, `Coax_Pigtail_Pads`). |
| `filecheck.py` | **niezależna** weryfikacja: czyta tylko gotowy `.kicad_sch` i porównuje połączenia z `netlist.txt`. Sprawdza też zasilanie: jeden pin `power_out` na sieć i sterownik dla każdego pinu `power_in`. |
| `render.py` | poglądowy podgląd PNG (matplotlib). Nie jest to render KiCad, więc położenie tekstów jest przybliżone. |

## Konwencje w `gen.py`

* Współrzędne podaje się w jednostkach `U` = 2,54 mm, a punkty połączeń leżą na siatce 1,27 mm.
* `s.part(lib, ref, value, x, y, rot=0, mirror=False, fp=..., dnp=False, Spec=..., MPN=..., Datasheet=...)`.
  Oznaczenie zakończone `?` (np. `'C?'`) jest numerowane automatycznie w kolejności tworzenia.
  Nowy element dodany w środku pliku przenumeruje więc wszystkie późniejsze elementy tego typu.
  Żeby tego uniknąć, dopisz go na końcu (tak dodano C48) albo podaj stałe oznaczenie.
* `s.wire(p1, p2, ...)` – łamana pozioma i pionowa. Węzły i podział przewodów wstawia `finalize()`.
* `s.label(nazwa, punkt, kąt)` – etykieta lokalna. Musi leżeć na końcu przewodu albo na pinie.
* `s.power('+50V', punkt)`, `s.gnd(punkt)`, `s.power('PWR_FLAG', punkt)`.
* `fpos(part, (x, y, kąt, justowanie), (…))` – ręczne położenie pól Reference/Value. Kąt to kąt
  wyświetlania; konwersję względem obrotu symbolu robi skrypt.
* `s.shift(dx, dy)` przesuwa cały rysunek przed zapisem. Obecnie przesunięcie wynosi 3·U w prawo,
  żeby rysunek mieścił się w ramce A3.
* Numer rewizji ustawia się w `s.title_block` (`rev=`).

## Zasada pracy

1. Zmiana w `gen.py`, czasem też w `symbols.py` lub `footprints.py`.
2. `python3 hfpa_gen/gen.py HF_PA_2xHT20340S`: wynik musi kończyć się `ERRORS: 0`.
3. `filecheck.py`: wynik musi zawierać `identical: True` i puste listy problemów.
4. Otwarcie w KiCad 10 i ERC. Generator nie zastępuje ERC programu KiCad.

Uwaga: zmiany wprowadzone ręcznie w KiCad zostaną nadpisane przy kolejnym uruchomieniu `gen.py`.
Po przejściu do ręcznej edycji w KiCad (np. etap PCB) generator traktuj jako zamknięty.
