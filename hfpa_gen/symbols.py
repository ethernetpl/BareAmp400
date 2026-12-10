# Symbol definitions for the HF_PA project library (KiCad 10 s-expression output)
# Library coordinates in mm, Y axis pointing UP (KiCad symbol-editor convention).

def coil_v(xc, ytop, ybot, d, n=4):
    """vertical coil made of n half-circle bumps, bulging to side d (+1 right / -1 left)"""
    g = []
    h = (ytop - ybot) / n
    for i in range(n):
        ya = ytop - i * h
        yb = ya - h
        g.append(('arc', (xc, ya), (xc + d * h / 2, (ya + yb) / 2), (xc, yb)))
    return g


def coil_h(yc, xl, xr, d, n=4):
    g = []
    w = (xr - xl) / n
    for i in range(n):
        xa = xl + i * w
        xb = xa + w
        g.append(('arc', (xa, yc), ((xa + xb) / 2, yc + d * w / 2), (xb, yc)))
    return g


def P(num, name, x, y, ang, ln, typ='passive', hide=False):
    return dict(num=num, name=name, x=x, y=y, ang=ang, len=ln, type=typ, hide=hide)


SYMS = {}


def sym(name, ref, pins, gfx, desc='', kw='', fpf='', power=False, hide_pin_numbers=True,
        hide_pin_names=True, pin_name_offset=0.0, value=None, ref_at=(2.032, 0), val_at=(2.032, -2.54),
        val_hidden=False, ref_hidden=False, in_bom=True, on_board=True):
    SYMS[name] = dict(name=name, ref=ref, pins=pins, gfx=gfx, desc=desc, kw=kw, fpf=fpf, power=power,
                      hide_pin_numbers=hide_pin_numbers, hide_pin_names=hide_pin_names,
                      pin_name_offset=pin_name_offset, value=value or name, ref_at=ref_at, val_at=val_at,
                      val_hidden=val_hidden, ref_hidden=ref_hidden, in_bom=in_bom, on_board=on_board)


# ---------------- passives ----------------
sym('R', 'R', [P('1', '~', 0, 3.81, 270, 1.27), P('2', '~', 0, -3.81, 90, 1.27)],
    [('rect', -1.016, 2.54, 1.016, -2.54, 'none')],
    desc='Rezystor', kw='R res resistor', fpf='R_*')

sym('R_NTC', 'RT', [P('1', '~', 0, 3.81, 270, 1.27), P('2', '~', 0, -3.81, 90, 1.27)],
    [('rect', -1.016, 2.54, 1.016, -2.54, 'none'),
     ('poly', [(-1.778, -2.794), (-1.778, -1.778), (1.778, 1.778)], 0.254, 'none'),
     ('text', '-t°', -3.302, 0, 1.0)],
    desc='Termistor NTC', kw='NTC thermistor', fpf='*')

sym('C', 'C', [P('1', '~', 0, 3.81, 270, 3.048), P('2', '~', 0, -3.81, 90, 3.048)],
    [('poly', [(-2.032, 0.762), (2.032, 0.762)], 0.508, 'none'),
     ('poly', [(-2.032, -0.762), (2.032, -0.762)], 0.508, 'none')],
    desc='Kondensator niespolaryzowany', kw='cap capacitor', fpf='C_*')

sym('C_Polarized', 'C', [P('1', '~', 0, 3.81, 270, 2.794), P('2', '~', 0, -3.81, 90, 2.794)],
    [('rect', -2.286, 1.016, 2.286, 0.508, 'none'),
     ('rect', -2.286, -0.508, 2.286, -1.016, 'outline'),
     ('poly', [(-1.778, 2.286), (-0.762, 2.286)], 0.0, 'none'),
     ('poly', [(-1.27, 2.794), (-1.27, 1.778)], 0.0, 'none')],
    desc='Kondensator elektrolityczny (pin 1 = +)', kw='cap elko polarized', fpf='CP_*')

