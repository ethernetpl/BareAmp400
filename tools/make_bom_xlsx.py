"""Arkusz zakupowy BOM (xlsx): kazdy element (C3, R1, ...) z linkiem do sklepu.

Uzycie (z folderu glownego, zwykly python z openpyxl):
    "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe" sch export netlist --format kicadxml -o net.xml \
        HF_PA_2xHT20340S/HF_PA_2xHT20340S.kicad_sch
    python tools/make_bom_xlsx.py net.xml BOM/HF_PA_2xHT20340S_zakupy.xlsx

Linki "produkt" = adresy stron produktow widziane w wynikach wyszukiwania TME (2026-12-10).
Linki "wyszukiwanie" = zapytanie w katalogu sklepu; czesc trzeba wybrac samemu wg kolumny Specyfikacja.
"""
import sys
import urllib.parse
import xml.etree.ElementTree as ET
from collections import OrderedDict

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

CHECKED = "2026-12-10"
TME = {  # MPN -> strona produktu TME (widziana w wynikach wyszukiwania TME)
    "SJ-3523-SMT-TR": "https://www.tme.eu/pl/details/sj3523smttr/zlacza-jack/same-sky-r/sj-3523-smt-tr/",
    "XT60PT-M": "https://www.tme.eu/pl/details/xt60pt-m/zlacza-dc/amass/",
    "S2B-PH-SM4-TB(LF)(SN)": "https://www.tme.eu/pl/details/s2b-ph-sm4-tb/zlacza-sygnalowe-raster-2-00mm/jst/s2b-ph-sm4-tb-lf-sn/",
    "PHR-2": "https://www.tme.eu/pl/details/phr-2/zlacza-sygnalowe-raster-2-00mm/jst/",
    "SPH-002T-P0.5S": "https://www.tme.eu/pl/details/sph-002t-p0.5s/zlacza-sygnalowe-raster-2-00mm/jst/",
    "EEVFK1K471M": "https://www.tme.eu/pl/details/eevfk1k471m/kondensatory-elektrolityczne-smd/panasonic/",
    "1N4148W": "https://www.tme.eu/pl/details/1n4148w-dio/diody-uniwersalne-smd/diotec-semiconductor/1n4148w/",
    "L7805CD2T-TR": "https://www.tme.eu/pl/details/l7805cd2t/stabilizatory-napiecia-nieregulowane/stmicroelectronics/l7805cd2t-tr/",
    "3269W-1-102GLF": "https://www.tme.eu/pl/details/3269w1102glf-bou-0/potencjometry-smd-wieloobrotowe/bourns/3269w-1-102glf/",
    "C3225C0G2J103J125AA": "https://www.tme.eu/pl/details/c3225c0g2j103jaa/kondensatory-mlcc-smd/tdk/c3225c0g2j103j125aa/",
    "2643102002": "https://www.tme.eu/pl/details/2643102002/ferryty-walcowe/fair-rite/",
    "2843000302": "https://www.tme.eu/pl/details/2843000302/ferryty-na-przewod/fair-rite/",
    "T106-26": "https://www.tme.eu/pl/details/t106-26/ferryty-pierscieniowe/micrometals/",
}


def tme_search(q):
    return "https://www.tme.eu/pl/katalog/?queryPhrase=" + urllib.parse.quote(q)


def mouser_search(q):
    return "https://www.mouser.pl/c/?q=" + urllib.parse.quote(q)


