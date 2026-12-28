"""Twenty different floors for a scene to stand on, because 188 cells had all been given the same chequered one.

    floors.lay(w, "floes", FY - 6, "that is the ice", MAIN, SECOND)

A floor is seen before anything that stands on it: it is the largest surface in the first picture, and its OUTLINE is what the eye keeps.
Take the kind the story would have (ice is floes, a hall is planks, a street is a street) and not the one the last cell had. The top is level
at `y` wherever somebody can stand in front of the core. Give MAIN to the lightest team. See them all from above, as one picture: python3 Tools/Build/cell_kit/floors.py /tmp/floors.png
"""
import math

import numpy as np

import world as W
from figures import UP, X, Z, fill

NEAR, FAR = 446.0, 1130.0
G = W.GOLDEN


class Floor:
    def __init__(self, w, y, part, main, second, pale):
        self.w, self.y, self.part, self.a, self.b, self.c = w, y, part, main, second, pale
        self.R = math.sqrt(max(0.0, 1102.0 ** 2 - y * y))          # how far out the floor can reach at this height

    def tile(self, x, z, along, across, long, hue, thick=13, drop=0.0, lean=None):
        """One plate, `along` the way its long side runs on the ground."""
        p = np.array([x, self.y - drop, z], float)
        if np.linalg.norm(p) < 1102:
            d = np.array([along[0], 0.0, along[1]], float)
            n = UP if lean is None else W.unit(UP + np.array([lean[0], 0.0, lean[1]], float))
            d = W.unit(d - n * float(d @ n))
            fill(self.w, p, n, d, (across, thick, long), hue, self.part, NEAR, FAR)

    def rows(self, step):
        n = int(self.R / step) + 1
        return [k * step for k in range(-n, n + 1)]

    # ---- laid by hand
    def planks(self):
        """Long boards that end where they like."""
        for i, x in enumerate(self.rows(62)):
            end = self.R * (0.72 + 0.26 * ((i * 0.7549) % 1))
            for j, z in enumerate(self.rows(152)):
                z += 152 * ((i * 0.5698) % 1)
                if abs(z) < end:
                    self.tile(x, z, (0, 1), 57, 143, self.b if i % 4 == 1 else self.c if (i * 3 + j) % 11 == 0 else self.a)

    def bricks(self):
        for j, z in enumerate(self.rows(58)):
            for i, x in enumerate(self.rows(112)):
                x += 56 * (j % 2)
                self.tile(x, z, (1, 0), 52, 105, self.c if (i * 5 + j * 3) % 13 == 0 else self.b if (i + j * 2) % 5 < 2 else self.a)

    def herringbone(self):
        k, u = 0.7071, 62.0
        for i in range(-19, 20):
            for j in range(-19, 20):
                way = (i - j) % 4
                if way in (0, 3):
                    x, z = (i + 0.5, j) if way == 0 else (i, j + 0.5)
                    hue = self.c if (i + j) % 12 == 0 else self.a if way else self.b
                    self.tile((x + z) * u * k, (z - x) * u * k, (k, -k) if way == 0 else (k, k), u - 6, 2 * u - 6, hue)

    def harlequin(self):
        """Tall diamonds, point to point."""
        for i in range(-9, 10):
            for j in range(-9, 10):
                x, z = (i + j) * 62, (i - j) * 104
                self.tile(x, z, (0.512, 0.859), 104, 104, self.c if (i - j) % 6 == 0 else self.a if i % 2 else self.b)

    def rug(self):
        """An oblong with a border, a field and a fringe."""
        h, v = 5, 8
        for i in range(-h, h + 1):
            for j in range(-v, v + 1):
                edge = max(abs(i) - h, abs(j) - v)
                field = (abs(i) + abs(j)) % 4
                self.tile(i * 78, j * 78, (0, 1), 73, 73, self.b if edge == 0 else self.c if edge == -1 else self.b if field == 0 else self.a)
        for e in (-1, 1):
            for i in range(-13, 14):
                self.tile(i * 32, e * (v * 78 + 74), (0.12 * math.sin(i * 2.4), e), 12, 62, self.c if i % 3 else self.a)

    # ---- round
    def rings(self):
        r, m = 60, 0
        while r < self.R:
            n = max(5, round(math.tau * r / 92))
            for i in range(n):
                a = math.tau * (i + 0.5 * (m % 2)) / n
                self.tile(r * math.cos(a), r * math.sin(a), (-math.sin(a), math.cos(a)), 70, math.tau * r / n * 0.93,
                          self.c if m % 4 == 2 and i % 3 == 0 else self.b if m % 3 == 1 else self.a)
            r, m = r + 76, m + 1

    def sunflower(self):
        """Every tile a golden turn on from the last: spirals both ways."""
        for i in range(1, 420):
            r, a = 39.5 * math.sqrt(i), i * G
            if r < self.R:
                self.tile(r * math.cos(a), r * math.sin(a), (math.cos(a), math.sin(a)), 57, 57,
                          self.c if i % 13 == 0 else self.b if i % 8 < 3 else self.a)

    def rays(self):
        """Sunbeams, every other one longer."""
        for i in range(24):
            a = math.tau * (i + 0.5) / 24
            end = self.R * (1.0 if i % 2 else 0.78)
            r = 210
            while r < end:
                self.tile(r * math.cos(a), r * math.sin(a), (math.cos(a), math.sin(a)), min(150, math.tau * r / 24 * 0.9), 78,
                          self.c if r > end - 84 else self.b if i % 2 else self.a)
                r += 84
        for i in range(12):
            a = math.tau * i / 12
            self.tile(120 * math.cos(a), 120 * math.sin(a), (math.cos(a), math.sin(a)), 54, 74, self.c if i % 3 == 0 else self.b)

    def whirl(self):
        """Seven arms that wind out from the middle, with the dark between them."""
        for m in range(7):
            for i in range(34):
                r = 70 + i * 24.0
                a = math.tau * m / 7 + r * 0.0031
                t = W.unit(np.array([math.cos(a) - r * 0.0031 * math.sin(a), 0, math.sin(a) + r * 0.0031 * math.cos(a)]))
                if r < self.R and i % 2 == 0:
                    self.tile(r * math.cos(a), r * math.sin(a), (t[0], t[2]), min(150, r * 0.62), 49 * math.hypot(1, r * 0.0031) * 0.93,
                              self.c if i % 10 == 0 else self.b if m % 3 == 1 else self.a)

    def star(self):
        """Eight points."""
        for m in range(8):
            a = math.tau * m / 8 + math.pi / 8
            o, s = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            for i in range(12):
                r = 150 + 62 * i
                half = max(24, (min(r * 0.40, (self.R + 30 - r) * 0.44)))
                n = max(1, round(2 * half / 74))
                for j in range(n):
                    q = (j - (n - 1) / 2) * 2 * half / n
                    if r < self.R:
                        self.tile(o[0] * r + s[0] * q, o[1] * r + s[1] * q, o, 2 * half / n * 0.92, 57,
                                  self.c if i % 5 == 3 else self.a if (j * 2 + 1 < n) ^ (m % 2 == 0) else self.b)

    def scales(self):
        """Fish scales, row behind row."""
        for j, z in enumerate(self.rows(92)):
            for x in self.rows(156):
                x += 78 * (j % 2)
                for i in range(5):
                    a = math.pi * (i + 0.5) / 5
                    self.tile(x + 58 * math.cos(a), z + 58 * math.sin(a), (-math.sin(a), math.cos(a)), 26, 34, self.c if i == 2 else self.b, drop=0)
                self.tile(x, z + 8, (1, 0), 54, 66, self.a)

    # ---- out of doors
    def floes(self, size=250.0, gap=17.0, melt=0.0):
        """Broken plates of something with black water between."""
        n = 26
        pts = [(math.sqrt((i + 0.5) / n) * self.R * 1.04, i * G) for i in range(n)]
        pts = [(r * math.cos(a), r * math.sin(a)) for r, a in pts]
        for k, (px, pz) in enumerate(pts):
            t = k * 1.7
            c, s = math.cos(t), math.sin(t)
            for i in range(-4, 5):
                for j in range(-4, 5):
                    x, z = px + (i * c - j * s) * 58, pz + (i * s + j * c) * 58
                    own = math.hypot(x - px, z - pz)
                    room_ = min((math.hypot(x - qx, z - qz) - own) for m, (qx, qz) in enumerate(pts) if m != k)
                    if room_ > 2 * gap + 34 and own < size and math.hypot(x, z) < self.R:
                        self.tile(x, z, (-s, c), 54, 54, self.c if k % 5 == 0 or (i + j) % 7 == 3 else self.b if k % 3 == 1 else self.a, drop=(k * 0.7549) % 1 * 5)

    def furrows(self):
        """Ploughed: long ridges, every other face turned to the light."""
        for i, x in enumerate(self.rows(84)):
            bend = 46
            for j, z in enumerate(self.rows(96)):
                sx = bend * math.sin(z / 250)
                d = (bend / 250 * math.cos(z / 250), 1)
                for e in (-1, 1):
                    self.tile(x + sx + e * 20, z, d, 40, 90, (self.a if e < 0 else self.b) if (i * 2 + j) % 9 else self.c, 11, 6, (e * 0.45, 0))

    def ripples(self):
        """Sand or water: crests that run across, broken and unequal."""
        for j, z in enumerate(self.rows(70)):
            for i, x in enumerate(self.rows(88)):
                zz = z + 34 * math.sin(x / 150 + j * 0.35)
                sl = 34 / 150 * math.cos(x / 150 + j * 0.35)
                lit = math.sin(x / 260 + j * 1.9)
                if lit > -0.72:
                    self.tile(x, zz, (1, sl), 48 if j % 2 else 30, 84, self.c if lit > 0.93 else self.a if j % 2 else self.b, 12, 3, (0, 0.22 if j % 2 else -0.22))

    def stones(self):
        """Stepping stones, each a small round of its own, with nothing between."""
        n = 62
        for k in range(n):
            r, a = 96 * math.sqrt(k + 0.4), k * G
            if r > self.R:
                continue
            x, z, big = r * math.cos(a), r * math.sin(a), 0.8 + 0.4 * ((k * 0.7549) % 1)
            hue = self.b if k % 3 == 1 else self.a
            for i in range(6):
                b = math.tau * i / 6 + k
                self.tile(x + 44 * big * math.cos(b), z + 44 * big * math.sin(b), (-math.sin(b), math.cos(b)), 34 * big, 42 * big, hue)
            self.tile(x, z, (math.cos(k), math.sin(k)), 40 * big, 40 * big, self.c)

    def street(self):
        """A road with its white line, two kerbs and the paving."""
        for j, z in enumerate(self.rows(82)):
            for i in range(-3, 4):
                if i:
                    self.tile((abs(i) - 0.28) * math.copysign(84, i), z, (0, 1), 79, 77, self.a)
            if j % 2:
                self.tile(0, z, (0, 1), 26, 74, self.c)
            for e in (-1, 1):
                self.tile(e * 296, z, (0, 1), 30, 77, self.c, 26, -4)
                for m in range(6):
                    self.tile(e * (352 + 72 * m), z + 41 * (m % 2), (0, 1), 67, 77, self.b if (m + j) % 3 else self.c if m == 2 else self.b)

    def plots(self):
        """Fields from a balloon: big squares, each one drilled its own way, and hedges between."""
        for i in range(-2, 3):
            for j in range(-2, 3):
                cx, cz = i * 330 + 40 * math.sin(j * 2), j * 330
                way, hue = (i + j) % 2, (self.a, self.b, self.a, self.c, self.b)[(i * 2 + j * 3) % 5]
                for m in range(6):
                    for n in range(3):
                        u, v = (m - 2.5) * 48, (n - 1) * 94
                        self.tile(cx + (v if way else u), cz + (u if way else v), (1, 0) if way else (0, 1), 40, 89, hue)

    # ---- see through
    def lattice(self):
        """Only the laths: what is under it shows."""
        for i, x in enumerate(self.rows(118)):
            for j, z in enumerate(self.rows(118)):
                self.tile(x, z, (0, 1), 44, 44, self.c if (i + j) % 3 == 0 else self.a, 18)
                self.tile(x, z + 59, (0, 1), 22, 66, self.a)
                self.tile(x + 59, z, (1, 0), 22, 66, self.b)

    def plait(self):
        """Over two and under one, in broad straps."""
        for i, x in enumerate(self.rows(100)):
            for j, z in enumerate(self.rows(100)):
                if (i + j) % 2:
                    [self.tile(x + e * 25, z, (0, 1), 44, 138, self.a, 12) for e in (-1, 1)]
                else:
                    self.tile(x, z, (1, 0), 40, 58, self.b, 11)
                    [self.tile(x, z + e * 34, (1, 0), 22, 52, self.c, 11) for e in (-1, 1)]

    def steps(self):
        """A round stage and the steps that go down from it on every side but the front."""
        r, m = 50, 0
        while r < self.R:
            n = max(4, round(math.tau * r / 88))
            for i in range(n):
                a = math.tau * i / n
                back = math.sin(a) > -0.45
                self.tile(r * math.cos(a), r * math.sin(a), (-math.sin(a), math.cos(a)), 58, math.tau * r / n * 0.92,
                          self.c if m % 4 == 3 else self.a if (m // 4) % 2 == 0 else self.b, drop=0 if not back or r < 520 else 26 * ((r - 520) // 64 + 1))
            r, m = r + 64, m + 1


KINDS = [k for k, v in vars(Floor).items() if not k.startswith("_") and k not in ("tile", "rows")]


def lay(w, kind, y, part, main, second, pale=W.BLUE):
    getattr(Floor(w, y, part, main, second, pale), kind)()


def draw(path, y=-806.0, cell=300):
    """Every kind from above, six to a row: orange is MAIN, purple SECOND, blue the pale one."""
    from PIL import Image, ImageDraw
    main, second = W.TEAMS[2], W.TEAMS[1]
    ink = {main: (230, 130, 30), second: (140, 50, 230), W.BLUE: (120, 170, 255)}
    im = Image.new("RGB", (cell * 6, cell * math.ceil(len(KINDS) / 6)))
    d = ImageDraw.Draw(im)
    for k, kind in enumerate(KINDS):
        w = W.World(1)
        lay(w, kind, y, "floor", main, second)
        ox, oy = cell * (k % 6 + 0.5), cell * (k // 6 + 0.5)
        for c, R, s, hue in zip(w.c, w.R, w.s, w.dom):
            a, b = R[:, 0] * s[0] / 2, R[:, 2] * s[2] / 2
            corners = [c + a * e + b * f for e, f in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
            d.polygon([(ox + p[0] * cell / 1660, oy - p[2] * cell / 1660) for p in corners], outline=ink[hue], fill=tuple(v // 2 for v in ink[hue]))
        d.text((ox - cell / 2 + 4, oy - cell / 2 + 4), kind, fill="white")
    im.save(path)


if __name__ == "__main__":
    import sys
    draw(sys.argv[1] if len(sys.argv) > 1 else "/tmp/floors.png")