sym('R_Pot_Trim', 'RV', [P('1', '1', 0, 3.81, 270, 1.27), P('2', 'W', 3.81, 0, 180, 2.032),
                         P('3', '3', 0, -3.81, 90, 1.27)],
    [('rect', -1.016, 2.54, 1.016, -2.54, 'none'),
     ('poly', [(1.778, 0), (1.143, 0.508), (1.143, -0.508), (1.778, 0)], 0.0, 'outline')],
    desc='Potencjometr montażowy (trymer)', kw='pot trimmer', fpf='Potentiometer*')

# ---------------- diodes ----------------
sym('D', 'D', [P('1', 'K', 3.81, 0, 180, 2.54), P('2', 'A', -3.81, 0, 0, 2.54)],
    [('poly', [(-1.27, 1.27), (-1.27, -1.27), (1.27, 0), (-1.27, 1.27)], 0.254, 'none'),
     ('poly', [(1.27, 1.27), (1.27, -1.27)], 0.254, 'none'),
     ('poly', [(-1.27, 0), (1.27, 0)], 0.0, 'none')],
    desc='Dioda (pin 1 = katoda)', kw='diode', fpf='D_*', ref_at=(0, 2.54), val_at=(0, -2.54))

sym('D_TVS_Bi', 'D', [P('1', 'A1', -3.81, 0, 0, 2.54), P('2', 'A2', 3.81, 0, 180, 2.54)],
    [('poly', [(-1.27, 1.27), (-1.27, -1.27), (0, 0), (-1.27, 1.27)], 0.254, 'none'),
     ('poly', [(1.27, 1.27), (1.27, -1.27), (0, 0), (1.27, 1.27)], 0.254, 'none'),
     ('poly', [(-0.508, 1.524), (0, 1.27), (0, -1.27), (0.508, -1.524)], 0.254, 'none')],
    desc='Dioda TVS dwukierunkowa', kw='tvs', fpf='D_*', ref_at=(0, 2.54), val_at=(0, -2.54))

# ---------------- magnetics ----------------
_core_v = [('poly', [(-0.508, 5.08), (-0.508, -5.08)], 0.254, 'none'),
           ('poly', [(0.508, 5.08), (0.508, -5.08)], 0.254, 'none')]

sym('L_Bifilar', 'L',
    [P('1', '~', 2.54, 7.62, 270, 2.54), P('2', '~', 2.54, -7.62, 90, 2.54),
     P('3', '~', -2.54, 7.62, 270, 2.54), P('4', '~', -2.54, -7.62, 90, 2.54)],
    coil_v(2.54, 5.08, -5.08, +1) + coil_v(-2.54, 5.08, -5.08, -1) + _core_v +
    [('circle', 4.064, 5.588, 0.381, 'outline'), ('circle', -4.064, 5.588, 0.381, 'outline')],
    desc='Dławik bifilarny zasilania drenów (uzwojenia 1-2 i 3-4, kropki przy 1 i 3)',
    kw='choke bifilar coupled', fpf='*', hide_pin_numbers=False, ref_at=(6.35, 1.27), val_at=(6.35, -1.27))

sym('Transformer_1P_1S', 'T',
    [P('1', '~', -7.62, 5.08, 0, 5.08), P('2', '~', -7.62, -5.08, 0, 5.08),
     P('3', '~', 7.62, 5.08, 180, 5.08), P('4', '~', 7.62, -5.08, 180, 5.08)],
    coil_v(-2.54, 5.08, -5.08, -1) + coil_v(2.54, 5.08, -5.08, +1) + _core_v +
    [('circle', -4.064, 5.842, 0.381, 'outline'), ('circle', 4.064, 5.842, 0.381, 'outline')],
    desc='Transformator / TLT (pierwotne 1-2, wtórne 3-4)', kw='transformer tlt', fpf='*',
    hide_pin_numbers=False, ref_at=(0, 8.89), val_at=(0, -8.89))

