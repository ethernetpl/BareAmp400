"""Podglad warstwy miedzi do PNG (bez zaleznosci poza numpy): strefy wypelnione, sciezki, pady, przelotki,
okna i obrys, siatka co 10 mm (co 5 mm cienka). Kolory: GND szary, D_A/D_B czerwony, +50V pomaranczowy,
RF wyjsciowe fioletowe, reszta niebieska/zielona.

  "C:/Program Files/KiCad/10.0/bin/python.exe" hfpa_pcb/preview.py <plik.kicad_pcb> <wyj.png> [F|B] [x0 y0 x1 y1] [px/mm]
Wspolrzedne lokalne plytki (mm), jak w placement.py.
"""
import os
import struct
import sys
import zlib

import numpy as np
import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import placement as PL  # noqa: E402

O = PL.ORIGIN


def color(net):
    if net == "GND":
        return (95, 95, 95)
    if net in ("/D_A", "/D_B"):
        return (220, 40, 40)
    if net == "+50V":
        return (240, 140, 0)
    if net.startswith(("/TLT", "/OUT", "/RF_OUT")):
        return (160, 60, 200)
    if net.startswith(("/G_", "Net-(Q1-G)", "Net-(Q2-G)", "/SEC", "/RF_IN", "Net-(R2")):
        return (30, 160, 60)
    h = (sum(map(ord, net)) * 2654435761) & 0xFFFFFF
    return (40 + (h & 0x7F), 90 + ((h >> 8) & 0x7F), 160 + ((h >> 16) & 0x3F))


def write_png(path, img):
    h, w, _ = img.shape
    raw = b"".join(b"\x00" + img[y].tobytes() for y in range(h))

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")
    open(path, "wb").write(png)


class Canvas:
    def __init__(self, x0, y0, x1, y1, ppm):
        self.x0, self.y0, self.ppm = x0, y0, ppm
        self.w = int((x1 - x0) * ppm)
        self.h = int((y1 - y0) * ppm)
        self.img = np.full((self.h, self.w, 3), 255, np.uint8)
        self.X = x0 + (np.arange(self.w) + 0.5) / ppm
        self.Y = y0 + (np.arange(self.h) + 0.5) / ppm

    def _box(self, xa, ya, xb, yb):
        i0 = max(0, int((xa - self.x0) * self.ppm))
        i1 = min(self.w, int((xb - self.x0) * self.ppm) + 2)
        j0 = max(0, int((ya - self.y0) * self.ppm))
        j1 = min(self.h, int((yb - self.y0) * self.ppm) + 2)
        return i0, i1, j0, j1

    def capsule(self, a, b, r, col):
        i0, i1, j0, j1 = self._box(min(a[0], b[0]) - r, min(a[1], b[1]) - r, max(a[0], b[0]) + r, max(a[1], b[1]) + r)
        if i0 >= i1 or j0 >= j1:
            return
        X = self.X[i0:i1][None, :]
        Y = self.Y[j0:j1][:, None]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dy * dy
        t = 0 if L2 == 0 else np.clip(((X - a[0]) * dx + (Y - a[1]) * dy) / L2, 0, 1)
        m = (X - a[0] - t * dx) ** 2 + (Y - a[1] - t * dy) ** 2 <= r * r
        self.img[j0:j1, i0:i1][m] = col

    def poly(self, pts, col, holes=()):
        """Wypelnienie wielokata (z otworami) metoda linii skanujacych, regula parzystosci."""
        rings = [pts] + list(holes)
        xs = np.concatenate([np.array(r)[:, 0] for r in rings])
        ys = np.concatenate([np.array(r)[:, 1] for r in rings])
        i0, i1, j0, j1 = self._box(xs.min(), ys.min(), xs.max(), ys.max())
        if i0 >= i1 or j0 >= j1:
            return
        E = []
        for r in rings:
            a = np.array(r)
            b = np.roll(a, -1, axis=0)
            E.append(np.hstack([a, b]))
        E = np.vstack(E)
        for j in range(j0, j1):
            y = self.Y[j]
            ya, yb = E[:, 1], E[:, 3]
            m = (ya <= y) != (yb <= y)
            if not m.any():
                continue
            e = E[m]
            xi = e[:, 0] + (y - e[:, 1]) * (e[:, 2] - e[:, 0]) / (e[:, 3] - e[:, 1])
            xi.sort()
            for k in range(0, len(xi) - 1, 2):
                a = max(i0, int((xi[k] - self.x0) * self.ppm + 0.5))
                b = min(i1, int((xi[k + 1] - self.x0) * self.ppm + 0.5))
                if b > a:
                    self.img[j, a:b] = col

    def hline(self, y, col):
        j = int((y - self.y0) * self.ppm)
        if 0 <= j < self.h:
            self.img[j, :] = col

    def vline(self, x, col):
        i = int((x - self.x0) * self.ppm)
        if 0 <= i < self.w:
            self.img[:, i] = col


