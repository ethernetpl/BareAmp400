# Minimal KiCad 10 schematic writer + geometric connectivity checker + preview renderer
import math, uuid as _uuid
from symbols import SYMS

U = 2.54  # layout unit (100 mil)
SCH_VERSION = '20260306'      # KiCad 10.0 (eeschema/sch_file_versions.h)
SYMLIB_VERSION = '20251024'   # KiCad 10.0 symbol library
GEN = 'hfpa_gen'

_ns = _uuid.UUID('6f1c2b1e-6a7e-4c55-9d7e-2f0b5a1c0de1')
_cnt = [0]


def uid(tag=None):
    _cnt[0] += 1
    return str(_uuid.uuid5(_ns, '%s-%d' % (tag, _cnt[0])))


def q(s):
    return '"' + str(s).replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'


def f(v):
    v = round(v, 4)
    if v == int(v):
        return str(int(v))
    return ('%.4f' % v).rstrip('0').rstrip('.')


def eff(size=1.27, justify=None, bold=False, hide=False):
    s = '(effects (font (size %s %s)%s)' % (f(size), f(size), ' (bold yes)' if bold else '')
    if justify:
        s += ' (justify %s)' % justify
    if hide:
        s += ' (hide yes)'
    return s + ')'


# ------------------------------------------------------------------ symbol library text
def lib_symbol_text(s, prefix=''):
    name = prefix + s['name']
    o = ['(symbol %s' % q(name)]
    if s['power']:
        o.append('(power)')
    if s['hide_pin_numbers']:
        o.append('(pin_numbers (hide yes))')
    pn = '(pin_names (offset %s)%s)' % (f(s['pin_name_offset']), ' (hide yes)' if s['hide_pin_names'] else '')
    o.append(pn)
    o.append('(exclude_from_sim no) (in_bom %s) (on_board %s)' % ('yes' if s['in_bom'] else 'no',
                                                                 'yes' if s['on_board'] else 'no'))

    def prop(k, v, x, y, hide=False):
        return '(property %s %s (at %s %s 0) (show_name no) (do_not_autoplace no)%s %s)' % (
            q(k), q(v), f(x), f(y), ' (hide yes)' if hide else '', eff())

    o.append(prop('Reference', s['ref'], *s['ref_at'], hide=s['ref_hidden']))
    o.append(prop('Value', s['value'], *s['val_at'], hide=s['val_hidden']))
    o.append(prop('Footprint', '', 0, 0, True))
    o.append(prop('Datasheet', '', 0, 0, True))
    o.append(prop('Description', s['desc'], 0, 0, True))
    if s['kw']:
        o.append(prop('ki_keywords', s['kw'], 0, 0, True))
    if s['fpf']:
        o.append(prop('ki_fp_filters', s['fpf'], 0, 0, True))
    # graphics unit 0
    g = ['(symbol %s' % q(s['name'] + '_0_1')]
    for it in s['gfx']:
        g.append(gfx_text(it))
    g.append(')')
    o.append(' '.join(g))
    p = ['(symbol %s' % q(s['name'] + '_1_1')]
    for pin in s['pins']:
        p.append('(pin %s line (at %s %s %d) (length %s)%s (name %s %s) (number %s %s))' % (
            pin['type'], f(pin['x']), f(pin['y']), pin['ang'], f(pin['len']), ' (hide yes)' if pin['hide'] else '',
            q(pin['name']), eff(1.016), q(pin['num']), eff(1.016)))
    p.append(')')
    o.append(' '.join(p))
    o.append('(embedded_fonts no))')
    return '\n'.join(o)


def stroke(w=0.254):
    return '(stroke (width %s) (type default))' % f(w)


def gfx_text(it):
    k = it[0]
    if k == 'rect':
        _, x1, y1, x2, y2, fill = it
        return '(rectangle (start %s %s) (end %s %s) %s (fill (type %s)))' % (f(x1), f(y1), f(x2), f(y2), stroke(), fill)
    if k == 'poly':
        _, pts, w, fill = it
        return '(polyline (pts %s) %s (fill (type %s)))' % (' '.join('(xy %s %s)' % (f(a), f(b)) for a, b in pts),
                                                           stroke(w), fill)
    if k == 'circle':
        _, cx, cy, r, fill = it
        return '(circle (center %s %s) (radius %s) %s (fill (type %s)))' % (f(cx), f(cy), f(r), stroke(), fill)
    if k == 'arc':
        _, s, m, e = it
        return '(arc (start %s %s) (mid %s %s) (end %s %s) %s (fill (type none)))' % (
            f(s[0]), f(s[1]), f(m[0]), f(m[1]), f(e[0]), f(e[1]), stroke())
    if k == 'text':
        _, t, x, y, sz = it
        return '(text %s (at %s %s 0) %s)' % (q(t), f(x), f(y), eff(sz))
    raise ValueError(k)


