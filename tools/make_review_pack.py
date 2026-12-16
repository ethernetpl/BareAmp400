#!/usr/bin/env python3
"""Buduje paczke review/pack/ przez kicad-cli (KiCad 10) i liczy bramke ERC/DRC.

Uzycie (z katalogu projektu, obok pliku .kicad_pro):
    python tools/make_review_pack.py --stage sch --round 1
    python tools/make_review_pack.py --stage place --round 1   # rozmieszczenie (bez routingu)
    python tools/make_review_pack.py --stage route --round 1   # routing Claude
    python tools/make_review_pack.py --stage pcb --round 1     # recenzja plytki po Twoich poprawkach

Kazdy krok kicad-cli jest "best effort": porazka jednego eksportu nie przerywa reszty,
status trafia do manifest.json. Jesli krok sie nie udaje, sprawdz: kicad-cli <polecenie> -h
i popraw wywolanie w tej liscie (flagi bywaja zmieniane miedzy wersjami).
"""
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

MAX_DATASHEET_MB = 12.0  # sumarycznie, by zmiescic sie w limicie zapytania
# karty elementow, ktorych juz nie ma w projekcie (zostaja w review/datasheets/ jako historia)
UNUSED_DATASHEETS = {"Wurth_7466005R.pdf", "IRF9520NPBF.PDF", "3296.pdf", "rdzen-ferrytowy-mat43-2643251002.pdf"}


def find_kicad_cli() -> str:
    exe = shutil.which("kicad-cli")
    if exe:
        return exe
    patterns = [
        r"C:\Program Files\KiCad\*\bin\kicad-cli.exe",
        r"C:\Program Files (x86)\KiCad\*\bin\kicad-cli.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\KiCad\*\bin\kicad-cli.exe"),
    ]
    found = []
    for p in patterns:
        found += glob.glob(p)
    if not found:
        sys.exit("Nie znaleziono kicad-cli. Dodaj katalog bin KiCada do PATH.")
    return sorted(found)[-1]


def count_severity(node, acc, ignore=()):
    """Rekurencyjnie liczy obiekty z polem 'severity' (format JSON z ERC/DRC).
    Klucze z listy ignore sa pomijane (np. unconnected_items na etapie rozmieszczenia)."""
    if isinstance(node, dict):
        sev = node.get("severity")
        if isinstance(sev, str):
            acc[sev] = acc.get(sev, 0) + 1
        for k, v in node.items():
            if k in ignore:
                continue
            count_severity(v, acc, ignore)
    elif isinstance(node, list):
        for v in node:
            count_severity(v, acc, ignore)


