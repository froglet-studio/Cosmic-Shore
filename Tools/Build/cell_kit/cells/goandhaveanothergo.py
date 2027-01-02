"""Two hills made of wood and ice in a palace garden, facing one another, so that sliding down one of them leaves you at the bottom of the other.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "goandhaveanothergo"
SEED = 4470
NAME = "The Empress Wants Another Go"
DESCRIPTION = "There are not any hills here. It is flat for a thousand miles. So they have built two, out of whole trees, as high as the palace, with a stair up the back and a slope down the front, and thrown water down it until it froze like a window. You sit on a block of ice with some straw on it, or on somebody's knee. It is over before you have finished shouting. And then there you are at the foot of the other one, so you may as well. The Empress is sixty and has been down nineteen times. The ambassador is at the top and would like it to be known that he has a bad back."
ORIGIN = {
    "maker": "an empress with nothing else on this afternoon",
    "today": "whole trees, and water thrown down a slope",
    "needs": "a country without any hills",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.36])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


def ball(w, rows, size, hue, lift=0.0):
    """The core in courses; hue(lat, q) says what colour a place is."""
    w.part = "core"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = G0 * math.cos(lat)
        n = max(6, size * max(1, round(math.tau * r / 60 / size)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t, up = hue(lat, q)
            w.plate(d * (G0 - 14 + up), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / rows * 0.94, 9, math.tau * r / n * 0.94), t)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def dirn(q, t):
    """q round and t up, both as angles."""
    return W.unit(at(q, 1.0, t))


def ground(w, rise, rows, paint, turn=None):
    """Lay the whole ground in courses round `turn`, tilted to its own slope. paint(d, i, h) gives (part, team, sow, sink)."""
    up = Y if turn is None else W.unit(turn)
    e = W.tangent_pair(up)[0]
    g = np.cross(up, e)
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(t) * 560 / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = W.unit((e * math.cos(a) + g * math.sin(a)) * math.cos(t) + up * math.sin(t))
            got = paint(d, i, h)
            if got is None:
                continue
            part, team, sow, sink = got
            r = rise(d) - sink
            s = g * math.cos(a) - e * math.sin(a)
            v = np.cross(d, s)
            m = 0.02
            gs = (rise(W.unit(d + s * m)) - rise(W.unit(d - s * m))) / (2 * m * r)
            gv = (rise(W.unit(d + v * m)) - rise(W.unit(d - v * m))) / (2 * m * r)
            u = W.unit(d - s * gs - v * gv)
            along = W.unit(s - u * (s @ u))
            w.part = part
            w.plate(d * r, u, along, (math.pi * r / rows * 0.96 * min(1.5, math.sqrt(1 + gv * gv)), 14, math.tau * math.cos(t) * r / n * 0.95 * min(1.5, math.sqrt(1 + gs * gs))), team)
            if sow:
                w.sow(d * (r + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def smooth(a, b, x):
    k = min(1.0, max(0.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def set_up(d, r, toward):
    """Where to stand: the spot, up, forward, and right as you look forward."""
    u = W.unit(d)
    f = W.unit(toward - u * (toward @ u))
    return u * r, u, f, np.cross(u, f)


def block(w, c, u, f, size, team):
    """A box of four walls and a lid: size is across, high, deep, and c is the middle of its foot."""
    s = np.cross(u, f)
    a, h, b = size
    for z in (-1, 1):
        w.plate(c + s * z * (a / 2 - 5) + u * h / 2, s, f, (h * 0.96, 9, b - 22), team)
        w.plate(c + f * z * (b / 2 - 5) + u * h / 2, f, s, (h * 0.96, 9, a), team)
    w.plate(c + u * (h + 5), u, f, (a, 8, b), team)


def bar(w, a, b, n, th, team, other=None):
    """A straight thing from here to there."""
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    s = W.tangent_pair(v)[0]
    for i in range(n):
        w.plate(a + v * L * (i + 0.5) / n, s, v, (th, th, L / n * 0.93), team if other is None or i % 2 else other)


def turned(d, hint):
    """A way to look, lying flat on the ground at d."""
    return W.unit(hint - d * (hint @ d))


UP = Y
F, S = X, Z
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def at(x, z, h, t0=0.0):
    # x along the river, z across it, h above the water, all bent round the world
    t = t0 + x / (R + 40)
    q = z / (R + 40)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)
    return d * (R + h)


def axes(x, z, t0=0.0):
    d = W.unit(at(x, z, 0, t0))
    f = W.unit(at(x + 1, z, 0, t0) - at(x - 1, z, 0, t0))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def home(w, d, f, hue, tile, k, floors=1, glass=A):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    high = 50 * floors
    w.part = "window"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * 37 + s * g * 21 + d * (28 + 48 * h)) * k, f, d, (17 * k, 5 * k, 23 * k), glass)
    w.part = "house"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * g * 29 + d * (25 + 49 * h)) * k, f, s, (46 * k, 9 * k, 84 * k), hue)
            w.plate(c + (s * g * 40 + d * (25 + 49 * h)) * k, s, f, (46 * k, 9 * k, 47 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 23 + d * (high + 15)) * k, W.unit(d + f * g * 0.7), s, (56 * k, 9 * k, 100 * k), tile)


def spread(w, n, clear, put):
    # the rest of the world, evenly, keeping out of the way
    k = 0
    for v in W.fibonacci(n):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
        if clear(d, x, z):
            continue
        k += 1
        put(k, d, x, z)


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def on(x, z):
    """the ground there, and up"""
    d = W.unit(at(x, z, 0))
    return d * rise(d), d


BASE = R + 10.0


def G(x, y, z):
    """a flat floor, laid on the top of the world, so that what stands on it stands up straight"""
    return UP * (BASE + y) + F * x + S * z


def table(d, reach, down):
    """how high the ground is: level out to reach, and then down to the ball by an angle"""
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    e = math.atan2(reach, BASE)
    if t < e:
        return BASE / math.cos(t)
    top = BASE / math.cos(e)
    return R + 6 + (top - R - 6) * smooth(down, e, t)


class Bigger:
    """draws what it is given, k times as big, round c"""

    def __init__(self, w, c, k):
        self.w, self.c, self.k = w, c, k

    @property
    def part(self):
        return self.w.part

    @part.setter
    def part(self, name):
        self.w.part = name

    def plate(self, p, n, along, size, team):
        self.w.plate(self.c + (p - self.c) * self.k, n, along, tuple(x * self.k for x in size), team)


def rise(d):
    return table(d, 470, 1.0)


HT = 300.0
XT = 330.0                                                        # where the towers stand
LANE_ = 78.0                                                      # one slope each side of the middle


def slope(g, a):
    """a goes from the top of the tower to the far end. returns x and height"""
    x = g * (XT - 40 - a * 620)
    y = 10 + (HT - 14) * max(0.0, 1 - a / 0.66) ** 1.7
    return x, y


def ice(w):
    N = 26
    for g in (-1, 1):
        z0 = LANE_ * g
        for m in range(N):
            x0, y0 = slope(g, m / N)
            x1, y1 = slope(g, (m + 1) / N)
            p, q = G(x0, y0, z0), G(x1, y1, z0)
            v = W.unit(q - p)
            n = W.unit(np.cross(S, v))
            n = n if n @ UP > 0 else -n
            L = float(np.linalg.norm(q - p))
            w.part = "ice"
            for e in (-1, 1):
                w.plate((p + q) / 2 + S * 25 * e, n, v, (48, 10, L * 0.96), A if m % 6 else W.BLUE)
            w.part = "rail"
            for e in (-1, 1):
                w.plate((p + q) / 2 + S * 57 * e + n * 13, S, v, (30, 8, L * 0.96), C)
            if m % 3 == 1:
                w.part = "lantern"
                for e in (-1, 1):
                    w.plate((p + q) / 2 + S * 64 * e + UP * 42, F, UP, (5, 5, 40), W.BLUE)
                    w.plate((p + q) / 2 + S * 64 * e + UP * 70, F, UP, (14, 14, 17), B)
            if y0 > 60 and m % 2 == 0:                            # whole trees
                w.part = "trestle"
                for e in (-1, 1):
                    k = max(1, int((y0 - 14) / 70))
                    for h in range(k):
                        w.plate(G(x0, (y0 - 12) * (h + 0.5) / k, z0 + 44 * e), F, UP, (14, 14, (y0 - 12) / k * 0.95), B)
                stick(w, G(x0 + 9, 8, z0 - 40), G(x0 + 9, y0 - 22, z0 + 40), 9, 9, C)
                if y0 > 130:
                    stick(w, G(x0 - 9, y0 - 22, z0 - 40), G(x0 - 9, 8, z0 + 40), 9, 9, C)


def towers(w):
    for g in (-1, 1):
        z0 = LANE_ * g
        w.part = "top"
        for i in range(2):
            for j in range(3):
                w.plate(G(g * (XT - 4 + 46 * i), HT, z0 + 46 * (j - 1)), UP, F, (43, 9, 43), W.BLUE)
        w.part = "pavilion"
        c = G(g * (XT + 20), HT, z0)
        for a in (-1, 1):
            for b in (-1, 1):
                for h in range(2):
                    w.plate(c + F * 40 * a + S * 60 * b + UP * (30 + 48 * h), F, UP, (12, 12, 46), C)
        for m in range(6):
            r = (74, 62, 46, 34, 24, 12)[m]
            hoop(w, c + UP * (110 + 17 * m), UP, F, r, 9, 22, 8, (B if m % 2 else C,), tilt=(0.9, 0.7, 0.5, 0.4, 0.5, 0.9)[m])
        w.plate(c + UP * 228, F, UP, (7, 7, 44), W.BLUE)
        w.plate(c + UP * 238 + F * 20, S, F, (20, 4, 34), A)
        w.part = "leg"
        for a in (-1, 1):
            for b in (-1, 1):
                for h in range(4):
                    w.plate(c + F * 40 * a + S * 60 * b - UP * (HT - 6 - 72 * (h + 0.5) - 2), F, UP, (16, 16, 69), B)
        for h in range(4):
            for b in (-1, 1):
                a0, a1 = (-1, 1) if h % 2 else (1, -1)
                stick(w, c + F * 34 * a0 + S * 60 * b - UP * (HT - 8 - 72 * h), c + F * 34 * a1 + S * 60 * b - UP * (HT - 72 * h - 70), 9, 9, W.BLUE)
        w.part = "step"                                           # and a stair up the back
        for m in range(15):
            y = HT - 6 - 19.4 * m
            w.plate(G(g * (XT + 20), y, z0 + (84 + 9.0 * m) * g), UP, F, (12, 6, 60), W.BLUE if m % 2 else C)


def riders(w):
    n = 0
    for g in (-1, 1):
        z0 = LANE_ * g
        for m, a in enumerate((0.07, 0.20, 0.31, 0.43, 0.56, 0.72, 0.90)):
            x, y = slope(g, a)
            x2, y2 = slope(g, a + 0.02)
            v = W.unit(G(x2, y2, 0) - G(x, y, 0))
            nn = W.unit(np.cross(S, v))
            nn = nn if nn @ UP > 0 else -nn
            p = G(x, y, z0 + 14 * (-1) ** m) + nn * 14
            w.part = "block"
            w.plate(p, nn, v, (38, 17, 58), W.BLUE)
            for e in range(1 + m % 2):
                n += 1
                person(w, p + nn * 6 - v * 22 * e + v * 6, nn, v, (B, C, B, W.BLUE)[n % 4], (C, B, W.BLUE)[n % 3], ((2.6, 2.6), (2.4, 1.0), (1.2, 1.2))[n % 3], 0.74)
        c = G(g * (XT + 6), HT + 5, z0)
        person(w, c + S * 34, UP, -F * g, B, C, (0.5, 0.5), 0.9)
        person(w, c - S * 34, UP, -F * g, C, W.BLUE, (2.6, 0.5), 0.9)
        for m in range(7):
            y = HT - 6 - 19.4 * (2 * m)
            n += 1
            person(w, G(g * (XT + 20 + 9 * (-1) ** m), y + 6, z0 + (84 + 9.0 * (2 * m)) * g), UP, -S * g, (B, W.BLUE, C)[n % 3], (C, B)[n % 2], (0.6, 0.6), 0.62)


def palace(w):
    """as high as that"""
    w.part = "palace"
    for i in range(9):
        x = 76 * (i - 4)
        z = -372 + 0.00022 * x * x * 300 / 100
        big = i in (0, 4, 8)
        for h in range(3):
            y = 36 + 66 * h
            w.part = "column"
            w.plate(G(x - 37, y, z + 9), S, UP, (12, 13, 62), W.BLUE)
            w.part = "palace"
            w.plate(G(x - 21, y, z), S, UP, (17, 10, 62), B)
            w.plate(G(x + 21, y, z), S, UP, (17, 10, 62), B)
            w.plate(G(x, y + 26, z), S, F, (12, 10, 23), B)
            w.part = "pane"
            w.plate(G(x, y - 5, z - 2), S, UP, (23, 5, 46), C if (i + h) % 3 else A)
        w.part = "cornice"
        w.plate(G(x, 208, z + 6), UP, F, (30, 11, 73), W.BLUE)
        if big:
            w.part = "dome"
            for m in range(6):
                r = (26, 34, 35, 27, 15, 6)[m]
                hoop(w, G(x, 226 + 17 * m, z - 12), UP, F, r, 8, 18, 8, (C,), tilt=(-0.4, -0.1, 0.25, 0.6, 0.8, 0.3)[m])
            w.plate(G(x, 340, z - 12), F, UP, (6, 6, 34), W.BLUE)


def crowd(w):
    n = 0
    for k in range(60):
        x = -390 + 780 * ((k * 23) % 60) / 60
        z = (170 + 40 * (k % 5)) * (1 if k % 2 else -1)
        if math.hypot(x, z) > 440 or z < -320:
            continue
        n += 1
        person(w, G(x, 3, z), UP, W.unit(-S * (1 if z > 0 else -1) + F * 0.4 * math.sin(n)), (B, C, W.BLUE, A)[n % 4], (C, B, W.BLUE)[n % 3], ((0.4, 0.4), (2.6, 2.6), (0.4, 2.6))[n % 3], 0.74)
    w.part = "fire"
    for x in (-200, 0, 200):
        for m in range(5):
            a = 2 * math.pi * m / 5
            v = F * math.cos(a) + S * math.sin(a)
            w.plate(G(x, 14, 330) + v * 9, W.unit(v + UP * 0.6), UP, (9, 9, 34), C)
    w.part = "fir"
    for k in range(22):
        a = 2 * math.pi * (k + 0.5) / 22
        x, z = 446 * math.cos(a), 446 * math.sin(a)
        if z < -250 or abs(x) > 280:
            continue
        w.plate(G(x, 12, z), F, UP, (10, 10, 24), W.BLUE)
        for m in range(4):
            hoop(w, G(x, 34 + 23 * m, z), UP, F, 30 - 7 * m, 7, 27, 7, (B,), tilt=0.7)


def flat(w):
    def clear(d, x, z):
        return d @ UP > 0.60

    def put(k, d, x, z):
        if k % 2:
            w.part = "fir"
            c = d * rise(d)
            f = turned(d, F)
            w.plate(c + d * 12, f, d, (10, 10, 24), W.BLUE)
            for m in range(4):
                hoop(w, c + d * (34 + 23 * m), d, f, 30 - 7 * m, 7, 27, 7, (B,), tilt=0.7)
            return
        home(w, d, turned(d, UP), C if k % 4 else B, W.BLUE, 1.15, 1, C if k % 4 == 0 else A)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.66:
            return ("garden", W.BLUE if (i + h) % 4 == 0 else A, False, 0)
        return ("land", (W.BLUE, A, W.BLUE, C)[(i // 2 + h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(8 * lat) > -0.4 else (B, 0))


def build(w):
    riders(w)
    ice(w)
    towers(w)
    palace(w)
    crowd(w)
    flat(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    riders(w)
    ice(w)
    towers(w)
    palace(w)
    crowd(w)
    flat(w)
    core(w)
    air.fill(w, "sledge", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "hat", "arm", "man", "lantern", "block", "step", "rail", "trestle", "leg", "pavilion", "top", "ice", "pane", "column", "cornice", "dome", "palace", "fire", "fir", "window", "house", "roof", "garden", "land", "core", "core")
    room.open_starts(w)


def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}




SHOTS = {
    "whole": look(S * 900 - F * 260 + UP * 1080, UP * 620, 104, UP),
    "down": look(G(XT - 52, HT + 66, LANE_ - 6), G(-60, 20, LANE_ - 20), 104, UP),
    "side": look(G(20, 190, 330), G(0, 110, 0), 108, UP),
    "under": look(G(110, 60, LANE_ + 170), G(310, 170, LANE_), 108, UP),
    "up": look(G(-215, 84, LANE_ + 4), G(330, 260, LANE_), 104, UP),
    "far": look(-S * 640 + F * 700 + UP * 900, UP * 600, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Crazing", "cytoplasm": ("Freshpowder", "layers"), "sky": "Forthebirds"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bison", "Mass", 2), ("Colinus", "Time", 4), ("Megaloceros", "Charge", 2), ("Diplodocus", "Space", 2), ("Dimetrodon", "Time", 2))]
HIVES = []