sym('TLT_Line', 'T',
    [P('1', '~', -7.62, 2.54, 0, 2.54), P('2', '~', 7.62, 2.54, 180, 2.54),
     P('3', '~', -7.62, -2.54, 0, 2.54), P('4', '~', 7.62, -2.54, 180, 2.54)],
    coil_h(2.54, -5.08, 5.08, +1) + coil_h(-2.54, -5.08, 5.08, -1) +
    [('poly', [(-5.08, 0.508), (5.08, 0.508)], 0.254, 'none'),
     ('poly', [(-5.08, -0.508), (5.08, -0.508)], 0.254, 'none'),
     ('circle', -5.842, 3.81, 0.381, 'outline'), ('circle', -5.842, -1.27, 0.381, 'outline')],
    desc='Linia transmisyjna na ferrycie (TLT / balun): przewodnik 1-2 i 3-4, kropki po stronie 1 i 3',
    kw='tlt transmission line transformer balun', fpf='*', hide_pin_numbers=False,
    ref_at=(0, 6.35), val_at=(0, -6.35))

# ---------------- transistors ----------------
def _mos_gfx(flip, pch=False):
    s = -1 if flip else 1
    g = [('circle', 0.635, 0, 3.302, 'none'),
         ('poly', [(-2.54, 1.905), (-2.54, -1.905)], 0.254, 'none'),
         ('poly', [(-1.778, 2.032), (-1.778, 0.762)], 0.254, 'none'),
         ('poly', [(-1.778, 0.635), (-1.778, -0.635)], 0.254, 'none'),
         ('poly', [(-1.778, -0.762), (-1.778, -2.032)], 0.254, 'none'),
         ('poly', [(-1.778, 1.27 * s), (2.54, 1.27 * s), (2.54, 2.54 * s)], 0.0, 'none'),   # drain
         ('poly', [(-1.778, -1.27 * s), (2.54, -1.27 * s), (2.54, -2.54 * s)], 0.0, 'none'),  # source
         ('poly', [(-1.778, 0), (2.54, 0), (2.54, -1.27 * s)], 0.0, 'none')]
    if pch:
        g.append(('poly', [(-0.254, 0), (-1.27, 0.508), (-1.27, -0.508), (-0.254, 0)], 0.0, 'outline'))
    else:
        g.append(('poly', [(-1.778, 0), (-0.762, 0.508), (-0.762, -0.508), (-1.778, 0)], 0.0, 'outline'))
    return g


def ldmos(name, gnum, snum, dnum, flip, desc):
    dy = -5.08 if flip else 5.08
    sym(name, 'Q', [P(gnum, 'G', -5.08, 0, 0, 2.54), P(dnum, 'D', 2.54, dy, 270 if dy > 0 else 90, 2.54),
                    P(snum, 'S', 2.54, -dy, 90 if dy > 0 else 270, 2.54)],
        _mos_gfx(flip), desc=desc, kw='LDMOS RF N-channel', fpf='TO?247*', hide_pin_numbers=False,
        hide_pin_names=False, pin_name_offset=0.0, ref_at=(5.08, 1.27), val_at=(5.08, -1.27))


ldmos('HT20340S', '1', '2', '3', False, 'LDMOS 400 W 10-300 MHz 50 V (max 55 V), TO-247-3L: 1=G 2=S 3=D, tył obudowy=S; brak wersji lustrzanej')
ldmos('MRF300AN', '1', '2', '3', False, 'LDMOS 300 W 1,8-250 MHz 50 V, TO-247-3: 1=G 2=S 3=D, tył obudowy=S')
ldmos('MRF300BN', '3', '2', '1', True, 'LDMOS 300 W 1,8-250 MHz 50 V, TO-247-3 lustrzany: 1=D 2=S 3=G, tył obudowy=S')

sym('Q_PMOS_GSD', 'Q', [P('1', 'G', -5.08, 0, 0, 2.54), P('2', 'S', 2.54, 5.08, 270, 2.54),
                        P('3', 'D', 2.54, -5.08, 90, 2.54)],
    _mos_gfx(True, pch=True), desc='P-MOSFET logic level, SOT-23: 1=G 2=S 3=D', kw='pmos',
    fpf='SOT?23*', hide_pin_numbers=False, hide_pin_names=False, ref_at=(5.08, 1.27), val_at=(5.08, -1.27))

