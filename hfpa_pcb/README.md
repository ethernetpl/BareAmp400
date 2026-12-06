# hfpa_pcb: generator PCB (etapy place i route)

Uruchom z folderu głównego pythonem KiCada 10 (moduł `pcbnew`):

    "C:/Program Files/KiCad/10.0/bin/python.exe" hfpa_pcb/build.py HF_PA_2xHT20340S

- `placement.py`: JEDYNE źródło pozycji (ref → x, y, obrót, strona; mm, (0,0) = lewy górny róg płytki),
  okna w PCB nad rozpraszaczem, obrys rozpraszacza (Dwgs.User), otwory M3, pary do raportu symetrii.
- `build.py`: eksportuje netlistę (kicad-cli), ładuje footprinty (`libs.py`), przypisuje sieci i ścieżki
  symboli (zgodność ze schematem), kopiuje pola (MPN, Spec), rysuje Edge.Cuts, sprawdza kolizje courtyardów,
  pady przy krawędzi i w oknach, wypisuje raport symetrii A/B. Kończy się `ERRORS: <n>`.
- Klasy sieci (`RF_HiPwr`, `Power_50V`) pochodzą z wzorców w `.kicad_pro`.
- `fpinfo.py`: pomocnik, wypisuje courtyard i pady footprintów z netlisty.
- `routing.py` (etap route, domyślnie włączony; `--place-only` go pomija): jawna geometria sieci RF/mocy/bramek
  (lista `TRACKS`, strefy drenów `ZONES`), router A* po siatce 0,2 mm tylko na F.Cu dla sieci małej mocy (`SMALL_NETS`),
  przelotki GND przy padach i zszywające (5 mm), strefy GND na F.Cu i B.Cu. Strefy są wypełniane po ponownym wczytaniu
  pliku (dopiero wtedy sieci mają klasy z `.kicad_pro`). B.Cu: wyłącznie GND (rozpraszacz pod płytką).
- `preview.py`: podgląd warstwy miedzi do PNG z kadrowaniem, np.
  `"C:/Program Files/KiCad/10.0/bin/python.exe" hfpa_pcb/preview.py <pcb> out.png F 30 32 95 95 14`.

Plik `.kicad_pcb` jest WYNIKIEM generatora do czasu ręcznego routingu. Po rozpoczęciu routingu w KiCadzie
nie regeneruj go (nadpisze ścieżki). Przed uruchomieniem zamknij edytor PCB w KiCadzie.