def read_counts(path: Path, ignore=()):
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        return {"parse_error": str(e)}
    acc = {}
    count_severity(data, acc, ignore)
    if ignore and isinstance(data, dict):
        for k in ignore:
            if isinstance(data.get(k), list):
                acc[f"ignored_{k}"] = len(data[k])
    return acc


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["sch", "fp", "place", "route", "pcb"], default="sch")
    ap.add_argument("--round", type=int, default=1)
    ap.add_argument("--project-dir", default=None,
                    help="folder z plikiem .kicad_pro (domyslnie: wykrywany automatycznie)")
    args = ap.parse_args()

    work = Path(__file__).resolve().parent.parent  # folder glowny: tools/, review/, hfpa_gen/
    if args.project_dir:
        root = Path(args.project_dir).resolve()
    elif list(work.glob("*.kicad_pro")):
        root = work
    else:
        cands = sorted(d for d in work.iterdir() if d.is_dir() and list(d.glob("*.kicad_pro")))
        if not cands:
            sys.exit(f"Nie znaleziono pliku .kicad_pro w {work} ani w jego podfolderach")
        root = cands[0]
    pro = sorted(root.glob("*.kicad_pro"))
    if not pro:
        sys.exit(f"Brak pliku .kicad_pro w {root}")
    stem = pro[0].stem
    sch = root / f"{stem}.kicad_sch"
    pcb = root / f"{stem}.kicad_pcb"
    if not sch.exists():
        sys.exit(f"Brak schematu {sch}")

    cli = find_kicad_cli()
    pack = work / "review" / "pack"
    if pack.exists():
        shutil.rmtree(pack)
    pack.mkdir(parents=True)
    log = pack / "_cli.log"
    manifest = {"round": args.round, "stage": args.stage, "kicad_cli": cli, "steps": {}}

    def run(name, cmd, output: Path, ok_codes=(0,)):
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=600)
            with log.open("a", encoding="utf-8") as f:
                f.write(f"\n$ {' '.join(cmd)}\nexit={p.returncode}\n{p.stdout}\n{p.stderr}\n")
            # ERC/DRC zwracaja kod != 0 przy naruszeniach tylko z --exit-code-violations;
            # tu nie uzywamy tej flagi, wiec liczy sie obecnosc pliku wyjsciowego.
            ok = output.exists() and output.stat().st_size > 0 and p.returncode in ok_codes
            manifest["steps"][name] = "ok" if ok else f"failed (exit {p.returncode})"
        except Exception as e:  # noqa: BLE001
            manifest["steps"][name] = f"failed ({e})"

    # --- schemat ---
    run("erc", [cli, "sch", "erc", "--format", "json", "--severity-all",
                "--output", str(pack / "erc.json"), str(sch)], pack / "erc.json")
    run("netlist", [cli, "sch", "export", "netlist", "--output", str(pack / "netlist.net"),
                    str(sch)], pack / "netlist.net")
    run("bom", [cli, "sch", "export", "bom", "--output", str(pack / "bom.csv"),
                str(sch)], pack / "bom.csv")
    run("schematic_pdf", [cli, "sch", "export", "pdf", "--output", str(pack / "schematic.pdf"),
                          str(sch)], pack / "schematic.pdf")

    # --- plytka ---
    if args.stage in ("place", "route", "pcb"):
        if not pcb.exists():
            sys.exit(f"Etap {args.stage}, ale brak {pcb}")
        run("drc", [cli, "pcb", "drc", "--format", "json", "--severity-all",
                    "--schematic-parity", "--all-track-errors",
                    "--output", str(pack / "drc.json"), str(pcb)], pack / "drc.json")
        for side in ("top", "bottom"):
            run(f"render_{side}", [cli, "pcb", "render", "--side", side, "--width", "2700",
                                   "--height", "1800", "--output", str(pack / f"board_{side}.png"),
                                   str(pcb)], pack / f"board_{side}.png")
        run("placement_csv", [cli, "pcb", "export", "pos", "--format", "csv", "--units", "mm",
                              "--output", str(pack / "placement.csv"), str(pcb)],
            pack / "placement.csv")
        run("pcb_pdf", [cli, "pcb", "export", "pdf", "--layers",
                        "F.Cu,B.Cu,F.SilkS,B.SilkS,Edge.Cuts",
                        "--output", str(pack / "board_layers.pdf"), str(pcb)],
            pack / "board_layers.pdf")

    # --- brief, log, notatki projektu, BOM ze specyfikacja, footprinty projektu ---
    names = ["BRIEF.md", "log.md"]
    if args.stage in ("place", "route", "pcb"):
        names.append("PLACEMENT_RULES.md")
    if args.stage in ("route", "pcb"):
        names += ["ROUTING_RULES.md", "HANDOFF.md"]
    for name in names:
        src = work / "review" / name
        if src.exists():
            shutil.copy2(src, pack / name)
    # szkic odreczny = schemat glowny (decyzja uzytkownika 2026-12-08: zawsze decyduje)
    sketch = work / "main_scheme" / "SO6OO_main_scheme.jpg"
    if sketch.exists():
        shutil.copy2(sketch, pack / "SO6OO_main_scheme.jpg")
    else:
        print("UWAGA: brak main_scheme/SO6OO_main_scheme.jpg - recenzent nie dostanie szkicu glownego")
    notes = root / "README.md"
    if notes.exists():
        shutil.copy2(notes, pack / "project_notes.md")
    for bom_extra in sorted(root.glob("*_BOM.csv")):
        shutil.copy2(bom_extra, pack / "bom_with_specs.csv")
        break
    if args.stage in ("fp", "place", "route", "pcb"):
        used_fp = None  # na plytce: tylko footprinty projektu, ktore naprawde sa na PCB
        if pcb.exists() and args.stage in ("place", "route", "pcb"):
            import re
            used_fp = set(re.findall(r'\(footprint "[^":]+:([^"]+)"', pcb.read_text(encoding="utf-8")))
        for mod in sorted(root.glob("*.pretty/*.kicad_mod")):
            if used_fp is not None and mod.stem not in used_fp:
                continue
            shutil.copy2(mod, pack / f"footprint_{mod.name}")
    if args.stage in ("route", "pcb"):
        # najnowszy przeglad skryptem tools/pcb_check.py, reguly DRU, plik plytki, rysunek plyty Cu
        checks = sorted((work / "review").glob("pcb_check_*.md"), key=lambda f: f.stat().st_mtime)
        if checks:
            shutil.copy2(checks[-1], pack / "pcb_check.md")
            manifest["pcb_check_source"] = checks[-1].name
        for extra in (root / f"{stem}.kicad_dru", pcb):
            if extra.exists():
                shutil.copy2(extra, pack / extra.name)
        plates = sorted((work / "review").glob("plyta_cu_*.pdf"), key=lambda f: f.stat().st_mtime)
        if plates:
            shutil.copy2(plates[-1], pack / plates[-1].name)
    ds_dir = work / "review" / "datasheets"
    used = 0.0
    skipped = []
    if ds_dir.exists():
        for f in sorted(ds_dir.glob("*.pdf")):
            if f.name in UNUSED_DATASHEETS:
                continue
            mb = f.stat().st_size / 1e6
            if used + mb > MAX_DATASHEET_MB:
                skipped.append(f.name)
                continue
            shutil.copy2(f, pack / f"datasheet_{f.name}")
            used += mb
    manifest["datasheets_skipped_over_size_limit"] = skipped

    # --- bramka ---
    gate = {"stage": args.stage, "round": args.round}
    erc = read_counts(pack / "erc.json")
    gate["erc"] = erc
    errors = (erc or {}).get("error", 0)
    if erc is None or "parse_error" in (erc or {}):
        errors = 1
        gate["note_erc"] = "brak lub nieczytelny erc.json: traktuje jako blad"
    if args.stage in ("place", "route", "pcb"):
        # Na etapie rozmieszczenia nieprowadzone polaczenia (unconnected_items) sa oczekiwane.
        ignore = ("unconnected_items",) if args.stage == "place" else ()
        drc = read_counts(pack / "drc.json", ignore)
        gate["drc"] = drc
        d_err = (drc or {}).get("error", 0)
        if drc is None or "parse_error" in (drc or {}):
            d_err = 1
            gate["note_drc"] = "brak lub nieczytelny drc.json: traktuje jako blad"
        errors += d_err
    gate["blocking_errors"] = errors
    gate["gate"] = "pass" if errors == 0 else "fail"
    (pack / "gate.json").write_text(json.dumps(gate, indent=2, ensure_ascii=False), encoding="utf-8")
    (pack / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False),
                                        encoding="utf-8")

    # Gotowy prompt dla recenzenta (ASCII, zeby schowek Windows nie psul znakow)
    prompt = (
        f"You are the PCB reviewer. Read review/REVIEWER_PROMPT.md and follow it exactly. "
        f"Stage: {args.stage}. Round: {args.round}. Input: only files in review/pack/ "
        f"(and review/datasheets/). Do NOT edit any project file. Write the result as pure JSON "
        f"to review/findings_round{args.round}.json and nothing else. "
        f"Use maximum reasoning effort; check every pin against the datasheets."
    )
    (work / "review" / "NEXT_PROMPT.txt").write_text(prompt, encoding="ascii")

    print(json.dumps({"gate": gate["gate"], "blocking_errors": errors,
                      "steps": manifest["steps"]}, indent=2, ensure_ascii=False))
    return 0 if gate["gate"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