sym('Q_PMOS_GDS', 'Q', [P('1', 'G', -5.08, 0, 0, 2.54), P('3', 'S', 2.54, 5.08, 270, 2.54),
                        P('2', 'D', 2.54, -5.08, 90, 2.54)],
    _mos_gfx(True, pch=True), desc='P-MOSFET TO-220AB: 1=G 2=D 3=S', kw='pmos',
    fpf='TO?220*', hide_pin_numbers=False, hide_pin_names=False, ref_at=(5.08, 1.27), val_at=(5.08, -1.27))

sym('L', 'L', [P('1', '~', 0, 3.81, 270, 1.27), P('2', '~', 0, -3.81, 90, 1.27)],
    coil_v(0, 2.54, -2.54, +1, n=3), desc='Dławik', kw='inductor choke', fpf='*')

# ---------------- regulator ----------------
sym('L7805_TO220', 'U', [P('1', 'VI', -7.62, 0, 0, 2.54, 'power_in'), P('3', 'VO', 7.62, 0, 180, 2.54, 'power_out'),
                         P('2', 'GND', 0, -5.08, 90, 2.54, 'passive')],
    [('rect', -5.08, 2.54, 5.08, -2.54, 'background')],
    desc='Stabilizator 5 V 1,5 A, TO-220: 1=IN 2=GND(radiator) 3=OUT', kw='regulator 7805', fpf='TO?220*',
    hide_pin_numbers=False, hide_pin_names=False, pin_name_offset=0.254, ref_at=(0, 3.81), val_at=(0, -7.62))

sym('L78L05_SOT89', 'U', [P('3', 'VI', -7.62, 0, 0, 2.54, 'power_in'), P('1', 'VO', 7.62, 0, 180, 2.54, 'power_out'),
                          P('2', 'GND', 0, -5.08, 90, 2.54, 'passive')],
    [('rect', -5.08, 2.54, 5.08, -2.54, 'background')],
    desc='Stabilizator 5 V 100 mA, SOT-89: 1=OUT 2=GND 3=IN', kw='regulator 78L05', fpf='SOT?89*',
    hide_pin_numbers=False, hide_pin_names=False, pin_name_offset=0.254, ref_at=(0, 3.81), val_at=(0, -7.62))

# ---------------- connectors ----------------
_coax = [('circle', 0, 0, 2.032, 'none'), ('circle', 0, 0, 0.508, 'outline'),
         ('arc', (-1.778, -0.762), (-1.94, 0.0), (-1.778, 0.762))]
sym('Conn_Coax_R', 'J', [P('1', 'In', 5.08, 0, 180, 3.048), P('2', 'Ext', 0, -5.08, 90, 3.048)],
    [('circle', 0, 0, 2.032, 'none'), ('circle', 0, 0, 0.508, 'outline')],
    desc='Gniazdo koncentryczne (1 = środek, 2 = ekran)', kw='coax bnc n sma', fpf='*',
    ref_at=(0, 3.81), val_at=(0, 6.35))
sym('Conn_Coax_L', 'J', [P('1', 'In', -5.08, 0, 0, 3.048), P('2', 'Ext', 0, -5.08, 90, 3.048)],
    [('circle', 0, 0, 2.032, 'none'), ('circle', 0, 0, 0.508, 'outline')],
    desc='Gniazdo / pigtail koncentryczny (1 = środek, 2 = ekran)', kw='coax', fpf='*',
    ref_at=(0, 3.81), val_at=(0, 6.35))
sym('Conn_01x03_R', 'J', [P('1', 'P1', 5.08, 2.54, 180, 3.81), P('2', 'P2', 5.08, 0, 180, 3.81),
                          P('3', 'P3', 5.08, -2.54, 180, 3.81)],
    [('rect', -2.54, 3.81, 1.27, -3.81, 'background')],
    desc='Złącze 3-pin', kw='connector terminal', fpf='*', hide_pin_numbers=False,
    ref_at=(-0.635, 5.08), val_at=(-0.635, -5.08))