# ------------------------------------------------------------------ transforms
def xf(px, py, X, Y, rot, mirror=False):
    if mirror:  # KiCad (mirror x): flip about the horizontal axis
        py = -py
    r = math.radians(rot)
    x = px * math.cos(r) - py * math.sin(r)
    y = px * math.sin(r) + py * math.cos(r)
    return (round(X + x, 4), round(Y - y, 4))


class Part:
    def __init__(self, sch, lib, ref, value, x, y, rot=0, fp='', fields=None, dnp=False, label_side='r', mirror=False,
                 board=None):
        self.sch, self.lib, self.ref, self.value = sch, lib, ref, value
        self.board = board  # None = jak w symbolu; False = element poza plytka (np. gniazdo na panelu)
        self.X, self.Y, self.rot = round(x, 4), round(y, 4), rot
        self.fp, self.fields, self.dnp = fp, fields or {}, dnp
        self.mirror = mirror
        self.sym = SYMS[lib]
        self.uuid = uid('sym' + ref)
        self.label_side = label_side
        self.ref_pos = None
        self.val_pos = None
        self.hide_val = False

    def p(self, num):
        for pin in self.sym['pins']:
            if pin['num'] == num:
                return xf(pin['x'], pin['y'], self.X, self.Y, self.rot, self.mirror)
        raise KeyError('%s has no pin %s' % (self.ref, num))

    def pins(self):
        return [(pin['num'], xf(pin['x'], pin['y'], self.X, self.Y, self.rot, self.mirror)) for pin in self.sym['pins']]


