# Project footprints for wound parts (off-board magnetics soldered to pads) and coax pigtail
import os
from kicad import uid, q, pretty

FP_VERSION = '20241229'


def _fp(name, descr, tags, pads, body, crt, ref_y, val_y, notes=()):
    o = ['(footprint %s (version %s) (generator "hfpa_gen") (generator_version "1.0") (layer "F.Cu")' % (q(name), FP_VERSION),
         '(descr %s) (tags %s)' % (q(descr), q(tags))]
    ef = '(effects (font (size 1 1) (thickness 0.15)))'
    o.append('(property "Reference" "REF**" (at 0 %s 0) (layer "F.SilkS") (uuid %s) %s)' % (ref_y, q(uid('fp')), ef))
    o.append('(property "Value" %s (at 0 %s 0) (layer "F.Fab") (uuid %s) %s)' % (q(name), val_y, q(uid('fp')), ef))
    for k in ('Datasheet', 'Description'):
        o.append('(property %s "" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid %s) %s)' % (q(k), q(uid('fp')), ef))
    o.append('(attr smd)')
    x1, y1, x2, y2 = body
    o.append('(fp_rect (start %s %s) (end %s %s) (stroke (width 0.12) (type solid)) (fill no) (layer "F.SilkS") (uuid %s))' % (
        x1, y1, x2, y2, q(uid('fp'))))
    o.append('(fp_rect (start %s %s) (end %s %s) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab") (uuid %s))' % (
        x1, y1, x2, y2, q(uid('fp'))))
    cx1, cy1, cx2, cy2 = crt
    o.append('(fp_rect (start %s %s) (end %s %s) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd") (uuid %s))' % (
        cx1, cy1, cx2, cy2, q(uid('fp'))))
    o.append('(fp_text user "${REFERENCE}" (at 0 0 0) (layer "F.Fab") (uuid %s) %s)' % (q(uid('fp')), ef))
    for t, x, y in notes:
        o.append('(fp_text user %s (at %s %s 0) (layer "F.SilkS") (uuid %s) (effects (font (size 0.8 0.8) (thickness 0.12))))' % (
            q(t), x, y, q(uid('fp'))))
    for num, x, y, w, h in pads:
        o.append('(pad %s smd roundrect (at %s %s) (size %s %s) (layers "F.Cu" "F.Mask") (roundrect_rratio 0.2) (uuid %s))' % (
            q(num), x, y, w, h, q(uid('pad'))))
    o.append('(embedded_fonts no))')
    return pretty('\n'.join(o))


def write_all(d):
    os.makedirs(d, exist_ok=True)
    fps = {
        'Wound_4Pad_Small': _fp(
            'Wound_4Pad_Small', 'Pola lutownicze pod mały transformator/TLT na rdzeniu dwuotworowym (np. BN-43-202). '
            'Piny 1-2 = uzwojenie/przewodnik pierwszy, 3-4 = drugi', 'transformer binocular tlt pads',
            [('1', -6, -4, 3.5, 4), ('2', -6, 4, 3.5, 4), ('3', 6, -4, 3.5, 4), ('4', 6, 4, 3.5, 4)],
            (-8.5, -7, 8.5, 7), (-9, -7.5, 9, 7.5), -8.5, 8.5,
            notes=[('1', -9.6, -4), ('2', -9.6, 4), ('3', 9.6, -4), ('4', 9.6, 4)]),
        'Coax_Line_4Pad': _fp(
            'Coax_Line_4Pad', 'Linia koncentryczna na tulejkach ferrytowych (TLT / balun): na każdym końcu kabla '
            'żyła i ekran na sąsiednich polach (5 mm), bez rozplatania ekranu. 1/3 = początek (kropka), 2/4 = koniec; '
            '1-2 = żyła, 3-4 = ekran', 'coax tlt balun pads',
            [('1', -10, -2.5, 4, 3.5), ('3', -10, 2.5, 4, 3.5), ('2', 10, -2.5, 4, 3.5), ('4', 10, 2.5, 4, 3.5)],
            (-13, -7, 13, 7), (-13.5, -7.5, 13.5, 7.5), -8.5, 8.5,
            notes=[('1', -13.2, -2.5), ('3', -13.2, 2.5), ('2', 13.2, -2.5), ('4', 13.2, 2.5)]),
        'Wound_4Pad_Large_UNUSED': _fp(
            'Wound_4Pad_Large', 'Pola lutownicze (6x6 mm) pod TLT/balun/dławik bifilarny wysokiej mocy. '
            'Piny 1-2 = przewodnik 1 (kropka przy 1), 3-4 = przewodnik 2 (kropka przy 3)', 'tlt balun choke pads high power',
            [('1', -12, -8, 6, 6), ('2', 12, -8, 6, 6), ('3', -12, 8, 6, 6), ('4', 12, 8, 6, 6)],
            (-16, -12, 16, 12), (-16.5, -12.5, 16.5, 12.5), -13.5, 13.5,
            notes=[('1', -12, -12.2), ('2', 12, -12.2), ('3', -12, 12.2), ('4', 12, 12.2)]),
        'Wound_2Pad_Large': _fp(
            'Wound_2Pad_Large', 'Pola lutownicze (6x6 mm) pod dławik nawijany (toroid) wysokoprądowy', 'choke toroid pads',
            [('1', -10, 0, 6, 6), ('2', 10, 0, 6, 6)],
            (-14, -8, 14, 8), (-14.5, -8.5, 14.5, 8.5), -9.5, 9.5,
            notes=[('1', -10, -4.2), ('2', 10, -4.2)]),
        'Coax_Pigtail_Pads': _fp(
            'Coax_Pigtail_Pads', 'Pola pod przylutowanie kabla koncentrycznego: 1 = żyła, 2 = ekran (dwa pola)',
            'coax pigtail',
            [('1', 0, 0, 3, 5), ('2', 0, -6, 6, 4), ('2', 0, 6, 6, 4)],
            (-4, -9, 4, 9), (-4.5, -9.5, 4.5, 9.5), -10.5, 10.5),
    }
    for n, t in fps.items():
        if n.endswith('_UNUSED'):
            continue
        open(os.path.join(d, n + '.kicad_mod'), 'w', encoding='utf-8').write(t)