sym('Conn_01x02_L', 'J', [P('1', 'P1', -5.08, 0, 0, 3.81), P('2', 'P2', -5.08, -2.54, 0, 3.81),
                          P('MP', 'MP', 0, -6.35, 90, 2.54)],
    [('rect', -1.27, 1.27, 2.54, -3.81, 'background')],
    desc='Złącze 2-pin (piny z lewej), MP = pola mocujące',kw='connector terminal', fpf='*', hide_pin_numbers=False,
    ref_at=(3.175, 0), val_at=(3.175, -2.54))
sym('Conn_Bolt', 'J',[P('1', '1', 5.08, 0, 180, 3.81)],
    [('circle', 0, 0, 1.27, 'none'), ('circle', 0, 0, 0.508, 'none')],
    desc='Zacisk śrubowy M5 (pad pod oczko)', kw='terminal bolt M5', fpf='MountingHole*',
    ref_at=(0, 2.54), val_at=(0, -2.54))

# rev Q: wejscie zasilania XT60PT-M (AMASS, SMD): 1 = +50V, 2 = GND; rozstaw pinow symbolu jak dawne J4/J5 (3 jedn.)
sym('Conn_Jack_TRS', 'J', [P('T', 'T', 5.08, 0, 180, 3.81), P('R', 'R', 5.08, -2.54, 180, 3.81),
                            P('S', 'S', 5.08, -5.08, 180, 3.81)],
    [('rect', -2.54, 1.27, 1.27, -6.35, 'background')],
    desc='Gniazdo jack 3,5 mm stereo (T = tip, R = ring, S = sleeve)', kw='connector audio jack 3.5mm trs',
    fpf='Jack*3.5mm*', hide_pin_numbers=True, hide_pin_names=False, ref_at=(-0.635, 2.54), val_at=(-0.635, -7.62))
sym('Conn_XT60', 'J', [P('1', '+', 5.08, 0, 180, 3.81), P('2', '-', 5.08, -7.62, 180, 3.81)],
    [('rect', -2.54, 1.27, 1.27, -8.89, 'background')],
    desc='Gniazdo zasilania XT60 (1 = +, 2 = -)', kw='connector power xt60', fpf='*XT60*', hide_pin_numbers=False,
    hide_pin_names=False, ref_at=(-0.635, 2.54), val_at=(-0.635, -10.16))

# ---------------- power ----------------
def pwr_up(name):
    sym(name, '#PWR', [P('1', '~', 0, 0, 90, 0, 'power_in', hide=True)],
        [('poly', [(-0.762, 1.27), (0, 2.54)], 0.0, 'none'), ('poly', [(0, 2.54), (0.762, 1.27)], 0.0, 'none'),
         ('poly', [(0, 0), (0, 2.54)], 0.0, 'none')],
        desc='Symbol zasilania – tworzy sieć globalną "%s"' % name, kw='global power', power=True,
        ref_at=(0, -3.81), val_at=(0, 3.556), ref_hidden=True, in_bom=False, on_board=False)


for n in ['+12V', '+50V']:
    pwr_up(n)

sym('GND', '#PWR', [P('1', '~', 0, 0, 270, 0, 'power_in', hide=True)],
    [('poly', [(0, 0), (0, -1.27), (1.27, -1.27), (0, -2.54), (-1.27, -1.27), (0, -1.27)], 0.0, 'none')],
    desc='Masa', kw='global power gnd', power=True, ref_at=(0, -6.35), val_at=(0, -3.81),
    ref_hidden=True, val_hidden=True, in_bom=False, on_board=False)

sym('PWR_FLAG', '#FLG', [P('1', '~', 0, 0, 90, 0, 'power_out')],
    [('poly', [(0, 0), (0, 1.27), (-1.016, 1.905), (0, 2.54), (1.016, 1.905), (0, 1.27)], 0.0, 'none')],
    desc='Flaga ERC: sieć jest zasilana z zewnątrz', kw='flag power', power=True,
    ref_at=(0, 1.905), val_at=(0, 3.81), ref_hidden=True, in_bom=False, on_board=False)
