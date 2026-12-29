"""A perching bird, feet to bill, for any cell that needs one."""
import math

import numpy as np

import bodies as B
import world as W


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


class Bird:
    """Feet at `o`, up `y`, facing `z`, `k` the size. `dom` is the plumage, `horn` the bill, legs and eye ring.

    `draw` looks along `look`; `gift` puts a feather in the bill; `tail=False` leaves room for a tail of the cell's own.
    """

    def __init__(self, w, o, y, z, k, dom, horn, seed):
        self.w, self.o, self.y, self.k, self.dom, self.horn, self.seed = w, o, W.unit(y), k, dom, horn, seed
        self.z = W.unit(z - self.y * (z @ self.y))
        self.x = np.cross(self.y, self.z)

    def p(self, x, y, z):
        return self.o + (self.x * x + self.y * y + self.z * z) * self.k

    def fur(self, part, body, rows, pane, long=1.6, along=1, out=0.13, sd=0):
        self.w.part = part
        B.tufts(self.w, body, max(5, int(rows * (0.45 + 0.55 * self.k))), max(24, pane * self.k), lambda s, f, i, q: W.BLUE if (3 * i + q) % 17 == 0 else self.dom, along=along, out=out, long=long, thick=15, seed=self.seed + sd)

    def draw(self, look, gift, tail=True):
        w, k, p = self.w, self.k, self.p
        trunk = B.Body(B.path(B.bezier([p(0, 230, -250), p(0, 270, -90), p(0, 340, 80), p(0, 455, 130)], 40)), [(0, 60 * k), (0.35, 126 * k), (0.7, 112 * k), (1, 62 * k)], [(0, 52 * k), (0.35, 112 * k), (0.7, 104 * k), (1, 60 * k)], back=self.y)
        c = p(0, 690, 225)
        look = W.unit(look)
        up = W.unit(self.y - look * (self.y @ look))
        s_ = np.cross(up, look)
        skull = B.Body(B.path([c - look * 84 * k, c, c + look * 88 * k], 20), [(0, 70 * k), (0.45, 104 * k), (1, 52 * k)], [(0, 70 * k), (0.45, 98 * k), (1, 50 * k)], back=up)
        for m in (-1, 1):
            w.part = "bird eye"
            q, o = skull.at(0.66, m * 1.25, 7), skull.out(0.66, m * 1.25)
            w.plate(q + o * 13 * k, o, up, (24 * k + 3, 12, 24 * k + 3), W.BLUE)
            w.ring(q + o * 5, o, 27 * k + 3, 20 * k, 14, 9, self.horn, face="axis")
        w.part = "bill"
        for m in (1, -1):
            for i in range(4):
                t = i / 4
                for q in (-1, 1):
                    w.plate(c + look * (100 + 32 * i) * k + up * m * (17 - 3 * i) * k - up * 7 * i * t * k + s_ * q * 15 * (1 - 0.6 * t) * k, W.unit(up * m + s_ * q * 0.8), look, (31 * (1 - 0.6 * t) * k + 3, 13 * k + 2, 29 * k), self.horn)
        if gift:                                                            # one blue feather, held across
            w.part = "gift"
            e = c + look * 212 * k
            g = W.unit(s_ + up * 0.25)
            w.rod([e + g * L for L in np.linspace(-150, 250, 9)], 10, 12, 46, self.horn, normal=look)
            for i in range(9):
                L = -60 + 36 * i
                wd = 74 * math.sin(math.pi * (i + 1) / 10.5) ** 0.7
                for m in (-1, 1):
                    d = W.unit(up * m + g * 0.55)
                    w.plate(e + g * L + d * (12 + wd / 2), look, d, (31, 11, wd), W.BLUE)
        self.fur("bird head", skull, 8, 27, long=1.4, along=-1, sd=3)
        neck = B.Body(B.path([trunk.path(0.98), (trunk.path(1.0) + c) / 2, c - look * 34 * k - up * 50 * k], 12), [(0, 72 * k), (0.5, 58 * k), (1, 66 * k)])
        self.fur("bird neck", neck, 8, 27, sd=4)
        self.fur("bird body", trunk, 16, 33, along=-1, sd=1)
        w.part = "bird tail"
        for j in range(7 if tail else 0):
            q = (j - 3) / 3
            g = W.unit(-self.z + self.y * 0.62 + self.x * q * 0.30)
            w.rod([hold(p(q * 30, 236 - 10 * abs(q), -250) + g * L * k, 480, 1125) for L in np.linspace(6, 300, 7)], 40 * k, 12, 42 * k, W.BLUE if j % 3 == 0 else self.dom, normal=self.y)
        for m in (-1, 1):
            w.part = "wing"
            for row in range(3):
                for j in range(8 - row):
                    s = 0.86 - 0.085 * j - 0.05 * row
                    q, o = trunk.at(s, m * (0.92 + 0.36 * row), 18 + 9 * (2 - row)), trunk.out(s, m * (0.92 + 0.36 * row))
                    g = W.unit(-self.z - self.y * 0.20)
                    g = W.unit(g - o * (g @ o))
                    w.rod([q + g * L * k for L in (16, 62, 108)], 34 * k, 11, 42 * k, W.BLUE if (j + row) % 4 == 0 else self.dom, normal=o)
            w.part = "bird leg"
            a, b = p(m * 60, 210, -20), p(m * 66, 14, 10)
            w.rod([a + (b - a) * t for t in np.linspace(0, 1, 7)], 27 * k, 25 * k, 32 * k, self.horn, normal=self.x)
            for d in ((-0.45, 1), (0, 1.1), (0.45, 1), (0, -0.8)):
                g = W.unit(self.x * d[0] + self.z * d[1])
                w.rod([b + g * L * k for L in (16, 48, 80, 110)], 21 * k, 21 * k, 30 * k, self.horn, normal=self.y, taper=lambda t: 1.1 - 0.4 * t)
