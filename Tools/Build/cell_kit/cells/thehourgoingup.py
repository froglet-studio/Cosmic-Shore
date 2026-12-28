"""A black hill that is still smoking, and people in orange suits coming down it on planks.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thehourgoingup"
SEED = 4258
NAME = "An Hour Up and a Minute Down"
DESCRIPTION = "A black hill that is still smoking, and people in orange suits coming down it on planks. You have to carry the plank up yourself, and it takes an hour, and it is hot through your shoes. It is all made of little bits, like walking up breakfast. Then you sit on it, and they tell you to keep your mouth shut, and that is the whole of the lesson. There is grit in everything for a week. Nobody has ever once gone back up straight away, and everybody says that they are going to."
ORIGIN = {
    "maker": "a hill, some of the time",
    "today": "ash, and a plank",
    "needs": "one thing to say, which is mouth shut",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.90, 0.16, 0.38])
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


CRATER = 0.24
TALL = 300.0
FOOT = 1.28


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    a = math.atan2(d @ S, d @ F)
    if q < CRATER:
        return R + TALL - 150 * (1 - (q / CRATER) ** 2) + 0.0
    x = min(1.0, max(0.0, (FOOT - q) / (FOOT - CRATER)))
    return R + 1 + TALL * x ** 1.35 + (1 - x) * min(1.0, max(0.0, (q - 0.9) * 2)) * 13 * (1 + math.sin(5 * a + 7 * q))


def on(a, q, h=0.0):
    d = spot(a, q)
    return d * (rise(d) + h)


def frame(a, q, b, p, h):
    c = on(a, q, h)
    f = W.unit(on(b, p, h) - c)
    d = W.unit(c)
    s = W.unit(np.cross(d, f))
    return c, W.unit(np.cross(f, s)), f


def slider(w, a, q, k, hue, spray=9):
    # you sit on it, and keep your mouth shut
    c, d, f = frame(a, q, a, q + 0.05, 6)
    s = np.cross(d, f)

    def at(x, z, h):
        return c + (f * x + s * z + d * h) * k
    w.part = "plank"
    w.plate(at(0, 0, 5), d, f, (34 * k, 7 * k, 104 * k), W.BLUE)
    w.plate(at(62, 0, 14), W.unit(d - f * 0.6), W.unit(f + d * 0.6), (34 * k, 7 * k, 28 * k), W.BLUE)
    w.part = "rider"
    lean = W.unit(d - f * 0.45)
    w.plate(at(-14, 0, 20), d, f, (32 * k, 18 * k, 28 * k), hue)
    for m in (-1, 1):
        w.plate(at(24, m * 10, 21), d, f, (13 * k, 13 * k, 50 * k), hue)
        w.plate(at(50, m * 11, 25), f, d, (12 * k, 10 * k, 22 * k), B)
        stick(w, at(-20, m * 20, 58), at(34, m * 13, 40), 9 * k, 9 * k, hue)
    w.plate(at(-22, 0, 50), W.unit(f + d * 0.45), lean, (34 * k, 19 * k, 40 * k), hue)
    w.part = "helmet"
    w.plate(at(-32, 0, 84), f, d, (22 * k, 23 * k, 24 * k), W.BLUE)
    w.plate(at(-19, 0, 85), f, d, (21 * k, 5 * k, 10 * k), A)
    w.part = "ash"
    for j in range(spray):
        for m in (-1, 1):
            g = 46 + 21 * j
            w.plate(at(-g, m * (22 + 7 * j), 10 + 7 * j + 4 * (j % 2)), W.unit(d + s * m * 0.7), W.unit(-f + s * m * 0.5 + d * 0.5), ((15 + 1.6 * j) * k, 7 * k, (17 + 1.6 * j) * k), B if j % 3 else W.BLUE)


def riders(w):
    slider(w, 0.12, 0.80, 1.9, C, 10)
    for i, (a, q) in enumerate(((0.62, 0.55), (-0.40, 0.98), (-0.72, 0.52), (1.05, 0.92), (-1.12, 0.86), (0.72, 1.12))):
        slider(w, a, q, 1.05, C, 8)
    for a, q in ((0.12, 0.66), (0.62, 0.45), (-0.40, 0.86), (-0.72, 0.42), (1.05, 0.80), (-1.12, 0.74), (0.72, 1.0)):
        w.part = "track"
        x = q - 0.06
        while x > 0.31:
            c, d, f = frame(a, x, a, x + 0.04, 7)
            w.plate(c, d, f, (24, 8, 30), A)
            x -= 0.056


def climb(w):
    n = 58                                                        # it takes an hour
    for i in range(n):
        k = i / (n - 1)
        q = 1.26 - 0.94 * k
        a = math.pi + 0.95 * math.sin(k * 4.5 * math.pi)
        e = 1.26 - 0.94 * (k + 0.01)
        b = math.pi + 0.95 * math.sin((k + 0.01) * 4.5 * math.pi)
        c, d, f = frame(a, q, b, e, 3)
        up = W.unit(c)
        f = turned(up, f)
        s = np.cross(up, f)
        w.part = "path"
        w.plate(c + d * 1, d, W.unit(on(b, e) - on(a, q)), (40, 8, 30), W.BLUE)
        if i % 2 == 0:
            person(w, c + up * 9, up, f, C, B, (0.5, 0.5), 0.86)
            w.part = "plank"
            w.plate(c + up * 70 - f * 26, f, W.unit(up + s * 0.35), (29, 6, 96), A if i % 6 == 0 else W.BLUE)


def crater(w):
    top = R + TALL
    for i in range(26):
        a = math.tau * i / 26
        c = on(a, CRATER + 0.02, 14)
        d = W.unit(c)
        o = turned(d, spot(a, 1.5))
        w.part = "rim"
        w.plate(c, W.unit(d + o * 0.5), np.cross(d, o), (34, 24, 27), B)
    w.part = "fire"
    for i in range(24):
        a = 2.399963 * i
        q = 0.135 * math.sqrt((i + 0.5) / 24)
        d = spot(a, q)
        w.plate(d * (rise(d) + 34 + 9 * math.sin(3 * i)), turned(d, UP + S * 0.1), d, (17, 14, 38 + 14 * math.sin(2 * i)), C)
    w.part = "smoke"
    for h in range(8):
        c = UP * (top + 50 + 43 * h) + S * (3.2 * h * h) + F * (9 * math.sin(h))
        hoop(w, c, W.unit(UP + S * 0.1 * h), F, 30 + 13 * h, 8 + h, 30, 11, (W.BLUE, B) if h % 2 else (W.BLUE,), 0.3 * math.sin(2 * h))


def below(w):
    for i in range(96):
        z = 0.20 - 1.16 * (i + 0.5) / 96
        a = 2.399963 * i
        d = spot(a, math.acos(z))
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 1)
        if i < 9:
            person(w, c, d, f, (A, C, B)[i % 3], B, (2.5, 0.5) if i % 2 else (2.5, 2.5), 0.95)
        elif i % 7 == 3:
            w.part = "truck"
            w.plate(c + d * 34, s, f, (32, 46, 96), C)
            w.plate(c + d * 40 + f * 64, f, d, (44, 28, 44), W.BLUE)
            for m in (-1, 1):
                for x in (-30, 56):
                    w.plate(c + d * 12 + s * m * 25 + f * x, s, f, (23, 9, 23), B)
            for x in (-28, 6):
                w.plate(c + d * 62 + f * x, W.unit(d + s * 0.2), s, (28, 6, 60), A)
        elif i % 3 == 0:
            w.part = "crop"
            for g in range(3):
                for m in (-1, 0, 1):
                    w.plate(c + f * (36 * g - 36) + s * 32 * m + d * 14, W.unit(f + d * 0.3), d, (16, 9, 28), A)
        else:
            w.part = "tree"
            w.plate(c + d * 30, f, d, (13, 13, 58), B)
            for h in range(2):
                hoop(w, c + d * (76 + 32 * h), d, f, 31 - 9 * h, 7, 32, 10, (A,), 0.4 - 0.8 * h)


def hill(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        a = math.atan2(d @ S, d @ F)
        if q < CRATER:
            return ("mouth", C, False, 0)
        if q < FOOT:
            g = math.sin(7 * a + 1.2 * math.sin(3 * a)) + 0.4 * math.sin(9 * q)
            return ("cone", B if g > 0.42 else W.BLUE, False, 0)
        return ("fields", (A if (math.floor(a * 3) + math.floor(q * 4)) % 3 == 0 else C if (math.floor(a * 3) + math.floor(q * 4)) % 3 == 1 else W.BLUE), (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 56, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    riders(w)
    climb(w)
    crater(w)
    below(w)
    hill(w)
    core(w)
    air.fill(w, "lamp", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="barrel")
    land.first(w, "rider", "helmet", "plank", "man", "fire", "ash", "track", "path", "rim", "truck", "crop", "tree", "smoke", "mouth", "cone", "fields", "core")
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
    "whole": look(F * 760 + S * 520 + UP * 700, UP * 500, 104, UP),
    "rider": look(on(0.32, 1.16, 150), on(0.10, 0.72, 30), 104, UP),
    "down": look(on(-0.18, 0.38, 210), on(0.02, 1.12, 20), 104, UP),
    "mouth": look(UP * 1130 + F * 170, UP * 640, 104, F),
    "climb": look(on(math.pi - 0.2, 1.42, 280), on(math.pi, 0.66, 20), 104, UP),
    "far": look(-F * 780 + S * 640 + UP * 420, UP * 330, 104, UP),
}
PARTS = {"nucleus": "Basalt", "membrane": "Strata", "cytoplasm": ("Cinders", "streams"), "sky": "Volcanoes"}
FLORA = [
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "QuiverTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.32},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmeleon", "Charge", 4), ("Vinegaroon", "Time", 4), ("Protoceratops", "Space", 2), ("Kudu", "Mass", 2), ("Solifuge", "Space", 4))]
HIVES = []