def L(v):
    return (pcbnew.ToMM(v.x) - O[0], pcbnew.ToMM(v.y) - O[1])


def chain_pts(ch):
    return [L(ch.CPoint(k)) for k in range(ch.PointCount())]


def main():
    pcb, out = sys.argv[1], sys.argv[2]
    side = sys.argv[3] if len(sys.argv) > 3 else "F"
    box = tuple(map(float, sys.argv[4:8])) if len(sys.argv) >= 8 else (0, 0, PL.BOARD_W, PL.BOARD_H)
    ppm = float(sys.argv[8]) if len(sys.argv) > 8 else 6.0
    layer = pcbnew.F_Cu if side == "F" else pcbnew.B_Cu
    b = pcbnew.LoadBoard(pcb)
    c = Canvas(*box, ppm)
    for z in b.Zones():
        if not z.IsOnLayer(layer):
            continue
        col = tuple(int(v * 0.55 + 255 * 0.45) for v in color(z.GetNetname()))
        fp = z.GetFilledPolysList(layer)
        for k in range(fp.OutlineCount()):
            c.poly(chain_pts(fp.Outline(k)), col, [chain_pts(fp.Hole(k, h)) for h in range(fp.HoleCount(k))])
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            p = L(t.GetPosition())
            c.capsule(p, p, pcbnew.ToMM(t.GetWidth(pcbnew.F_Cu)) / 2, (0, 0, 0))
            c.capsule(p, p, pcbnew.ToMM(t.GetDrillValue()) / 2, (255, 255, 255))
        elif t.GetLayer() == layer:
            c.capsule(L(t.GetStart()), L(t.GetEnd()), pcbnew.ToMM(t.GetWidth()) / 2, color(t.GetNetname()))
    for f in b.GetFootprints():
        for p in f.Pads():
            if not p.IsOnLayer(layer):
                continue
            poly = p.GetEffectivePolygon(layer, pcbnew.ERROR_INSIDE)
            col = tuple(max(0, v - 50) for v in color(p.GetNetname()))
            for k in range(poly.OutlineCount()):
                c.poly(chain_pts(poly.Outline(k)), col)
            if p.HasHole():
                q = L(p.GetPosition())
                c.capsule(q, q, pcbnew.ToMM(p.GetDrillSizeX()) / 2, (255, 255, 255))
    for d in b.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts and d.GetShape() == pcbnew.SHAPE_T_RECT:
            x0, y0 = L(d.GetStart())
            x1, y1 = L(d.GetEnd())
            for (a, e) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
                c.capsule(a, e, 0.15, (0, 120, 255))
    for g in np.arange(0, 201, 5):
        col = (180, 180, 255) if g % 10 else (120, 120, 230)
        c.vline(g, col)
        c.hline(g, col)
    write_png(out, c.img)
    print(out, c.img.shape)


if __name__ == "__main__":
    main()
