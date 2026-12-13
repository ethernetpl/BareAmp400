"""Arkusz zakupowy BOM (xlsx): jeden wiersz na czesc (elementy o tym samym MPN zlaczone), ilosc do zamowienia i cena.

Dane zakupowe sa w schemacie (pola MPN, Producent, Sklep, Link, Zakup; zrodlo: tabela BUY w hfpa_gen/gen.py).
Ceny, progi ilosciowe i uwagi o zamiennikach/wysylce: tools/bom_ceny.py.
Uzycie (z folderu glownego, python z openpyxl):
    "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe" sch export netlist --format kicadxml -o net.xml \
        HF_PA_2xHT20340S/HF_PA_2xHT20340S.kicad_sch
    python tools/make_bom_xlsx.py net.xml BOM/HF_PA_2xHT20340S_zakupy.xlsx
"""
import math
import os
import sys
import xml.etree.ElementTree as ET
from collections import OrderedDict

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bom_ceny import CENY, SPRAWDZONO, WYSYLKA  # noqa: E402

PLYTKI = 1                                  # liczba kompletow (decyzja uzytkownika 2026-12-13)
T = "https://www.tme.eu/pl/details/"
QTY = {"T2": 2, "T3": 2, "T4": 2}          # rdzenie 2643102002: 2 szt. na element
EXTRA = [  # pozycje bez symbolu na schemacie: nazwa, MPN sklepu, ilosc na plytke, sklep, link, status
    ("JST PHR-2 (obudowa wtyku LED)", "PHR-2", 3, "TME", T + "phr-2/zlacza-sygnalowe-raster-2-00mm/jst/",
     "TME: 112641 szt. 2026-12-13; J6–J8"),
    ("JST SPH-002T-P0.5S (styk zaciskany)", "SPH-002T-P0.5S", 6, "TME",
     T + "sph-002t-p0.5s/zlacza-sygnalowe-raster-2-00mm/jst/", "TME: 278904 szt. 2026-12-13; 2 na wtyk"),
    ("Telegärtner 100012815 (kabel koncentryczny 50 Ω PTFE RG142, cena za 1 m)", "L01000B0007", 1, "TME",
     T + "l01000b0007/przewody-koncentryczne/telegartner/100012815/",
     "TME: 54 m 2026-12-13; T4 3 zw. + odcinek do J2: ok. 0,5 m, kupujesz 1 m (długość dobrać)"),
    ("Kabel koncentryczny 25 Ω PTFE RG316-25", "", "", "", "",
     "NIE ZNALEZIONO (TME, Mouser, DigiKey); T2/T3 3 zw. na linię. DO DECYZJI: propozycja recenzenta 2× RG316 50 Ω "
     "równolegle (TME TAS-RG316U 30,86 zł/m) zmienia budowę linii TLT 600 W, nie przyjmuję bez Twojej decyzji"),
    ("BQ Cable FLRY-B1.50-BK/1 (linka 1,5 mm² PVC, cena za 1 m)", "FLRY-B1.50-BK/1", 1, "TME",
     T + "flry-b1.50-bk_1/przewody-do-instalacji-samochodowej/bq-cable/",
     "TME: 2430 m 2026-12-13; L1/L2 7 zw. (ok. 0,3 m na dławik), kupujesz 1 m"),
]
BAD = ("NIE ZNALEZIONO", "WYCOFANY", "BRAK", "UWAGA", "DO DECYZJI")