# ref -> (pozycja zakupu = MPN albo opis, ilosc na element, sklep, link, status, uwaga)
def item_for(ref, val, fp, spec):
    P, S = "produkt TME (sprawdzony " + CHECKED + ")", "wyszukiwanie TME – wybierz część wg specyfikacji"
    pre = "".join(ch for ch in ref if ch.isalpha())
    n = int("".join(ch for ch in ref if ch.isdigit()))
    parts = fp.split(":")[-1].split("_")
    size = parts[1] if len(parts) > 1 else parts[0]
    if ref in ("Q1", "Q2"):
        return ("HOLTO HT20340S", 1, "HOLTO / Andesource", "https://www.andesource.com/",
                "dystrybutor z karty katalogowej – brak w TME", "")
    if ref == "Q3":
        return ("Infineon IRF9520NSPBF", 1, "Mouser", mouser_search("IRF9520NSPBF"),
                "wyszukiwanie Mouser – brak w TME, nie sprawdzone", "")
    if ref in ("R1", "R3"):
        return ("Bourns PWR220T-20-2200F", 1, "Mouser", mouser_search("PWR220T-20-2200F"),
                "wyszukiwanie Mouser – brak w TME, nie sprawdzone", "")
    if ref == "R2":
        return ("Bourns PWR220T-20-24R0F", 1, "Mouser", mouser_search("PWR220T-20-24R0F"),
                "wyszukiwanie Mouser – brak w TME, nie sprawdzone", "")
    if ref == "U1":
        return ("ST L7805CD2T-TR", 1, "TME", TME["L7805CD2T-TR"], P, "")
    if pre == "D":
        return ("Diotec 1N4148W", 1, "TME", TME["1N4148W"], P, "obudowa SOD-123F – sprawdź na stronie produktu")
    if pre == "RV":
        return ("Bourns 3269W-1-102GLF", 1, "TME", TME["3269W-1-102GLF"], P, "")
    if ref in ("J3", "J4"):
        return ("AMASS XT60PT-M", 1, "TME", TME["XT60PT-M"], P, "")
    if ref == "J5":
        return ("Same Sky SJ-3523-SMT-TR", 1, "TME", TME["SJ-3523-SMT-TR"], P, "")
    if ref in ("J6", "J7", "J8"):
        return ("JST S2B-PH-SM4-TB(LF)(SN)", 1, "TME", TME["S2B-PH-SM4-TB(LF)(SN)"], P,
                "do kabla: PHR-2 + 2× SPH-002T-P0.5S (arkusz Zamówienie)")
    if ref == "J1":
        return ("Gniazdo UHF SO-239 na panel", 1, "TME", tme_search("SO-239"), S,
                "na płytce tylko pola pod kabel PTFE; gniazdo wejścia w obudowie")
    if ref == "J2":
        return ("Gniazdo UHF SO-239 na panel", 1, "TME", tme_search("SO-239"), S,
                "poza płytką; kabel balunu T4 lutowany wprost do gniazda")
    if ref in ("T2", "T3"):
        return ("Fair-Rite 2643102002", 2, "TME", TME["2643102002"], P, "para tulei na linię + kabel RG316-25 (Zamówienie)")
    if ref == "T4":
        return ("Fair-Rite 2643102002", 2, "TME", TME["2643102002"], P, "2 rdzenie + kabel RG142 (Zamówienie)")
    if ref == "T1":
        return ("Fair-Rite 2843000302", 1, "TME", TME["2843000302"], P, "rdzeń dwuotworowy; uzwojenia drutem w PTFE")
    if ref in ("L1", "L2"):
        return ("Micrometals T106-26", 1, "TME", TME["T106-26"], P,
                "T106-26 (nie 26A/26B); 7 zw. drutu 1,5 mm² (Zamówienie)")
    if pre == "C" and 17 <= n <= 40:
        return ("TDK C3225C0G2J103J125AA", 1, "TME", TME["C3225C0G2J103J125AA"], P,
                "w projekcie „np. TDK C3225C0G2J103J”; w TME wariant J125AA")
    if ref == "C48":
        return ("Panasonic EEVFK1K471M", 1, "TME", TME["EEVFK1K471M"], P, "")
    if ref in ("C49", "C50"):
        return ("390 pF C0G 1210 ≥ 500 V", 1, "TME", tme_search("390pF 1210 C0G"), S,
                "napięcie ≥ 500 V – wymaganie projektu")
    # pozostale pasywne: wyszukiwanie po wartosci i obudowie
    sp = (spec or "").split(";")[0].split(",")[0]
    if pre == "C":
        diel = "C0G" if "C0G" in sp else ("X7R" if "X7R" in sp else "")
        volt = next((t for t in sp.replace("V", " V").split() if t.isdigit()), "")
        key = f"{val}F {size} {diel} {volt} V".replace("  ", " ")
        return (key, 1, "TME", tme_search(f"{val}F {size} {diel}".strip()), S, "")
    if pre == "R":
        v = {"60": "60.4"}.get(val, val)
        key = f"{v} Ω {size}"
        return (key, 1, "TME", tme_search(f"{v}Ω {size}"), S, "E96: 60,4 Ω" if val == "60" else "")
    return (val, 1, "", "", "do uzupełnienia", "")