class Sch:
    def __init__(self, title, project, paper='A3'):
        self.title, self.project, self.paper = title, project, paper
        self.root = uid('root')
        self.parts, self.wires, self.labels, self.texts, self.junctions, self.noconn = [], [], [], [], [], []
        self.pwr_n = 0
        self.flg_n = 0
        self.title_block = {}

    # ---- placement helpers (positions in layout units of 2.54 mm)
    def part(self, lib, ref, value, ux, uy, rot=0, fp='', dnp=False, mirror=False, board=None, **fields):
        if ref.endswith('?'):
            self._refn = getattr(self, '_refn', {})
            pre = ref[:-1]
            self._refn[pre] = self._refn.get(pre, 0) + 1
            ref = '%s%d' % (pre, self._refn[pre])
        p = Part(self, lib, ref, value, ux * U, uy * U, rot, fp, fields, dnp, mirror=mirror, board=board)
        self.parts.append(p)
        return p

    def power(self, name, pt, rot=0):
        if name == 'PWR_FLAG':
            self.flg_n += 1
            ref = '#FLG%02d' % self.flg_n
        else:
            self.pwr_n += 1
            ref = '#PWR%03d' % self.pwr_n
        p = Part(self, name, ref, name, pt[0], pt[1], rot)
        self.parts.append(p)
        return p

    def shift(self, dx, dy):
        sh = lambda xy: (round(xy[0] + dx, 4), round(xy[1] + dy, 4))
        for p in self.parts:
            p.X, p.Y = round(p.X + dx, 4), round(p.Y + dy, 4)
            if p.ref_pos:
                p.ref_pos = (p.ref_pos[0] + dx, p.ref_pos[1] + dy) + tuple(p.ref_pos[2:])
            if p.val_pos:
                p.val_pos = (p.val_pos[0] + dx, p.val_pos[1] + dy) + tuple(p.val_pos[2:])
        self.wires = [[sh(a), sh(b)] for a, b in self.wires]
        self.labels = [(n, sh(xy), a) for n, xy, a in self.labels]
        self.texts = [(t, x + dx, y + dy, sz, b) for t, x, y, sz, b in self.texts]
        self.noconn = [sh(xy) for xy in self.noconn]

    def gnd(self, pt, rot=0):
        return self.power('GND', pt, rot)

    def wire(self, *pts):
        pts = [(round(a, 4), round(b, 4)) for a, b in pts]
        for a, b in zip(pts, pts[1:]):
            if a != b:
                assert a[0] == b[0] or a[1] == b[1], ('non-orthogonal wire', a, b)
                self.wires.append([a, b])

    def hv(self, a, b):  # horizontal first then vertical
        self.wire(a, (b[0], a[1]), b)

    def vh(self, a, b):
        self.wire(a, (a[0], b[1]), b)

    def label(self, name, pt, ang=0):
        self.labels.append((name, (round(pt[0], 4), round(pt[1], 4)), ang))

    def text(self, s, ux, uy, size=1.27, bold=False):
        self.texts.append((s, ux * U, uy * U, size, bold))

    def nc(self, pt):
        self.noconn.append(pt)

    # ---- connectivity
    def _points(self):
        pts = {}
        for p in self.parts:
            for n, xy in p.pins():
                pts.setdefault(xy, []).append(('pin', p.ref, n))
        return pts

    def finalize(self):
        """split wires at T-points / pins lying on them, add junctions where >=3 items meet"""
        pinpts = self._points()
        special = set(pinpts) | {l[1] for l in self.labels}
        for w in self.wires:
            special.add(w[0]); special.add(w[1])
        changed = True
        while changed:
            changed = False
            new = []
            for a, b in self.wires:
                cut = None
                for s in special:
                    if s != a and s != b and on_seg(s, a, b):
                        cut = s
                        break
                if cut:
                    new += [[a, cut], [cut, b]]
                    changed = True
                else:
                    new.append([a, b])
            self.wires = new
        # dedupe
        seen = set(); ws = []
        for a, b in self.wires:
            k = tuple(sorted([a, b]))
            if k not in seen:
                seen.add(k); ws.append([a, b])
        self.wires = ws
        cnt = {}
        for a, b in self.wires:
            cnt[a] = cnt.get(a, 0) + 1
            cnt[b] = cnt.get(b, 0) + 1
        for xy, items in pinpts.items():
            if xy in cnt:
                cnt[xy] += len(items)
        self.junctions = sorted([xy for xy, c in cnt.items() if c >= 3])

    def netlist(self):
        parent = {}

        def find(a):
            parent.setdefault(a, a)
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        def union(a, b):
            parent[find(a)] = find(b)

        for a, b in self.wires:
            union(('pt', a), ('pt', b))
        names = {}
        for p in self.parts:
            for n, xy in p.pins():
                union(('pin', p.ref, n), ('pt', xy))
                pt_ = [pin for pin in p.sym['pins'] if pin['num'] == n][0]['type']
                if p.sym['power'] and pt_ == 'power_in':  # KiCad: global power = power_in pin of power symbol
                    union(('pin', p.ref, n), ('net', p.value))
                    names.setdefault(('net', p.value), p.value)
        for name, xy, ang in self.labels:
            union(('lbl', name, xy), ('pt', xy))
            union(('lbl', name, xy), ('net', name))
        nets = {}
        for p in self.parts:
            if p.sym['power']:
                continue
            for n, xy in p.pins():
                r = find(('pin', p.ref, n))
                nets.setdefault(r, []).append('%s.%s' % (p.ref, n))
        # name nets
        named = {}
        for r, members in nets.items():
            nm = None
            for k in parent:
                if k[0] == 'net' and find(k) == r:
                    nm = k[1] if nm is None or k[1] < nm else nm
            named[nm or 'N$' + members[0]] = sorted(members)
        return named

    def check(self):
        errs = []
        pinpts = self._points()
        endpoints = {}
        for a, b in self.wires:
            endpoints[a] = endpoints.get(a, 0) + 1
            endpoints[b] = endpoints.get(b, 0) + 1
        lblpts = {l[1] for l in self.labels}
        # dangling wire ends
        for xy, c in endpoints.items():
            if c == 1 and xy not in pinpts and xy not in lblpts:
                errs.append('dangling wire end at %s' % (xy,))
        # unconnected pins (pin point not shared with any wire / other pin / label)
        for p in self.parts:
            for n, xy in p.pins():
                others = len(pinpts.get(xy, [])) - 1
                if endpoints.get(xy, 0) == 0 and others == 0 and xy not in lblpts and xy not in self.noconn:
                    errs.append('unconnected pin %s.%s at %s' % (p.ref, n, xy))
        # labels not on wire end / pin
        for name, xy, a in self.labels:
            if xy not in endpoints and xy not in pinpts:
                errs.append('floating label %s at %s' % (name, xy))
        # wire crossing a pin or wire end without split (should not happen after finalize)
        for a, b in self.wires:
            for s in list(pinpts) + list(endpoints):
                if s != a and s != b and on_seg(s, a, b):
                    errs.append('point %s on wire interior %s-%s' % (s, a, b))
        # grid check (connection points on 1.27 grid)
        for xy in list(pinpts) + list(endpoints):
            for c in xy:
                if abs(c / 1.27 - round(c / 1.27)) > 1e-3:
                    errs.append('off-grid point %s' % (xy,))
                    break
        # duplicate refs
        refs = [p.ref for p in self.parts]
        for r in set(refs):
            if refs.count(r) > 1:
                errs.append('duplicate ref ' + r)
        return errs

    # ---- output
    def lib_symbols_used(self):
        used = []
        for p in self.parts:
            if p.lib not in used:
                used.append(p.lib)
        return used

    def write(self, path, libname):
        o = ['(kicad_sch', '(version %s)' % SCH_VERSION, '(generator %s)' % q(GEN), '(generator_version "1.0")',
             '(uuid %s)' % q(self.root), '(paper %s)' % q(self.paper)]
        tb = ['(title_block']
        for k in ['title', 'date', 'rev', 'company']:
            if k in self.title_block:
                tb.append('(%s %s)' % (k, q(self.title_block[k])))
        for i, c in enumerate(self.title_block.get('comments', []), 1):
            tb.append('(comment %d %s)' % (i, q(c)))
        tb.append(')')
        o.append(' '.join(tb))
        o.append('(lib_symbols')
        for name in self.lib_symbols_used():
            o.append(lib_symbol_text(SYMS[name], prefix=libname + ':'))
        o.append(')')
        for xy in self.junctions:
            o.append('(junction (at %s %s) (diameter 0) (color 0 0 0 0) (uuid %s))' % (f(xy[0]), f(xy[1]), q(uid('j'))))
        for xy in self.noconn:
            o.append('(no_connect (at %s %s) (uuid %s))' % (f(xy[0]), f(xy[1]), q(uid('nc'))))
        for a, b in self.wires:
            o.append('(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid %s))' % (
                f(a[0]), f(a[1]), f(b[0]), f(b[1]), q(uid('w'))))
        for name, xy, ang in self.labels:
            just = {0: 'left bottom', 90: 'left bottom', 180: 'right bottom', 270: 'right bottom'}[ang]
            o.append('(label %s (at %s %s %d) %s (uuid %s))' % (q(name), f(xy[0]), f(xy[1]), ang, eff(1.27, just),
                                                               q(uid('l'))))
        for s, x, y, size, bold in self.texts:
            o.append('(text %s (exclude_from_sim no) (at %s %s 0) %s (uuid %s))' % (
                q(s), f(x), f(y), eff(size, 'left top', bold), q(uid('t'))))
        for p in self.parts:
            o.append(self.placed_text(p, libname))
        o.append('(sheet_instances (path "/" (page "1")))')
        o.append('(embedded_fonts no)')
        o.append(')')
        txt = '\n'.join(o) + '\n'
        open(path, 'w', encoding='utf-8').write(pretty(txt))

    def field_positions(self, p):
        s = p.sym
        if s['power']:
            vx, vy = xf(s['val_at'][0], s['val_at'][1], p.X, p.Y, p.rot)
            rx, ry = xf(s['ref_at'][0], s['ref_at'][1], p.X, p.Y, p.rot)
            return (rx, ry, 0, None), (vx, vy, 0, None)
        if p.ref_pos:
            return p.ref_pos, p.val_pos
        two_pin_vertical = p.lib in ('R', 'C', 'C_Polarized', 'R_Pot_Trim', 'R_NTC')
        if two_pin_vertical and p.rot in (0, 180):
            return (p.X + 2.032, p.Y - 1.016, 0, 'left'), (p.X + 2.032, p.Y + 1.27, 0, 'left')
        if two_pin_vertical and p.rot in (90, 270):
            return (p.X, p.Y - 2.794, 90, None), (p.X, p.Y + 2.794, 90, None)
        # generic: rotate lib-defined anchor
        rx, ry = xf(s['ref_at'][0], s['ref_at'][1], p.X, p.Y, p.rot, p.mirror)
        vx, vy = xf(s['val_at'][0], s['val_at'][1], p.X, p.Y, p.rot, p.mirror)
        ang = 90 if p.rot in (90, 270) else 0
        just = 'left' if s['ref_at'][0] > 3 and p.rot == 0 else None
        return (rx, ry, ang, just), (vx, vy, ang, just)

    def placed_text(self, p, libname):
        s = p.sym
        (rx, ry, ra, rj), (vx, vy, va, vj) = self.field_positions(p)
        o = ['(symbol (lib_id %s) (at %s %s %d)%s (unit 1) (body_style 1) (exclude_from_sim no) (in_bom %s) (on_board %s) (dnp %s) (uuid %s)' % (
            q(libname + ':' + p.lib), f(p.X), f(p.Y), p.rot, ' (mirror x)' if p.mirror else '', 'yes' if s['in_bom'] else 'no',
            'yes' if (s['on_board'] if p.board is None else p.board) else 'no', 'yes' if p.dnp else 'no', q(p.uuid))]

        def prop(k, v, x, y, ang, hide, just=None):
            return '(property %s %s (at %s %s %d)%s (show_name no) (do_not_autoplace no) %s)' % (
                q(k), q(v), f(x), f(y), ang, ' (hide yes)' if hide else '', eff(1.27, just))

        o.append(prop('Reference', p.ref, rx, ry, ra, s['ref_hidden'], rj))
        o.append(prop('Value', p.value, vx, vy, va, s['val_hidden'] or p.hide_val, vj))
        o.append(prop('Footprint', p.fp, p.X, p.Y, 0, True))
        o.append(prop('Datasheet', p.fields.get('Datasheet', ''), p.X, p.Y, 0, True))
        o.append(prop('Description', p.fields.get('Description', s['desc']), p.X, p.Y, 0, True))
        for k, v in p.fields.items():
            if k in ('Datasheet', 'Description'):
                continue
            o.append(prop(k, v, p.X, p.Y, 0, True))
        for pin in s['pins']:
            o.append('(pin %s (uuid %s))' % (q(pin['num']), q(uid('pin'))))
        o.append('(instances (project %s (path %s (reference %s) (unit 1))))' % (
            q(self.project), q('/' + self.root), q(p.ref)))
        o.append(')')
        return ' '.join(o)


