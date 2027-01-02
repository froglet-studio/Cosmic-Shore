"""The biggest ship in the world coming in for the first time, with every fire boat in the city squirting water over her.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "shehasnotputafootwrong"
SEED = 4391
NAME = "Nothing Is on Fire"
DESCRIPTION = "Nothing is on fire. It is how they say hello. There are eleven of them, and they are all going at once, straight up, and there is a rainbow over the third funnel. Everybody with an office on that side has stopped work. Down at the front there is a very small tug with her nose against the side, doing all of it, and getting extremely wet."
ORIGIN = {
    "maker": "somebody who said they could do it in under four days",
    "today": "one ship, and eleven fire boats",
    "needs": "water",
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
    x, z = flat(d)
    return R + (4 if abs(z) < 330 or d @ UP < -0.2 else 26)


def wide(x):
    """how wide she is there"""
    if x > 120:
        return 52 * max(0.03, 1 - ((x - 120) / 235) ** 1.8)
    return 52 * (1 - 0.35 * smooth(-200, -340, x) ** 2)


def ship(w):
    w.part = "hull"
    n = 17
    for i in range(n):
        x = -330 + 680 * (i + 0.5) / n
        for h in range(6):
            y = -92 + 29 * h
            d = W.unit(G(x, y, 0))
            if (G(x, y, 0)) @ d < R - 18:
                continue
            a, b = wide(x - 20), wide(x + 20)
            k = 0.86 + 0.14 * h / 5
            for g in (-1, 1):
                v = W.unit(F * 40 + S * g * (b - a))
                m = W.unit(np.cross(UP, v)) * (1 if np.cross(UP, v) @ S * g > 0 else -1)
                w.plate(G(x, y, g * wide(x) * k), W.unit(m - UP * 0.08), v, (28, 7, 39), C if h == 0 else (W.BLUE if h == 5 else B))
    w.part = "porthole"
    for g in (-1, 1):
        for i in range(24):
            x = -300 + 23 * i
            w.plate(G(x, 25, g * (wide(x) * 0.98 + 6)), S, F, (8, 4, 8), A)
    w.part = "deck"
    for i in range(15):
        x = -308 + 44 * i
        w.plate(G(x, 72, 0), UP, F, (2 * wide(x) - 10, 6, 42), C if i % 2 else W.BLUE)
    # everybody is on this bit, on the side with the view, and she is leaning
    for h, (a, b, z) in enumerate(((-262, 146, 43), (-236, 128, 37), (-206, 112, 30))):
        y = 88 + 27 * h
        m = round((b - a) / 34)
        w.part = "cabin"
        for i in range(m):
            x = a + (b - a) * (i + 0.5) / m
            for g in (-1, 1):
                w.plate(G(x, y, z * g), S, F, (23, 5, (b - a) / m * 0.95), W.BLUE)
            w.plate(G(x, y + 13, 0), UP, F, (2 * z + 14, 4, (b - a) / m * 0.95), B if h % 2 else W.BLUE)
        for x in (a, b):
            w.plate(G(x, y, 0), F, S, (23, 5, 2 * z - 6), W.BLUE)
        w.part = "glass"
        for i in range(2 * m):
            x = a + (b - a) * (i + 0.5) / (2 * m)
            for g in (-1, 1):
                w.plate(G(x, y + 1, (z + 6) * g), S, F, (10, 4, 11), A)
    w.part = "bridge"
    w.plate(G(94, 184, 0), F, S, (25, 26, 92), W.BLUE)
    for k in range(6):
        w.plate(G(110, 187, 14 * (k - 2.5)), F, UP, (11, 4, 12), A)
    w.part = "funnel"
    for k, x in enumerate((-156, -58, 40)):
        lean = W.unit(UP - F * 0.17)
        for h in range(5):
            hoop(w, G(x, 188, 0) + lean * 26 * h, lean, F, 30, 13, 25, 7, (B,) if h == 4 else (C,), off=0.5 * (h % 2), flat=0.72)
        w.part = "steam"
        for h in range(4):
            hoop(w, G(x - 34 - 30 * h, 332 + 15 * h, 9 * math.sin(h + k)), W.unit(-F + UP * 0.4), UP, 11 + 5 * h, 6, 18, 5, (W.BLUE,))
        w.part = "funnel"
    w.part = "mast"
    for x, tall in ((196, 210), (-286, 170)):
        for h in range(3):
            stick(w, G(x, 76 + tall * h / 3, 0), G(x - 6 * h, 76 + tall * (h + 1) / 3, 0), 7 - h, 7 - h, C)
    w.part = "flag"                                               # every one that they had
    for k in range(17):
        t = (k + 0.5) / 17
        p = G(190 - 128 * t, 280 + 40 * t - 34 * math.sin(math.pi * t), 0)
        w.plate(p - UP * 10, S, UP, (9, 3, 17), (A, B, C)[k % 3])
    for k in range(20):
        g = 1 if k % 4 else -1
        x = -284 + 25 * k
        if x > 154:
            x = 160 + 9 * (k - 17)
        person(w, G(x, 75 if abs(x + 55) > 210 else 103, g * (wide(x) - 9 if abs(x + 55) > 210 else 47)), UP, S * g, (A, C, B)[k % 3], W.BLUE, ((2.4, 2.8), (0.5, 2.5))[k % 2], 0.34)


def boats(w):
    n = 0
    for g in (-1, 1):
        for k in range(5):
            n += 1
            x, z = -300 + 146 * k + 18 * g, 190 * g + 12 * math.sin(2 * k)
            d, f, s = axes(x, z)
            c = d * (R + 10)
            w.part = "boat"
            for m in range(3):
                for q in (-1, 1):
                    w.plate(c + f * 27 * (m - 1) + s * q * (15 - 7 * (m == 2)) + d * 7, W.unit(s * q - d * 0.4), W.unit(f - s * q * 0.4 * (m == 2)), (19, 5, 27), C)
            w.plate(c + d * 16, d, f, (25, 4, 72), W.BLUE)
            w.part = "wheelhouse"
            w.plate(c + d * 31 - f * 6, d, f, (19, 25, 24), C)
            w.plate(c + d * 49 - f * 16, d, f, (9, 18, 9), W.BLUE)
            w.part = "water"                                      # hello
            for j, (aim, high) in enumerate(((0.0, 215), (0.34, 170), (-0.34, 170))):
                a = c + d * 40 + f * (9 * (j - 1) + 18)
                far = (178, 118, 118)[j]
                v = W.unit(-S * g + F * aim)
                m = 11
                pts = [a + v * far * i / m + UP * 4 * high * (i / m) * (1 - i / m) * 1.0 for i in range(m + 1)]
                stop = m if j else 7                              # those two meet over the top
                for i in range(stop):
                    p, q = pts[i], pts[i + 1]
                    r = 6 + 0.9 * i
                    w.plate((p + q) / 2, W.unit(np.cross(q - p, F + S * 0.2)), W.unit(q - p), (r, r, np.linalg.norm(q - p) * 0.93), W.BLUE if (i + j) % 4 else A)
    w.part = "rainbow"
    for j, hue in enumerate((C, A, B)):
        r = 262 - 17 * j
        for i in range(17):
            q = math.pi * (i + 0.5) / 17
            u = S * math.cos(q) + UP * math.sin(q)
            w.plate(G(-156, 150, 0) + u * r, F, np.cross(u, F), (14, 5, math.pi * r / 17 * 0.95), hue)


def tug(w):
    # she is the one who is doing it
    d, f, s = axes(316, 84)
    f = W.unit(-S - F * 0.4)
    f = W.unit(f - d * (f @ d))
    s = np.cross(d, f)
    c = d * (R + 12)
    w.part = "boat"
    for m in range(3):
        for q in (-1, 1):
            w.plate(c + f * 27 * (m - 1) + s * q * (21 - 8 * (m == 2)) + d * 9, W.unit(s * q - d * 0.4), W.unit(f - s * q * 0.4 * (m == 2)), (25, 6, 27), A)
    w.plate(c + d * 20, d, f, (36, 5, 76), W.BLUE)
    w.part = "wheelhouse"
    w.plate(c + d * 38, d, f, (25, 32, 28), A)
    hoop(w, c + d * 66 - f * 26, d, f, 9, 7, 44, 4, (C, W.BLUE))
    person(w, c + d * 22 + f * 28, d, -f, C, C, (2.7, 0.4), 0.5)


def city(w):
    def clear(d, x, z):
        return abs(z) < 372

    def put(k, d, x, z):
        f = turned(d, -S if z > 0 else S)
        c = d * (rise(d) + 2)
        tall = (110, 190, 74, 236, 148)[k % 5]
        hue = (C if z > 0 else A)
        m = round(tall / 37)
        w.part = "tower"
        for h in range(m):
            r = 27 - 5 * (h > m / 2)
            hoop(w, c + d * (tall * (h + 0.5) / m), d, f, r, 4, tall / m * 0.95, 7, (hue, W.BLUE) if h % 2 else (hue,))
        if k % 5 == 3:
            w.part = "mast"
            stick(w, c + d * tall, c + d * (tall + 62), 7, 7, W.BLUE)
        else:
            w.part = "top"
            w.plate(c + d * (tall + 4), d, f, (40, 6, 40), B)
    spread(w, 210, clear, put)
    w.part = "pier"
    for g in (-1, 1):
        for k in range(16):
            x = 230 * (k - 7.5)
            d, f, s = axes(x, 306 * g)
            w.plate(d * (R + 20), d, s, (74, 15, 104), B if k % 2 else W.BLUE)


def water(w):
    def paint(d, i, h):
        x, z = flat(d)
        if abs(z) < 330:
            return ("sea", (A if d @ UP > -0.4 else B) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 4 == 0 and d @ UP < 0.4, 0)
        return ("land", (C if z > 0 else B), (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    ship(w)
    boats(w)
    tug(w)
    city(w)
    water(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ship(w)
    boats(w)
    tug(w)
    city(w)
    water(w)
    core(w)
    air.fill(w, "anchor", "flags", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "hat", "arm", "man", "porthole", "glass", "flag", "mast", "bridge", "funnel", "steam", "cabin", "deck", "hull", "wheelhouse", "boat", "water", "rainbow", "top", "tower", "pier", "sea", "land", "core", "core")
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
    "whole": look(F * 620 + S * 900 + UP * 860, UP * 560, 104, UP),
    "bow": look(G(460, 150, 130), G(0, 130, 0), 104, UP),
    "water": look(G(300, 236, 104), G(-150, 190, 0), 104, UP),
    "side": look(G(120, 60, 220), G(-60, 130, 0), 104, UP),
    "back": look(G(-420, 260, -60), G(0, 170, 0), 104, UP),
    "far": look(-F * 760 - S * 860 + UP * 640, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Swimmingbaths", "cytoplasm": ("Treasurefleet", "clumps"), "sky": "Nursery"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Halimeda", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MermaidCup", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fregata", "Mass", 4), ("Porpita", "Time", 4), ("BoxJelly", "Space", 4), ("Solaster", "Charge", 4), ("Torpedo", "Charge", 4))]
HIVES = []
