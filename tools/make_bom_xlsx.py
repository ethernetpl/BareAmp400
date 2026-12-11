"""Arkusz zakupowy BOM (xlsx): kazdy element (C3, R1, ...) z numerem zamowieniowym i linkiem do sklepu.

Dane zakupowe sa w schemacie (pola MPN, Producent, Sklep, Link, Zakup; zrodlo: tabela BUY w hfpa_gen/gen.py).
Uzycie (z folderu glownego, python z openpyxl):
    "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe" sch export netlist --format kicadxml -o net.xml \
        HF_PA_2xHT20340S/HF_PA_2xHT20340S.kicad_sch
    python tools/make_bom_xlsx.py net.xml BOM/HF_PA_2xHT20340S_zakupy.xlsx
"""
import sys
import xml.etree.ElementTree as ET
from collections import OrderedDict

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

T = "https://www.tme.eu/pl/details/"
QTY = {"T2": 2, "T3": 2, "T4": 2}          # rdzenie 2643102002: 2 szt. na element
EXTRA = [  # pozycje bez symbolu na schemacie: nazwa, MPN sklepu, ilosc, sklep, link, status
    ("JST PHR-2 (obudowa wtyku LED)", "PHR-2", 3, "TME", T + "phr-2/zlacza-sygnalowe-raster-2-00mm/jst/",
     "TME: 112606 szt. 2026-12-11; J6–J8"),
    ("JST SPH-002T-P0.5S (styk zaciskany)", "SPH-002T-P0.5S", 6, "TME",
     T + "sph-002t-p0.5s/zlacza-sygnalowe-raster-2-00mm/jst/", "TME: 278924 szt. 2026-12-11; 2 na wtyk"),
    ("Kabel koncentryczny 50 Ω PTFE RG142", "", "", "TME", "https://www.tme.eu/pl/katalog/?queryPhrase=RG142",
     "do wyboru; T4 3 zw. + odcinek do J2, długość dobrać"),
    ("Kabel koncentryczny 25 Ω PTFE RG316-25", "", "", "", "", "NIE ZNALEZIONO (zwykle nie w TME); T2/T3 3 zw. na linię"),
    ("Drut nawojowy / linka 1,5 mm² (dławiki)", "", "", "TME",
     "https://www.tme.eu/pl/katalog/?queryPhrase=drut%20nawojowy%201%2C5mm", "do wyboru; L1/L2 7 zw."),
]
BAD = ("NIE ZNALEZIONO", "WYCOFANY", "BRAK", "UWAGA", "DO DECYZJI")