EXTRA = [  # pozycje bez symbolu na schemacie
    ("JST PHR-2 (obudowa wtyku LED)", 3, "TME", TME["PHR-2"], "produkt TME (sprawdzony " + CHECKED + ")", "J6–J8"),
    ("JST SPH-002T-P0.5S (styk zaciskany)", 6, "TME", TME["SPH-002T-P0.5S"], "produkt TME (sprawdzony " + CHECKED + ")",
     "J6–J8, 2 na wtyk"),
    ("Kabel koncentryczny 50 Ω PTFE RG142", "", "TME", tme_search("RG142"), "wyszukiwanie TME – wybierz część",
     "T4 balun 3 zw. + odcinek do J2; długość dobrać po nawinięciu"),
    ("Kabel koncentryczny 25 Ω PTFE RG316-25", "", "", "", "do znalezienia (zwykle nie w TME)", "T2/T3, 3 zw. na linię"),
    ("Drut nawojowy / linka 1,5 mm² (dławiki)", "", "TME", tme_search("drut nawojowy 1,5mm"),
     "wyszukiwanie TME – wybierz część", "L1/L2, 7 zw."),
]


def main():
    net, out = sys.argv[1:3]
    root = ET.parse(net).getroot()
    comps = []
    for c in root.find("components").findall("comp"):
        f = {x.get("name"): (x.text or "") for x in (c.find("fields") if c.find("fields") is not None else [])}
        comps.append((c.get("ref"), c.findtext("value") or "", c.findtext("footprint") or "", f.get("Spec", ""),
                      f.get("MPN", "")))

    def sortkey(r):
        a = "".join(ch for ch in r if ch.isalpha()); d = "".join(ch for ch in r if ch.isdigit())
        return (a, int(d or 0))
    comps.sort(key=lambda x: sortkey(x[0]))

    font = Font(name="Arial", size=10)
    bold = Font(name="Arial", size=10, bold=True, color="FFFFFF")
    link_font = Font(name="Arial", size=10, color="0563C1", underline="single")
    blue = Font(name="Arial", size=10, color="0000FF")
    head_fill = PatternFill("solid", fgColor="305496")
    warn_fill = PatternFill("solid", fgColor="FFF2CC")
    thin = Side(style="thin", color="BFBFBF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    wrap = Alignment(wrap_text=True, vertical="top")

    wb = Workbook()
    ws = wb.active
    ws.title = "Elementy"
    hdr = ["Oznaczenie", "Wartość", "Obudowa (footprint)", "Specyfikacja (schemat)", "MPN w schemacie",
           "Pozycja zakupu", "Ilość na element", "Sklep", "Link", "Status linku", "Uwagi"]
    ws.append(hdr)
    for ref, val, fp, spec, mpn in comps:
        key, qty, shop, url, status, note = item_for(ref, val, fp, spec)
        ws.append([ref, val, fp.split(":")[-1], spec, mpn, key, qty, shop, "otwórz" if url else "", status, note])
        r = ws.max_row
        if url:
            ws.cell(r, 9).hyperlink = url
            ws.cell(r, 9).font = link_font
        if not status.startswith("produkt"):
            ws.cell(r, 10).fill = warn_fill
    last = ws.max_row
    widths = [11, 16, 30, 48, 30, 32, 10, 12, 9, 34, 42]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=1, max_row=last):
        for c in row:
            c.border = border
            c.alignment = wrap
            if c.row == 1:
                c.font, c.fill = bold, head_fill
            elif c.font != link_font:
                c.font = font
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = f"A1:K{last}"

    # --- Zamowienie: pozycje unikalne, ilosci formula z arkusza Elementy
    wz = wb.create_sheet("Zamówienie")
    wz.append(["Pozycja zakupu", "Elementy", "Ilość z płytki", "Zapas (wpisz)", "Do zamówienia", "Sklep", "Link",
               "Status linku", "Uwagi"])
    items = OrderedDict()
    for row in ws.iter_rows(min_row=2, max_row=last, values_only=True):
        ref, key, qty, shop, status, note = row[0], row[5], row[6], row[7], row[9], row[10]
        if not qty:
            continue
        it = items.setdefault(key, {"refs": [], "shop": shop, "status": status, "note": note})
        it["refs"].append(ref)
    urls = {ws.cell(r, 6).value: ws.cell(r, 9).hyperlink.target for r in range(2, last + 1) if ws.cell(r, 9).hyperlink}
    for key, it in items.items():
        r = wz.max_row + 1
        wz.append([key, ", ".join(it["refs"]),
                   f"=SUMIF(Elementy!$F$2:$F${last},A{r},Elementy!$G$2:$G${last})", 0, f"=C{r}+D{r}",
                   it["shop"], "otwórz" if key in urls else "", it["status"], ""])
        if key in urls:
            wz.cell(r, 7).hyperlink = urls[key]
    first_extra = wz.max_row + 1
    for name, qty, shop, url, status, note in EXTRA:
        r = wz.max_row + 1
        wz.append([name, "(poza schematem)", qty, 0, f'=IF(C{r}="","",C{r}+D{r})', shop, "otwórz" if url else "",
                   status, note])
        if url:
            wz.cell(r, 7).hyperlink = url
    zl = wz.max_row
    for i, w in enumerate([36, 34, 13, 12, 14, 18, 9, 34, 44], 1):
        wz.column_dimensions[get_column_letter(i)].width = w
    for row in wz.iter_rows(min_row=1, max_row=zl):
        for c in row:
            c.border, c.alignment = border, wrap
            if c.row == 1:
                c.font, c.fill = bold, head_fill
            elif c.column == 7 and c.hyperlink:
                c.font = link_font
            elif c.column == 4 or (c.column == 3 and c.row >= first_extra):
                c.font = blue
            else:
                c.font = font
            if c.row > 1 and c.column == 8 and not str(c.value).startswith("produkt"):
                c.fill = warn_fill
    wz.freeze_panes = "A2"

    # --- Legenda
    wl = wb.create_sheet("Legenda")
    for line in [
        "HF_PA_2xHT20340S rev T – arkusz zakupowy (z netlisty schematu, tools/make_bom_xlsx.py).",
        "Elementy: jeden wiersz na oznaczenie (C3, R1 …); kolumna Link otwiera sklep.",
        f"Status „produkt TME (sprawdzony {CHECKED})”: adres strony produktu widziany w wynikach wyszukiwania TME; "
        "stan magazynowy i cena NIE sprawdzone.",
        "Status „wyszukiwanie …” (żółte tło): link otwiera wyniki wyszukiwania; wybierz część zgodną z kolumną "
        "Specyfikacja (wartość, obudowa, dielektryk, napięcie, moc).",
        "Zamówienie: ilości liczone formułą z arkusza Elementy; w kolumnie „Zapas (wpisz)” (niebieskie) dopisz zapas.",
        "Pozycje poza schematem (wtyki JST, kable, drut) mają ilości wpisane ręcznie (niebieskie); kable: długość dobrać.",
        "J1/J2: na płytce tylko pola pod kabel (J1) albo nic (J2); gniazda UHF SO-239 wejścia i wyjścia są w obudowie.",
        "Przed zamówieniem płytek i części zrób własny przegląd; to układ 600 W na 50 V.",
    ]:
        wl.append([line])
    wl.column_dimensions["A"].width = 140
    for row in wl.iter_rows():
        for c in row:
            c.font, c.alignment = font, Alignment(wrap_text=True)
    wb.save(out)
    print("zapisano", out, "elementow:", last - 1, "pozycji zamowienia:", zl - 1)


if __name__ == "__main__":
    main()