def on_seg(s, a, b):
    if a[0] == b[0] == s[0]:
        return min(a[1], b[1]) < s[1] < max(a[1], b[1])
    if a[1] == b[1] == s[1]:
        return min(a[0], b[0]) < s[0] < max(a[0], b[0])
    return False


# ------------------------------------------------------------------ s-expression pretty printer (tabs, KiCad style)
def tokenize(s):
    toks, i, n = [], 0, len(s)
    while i < n:
        c = s[i]
        if c in '()':
            toks.append(c); i += 1
        elif c.isspace():
            i += 1
        elif c == '"':
            j = i + 1
            while s[j] != '"':
                j += 2 if s[j] == '\\' else 1
            toks.append(s[i:j + 1]); i = j + 1
        else:
            j = i
            while j < n and not s[j].isspace() and s[j] not in '()':
                j += 1
            toks.append(s[i:j]); i = j
    return toks


def parse(s):
    toks = tokenize(s)
    stack = [[]]
    for t in toks:
        if t == '(':
            stack.append([])
        elif t == ')':
            x = stack.pop()
            stack[-1].append(x)
        else:
            stack[-1].append(t)
    assert len(stack) == 1, 'unbalanced parentheses'
    return stack[0]


INLINE = {'at', 'xy', 'size', 'length', 'start', 'end', 'mid', 'center', 'radius', 'width', 'type', 'diameter',
          'color', 'offset', 'hide', 'uuid', 'version', 'generator', 'generator_version', 'paper', 'unit',
          'body_style', 'exclude_from_sim', 'in_bom', 'on_board', 'dnp', 'lib_id', 'show_name', 'do_not_autoplace',
          'justify', 'reference', 'page', 'bold', 'embedded_fonts', 'power', 'mirror', 'fields_autoplaced',
          'title', 'date', 'rev', 'company', 'comment'}


def fmt(node, depth=0):
    if not isinstance(node, list):
        return node
    head = node[0] if node and not isinstance(node[0], list) else ''
    if head in INLINE or all(not isinstance(x, list) for x in node):
        return '(' + ' '.join(fmt(x) for x in node) + ')'
    if head == 'pts':
        return '(pts ' + ' '.join(fmt(x) for x in node[1:]) + ')'
    out = ['(']
    first = True
    items = []
    for x in node:
        if isinstance(x, list):
            items.append('\n' + '\t' * (depth + 1) + fmt(x, depth + 1))
        else:
            items.append(('' if first else ' ') + x)
        first = False
    return '(' + ''.join(items).lstrip() + '\n' + '\t' * depth + ')'


def pretty(txt):
    tree = parse(txt)
    return '\n'.join(fmt(t) for t in tree) + '\n'
