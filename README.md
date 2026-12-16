# BareAmp400 / HF_PA: wzmacniacz KF push-pull 2× HT20340S (ok. 400 W, +50 V)

Otwarty projekt wzmacniacza mocy KF (push-pull, 2× LDMOS HT20340S, ok. 400 W wyjścia, zasilanie +50 V):
schemat i płytka PCB w KiCad 10, generator schematu w Pythonie, BOM z zamiennikami oraz opis procesu projektowania.

## Pochodzenie

**Oryginalny schemat wzmacniacza opracował krótkofalowiec Eugene SO6OO.** Jego odręczny szkic
(`main_scheme/SO6OO_main_scheme.jpg`, pierwotnie dla tranzystorów MRF300) jest schematem głównym projektu:
płytka PCB i cała dokumentacja powstały na jego bazie, a odstępstwa od szkicu są opisane w
`HF_PA_2xHT20340S/README.md` i `review/BRIEF.md`.

## Autor

Projekt KiCad (schemat, PCB, BOM): **Jarek SP6ERI**, przy użyciu AI: **Claude** (Anthropic, Claude Code;
projektowanie i poprawki) oraz **Gemini** (Google; niezależna recenzja). Opis tej pętli pracy jest niżej.

## Status

* **Etap: recenzja płytki (`pcb`).** Schemat zamknięty (ERC bez błędów), rozmieszczenie i routing wykonane, ścieżki
  sprawdzone i poprawione ręcznie w KiCadzie. Trwa recenzja tej wersji płytki.
* **Wzmacniacz nigdy nie został zbudowany ani zmierzony.**

> Projekt przeszedł ERC/DRC i recenzje, ale nie był sprawdzony w działaniu i wymaga weryfikacji. Należy go traktować
> jako punkt wyjścia, a nie gotowy, sprawdzony układ. Przed zamówieniem płytek i pierwszym włączeniem konieczny jest
> niezależny przegląd: to układ 400 W na 50 V, a błąd kosztuje tranzystory i może być niebezpieczny.

## Licencja

Projekt jest udostępniony na licencji **Creative Commons Uznanie autorstwa – Na tych samych warunkach 4.0
(CC BY-SA 4.0)**: https://creativecommons.org/licenses/by-sa/4.0/deed.pl

Projekt wolno kopiować, zmieniać, budować i rozpowszechniać (także komercyjnie), pod warunkiem:
* podania autorów: **oryginalny schemat Eugene SO6OO, projekt KiCad Jarek SP6ERI**, z linkiem do tego repozytorium
  i do licencji, oraz zaznaczenia wprowadzonych zmian;
* udostępnienia wersji pochodnych na tej samej licencji (CC BY-SA 4.0).

Licencja nie obejmuje materiałów osób trzecich: noty katalogowe w `review/datasheets/` należą do ich producentów,
a `knowledge_base/Forte-600-HF-RF-Amplifier` (podmoduł) ma własną licencję.

## Zawartość repozytorium

```
main_scheme\SO6OO_main_scheme.jpg  ← oryginalny szkic Eugene SO6OO (schemat główny)
HF_PA_2xHT20340S\                  ← projekt KiCad 10: schemat, PCB, footprinty, bryły 3D, README projektu
hfpa_gen\                          ← generator schematu (źródło pliku .kicad_sch)
hfpa_pcb\                          ← generator rozmieszczenia i routingu PCB (zamknięty po przekazaniu płytki)
BOM\                               ← arkusz zakupowy
tools\                             ← skrypty: paczka recenzji, kontrole PCB, zmiany rewizji
review\                            ← BRIEF, reguły rozmieszczenia i routingu, log recenzji, noty katalogowe
```

Szczegóły elektryczne, historia rewizji i decyzje projektowe: `HF_PA_2xHT20340S/README.md`.

---

# Jak powstał projekt: pętla Claude (projektant) + Gemini (recenzent)

Claude Code projektuje i poprawia, Gemini recenzuje paczkę plików, aż schemat (a potem płytka) przejdzie ERC/DRC
i recenzent da wynik `pass`. Recenzenta uruchamia ręcznie użytkownik. Poniższa instrukcja opisuje, jak powtórzyć
ten proces.

```
                  ┌────────────── użytkownik (1 kliknięcie na rundę) ─────────┐
                  ▼                                                           │
 Claude Code: poprawia hfpa_gen/gen.py → regeneruje schemat → ERC (kicad-cli)  │
      │                                                                        │
      └─ ERC = 0 błędów → buduje review/pack + prompt ──► start_reviewer.cmd ──┘
                                                          (agy + Gemini czyta paczkę,
                                                           zapisuje review/findings_roundN.json)
 użytkownik: „dalej" → Claude rozstrzyga uwagi (review/log.md), poprawia, następna runda
```