def plan(need, c):
    """(ilosc, cena jedn.) o najmniejszym koszcie calkowitym, ilosc >= need, z minimum i krokiem sklepu."""
    progi, krok = c["progi"], c.get("krok", 1)

    def unit(q):
        return [p for od, p in progi if q >= od][-1]

    first = max(need, progi[0][0])
    cands = {int(math.ceil(first / krok) * krok)}
    cands |= {od for od, _ in progi if od >= first and od % krok == 0}
    return min(((q * unit(q), q, unit(q)) for q in cands))[1:]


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

    # --- jeden wiersz na czesc (MPN sklepu, a gdy brak: opis producenta)
    items = OrderedDict()
    for d in comps:
        it = items.setdefault(d["mpn"] or d["maker"], dict(d, refs=[], vals=[], fps=[], specs=[], qty=0))
        it["refs"].append(d["ref"])
        it["qty"] += QTY.get(d["ref"], 1) * PLYTKI
        for k, v in (("vals", d["val"]), ("fps", d["fp"]), ("specs", d["spec"])):
            if v and v not in it[k]:
                it[k].append(v)
    rows = [dict(refs=", ".join(it["refs"]), val=" / ".join(it["vals"]), fp=" / ".join(it["fps"]),
                 spec=" | ".join(it["specs"]), mpn=it["mpn"], maker=it["maker"], shop=it["shop"], need=it["qty"],
                 link=it["link"], note=it["note"]) for it in items.values()]
    for name, mpn, qty, shop, link, note in EXTRA:
        rows.append(dict(refs="(poza schematem)", val="", fp="", spec="", mpn=mpn, maker=name, shop=shop,
                         need=qty * PLYTKI if qty != "" else "", link=link, note=note))
    missing = [r["mpn"] for r in rows if r["mpn"] and r["mpn"] not in CENY]
    if missing:
        raise SystemExit("brak cen w tools/bom_ceny.py dla: " + " ".join(missing))

    font = Font(name="Arial", size=10)
    bold = Font(name="Arial", size=10, bold=True)
    head = Font(name="Arial", size=10, bold=True, color="FFFFFF")
    link_font = Font(name="Arial", size=10, color="0563C1", underline="single")
    blue = Font(name="Arial", size=10, color="0000FF")
    head_fill = PatternFill("solid", fgColor="305496")
    sum_fill = PatternFill("solid", fgColor="D9E1F2")
    warn_fill = PatternFill("solid", fgColor="FFF2CC")
    bad_fill = PatternFill("solid", fgColor="F8CBAD")
    thin = Side(style="thin", color="BFBFBF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    wrap = Alignment(wrap_text=True, vertical="top")
    PLN = '#,##0.00 "zł";-#,##0.00 "zł";"–"'
    PLN4 = '#,##0.00## "zł"'

    def status_fill(c, text):
        if any(b in text for b in BAD):
            c.fill = bad_fill
        elif "na stanie" not in text and " szt." not in text and " m " not in text:
            c.fill = warn_fill

    wb = Workbook()
    ws = wb.active
    ws.title = "Zakupy"
    cols = ["Lp.", "Elementy", "Wartość", "Obudowa (footprint)", "Specyfikacja (schemat)", "MPN (nr zamówieniowy sklepu)",
            "Producent / część", "Sklep", "Ilość na płytkę", "Ilość (do zamówienia)", "Cena jedn. netto (PLN)",
            "Cena netto (PLN)", "Link", "Stan / uwagi zakupu", "Uwaga: wysyłka / zamiennik"]
    ws.append(cols)
    for i, r in enumerate(rows, 1):
        c = CENY.get(r["mpn"])
        qty, unit = plan(r["need"], c) if (c and r["need"] != "") else ("", "")
        n = ws.max_row + 1
        ws.append([i, r["refs"], r["val"], r["fp"], r["spec"], r["mpn"], r["maker"], r["shop"], r["need"], qty, unit,
                   f'=IF(OR(J{n}="",K{n}=""),"",J{n}*K{n})', "otwórz" if r["link"] else "", r["note"],
                   c["uwaga"] if c else ("Cena na zapytanie u dystrybutora." if r["shop"] else "")])
        if r["link"]:
            ws.cell(n, 13).hyperlink = r["link"]
        status_fill(ws.cell(n, 14), r["note"])
    last = ws.max_row
    for row in ws.iter_rows(min_row=1, max_row=last, max_col=len(cols)):
        for c in row:
            c.border, c.alignment = border, wrap
            if c.row == 1:
                c.font, c.fill = head, head_fill
            elif c.column == 13 and c.hyperlink:
                c.font = link_font
            elif c.column == 10:
                c.font = blue
            else:
                c.font = font
            if c.row > 1 and c.column == 11:
                c.number_format = PLN4
            if c.row > 1 and c.column == 12:
                c.number_format = PLN

    # --- podsumowanie: czesci i wysylka na sklep, razem
    sums = []
    n = last + 2                            # jeden pusty wiersz pod tabela
    for shop in ("TME", "Mouser", "Andesource"):
        cost, note = WYSYLKA[shop]
        for col, v in enumerate(["", f"Razem {shop} (części)", "", "", "", "", "", shop, "", "", "",
                                 f'=SUMIF($H$2:$H${last},"{shop}",$L$2:$L${last})', "", "", ""], 1):
            ws.cell(n, col, v)
        for col, v in enumerate(["", f"Wysyłka {shop}", "", "", "", "", "", shop, "", "", "",
                                 cost if cost is not None else "", "", "", note], 1):
            ws.cell(n + 1, col, v)
        sums += [f"L{n}", f"L{n + 1}"]
        n += 2
    for col, v in enumerate(["", "RAZEM netto (bez HT20340S i bez wysyłki Mouser)", "", "", "", "", "", "", "", "", "",
               "=" + "+".join(sums), "", "", "Ceny z " + SPRAWDZONO + "; VAT 23 % doliczany do całości."], 1):
        ws.cell(n, col, v)
    for row in ws.iter_rows(min_row=last + 2, max_row=n, max_col=len(cols)):
        for c in row:
            c.border, c.alignment, c.font, c.fill = border, wrap, bold if c.column in (2, 12) else font, sum_fill
            if c.column == 12:
                c.number_format = PLN

    for i, w in enumerate([5, 22, 12, 24, 36, 22, 38, 10, 9, 11, 12, 12, 8, 42, 52], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:O{last}"

    wl = wb.create_sheet("Legenda")
    for line in [
        "HF_PA_2xHT20340S rev T8 – arkusz zakupowy (tools/make_bom_xlsx.py z pól schematu; źródło: tabela BUY w "
        "hfpa_gen/gen.py; ceny: tools/bom_ceny.py).",
        f"Jeden wiersz = jedna część; elementy o tym samym numerze zamówieniowym są złączone (kolumna Elementy). "
        f"Ilości dla {PLYTKI} płytki.",
        "Ilość (do zamówienia) = najtańszy zakup co najmniej ilości z płytki przy minimum zamówienia, wielokrotności i "
        "progach cenowych sklepu (np. SP123WJ0100T2E: minimum 5 szt.; ERJ8BQF4R7V: 5 szt. taniej niż 4). Kolumna jest "
        "niebieska: możesz ją zmienić, ale cena jednostkowa nie przeliczy się wtedy według progów.",
        "Cena jedn. = cena netto sklepu (PLN) przy tej ilości; Cena = Ilość × Cena jedn. Kable: cena za 1 m. "
        f"Ceny i stany sprawdzone w przeglądarce {SPRAWDZONO}; zmieniają się, sprawdź koszyk przed zamówieniem.",
        "Uwaga: wysyłka / zamiennik = ocena zamienników z review/zamienniki.xls: przyjęty (tańszy, technicznie równy lub "
        "lepszy), odrzucony (z powodem) albo brak tańszego. Koszty wysyłki w wierszach podsumowania.",
        "MPN = numer zamówieniowy sklepu (symbol TME; w Mouser numer producenta). Linki: TME – strona produktu; Mouser – "
        "wyszukiwanie po numerze.",
        "Kolory w kolumnie stanu: bez tła = na stanie; żółte = do wyboru albo stan nie sprawdzony; czerwone = brak, "
        "nie znaleziono albo do decyzji.",
        "Przed zamówieniem płytek i części zrób własny przegląd; to układ 600 W na 50 V.",
    ]:
        wl.append([line])
    wl.column_dimensions["A"].width = 140
    for row in wl.iter_rows():
        for c in row:
            c.font, c.alignment = font, Alignment(wrap_text=True)
    wb.save(out)
    print("zapisano", out, "pozycji:", last - 1)


if __name__ == "__main__":
    main()
