# HF_PA: pętla Claude (senior) + Gemini (junior) dla wzmacniacza 2× HT20340S

> **Pochodzenie projektu:** płytka PCB i cały projekt powstały na bazie schematu krótkofalowca Eugene **SO6OO** (odręczny szkic `main_scheme/SO6OO_main_scheme.jpg`, schemat główny projektu).

Ten folder zawiera projekt KiCad 10 (rev F), generator schematu `hfpa_gen` oraz gotową pętlę recenzji:
Claude Code projektuje i poprawia, Gemini (Twoje płatne konto Google) recenzuje, aż schemat przejdzie ERC
i recenzent da wynik `pass`.

```
                  ┌──────────────── Ty (1 kliknięcie na rundę) ───────────────┐
                  ▼                                                           │
 Claude Code: poprawia hfpa_gen/gen.py → regeneruje schemat → ERC (kicad-cli)  │
      │                                                                        │
      └─ ERC = 0 błędów → buduje review/pack + prompt ──► start_reviewer.cmd ──┘
                                                          (agy + Gemini czyta paczkę,
                                                           zapisuje review/findings_roundN.json)
 Ty: „dalej" → Claude rozstrzyga uwagi (review/log.md), poprawia, następna runda
```

## Spis treści
1. [Co zainstalować](#1-co-zainstalować-raz-windows-1011)
2. [Logowanie do Gemini (Antigravity CLI)](#2-logowanie-do-gemini-antigravity-cli)
3. [Logowanie do Claude Code](#3-logowanie-do-claude-code)
4. [Rozpakowanie i przygotowanie projektu](#4-rozpakowanie-i-przygotowanie-projektu)
5. [Testy przed pierwszą rundą](#5-testy-przed-pierwszą-rundą)
6. [Uruchomienie pętli](#6-uruchomienie-pętli-każda-runda-krok-po-kroku)
7. [Gdy coś nie działa](#7-gdy-coś-nie-działa)
8. [Zasady i ograniczenia](#8-zasady-i-ograniczenia)
9. [Rozmieszczenie elementów na PCB](#9-rozmieszczenie-elementów-na-pcb-claude-rozmieszcza-gemini-recenzuje)
10. [Routing: Claude trasuje, Ty poprawiasz](#10-routing-claude-trasuje-ty-poprawiasz)
11. [Co dalej](#11-co-dalej)

---

## 1. Co zainstalować (raz, Windows 10/11)

Wszystkie polecenia wpisuj w **PowerShell** (menu Start → „PowerShell"; administrator nie jest potrzebny).
Po każdej instalacji **zamknij okno PowerShell i otwórz nowe**, żeby system zobaczył nowe programy.

| # | Program | Do czego | Jak zainstalować | Test |
|---|---|---|---|---|
| 1 | **KiCad 10** (darmowy) | ERC/DRC (`kicad-cli`), podgląd schematu, później PCB | https://www.kicad.org/download/windows/ , domyślne opcje instalatora | patrz niżej |
| 2 | **Python 3.11 lub nowszy** | generator `hfpa_gen`, skrypt paczki | https://www.python.org/downloads/ , w instalatorze zaznacz **„Add python.exe to PATH"** | `python --version` |
| 3 | **Git for Windows** | historia zmian, możliwość cofnięcia rundy; zalecany też dla Claude Code | https://git-scm.com/downloads/win albo `winget install Git.Git` | `git --version` |
| 4 | **Claude Code** | senior (projektuje i poprawia) | `irm https://claude.ai/install.ps1 \| iex` albo `winget install Anthropic.ClaudeCode` | `claude --version` |
| 5 | **Antigravity CLI (`agy`)** | junior (recenzent Gemini) | `irm https://antigravity.google/cli/install.ps1 \| iex` albo `winget install Google.AntigravityCLI` | `agy --version` |

Uwagi:
* **KiCad:** test: `Get-ChildItem "C:\Program Files\KiCad"` ma pokazać folder wersji (np. `10.0`), a
  `& "C:\Program Files\KiCad\10.0\bin\kicad-cli.exe" version` ma wypisać numer wersji 10.x.
  Skrypt pętli sam szuka `kicad-cli` w `C:\Program Files\KiCad\*\bin`, więc dopisywanie do PATH nie jest konieczne.
* **Python:** jeśli `python` otwiera Microsoft Store albo nie istnieje, zainstaluj z python.org i zaznacz PATH.
* **Git:** jednorazowo ustaw podpis zmian:
  `git config --global user.name "Twoje Imie"` oraz `git config --global user.email "ty@example.com"`.
* **Claude Code** wymaga konta Claude z planem Pro, Max (lub Team/Enterprise/Console). Darmowy plan claude.ai
  nie obejmuje Claude Code. Diagnostyka instalacji: `claude doctor`.
* **agy** instaluje się w `C:\Users\<Twoja_nazwa>\AppData\Local\agy\bin`. Jeśli po zainstalowaniu
  `agy --version` nie działa w nowym oknie, sprawdź, czy ten folder jest w PATH.

## 2. Logowanie do Gemini (Antigravity CLI)

Potrzebujesz konta Google z płatnym planem **Google AI Pro** (lub Plus). Najmocniejsze modele (Neon, Carbon)
wymagają płatnego Pro; plan Plus daje m.in. Hydrogen.

1. Utwórz folder roboczy (krok 4) i wejdź do niego, np. `cd C:\PCB\HF_PA`.
2. Uruchom: `agy`
3. Przy pierwszym starcie pojawi się wybór metody logowania. Wybierz **„1. Google OAuth"** (strzałki + Enter).
   Nie wybieraj „Use a Google Cloud project".
4. Otworzy się przeglądarka. Wybierz **to konto Google, na którym masz płatny plan**, i zatwierdź dostęp.
   Jeśli zobaczysz kod, skopiuj go i wklej w oknie terminala z agy.
5. Gdy agy zapyta, czy ufać folderowi, odpowiedz **Tak** (tylko dla folderu `HF_PA`).
6. Wybierz model: wpisz `/model`, zaznacz najmocniejszy dostępny model i poziom rozumowania **Extra**
   (zwykle Neon; jeśli go nie ma, Hydrogen z Extra). Wybór jest zapamiętywany. `agy models` pokazuje identyfikatory.
7. Wpisz `/quit`. Logowanie jest zapamiętane na komputerze, więc kolejne uruchomienia nie pytają o nic.

Wylogowało Cię albo agy znów prosi o logowanie? Powtórz kroki 2–4.

## 3. Logowanie do Claude Code
1. W folderze projektu uruchom `claude`.
2. Przy pierwszym starcie wybierz logowanie kontem Claude (przeglądarka), zaloguj się na konto z planem Pro/Max.
3. Na pytanie o zaufanie folderowi odpowiedz **Tak**.
4. Claude będzie pytał o zgodę na uruchamianie poleceń (python, kicad-cli, git) i edycję plików. Zatwierdzaj
   w tym folderze. Wyjście: `/exit`.

## 4. Rozpakowanie i przygotowanie projektu

1. Rozpakuj paczkę do **`C:\PCB\HF_PA`** (prosta ścieżka, bez polskich znaków). Powinieneś zobaczyć:

```
C:\PCB\HF_PA\
  README.md              ← ten plik
  CLAUDE.md              ← instrukcje dla Claude'a (rola, zasady, decyzje projektowe)
  AGENTS.md              ← instrukcje dla Gemini (tylko czyta)
  .claude\commands\pcb-loop.md   ← komenda /pcb-loop
  hfpa_gen\              ← generator schematu (źródło schematu)
  HF_PA_2xHT20340S\      ← projekt KiCad 10 (otwierasz plik .kicad_pro)
  tools\                 ← make_review_pack.py, start_reviewer.cmd
  review\                ← BRIEF.md, REVIEWER_PROMPT.md, datasheets\
```

2. **Datasheety.** Wrzuć PDF-y do `review\datasheets\` (nazwa = MPN). Lista w `review\datasheets\README.txt`.
   Wymagane: `HT20340S.pdf`, `L7805CV.pdf`, `IRF9520NPBF.pdf`. Bez nich recenzja pinów i napięć jest niewiarygodna.
3. **BRIEF.** Otwórz `review\BRIEF.md` i uzupełnij pola `DO UZUPEŁNIENIA` (zakres częstotliwości, środowisko;
   dane płytki i producenta dopiero przed etapem PCB).
4. **Git.** W PowerShell:
```powershell
cd C:\PCB\HF_PA
git init
git add .
git commit -m "rev F v2 start"
```

## 5. Testy przed pierwszą rundą

Wykonaj po kolei. Każdy test ma jasny wynik „dobrze / źle".

**Test 1: generator** (z `C:\PCB\HF_PA`):
```powershell
python hfpa_gen\gen.py HF_PA_2xHT20340S
python -I hfpa_gen\filecheck.py HF_PA_2xHT20340S\HF_PA_2xHT20340S.kicad_sch netlist.txt
```
Dobrze: pierwsze polecenie kończy się `ERRORS: 0`, drugie zawiera `identical: True`. Generator odtwarza pliki
projektu bajt w bajt, więc `git status` po tym teście nie pokaże zmian w plikach projektu.

**Test 2: KiCad otwiera projekt i robi ERC** (ręcznie, 5 minut, bardzo ważne):
1. Otwórz `HF_PA_2xHT20340S\HF_PA_2xHT20340S.kicad_pro` w KiCad 10, potem schemat.
2. *Inspect → Electrical Rules Checker → Run ERC*. Schemat nigdy nie przeszedł pełnego ERC w KiCadzie, więc
   błędy formalne są możliwe. Zanotuj liczbę błędów; Claude naprawi je w pierwszej rundzie.
3. Jeśli KiCad nie chce otworzyć pliku albo zgłasza wersję formatu, zapisz dokładny komunikat i przekaż Claude'owi.
4. **Zamknij edytor schematu i KiCada** (inaczej nadpisze zmiany, które Claude zrobi na dysku).

**Test 3: paczka dla recenzenta:**
```powershell
python tools\make_review_pack.py --stage sch --round 1
```
Dobrze: wypisze JSON z `"gate"` oraz statusami kroków (`erc`, `netlist`, `bom`, `schematic_pdf`: `ok`) i powstanie
folder `review\pack\` z plikami `erc.json`, `netlist.net`, `schematic.pdf`. `"gate": "fail"` przy błędach ERC jest
normalne. Gdy któryś krok ma `failed`, zajrzyj do `review\pack\_cli.log`; flagi `kicad-cli` mogą się różnić między
wersjami (sprawdź `kicad-cli sch erc -h`), a Claude potrafi poprawić wywołanie w skrypcie.

**Test 4: agy widzi folder:** w `C:\PCB\HF_PA` uruchom `agy`, napisz „wypisz pliki w folderze review", sprawdź
odpowiedź i wyjdź (`/quit`).

## 6. Uruchomienie pętli: każda runda krok po kroku

1. W PowerShell: `cd C:\PCB\HF_PA`, potem `claude`.
2. Wpisz: **`/pcb-loop sch B`** (etap schemat, tryb B = recenzent uruchamiany przez Ciebie).
3. Claude sam: regeneruje schemat, sprawdza generator, uruchamia ERC i **naprawia błędy w `hfpa_gen/gen.py`**,
   aż ERC da 0 błędów. W tym czasie nie otwieraj schematu w KiCadzie.
4. Gdy ERC = 0, Claude zbuduje paczkę `review\pack\` i poprosi o recenzję. Wtedy:
   * otwórz **drugie okno PowerShell** i wpisz: `cd C:\PCB\HF_PA`, potem `.\tools\start_reviewer.cmd`
     (albo dwuklik na `tools\start_reviewer.cmd`);
   * skrypt kopiuje prompt do schowka i uruchamia `agy`;
   * w agy sprawdź model (`/model`: najmocniejszy z poziomem Extra), potem wklej prompt **Ctrl+V** i zatwierdź;
   * Gemini czyta pliki z `review\pack\` i datasheety. **Zatwierdzaj tylko odczyt plików i zapis jednego pliku**
     `review\findings_roundN.json`. Każdą inną prośbę o zapis lub uruchomienie polecenia odrzuć;
   * gdy plik `findings_roundN.json` powstanie, wyjdź z agy (`/quit`).
5. Wróć do okna Claude'a i napisz: **`dalej`**.
6. Claude wczyta uwagi, każdą oceni (`przyjęta` / `odrzucona` z uzasadnieniem / `do użytkownika`, zapis w
   `review\log.md`), poprawi `gen.py`, zregeneruje, zrobi commit i zacznie rundę N+1 od kroku 3.
   Uwagi, o których Claude nie umie rozstrzygnąć (np. tłumik −4 dB a margines VGS), przedstawi Tobie jako pytanie.
7. **Koniec pętli:** ERC = 0 błędów i recenzent daje `verdict: pass` bez otwartych blockerów i majorów, albo po
   5 rundach (Claude podsumuje, co zostało). Dostaniesz raport końcowy.

Limity Gemini: Antigravity ma osobne limity 5-godzinne i tygodniowe dla modeli Gemini, a recenzja z datasheetami
to duże zapytanie. Gdy limit się skończy, poczekaj albo wgraj pliki z `review\pack\` do aplikacji Gemini
(gemini.google.com, model Pro lub Deep Think), wklej tam treść `review\NEXT_PROMPT.txt` i zapisz odpowiedź (czysty
JSON) jako `review\findings_roundN.json`.

## 7. Gdy coś nie działa

| Objaw | Rozwiązanie |
|---|---|
| `python` nie działa albo otwiera Microsoft Store | Zainstaluj Pythona z python.org, zaznacz „Add python.exe to PATH", otwórz nowe okno PowerShell |
| `claude` / `agy` / `git` „nie jest rozpoznane" | Zamknij i otwórz PowerShell; sprawdź PATH (agy: `%LOCALAPPDATA%\agy\bin`); dla Claude: `claude doctor` |
| `kicad-cli` nie znaleziony | Skrypt szuka w `C:\Program Files\KiCad\*\bin`; jeśli KiCad jest gdzie indziej, dodaj folder `bin` do PATH |
| `gen.py` pokazuje `ERRORS: N` albo `identical: False` | Nie otwieraj plików ręcznie; poproś Claude'a o naprawę `hfpa_gen/gen.py` |
| ERC pokazuje dużo błędów | Normalne w pierwszej rundzie; Claude je naprawia przed recenzją |
| agy prosi o logowanie ponownie | Powtórz sekcję 2, krok 2–4 (Google OAuth, konto z płatnym planem) |
| W `/model` nie ma Neon albo Carbon | Wybierz najmocniejszy dostępny (Hydrogen z Extra); Neon/Carbon wymagają płatnego Google AI Pro |
| agy prosi o zapis poza `findings_roundN.json` | Odrzuć; sprawdź `git status` po rundzie, projekt nie powinien się zmienić |
| Plik findings nie jest poprawnym JSON | Wróć do agy i napisz: „Output only valid JSON per REVIEWER_PROMPT.md, rewrite findings_roundN.json" |
| Claude proponuje uruchomić `agy` sam | Nie zgadzaj się; recenzent ma być uruchamiany tylko przez Ciebie |
| Coś poszło źle po rundzie | `git log`, potem `git checkout <commit> -- .` (lub poproś Claude'a o cofnięcie rundy) |
| Limit Gemini wyczerpany | Zobacz akapit „Limity Gemini" w sekcji 6 |

## 8. Zasady i ograniczenia

* **Źródło schematu to `hfpa_gen/gen.py`.** Ręczne zmiany w KiCadzie lub w pliku `.kicad_sch` zostaną nadpisane
  przy następnym uruchomieniu generatora. Do czasu rozpoczęcia PCB zmieniaj schemat tylko przez Claude'a i generator.
* **Recenzent uruchamiany ręcznie.** Zasady planów konsumenckich Google nie wspierają automatycznego wywoływania
  `agy` przez inne narzędzia AI, więc Claude go nie uruchamia. To jest celowe.
* **Decyzje projektowe** (brak Zenerów na bramkach, wspólna sieć +50V, schemat zgodny ze szkicem) są zapisane w
  `CLAUDE.md` i `review\BRIEF.md`; Claude i Gemini mają ich nie ruszać bez nowego dowodu. Decyzję o tłumiku
  −4 dB / −6 dB zostawiono Tobie.
* **Prywatność.** Do Gemini trafia tylko to, co jest w `review\pack\` i `review\datasheets\`.
* **To pomoc, nie certyfikat.** ERC, DRC i dwa modele AI nie wyłapią wszystkich błędów. Przed zamówieniem płytek i
  pierwszym włączeniem 50 V zrób własny przegląd; to układ 600 W.

## 9. Rozmieszczenie elementów na PCB: Claude rozmieszcza, Gemini recenzuje

Po zamknięciu schematu (ERC = 0, `verdict: pass`) możesz uruchomić etap rozmieszczenia: `/pcb-loop place B`.

**Co robi:** Claude tworzy plik płytki (`HF_PA_2xHT20340S.kicad_pcb`): obrys, wszystkie 84 elementy na pozycjach
wynikających z `review/PLACEMENT_RULES.md`, przypisane sieci i klasy sieci. Sam renderuje płytkę i ogląda ją,
potem tworzy paczkę (`placement.csv` z pozycjami, rendery, PDF warstw, DRC), a Gemini recenzuje rozmieszczenie
(symetria Q1/Q2, pętle drenów, bank blokady DC, izolacja L7805, dostęp do trymerów itd.). Claude poprawia pozycje
i powtarza, aż recenzent da `pass` albo minie 5 rund.

**Czego NIE robi:** nie prowadzi ścieżek i nie rysuje poligonów. To robi kolejny etap `route` (sekcja 10).
Nieprowadzone połączenia (ratsnest) są na tym etapie oczekiwane i brama `place` je ignoruje.

**Przed startem uzupełnij w `review/BRIEF.md`** sekcję „Dane mechaniczne do rozmieszczenia": wymiary płytki,
rozpraszacz miedziany, radiator, obudowa, otwory montażowe. Bez tego Claude zapyta, zamiast zgadywać.

**Ważne:**
* Format pliku `.kicad_pcb` jest złożony, a w moim środowisku nie było KiCada, więc kod rozmieszczania
  nie jest jeszcze napisany ani przetestowany. Claude na Twoim komputerze zbuduje go sam i sprawdzi na
  prawdziwym KiCadzie (`kicad-cli`, renderowanie). Pierwsza runda może więc zająć więcej czasu i wymagać Twoich
  odpowiedzi.
* Plik PCB jest wynikiem generatora do chwili, gdy zaczniesz ręczny routing. Potem generator jest zamknięty
  (nadpisałby Twoją pracę); Claude ma Cię o tym uprzedzić.
* Rozmieszczenie 600 W / 50 V / RF zawsze wymaga Twojego przeglądu w KiCadzie. Gemini ocenia to, co da się
  zmierzyć z pozycji i renderów, a nie zachowanie układu w pracy.

## 10. Routing: Claude trasuje, Ty poprawiasz

Po zamknięciu `place` uruchom `/pcb-loop route B`.

**Co robi Claude:** trasuje płytkę według `review/ROUTING_RULES.md`. Sieci RF i mocy (drenowe, +50V, masa) robi
deterministycznie z pozycji padów: szerokie segmenty i poligony, strefa masy na dolnej warstwie, przelotki
zszywające, symetryczne połówki A i B. Sieci małej mocy (bias, PTT) trasuje prostymi ścieżkami; autoroutera
używa tylko dla nich i tylko jeśli da się go kontrolować. Po każdej partii robi DRC, render i oglądy obraz.
Gemini recenzuje wynik (symetria, pętla drenu, zapas prądowy, powrót prądu, odstępy 50 V, izolacja L7805).

**Brama etapu `route`:** DRC = 0 błędów **i brak nieprowadzonych połączeń**, zgodność ze schematem.

**Przekazanie Tobie (handoff):** na końcu Claude zapisuje `review/HANDOFF.md` (co zrobiono, długości i szerokości
kluczowych sieci, obliczenia prądowe, kompromisy, słabe punkty, co sprawdzić ręcznie) i robi commit z tagiem
`handoff-to-user`. Od tej chwili generator PCB jest zamknięty i płytkę poprawiasz Ty w KiCadzie.
Gdy skończysz poprawki: `/pcb-loop pcb B`. Claude i Gemini zrecenzują Twoją wersję (DRC, rendery, uwagi),
ale pliku PCB nie zmieniają sami; dostajesz listę poprawek do wykonania.

**Przed startem uzupełnij** w `review/BRIEF.md` sekcję „Dane do routingu" (warstwy, grubość miedzi, producent,
dopuszczalny przyrost temperatury, montaż). Bez tego Claude zapyta.

**Czego się spodziewać:**
* To jest pierwsza, kompletna wersja do poprawienia, nie gotowy projekt do produkcji. Największy zysk jest po
  stronie masy, szerokich ścieżek mocy i symetrii; to zwykle najżmudniejsza część.
* Plik `.kicad_pcb` jest złożony, a w moim środowisku nie było KiCada, więc generator routingu nie jest jeszcze
  napisany ani przetestowany. Claude zbuduje go na Twoim komputerze i sprawdzi na prawdziwym KiCadzie.
* Jeśli po 2 rundach brak poprawy, Claude nie ciągnie do 5, tylko przekazuje płytkę z listą otwartych punktów.
* Zachowanie układu RF (stabilność, nagrzewanie, pętle) zawsze wymaga Twojej oceny i pomiarów po zbudowaniu.

## 11. Co dalej

* Kolejność etapów: `sch` → `fp` → `place` → `route` → Twoje poprawki → `pcb` (recenzja Twojej wersji).
* Gerbery i zamówienie dopiero po własnym przeglądzie. To układ 600 W na 50 V.
* Po utworzeniu PCB każda zmiana schematu przez generator wymaga w KiCadzie *Tools → Update PCB from Schematic*
  i sprawdzenia listy zmian w oknie aktualizacji.