## Spis treści
1. [Instalacja](#1-instalacja-raz-windows-1011)
2. [Logowanie do Gemini (Antigravity CLI)](#2-logowanie-do-gemini-antigravity-cli)
3. [Logowanie do Claude Code](#3-logowanie-do-claude-code)
4. [Pobranie i przygotowanie projektu](#4-pobranie-i-przygotowanie-projektu)
5. [Testy przed pierwszą rundą](#5-testy-przed-pierwszą-rundą)
6. [Uruchomienie pętli](#6-uruchomienie-pętli-każda-runda-krok-po-kroku)
7. [Rozwiązywanie problemów](#7-rozwiązywanie-problemów)
8. [Zasady i ograniczenia](#8-zasady-i-ograniczenia)
9. [Rozmieszczenie elementów na PCB](#9-rozmieszczenie-elementów-na-pcb-claude-rozmieszcza-gemini-recenzuje)
10. [Kolejne etapy](#10-kolejne-etapy)

---

## 1. Instalacja (raz, Windows 10/11)

Polecenia wpisuje się w **PowerShell** (menu Start → „PowerShell"; uprawnienia administratora nie są potrzebne).
Po każdej instalacji należy zamknąć okno PowerShell i otworzyć nowe, żeby system zobaczył nowe programy.

| # | Program | Do czego | Instalacja | Test |
|---|---|---|---|---|
| 1 | **KiCad 10** (darmowy) | ERC/DRC (`kicad-cli`), podgląd schematu, PCB | https://www.kicad.org/download/windows/ , domyślne opcje instalatora | patrz niżej |
| 2 | **Python 3.11 lub nowszy** | generator `hfpa_gen`, skrypt paczki | https://www.python.org/downloads/ , w instalatorze zaznaczyć **„Add python.exe to PATH"** | `python --version` |
| 3 | **Git for Windows** | historia zmian, możliwość cofnięcia rundy; zalecany też dla Claude Code | https://git-scm.com/downloads/win albo `winget install Git.Git` | `git --version` |
| 4 | **Claude Code** | projektant (projektuje i poprawia) | `irm https://claude.ai/install.ps1 \| iex` albo `winget install Anthropic.ClaudeCode` | `claude --version` |
| 5 | **Antigravity CLI (`agy`)** | recenzent (Gemini) | `irm https://antigravity.google/cli/install.ps1 \| iex` albo `winget install Google.AntigravityCLI` | `agy --version` |

Uwagi:
* **KiCad:** `Get-ChildItem "C:\Program Files\KiCad"` ma pokazać folder wersji (np. `10.0`), a
  `& "C:\Program Files\KiCad\10.0\bin\kicad-cli.exe" version` ma wypisać numer wersji 10.x.
  Skrypt pętli sam szuka `kicad-cli` w `C:\Program Files\KiCad\*\bin`, więc dopisywanie do PATH nie jest konieczne.
* **Python:** jeśli `python` otwiera Microsoft Store albo nie istnieje, należy zainstalować go z python.org
  z zaznaczoną opcją PATH.
* **Git:** jednorazowo ustawić podpis zmian:
  `git config --global user.name "Imie Nazwisko"` oraz `git config --global user.email "adres@example.com"`.
* **Claude Code** wymaga konta Claude z planem Pro, Max (lub Team/Enterprise/Console). Darmowy plan claude.ai
  nie obejmuje Claude Code. Diagnostyka instalacji: `claude doctor`.
* **agy** instaluje się w `C:\Users\<nazwa_użytkownika>\AppData\Local\agy\bin`. Jeśli po instalacji
  `agy --version` nie działa w nowym oknie, należy sprawdzić, czy ten folder jest w PATH.

## 2. Logowanie do Gemini (Antigravity CLI)

Wymagane jest konto Google z płatnym planem **Google AI Pro** (lub Plus). Najmocniejsze modele (Neon, Carbon)
wymagają płatnego Pro; plan Plus daje m.in. Hydrogen.

1. Utworzyć folder roboczy (krok 4) i wejść do niego, np. `cd C:\PCB\HF_PA`.
2. Uruchomić: `agy`
3. Przy pierwszym starcie pojawia się wybór metody logowania. Wybrać **„1. Google OAuth"** (strzałki + Enter),
   nie „Use a Google Cloud project".
4. W przeglądarce wybrać **konto Google z płatnym planem** i zatwierdzić dostęp.
   Jeśli pojawi się kod, skopiować go i wkleić w oknie terminala z agy.
5. Na pytanie o zaufanie folderowi odpowiedzieć **Tak** (tylko dla folderu `HF_PA`).
6. Wybrać model: `/model`, najmocniejszy dostępny model i poziom rozumowania **Extra**
   (zwykle Neon; jeśli go nie ma, Hydrogen z Extra). Wybór jest zapamiętywany. `agy models` pokazuje identyfikatory.
7. Wyjść: `/quit`. Logowanie jest zapamiętane na komputerze, kolejne uruchomienia nie pytają o nic.

Po wylogowaniu albo ponownej prośbie o logowanie należy powtórzyć kroki 2–4.

## 3. Logowanie do Claude Code
1. W folderze projektu uruchomić `claude`.
2. Przy pierwszym starcie wybrać logowanie kontem Claude (przeglądarka), na konto z planem Pro/Max.
3. Na pytanie o zaufanie folderowi odpowiedzieć **Tak**.
4. Claude pyta o zgodę na uruchamianie poleceń (python, kicad-cli, git) i edycję plików; w tym folderze można je
   zatwierdzać. Wyjście: `/exit`.

## 4. Pobranie i przygotowanie projektu

1. Sklonować repozytorium do **`C:\PCB\HF_PA`** (prosta ścieżka, bez polskich znaków):
   `git clone https://github.com/ethernetpl/BareAmp400.git C:\PCB\HF_PA`. Struktura:

```
C:\PCB\HF_PA\
  README.md              ← ten plik
  CLAUDE.md              ← instrukcje dla Claude'a (rola, zasady, decyzje projektowe)
  AGENTS.md              ← instrukcje dla Gemini (tylko czyta)
  .claude\commands\pcb-loop.md   ← komenda /pcb-loop
  hfpa_gen\              ← generator schematu (źródło schematu)
  HF_PA_2xHT20340S\      ← projekt KiCad 10 (plik .kicad_pro)
  tools\                 ← make_review_pack.py, start_reviewer.cmd
  review\                ← BRIEF.md, REVIEWER_PROMPT.md, datasheets\
```

2. **Datasheety.** Noty katalogowe użytych części są w `review\datasheets\`. Przy dodaniu nowej części należy
   dołożyć jej PDF (nazwa = MPN); bez noty recenzja pinów i napięć jest niewiarygodna.
3. **BRIEF.** `review\BRIEF.md` zawiera wymagania projektu; pola `DO UZUPEŁNIENIA` (zakres częstotliwości,
   środowisko, dane płytki i producenta) należy uzupełnić przed odpowiednim etapem.

## 5. Testy przed pierwszą rundą

Testy wykonuje się po kolei; każdy ma jednoznaczny wynik „dobrze / źle".

**Test 1: generator** (z `C:\PCB\HF_PA`):
```powershell
python hfpa_gen\gen.py HF_PA_2xHT20340S
python -I hfpa_gen\filecheck.py HF_PA_2xHT20340S\HF_PA_2xHT20340S.kicad_sch netlist.txt
```
Dobrze: pierwsze polecenie kończy się `ERRORS: 0`, drugie zawiera `identical: True`. Generator odtwarza pliki
projektu bajt w bajt, więc `git status` po tym teście nie pokazuje zmian w plikach projektu.

**Test 2: KiCad otwiera projekt i robi ERC** (ręcznie, ok. 5 minut):
1. Otworzyć `HF_PA_2xHT20340S\HF_PA_2xHT20340S.kicad_pro` w KiCad 10, potem schemat.
2. *Inspect → Electrical Rules Checker → Run ERC*. Oczekiwane: 0 błędów. Błędy po własnych zmianach należy
   zanotować; Claude naprawia je w pierwszej rundzie.
3. Jeśli KiCad nie otwiera pliku albo zgłasza wersję formatu, dokładny komunikat należy przekazać Claude'owi.
4. **Zamknąć edytor schematu i KiCada** (inaczej nadpisze zmiany, które Claude zrobi na dysku).

**Test 3: paczka dla recenzenta:**
```powershell
python tools\make_review_pack.py --stage sch --round 1
```
Dobrze: wypisuje JSON z `"gate"` oraz statusami kroków (`erc`, `netlist`, `bom`, `schematic_pdf`: `ok`) i tworzy
folder `review\pack\` z plikami `erc.json`, `netlist.net`, `schematic.pdf`. `"gate": "fail"` przy błędach ERC jest
normalne. Gdy któryś krok ma `failed`, przyczyna jest w `review\pack\_cli.log`; flagi `kicad-cli` mogą się różnić
między wersjami (`kicad-cli sch erc -h`), a Claude potrafi poprawić wywołanie w skrypcie.

**Test 4: agy widzi folder:** w `C:\PCB\HF_PA` uruchomić `agy`, wpisać „wypisz pliki w folderze review", sprawdzić
odpowiedź i wyjść (`/quit`).

## 6. Uruchomienie pętli: każda runda krok po kroku

1. W PowerShell: `cd C:\PCB\HF_PA`, potem `claude`.
2. Wpisać: **`/pcb-loop sch B`** (etap schemat, tryb B = recenzent uruchamiany ręcznie).
3. Claude regeneruje schemat, sprawdza generator, uruchamia ERC i **naprawia błędy w `hfpa_gen/gen.py`**,
   aż ERC da 0 błędów. W tym czasie schemat nie powinien być otwarty w KiCadzie.
4. Gdy ERC = 0, Claude buduje paczkę `review\pack\` i prosi o recenzję. Wtedy:
   * w **drugim oknie PowerShell**: `cd C:\PCB\HF_PA`, potem `.\tools\start_reviewer.cmd`
     (albo dwuklik na `tools\start_reviewer.cmd`);
   * skrypt kopiuje prompt do schowka i uruchamia `agy`;
   * w agy sprawdzić model (`/model`: najmocniejszy z poziomem Extra), wkleić prompt **Ctrl+V** i zatwierdzić;
   * Gemini czyta pliki z `review\pack\` i datasheety. **Zatwierdzać wyłącznie odczyt plików i zapis jednego pliku**
     `review\findings_roundN.json`. Każdą inną prośbę o zapis lub uruchomienie polecenia należy odrzucić;
   * po utworzeniu `findings_roundN.json` wyjść z agy (`/quit`).
5. W oknie Claude'a wpisać: **`dalej`**.
6. Claude wczytuje uwagi, każdą ocenia (`przyjęta` / `odrzucona` z uzasadnieniem / `do użytkownika`, zapis w
   `review\log.md`), poprawia `gen.py`, regeneruje, robi commit i zaczyna rundę N+1 od kroku 3.
   Uwagi, których Claude nie umie rozstrzygnąć (np. tłumik −4 dB a margines VGS), trafiają do użytkownika jako pytanie.
7. **Koniec pętli:** ERC = 0 błędów i recenzent daje `verdict: pass` bez otwartych blockerów i majorów, albo po
   5 rundach (Claude podsumowuje, co zostało). Na końcu powstaje raport.

Limity Gemini: Antigravity ma osobne limity 5-godzinne i tygodniowe dla modeli Gemini, a recenzja z datasheetami
to duże zapytanie. Po wyczerpaniu limitu można poczekać albo wgrać pliki z `review\pack\` do aplikacji Gemini
(gemini.google.com, model Pro lub Deep Think), wkleić treść `review\NEXT_PROMPT.txt` i zapisać odpowiedź (czysty
JSON) jako `review\findings_roundN.json`.

## 7. Rozwiązywanie problemów

| Objaw | Rozwiązanie |
|---|---|
| `python` nie działa albo otwiera Microsoft Store | Zainstalować Pythona z python.org z opcją „Add python.exe to PATH", otworzyć nowe okno PowerShell |
| `claude` / `agy` / `git` „nie jest rozpoznane" | Zamknąć i otworzyć PowerShell; sprawdzić PATH (agy: `%LOCALAPPDATA%\agy\bin`); dla Claude: `claude doctor` |
| `kicad-cli` nie znaleziony | Skrypt szuka w `C:\Program Files\KiCad\*\bin`; przy innej lokalizacji dodać folder `bin` do PATH |
| `gen.py` pokazuje `ERRORS: N` albo `identical: False` | Nie edytować plików ręcznie; naprawa w `hfpa_gen/gen.py` przez Claude'a |
| ERC pokazuje dużo błędów | Normalne w pierwszej rundzie; Claude naprawia je przed recenzją |
| agy ponownie prosi o logowanie | Powtórzyć sekcję 2, kroki 2–4 (Google OAuth, konto z płatnym planem) |
| W `/model` nie ma Neon albo Carbon | Wybrać najmocniejszy dostępny (Hydrogen z Extra); Neon/Carbon wymagają płatnego Google AI Pro |
| agy prosi o zapis poza `findings_roundN.json` | Odrzucić; po rundzie sprawdzić `git status`, projekt nie powinien się zmienić |
| Plik findings nie jest poprawnym JSON | W agy wpisać: „Output only valid JSON per REVIEWER_PROMPT.md, rewrite findings_roundN.json" |
| Claude proponuje samodzielne uruchomienie `agy` | Nie zgadzać się; recenzent jest uruchamiany wyłącznie ręcznie |
| Problem po rundzie | `git log`, potem `git checkout <commit> -- .` (albo cofnięcie rundy przez Claude'a) |
| Limit Gemini wyczerpany | Akapit „Limity Gemini" w sekcji 6 |

## 8. Zasady i ograniczenia

* **Źródło schematu to `hfpa_gen/gen.py`.** Ręczne zmiany w KiCadzie lub w pliku `.kicad_sch` zostaną nadpisane
  przy następnym uruchomieniu generatora. Schemat zmienia się wyłącznie przez generator.
* **Recenzent uruchamiany ręcznie.** Zasady planów konsumenckich Google nie wspierają automatycznego wywoływania
  `agy` przez inne narzędzia AI, więc Claude go nie uruchamia. To jest celowe.
* **Decyzje projektowe** (brak Zenerów na bramkach, wspólna sieć +50V, schemat zgodny ze szkicem, tłumik −4 dB) są
  zapisane w `CLAUDE.md` i `review\BRIEF.md`; Claude i Gemini nie zmieniają ich bez nowego dowodu.
* **Prywatność.** Do Gemini trafia tylko zawartość `review\pack\` i `review\datasheets\`.
* **To pomoc, nie certyfikat.** ERC, DRC i dwa modele AI nie wyłapią wszystkich błędów. Przed zamówieniem płytek i
  pierwszym włączeniem 50 V wymagany jest niezależny przegląd; to układ 400 W.

## 9. Rozmieszczenie elementów na PCB: Claude rozmieszcza, Gemini recenzuje

Po zamknięciu schematu (ERC = 0, `verdict: pass`) etap rozmieszczenia uruchamia się komendą `/pcb-loop place B`.

**Zakres:** Claude tworzy plik płytki (`HF_PA_2xHT20340S.kicad_pcb`): obrys, wszystkie elementy na pozycjach
wynikających z `review/PLACEMENT_RULES.md`, przypisane sieci i klasy sieci. Renderuje płytkę i ogląda ją,
potem tworzy paczkę (`placement.csv` z pozycjami, rendery, PDF warstw, DRC), a Gemini recenzuje rozmieszczenie
(symetria Q1/Q2, pętle drenów, bank blokady DC, izolacja L7805, dostęp do trymerów itd.). Claude poprawia pozycje
i powtarza, aż recenzent da `pass` albo minie 5 rund.

**Poza zakresem:** prowadzenie ścieżek i poligony (etap `route`). Nieprowadzone połączenia (ratsnest) są na tym
etapie oczekiwane i brama `place` je ignoruje.

**Przed startem** należy uzupełnić w `review/BRIEF.md` sekcję „Dane mechaniczne do rozmieszczenia": wymiary płytki,
rozpraszacz miedziany, radiator, obudowa, otwory montażowe. Bez tych danych Claude pyta, zamiast zgadywać.

**Ważne:**
* Plik PCB jest wynikiem generatora do chwili rozpoczęcia ręcznego routingu. Potem generator jest zamknięty
  (nadpisałby ręczne zmiany).
* Rozmieszczenie 400 W / 50 V / RF zawsze wymaga przeglądu w KiCadzie. Gemini ocenia to, co da się
  zmierzyć z pozycji i renderów, a nie zachowanie układu w pracy.

## 10. Kolejne etapy

* Kolejność etapów: `sch` → `fp` → `place` → `route` → ręczne poprawki → `pcb` (recenzja poprawionej wersji).
  Projekt jest obecnie na etapie `pcb`: komenda `/pcb-loop pcb B` robi DRC, rendery i recenzję Gemini; pliku PCB
  nie zmienia, tylko zwraca listę poprawek do wykonania w KiCadzie.
* Gerbery i zamówienie dopiero po niezależnym przeglądzie. To układ 400 W na 50 V.
* Po utworzeniu PCB każda zmiana schematu przez generator wymaga w KiCadzie *Tools → Update PCB from Schematic*
  i sprawdzenia listy zmian w oknie aktualizacji.