def main():
    net, out = sys.argv[1:3]
    root = ET.parse(net).getroot()
    comps = []
    for c in root.find("components").findall("comp"):
        fl = c.find("fields")
        f = {x.get("name"): (x.text or "") for x in (fl if fl is not None else [])}
        g = lambda k: "" if f.get(k, "") == "-" else f.get(k, "")
        comps.append(dict(ref=c.get("ref"), val=c.findtext("value") or "", fp=(c.findtext("footprint") or "").split(":")[-1],
                          spec=f.get("Spec", ""), mpn=g("MPN"), maker=g("Producent"), shop=g("Sklep"), link=g("Link"),
                          note=f.get("Zakup", "")))

    def natkey(d):
        r = d["ref"]
        return ("".join(ch for ch in r if ch.isalpha()), int("".join(ch for ch in r if ch.isdigit()) or 0))
    comps.sort(key=natkey)

    font = Font(name="Arial", size=10)
    bold = Font(name="Arial", size=10, bold=True, color="FFFFFF")
    link_font = Font(name="Arial", size=10, color="0563C1", underline="single")
    blue = Font(name="Arial", size=10, color="0000FF")
    head_fill = PatternFill("solid", fgColor="305496")
    warn_fill = PatternFill("solid", fgColor="FFF2CC")
    bad_fill = PatternFill("solid", fgColor="F8CBAD")
    thin = Side(style="thin", color="BFBFBF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    wrap = Alignment(wrap_text=True, vertical="top")

    def status_fill(c, text):
        if any(b in text for b in BAD):
            c.fill = bad_fill
        elif "na stanie" not in text and " szt." not in text:
            c.fill = warn_fill

    def style(ws, ncol, last, link_col, blue_cols=(), blue_from=None):
        for row in ws.iter_rows(min_row=1, max_row=last, max_col=ncol):
            for c in row:
                c.border, c.alignment = border, wrap
                if c.row == 1:
                    c.font, c.fill = bold, head_fill
                elif c.column == link_col and c.hyperlink:
                    c.font = link_font
                elif c.column in blue_cols or (blue_from and c.column == blue_from[0] and c.row >= blue_from[1]):
                    c.font = blue
                else:
                    c.font = font

    wb = Workbook()
    ws = wb.active
    ws.title = "Elementy"
    ws.append(["Oznaczenie", "Wartość", "Obudowa (footprint)", "Specyfikacja (schemat)", "MPN (nr zamówieniowy sklepu)",
               "Producent / część", "Sklep", "Ilość na element", "Link", "Stan / uwagi zakupu"])
    for d in comps:
        qty = QTY.get(d["ref"], 1)
        ws.append([d["ref"], d["val"], d["fp"], d["spec"], d["mpn"], d["maker"], d["shop"], qty,
                   "otwórz" if d["link"] else "", d["note"]])
        r = ws.max_row
        if d["link"]:
            ws.cell(r, 9).hyperlink = d["link"]
        status_fill(ws.cell(r, 10), d["note"])
    last = ws.max_row
    for i, w in enumerate([11, 14, 30, 44, 24, 40, 11, 9, 9, 50], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    style(ws, 10, last, 9)
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = f"A1:J{last}"

    # --- Zamowienie: pozycja = MPN sklepu (albo opis, gdy brak), ilosc formula SUMIF z arkusza Elementy
    wz = wb.create_sheet("Zamówienie")
    wz.append(["MPN (nr zamówieniowy sklepu)", "Producent / część", "Elementy", "Ilość z płytki", "Zapas (wpisz)",
               "Do zamówienia", "Sklep", "Link", "Stan / uwagi zakupu"])
    items = OrderedDict()
    for d in comps:
        key = d["mpn"] or d["maker"]
        it = items.setdefault(key, dict(d, refs=[]))
        it["refs"].append(d["ref"])
    for key, it in items.items():
        r = wz.max_row + 1
        col = "E" if it["mpn"] else "F"   # SUMIF po MPN albo po opisie producenta
        crit = f"A{r}" if it["mpn"] else f"B{r}"
        wz.append([it["mpn"], it["maker"], ", ".join(it["refs"]),
                   f"=SUMIF(Elementy!${col}$2:${col}${last},{crit},Elementy!$H$2:$H${last})", 0, f"=D{r}+E{r}",
                   it["shop"], "otwórz" if it["link"] else "", it["note"]])
        if it["link"]:
            wz.cell(r, 8).hyperlink = it["link"]
        status_fill(wz.cell(r, 9), it["note"])
    first_extra = wz.max_row + 1
    for name, mpn, qty, shop, link, note in EXTRA:
        r = wz.max_row + 1
        wz.append([mpn, name, "(poza schematem)", qty, 0, f'=IF(D{r}="","",D{r}+E{r})', shop,
                   "otwórz" if link else "", note])
        if link:
            wz.cell(r, 8).hyperlink = link
        status_fill(wz.cell(r, 9), note)
    zl = wz.max_row
    for i, w in enumerate([24, 44, 30, 12, 11, 13, 11, 9, 50], 1):
        wz.column_dimensions[get_column_letter(i)].width = w
    style(wz, 9, zl, 8, blue_cols=(5,), blue_from=(4, first_extra))
    wz.freeze_panes = "A2"

    wl = wb.create_sheet("Legenda")
    for line in [
        "HF_PA_2xHT20340S rev T2 – arkusz zakupowy (tools/make_bom_xlsx.py z pól schematu; źródło: tabela BUY w hfpa_gen/gen.py).",
        "MPN = numer zamówieniowy sklepu (symbol TME; gdy części nie ma na stanie w TME – numer producenta w Mouser). Producent / część = "
        "producent i jego numer części z parametrami.",
        "Linki: TME – strona produktu; Mouser – wyszukiwanie po numerze (otwiera stronę produktu). Stany sprawdzone w "
        "przeglądarce 2026-12-10 / 2026-12-11 (liczba sztuk w kolumnie stanu; stan się zmienia, sprawdź przed zamówieniem).",
        "Kolory w kolumnie stanu: bez tła = na stanie; żółte = stan nie sprawdzony albo pozycja do wyboru; "
        "czerwone = brak na stanie, nie znaleziono, część wycofana albo uwaga do decyzji.",
        "Zamówienie: ilości liczone formułą z arkusza Elementy; w kolumnie „Zapas (wpisz)” (niebieskie) dopisz zapas. "
        "Pozycje poza schematem (wtyki JST, kable, drut) mają ilości wpisane ręcznie.",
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
