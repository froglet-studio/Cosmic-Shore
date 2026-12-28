"""The country a cell stands on: eighteen grounds, eighteen things that grow or stand on them, ten kinds of home.

    GROUND = terrain.Ground("dunes", "cactus", "tent", SEED, UP, (A, B, C))
    GROUND.rise(d)              how high the ground is along d
    GROUND.paint(d, i, h)       (part, team, sow, sink) for a course-laid ground
    GROUND.thing(w, d, t, k)    a thing at d, facing t. All of a cell's things wear one colour, and
                                its homes another: the teams in turn read as confetti from afar
    GROUND.home(w, p, d, t, k)  a home, its foot at p
    GROUND.scatter(w, clear_of) things over all the rest of the ground

Written on 2026-12-28, when 414 cells turned out to stand on one and the same ground, with one kind of tree and one kind of house: only what
stood on top was new. A cell takes a ground from its story. The relief is nothing round `up`, where the subject stands, and full from 1.1
radians away from it. It goes DOWN from the old level, so that whatever a cell hangs above its ground still hangs clear.
"""
import math

import numpy as np

import land
import world as W

TOP, FLOOR = 476.0, 441.0                     # the old flat level, and as deep as a ground goes over a core of 426
HIGH = 14.0                                   # and as far as it rises above the old level


def fade(x, a, b):
    x = min(1.0, max(0.0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def ring(w, part, c, u, t, r, n, wide, thick, hue, tilt=0.0, off=0.0):
    """n plates round the axis u at c, their faces outward and leaning up by tilt."""
    s = np.cross(u, t)
    for j in range(n):
        a = math.tau * (j + off) / n
        o = t * math.cos(a) + s * math.sin(a)
        w.part = part
        w.plate(c + o * r, W.unit(o + u * tilt), s * math.cos(a) - t * math.sin(a), (wide, thick, math.tau * r / n * 0.86), hue)


class Ground:
    def __init__(self, ground, thing, home, seed, up, teams):
        self.up = W.unit(up)
        self.f, self.s = W.tangent_pair(self.up)
        self.seed = seed
        self.teams = [teams[(j + seed) % 3] for j in range(3)] if seed % 2 else [teams[(seed - j) % 3] for j in range(3)]
        self.soft, self.fine = land.noise(seed, 5.2), land.noise(seed + 1, 9.0)
        self.turn = W.frame(self.up, W.unit(self.f * math.cos(seed) + self.s * math.sin(seed)))
        self.points = W.fibonacci(46) @ self.turn.T
        self.look = getattr(self, "on_" + ground)
        self.grow, self.build = getattr(self, "thing_" + thing), getattr(self, "home_" + home)

    # Each ground says, for a direction, (height from -1 to 1, which team, 3 for neutral).
    def polar(self, d):
        return math.acos(max(-1.0, min(1.0, float(d @ self.up)))), math.atan2(float(d @ self.s), float(d @ self.f))

    def plots(self, d):
        """The nearest of the scattered points, how near, and how far from the border with the next."""
        far = np.arccos(np.clip(self.points @ d, -1, 1))
        i, j = np.argpartition(far, 1)[:2]
        if far[i] > far[j]:
            i, j = j, i
        return int(i), float(far[i]), float(far[j] - far[i])

    def rise(self, d):
        h = self.look(W.unit(d))[0]
        return TOP + (HIGH if h > 0 else TOP - FLOOR) * h * fade(self.polar(d)[0], 0.72, 1.1)

    def paint(self, d, i, h):
        hue = self.look(d)[1]
        return "land", W.BLUE if hue == 3 else self.teams[hue], (i + h) % 2 == 0, 0

    # ── grounds ──
    def on_dunes(self, d):
        v = 8.5 * float(d @ self.f) + 1.3 * math.sin(3.1 * float(d @ self.s)) + 0.4 * float(self.soft(d))
        v = (v / math.tau) % 1.0
        up = v / 0.72 if v < 0.72 else (1 - v) / 0.28                      # a long back and a steep lee
        return -1 + 1.9 * up, 0 if v < 0.5 else 1 if v < 0.72 else 2

    def on_terraces(self, d):
        k = math.floor(float(self.soft(d)) * 1.3 + 2.5)
        return -1 + 0.38 * max(0, min(5, k)), k % 3

    def on_fields(self, d):
        i, _, edge = self.plots(d)
        a = 2.4 * i
        row = math.sin(34 * float(d @ (self.f * math.cos(a) + self.s * math.sin(a))))
        return (-0.75, 3) if edge < 0.045 else (-0.3 + 0.25 * row, i % 3)

    def on_floes(self, d):
        i, _, edge = self.plots(d)
        return (-1, 3) if edge < 0.06 else (0.5 - 0.4 * (i % 3), i % 2 if i % 7 else 2)

    def on_craters(self, d):
        i, near, _ = self.plots(d)
        wide = 0.15 + 0.05 * (i % 3)
        if i % 2 or near > wide * 1.45:
            return -0.35, 0
        return (-1 + 0.9 * (near / wide) ** 2, 1) if near < wide else (0.9, 2)

    def on_rivers(self, d):
        v = float(self.soft(d)) + 0.25 * float(self.fine(d))
        return (-1, 0) if abs(v) < 0.34 else (-0.45, 1) if abs(v) < 0.8 else (0.1, 2)

    def on_domes(self, d):
        i, near, edge = self.plots(d)
        return -1 + 1.9 * math.sqrt(max(0.0, 1 - (near / 0.3) ** 2)), 3 if edge < 0.05 else i % 3

    def on_ripples(self, d):
        a = math.acos(max(-1.0, min(1.0, float(d @ self.points[self.seed % 40 + 4]))))
        return 0.9 * math.sin(17 * a) - 0.1, int(17 * a / math.tau + 0.25) % 3

    def on_chess(self, d):
        t, a = self.polar(d)
        j = int(t / 0.262)
        n = max(3, 3 * round(24 * math.sin(max(0.13, 0.262 * (j + 0.5))) / 3))
        i = int((a / math.tau % 1.0) * n)
        return -0.8 * ((i + j) % 2), (i + j) % 3

    def on_spiral(self, d):
        t, a = self.polar(d)
        v = (3 * a / math.tau + 1.9 * t) % 3
        return 0.6 - 1.5 * (v % 1.0), int(v)

    def on_peaks(self, d):
        h = 1 - 1.5 * abs(float(self.soft(d)))
        return max(-1.0, min(1.0, 1.5 * h - 0.6)), 0 if h > 0.45 else 1 if h > -0.35 else 2

    def on_pools(self, d):
        i, _, edge = self.plots(d)
        if i % 3 == 0:
            return (-0.1, 2) if edge < 0.07 else (-1, 0)
        return -0.1 + 0.1 * float(self.fine(d)), 1 if i % 3 == 1 else 2

    def on_canyon(self, d):
        h = max(-1.0, min(0.6, 3.4 * float(self.soft(d))))
        return h, 0 if h >= 0.6 else 2 if h <= -1 else 1 if math.floor(h * 5) % 2 else 3

    def on_plaid(self, d):
        x, y = math.sin(9 * float(d @ self.f)), math.sin(9 * float(d @ self.s))
        return -0.3 + 0.35 * (x + y), 3 if x > 0.88 or y > 0.88 else 0 if x * y > 0.12 else 1 if x > y else 2

    def on_meadow(self, d):
        v = float(self.soft(d))
        return max(-1.0, min(1.0, -0.3 + 0.6 * float(self.fine(d)) * 0.6 + 0.3 * v)), 0 if v > 0.45 else 1 if v > -0.4 else 2

    def on_streets(self, d):
        (t, a), n = self.polar(d), 14
        x, y = t / 0.33, a / math.tau * n                                 # ring roads, and lanes out from the middle
        block = int(x) + 2 * int(y % n)
        x, y = x % 1.0, y % 1.0
        return (-0.8, 3) if x < 0.24 or y < 0.2 else (0.2, block % 3)

    def on_wheel(self, d):
        t, a = self.polar(d)
        k = int((a / math.tau % 1.0) * 12)
        return -0.75 * (k % 2) + 0.2 * math.sin(6 * t), k % 3

    def on_scales(self, d):
        t, a = self.polar(d)
        j = t / 0.24
        n = max(4, round(20 * math.sin(max(0.1, t))))
        bow = abs(((a / math.tau * n + 0.5 * (int(j) % 2)) % 1.0) - 0.5)
        v = (j + 1.1 * bow) % 1.0
        return 0.7 - 1.5 * v, int(j + 1.1 * bow) % 3

    # ── things ──
    def thing(self, w, d, t, _k=0):
        t = W.unit(t - d * (t @ d))
        self.grow(w, d * self.rise(d), d, t, np.cross(d, t), self.teams[1], self.teams[2])

    def scatter(self, w, clear_of, n=90):
        """And what grows here, evenly over the rest of the ground, wherever it is out of a camera's way."""
        for k, d in enumerate(W.fibonacci(n) @ self.turn.T):
            if d @ self.up < 0.75 and clear_of(d * 540, 96):
                self.thing(w, d, self.up + self.f * 0.3, k)

    def thing_cactus(self, w, c, u, t, s, a, b):
        for h in range(3):
            ring(w, "tree1", c + u * (22 + 36 * h), u, t, 17, 5, 34, 12, a)
        for e in (-1, 1):
            w.plate(c + s * 38 * e + u * (56 + 12 * e), u, s, (16, 15, 40), a)
            w.plate(c + s * 58 * e + u * (80 + 12 * e), s, u, (17, 16, 42), a)
        w.plate(c + u * 122, u, t, (24, 13, 24), b)

    def thing_pine(self, w, c, u, t, s, a, b):
        w.part = "tree1"
        w.plate(c + u * 9, t, u, (14, 14, 18), W.BLUE)
        for h in range(4):
            ring(w, "tree1", c + u * (36 + 27 * h), u, t, 42 - 10 * h, 7 - h, 31, 11, a, 0.75, 0.5 * (h % 2))

    def thing_palm(self, w, c, u, t, s, a, b):
        w.part = "tree1"
        for h in range(4):
            w.plate(c + u * (17 + 33 * h) + t * 3.5 * h * h, W.unit(t - u * 0.2 * h), W.unit(u + t * 0.2 * h), (19 - 2 * h, 17 - 2 * h, 32), b)
        for j in range(7):
            q = math.tau * j / 7
            o = t * math.cos(q) + s * math.sin(q)
            w.plate(c + u * 140 + t * 34 + o * 34, W.unit(u + o * 0.35), W.unit(o - u * 0.35), (17, 8, 52), a)

    def thing_mushroom(self, w, c, u, t, s, a, b):
        ring(w, "tree1", c + u * 26, u, t, 13, 5, 50, 9, W.BLUE)
        ring(w, "tree1", c + u * 60, u, t, 44, 9, 34, 12, a, 0.8)
        w.plate(c + u * 78, u, t, (44, 13, 44), b)

    def thing_stones(self, w, c, u, t, s, a, b):
        w.part = "tree1"
        for h, (r, lean) in enumerate(((54, 0), (42, 9), (33, -6), (22, 5))):
            w.plate(c + u * (14 + 25 * h) + s * lean, W.unit(u + s * 0.01 * lean), W.unit(t + s * 0.4 * h), (r, 22, r * 1.25), (a, b)[h % 2])

    def thing_reeds(self, w, c, u, t, s, a, b):
        w.part = "tree1"
        for j in range(8):
            q = 2.4 * j
            o = t * math.cos(q) + s * math.sin(q)
            v = W.unit(u + o * 0.22)
            tall = 70 + 13 * (j % 4)
            w.plate(c + o * (8 + 4 * j) + v * tall / 2, o, v, (8, 7, tall), a)
            if j % 2 == 0:
                w.plate(c + o * (8 + 4 * j) + v * (tall + 13), o, v, (14, 13, 24), b)

    def thing_parasol(self, w, c, u, t, s, a, b):
        w.part = "tree1"
        w.plate(c + u * 43, t, u, (9, 9, 84), W.BLUE)
        for j in range(8):
            q = math.tau * j / 8
            o = t * math.cos(q) + s * math.sin(q)
            w.plate(c + u * 98 + o * 33, W.unit(u + o * 0.55), np.cross(u, o), (50, 8, 26), (a, b)[j % 2])

    def thing_haystack(self, w, c, u, t, s, a, b):
        for h, r in enumerate((44, 42, 33, 19)):
            ring(w, "tree1", c + u * (15 + 24 * h), u, t, r, (8, 8, 7, 5)[h], 25, 13, a, (0, 0.15, 0.6, 1.1)[h], 0.5 * (h % 2))

    def thing_lamp(self, w, c, u, t, s, a, b):
        w.part = "tree1"
        w.plate(c + u * 7, u, t, (34, 13, 34), W.BLUE)
        w.plate(c + u * 76, t, u, (10, 10, 124), W.BLUE)
        ring(w, "tree1", c + u * 156, u, t, 17, 6, 32, 7, a)
        ring(w, "tree1", c + u * 181, u, t, 15, 6, 25, 7, b, 1.0)

    def thing_flag(self, w, c, u, t, s, a, b):
        w.part = "tree1"
        w.plate(c + u * 82, t, u, (9, 9, 164), W.BLUE)
        for j in range(3):
            w.plate(c + u * (140 - 3 * j) + s * (21 + 29 * j), W.unit(t + s * 0.45 * (-1) ** j), W.unit(s - t * 0.45 * (-1) ** j), (46, 6, 30), (a, b)[j % 2])

    def thing_snowman(self, w, c, u, t, s, a, b):
        for up, r, n in ((26, 31, 8), (72, 23, 7), (108, 16, 6)):
            for e in (-1, 1):
                ring(w, "tree1", c + u * (up + 0.4 * r * e), u, t, 0.86 * r, n, 0.86 * r, 9, a, 0.5 * e)
        w.plate(c + u * 130, u, t, (44, 6, 44), b)
        w.plate(c + u * 145, u, t, (26, 21, 26), b)

    def thing_boat(self, w, c, u, t, s, a, b):
        w.part = "tree1"
        for e in (-1, 1):
            w.plate(c + u * 20 + s * 19 * e, W.unit(s * e - u * 0.55), t, (32, 8, 82), a)
        w.plate(c + u * 9, u, t, (24, 8, 74), a)
        w.plate(c + u * 82, t, u, (8, 8, 118), W.BLUE)
        for h in range(3):
            w.plate(c + u * (54 + 28 * h) + t * (28 - 7 * h), s, t, (26, 6, 46 - 14 * h), b)

    def thing_spikes(self, w, c, u, t, s, a, b):
        w.part = "tree1"
        for j in range(6):
            q = math.tau * j / 6
            o = t * math.cos(q) + s * math.sin(q)
            v = W.unit(u + o * (0.55 if j else 0.0))
            tall = 128 if j == 0 else 66 + 11 * (j % 3)
            w.plate(c + o * (0 if j == 0 else 15) + v * tall / 2, o, v, (21, 17, tall), (a, b)[j % 2])

    def thing_flower(self, w, c, u, t, s, a, b):
        w.part = "tree1"
        w.plate(c + u * 52, t, u, (10, 10, 104), W.BLUE)
        v = W.unit(u * 0.8 + t)
        x = np.cross(v, s)
        for j in range(7):
            q = math.tau * j / 7
            o = s * math.cos(q) + x * math.sin(q)
            w.plate(c + u * 122 + o * 34, v, o, (26, 8, 38), a)
        w.plate(c + u * 122 + v * 5, v, s, (27, 13, 27), b)

    def thing_balloon(self, w, c, u, t, s, a, b):
        w.part = "tree1"
        w.plate(c + u * 62, t, u, (4, 4, 124), W.BLUE)
        for up, r, lean in ((142, 25, -0.7), (166, 34, 0.0), (190, 25, 0.8)):
            ring(w, "tree1", c + u * up, u, t, r, 7, 26, 8, a, lean)
        w.plate(c + u * 204, u, t, (26, 8, 26), b)

    def thing_sign(self, w, c, u, t, s, a, b):
        w.part = "tree1"
        w.plate(c + u * 66, t, u, (11, 11, 132), W.BLUE)
        for h, e in ((58, -1), (86, 1), (114, -1)):
            w.plate(c + u * h + s * 24 * e + t * 9, W.unit(t + s * 0.3 * e), W.unit(s - t * 0.3 * e), (21, 7, 66), (a, b)[h % 4 // 2])

    def thing_barrels(self, w, c, u, t, s, a, b):
        for x, h in ((-25, 0), (25, 0), (0, 46)):
            ring(w, "tree1", c + s * x + u * (23 + h), u, t, 19, 6, 42, 8, a if h == 0 else b)
            w.plate(c + s * x + u * (45 + h), u, t, (26, 5, 26), W.BLUE)

    def thing_topiary(self, w, c, u, t, s, a, b):
        w.part = "tree1"
        w.plate(c + u * 12, u, t, (36, 24, 36), b)
        w.plate(c + u * 42, t, u, (10, 10, 36), W.BLUE)
        for up, r, n, lean in ((60, 21, 6, -0.9), (80, 30, 8, 0.0), (100, 21, 6, 0.9)):
            ring(w, "tree1", c + u * up, u, t, r, n, 25, 10, a, lean)
        w.plate(c + u * 112, u, t, (22, 9, 22), a)

    # ── homes ──
    def home(self, w, p, d, t, _k=0):
        t = W.unit(t - d * (t @ d))
        self.build(w, p, d, t, np.cross(d, t), self.teams[2], self.teams[0])

    def walls(self, w, c, u, t, s, hue, wide, deep, tall, foot=0.0):
        w.part = "house"
        for e in (-1, 1):
            w.plate(c + u * (foot + tall / 2) + s * wide / 2 * e, s, t, (tall, 8, deep), hue)
            w.plate(c + u * (foot + tall / 2) + t * (deep / 2 - 5) * e, t, s, (tall, 8, wide - 12), hue)

    def door(self, w, c, u, t, hue, out, foot=0.0):
        w.part = "door"
        w.plate(c + u * (foot + 20) + t * out, t, u, (19, 6, 36), hue)

    def home_cottage(self, w, c, u, t, s, a, b):
        self.walls(w, c, u, t, s, a, 64, 84, 48)
        w.part = "roof"
        for e in (-1, 1):
            w.plate(c + u * 68 + s * 21 * e, W.unit(u + s * 0.75 * e), t, (54, 8, 96), b)
        w.plate(c + u * 96 - t * 22 + s * 17, t, u, (14, 14, 34), W.BLUE)
        self.door(w, c, u, t, b, 44)

    def home_tent(self, w, c, u, t, s, a, b):
        for h, (r, wide, lean) in enumerate(((46, 40, 0.15), (33, 48, 1.1), (14, 34, 0.7))):
            for j in range(8):
                q = math.tau * (j + 0.5) / 8
                o = t * math.cos(q) + s * math.sin(q)
                w.part = "roof"
                w.plate(c + u * (20, 56, 88)[h] + o * r, W.unit(o + u * lean), np.cross(u, o), (wide, 7, math.tau * r / 8 * 0.95), (a, b)[j % 2])
        w.plate(c + u * 126, t, u, (6, 6, 36), W.BLUE)
        w.plate(c + u * 137 + s * 13, t, s, (13, 5, 22), b)

    def home_dome(self, w, c, u, t, s, a, b):
        for h, (up, r, lean) in enumerate(((16, 48, 0.1), (45, 42, 0.45), (68, 27, 1.1))):
            ring(w, "house", c + u * up, u, t, r, 9 - h, 31, 9, a, lean, 0.5 * (h % 2))
        w.plate(c + u * 80, u, t, (28, 8, 28), b)
        for e in (-1, 1):
            w.part = "door"
            w.plate(c + u * 18 + t * 64 + s * 17 * e, s, t, (34, 8, 24), b)
        w.plate(c + u * 39 + t * 64, u, t, (42, 8, 24), b)

    def home_tower(self, w, c, u, t, s, a, b):
        for h in range(4):
            ring(w, "house", c + u * (21 + 41 * h), u, t, 29, 6, 39, 9, a if h % 2 == 0 else W.BLUE)
        ring(w, "roof", c + u * 183, u, t, 29, 7, 34, 7, b, 0.8)
        ring(w, "roof", c + u * 212, u, t, 14, 5, 28, 6, b, 0.6)
        self.door(w, c, u, t, b, 38)

    def home_stilts(self, w, c, u, t, s, a, b):
        for e in (-1, 1):
            for z in (-1, 1):
                w.part = "window"
                w.plate(c + u * 32 + s * 24 * e + t * 28 * z, s, u, (9, 9, 64), W.BLUE)
        w.part = "house"
        w.plate(c + u * 68, u, t, (82, 8, 104), b)
        self.walls(w, c, u, t, s, a, 54, 66, 40, 72)
        w.part = "roof"
        for e in (-1, 1):
            w.plate(c + u * 127 + s * 21 * e, W.unit(u + s * 0.6 * e), t, (52, 8, 88), b)
        for h in range(4):
            w.part = "door"
            w.plate(c + u * (12 + 15 * h) + t * (88 - 9 * h), t, s, (6, 6, 26), W.BLUE)

    def home_mill(self, w, c, u, t, s, a, b):
        for h, r in enumerate((36, 32, 27, 23)):
            ring(w, "house", c + u * (18 + 34 * h), u, t, r, 7, 32, 8, a, 0.12)
        ring(w, "roof", c + u * 146, u, t, 16, 6, 28, 8, b, 0.9)
        for j in range(4):
            o = W.unit(u * math.cos(math.tau * j / 4 + 0.4) + s * math.sin(math.tau * j / 4 + 0.4))
            w.part = "door"
            w.plate(c + u * 124 + t * 40 + o * 48, W.unit(t + np.cross(o, t) * 0.25), o, (22, 5, 76), (b, W.BLUE)[j % 2])

    def home_caravan(self, w, c, u, t, s, a, b):
        self.walls(w, c, u, t, s, a, 50, 92, 46, 20)
        w.part = "roof"
        for x, lean in ((-24, -0.7), (0, 0.0), (24, 0.7)):
            w.plate(c + u * (91 - 0.02 * x * x) + s * x, W.unit(u + s * lean), t, (22, 7, 98), b)
        for z in (-1, 1):
            for e in (-1, 1):
                w.part = "door"
                w.plate(c + u * 13 + t * 26 * z + s * 31 * e, s, u, (25, 8, 25), W.BLUE)

    def home_lighthouse(self, w, c, u, t, s, a, b):
        for h, r in enumerate((31, 28, 25, 22, 20)):
            ring(w, "house", c + u * (17 + 33 * h), u, t, r, 6, 31, 9, (a, b)[h % 2], 0.08)
        w.part = "window"
        w.plate(c + u * 170, u, t, (58, 6, 58), W.BLUE)
        ring(w, "roof", c + u * 192, u, t, 17, 5, 28, 6, a)
        ring(w, "roof", c + u * 219, u, t, 14, 5, 22, 6, b, 1.0)

    def home_shop(self, w, c, u, t, s, a, b):
        self.walls(w, c, u, t, s, a, 88, 62, 88)
        w.part = "roof"
        w.plate(c + u * 94, u, s, (76, 9, 100), b)
        for j in range(5):
            w.plate(c + u * 52 + t * 45 + s * (18 * j - 36), W.unit(u + t * 0.6), W.unit(t - u * 0.6), (17, 6, 32), (b, W.BLUE)[j % 2])
        self.door(w, c, u, t, b, 33)

    def home_barn(self, w, c, u, t, s, a, b):
        self.walls(w, c, u, t, s, a, 86, 112, 50)
        for e in (-1, 1):
            w.part = "roof"
            w.plate(c + u * 66 + s * 39 * e, W.unit(u * 0.6 + s * e), t, (40, 8, 118), b)
            w.plate(c + u * 90 + s * 16 * e, W.unit(u + s * 0.35 * e), t, (36, 8, 118), b)
            w.part = "door"
            w.plate(c + u * 23 + t * 58 + s * 12 * e, t, u, (21, 6, 42), W.BLUE)
