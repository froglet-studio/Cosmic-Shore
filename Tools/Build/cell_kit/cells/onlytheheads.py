"""Rows of heads sticking out of a hot black beach, each with a little umbrella, and ladies with shovels.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onlytheheads"
SEED = 4163
NAME = "She Will Dig You Out in Ten Minutes"
DESCRIPTION = "You lie down in the hole in your cotton dressing gown, with a towel on your head, and the lady shovels the beach over you until there is only your face. It is as hot as a bath, because of the volcano. It is also very heavy. You can hear your own heart. Then your nose itches. There is a clock on a pole, where everybody can see it, and there are forty of you, all in rows, looking at it. Go along between the heads, under the umbrellas, and up to have a look into the volcano that is doing it."
ORIGIN = {
    "maker": "a beach next to a volcano",
    "today": "forty holes, forty cotton dressing gowns, and a clock",
    "needs": "something for your nose",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.24], [0.92, 0.04, -0.39])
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


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def on(x, z):
    return W.unit(UP + F * x + S * z)


def brolly(w, c, u, f, lean, col, K=1.0):
    s = np.cross(u, f)
    v = W.unit(u + f * lean)
    w.part = "stick"
    for h in range(2):
        w.plate(c + v * (22 + 40 * h) * K, s, v, (6 * K, 6 * K, 38 * K), W.BLUE)
    t = c + v * 86 * K
    e1 = turned(v, f)
    e2 = np.cross(v, e1)
    w.part = "brolly"
    for j in range(8):
        g = math.tau * j / 8
        o = e1 * math.cos(g) + e2 * math.sin(g)
        w.plate(t + (o * 32 - v * 6) * K, W.unit(v + o * 0.42), W.unit(o - v * 0.42), (24 * K, 4 * K, 42 * K), col if j % 2 else W.BLUE)
    w.plate(t + v * 5 * K, v, e1, (18 * K, 6 * K, 18 * K), col)


def sleepers(w):
    """forty of you, looking at the clock"""
    k = 0
    for i in range(-3, 4):
        for j in range(-3, 4):
            x, z = 0.235 * i, 0.262 * j
            if abs(i) + abs(j) == 0 or math.hypot(x, z) > 0.86:
                continue
            d = on(x, z)
            f = turned(d, F)                                      # everybody's feet are towards the sea
            s = np.cross(d, f)
            c = d * (R + 1)
            HERE.append(d)
            w.part = "mound"
            for h in range(4):
                for m in (-1, 1):
                    w.plate(c + f * (h * 27 - 12) + s * m * 14 + d * (13 + 3 * (h in (1, 2))), W.unit(d + s * m * 0.65 + f * 0.25 * (h - 1.5) / 1.5), f, (31, 9, 26), B)
            for m in (-1, 1):
                w.part = "toes"                                   # she missed a bit
                if k % 5 == 0:
                    w.plate(c + f * 96 + s * m * 9 + d * 13, f, d, (13, 9, 20), W.BLUE)
            w.part = "head"
            q = c - f * 48 + d * 15
            w.plate(q, d, f, (27, 23, 29), W.BLUE)
            w.part = "towel"
            col = (C, A, C)[k % 3]
            w.plate(q - f * 16 + d * 2, f, s, (30, 8, 36), col)
            w.plate(q - d * 7 - f * 4, d, s, (38, 9, 40), col)
            w.part = "face"
            for m in (-1, 1):
                w.plate(q + d * 13 + s * m * 7 + f * -2, d, s, (4, 4, 6), B)
            w.plate(q + d * 15 + f * 4, d, f, (6, 6, 8), C if k % 3 == 1 else A)
            w.plate(q + d * 13 + f * 11, d, s, (4, 4, 12 if k % 4 else 6), B)
            brolly(w, c - f * 88, d, f, 0.42, (A, C)[(i + j) % 2], 0.92)
            k += 1


def clock(w):
    b = UP * (R + 2)
    for h in range(6):
        w.part = "post"
        w.plate(b + UP * (20 + 38 * h), F, UP, (17, 17, 37), W.BLUE if h % 2 else C)
    c = b + UP * 280
    for e in (-1, 1):
        for j in range(12):
            g = math.tau * j / 12
            o = UP * math.cos(g) + S * e * math.sin(g)
            w.part = "rim"
            w.plate(c + F * e * 13 + o * 52, o, W.unit(np.cross(F, o)), (24, 8, 26), C)
            w.part = "hand"
            w.plate(c + F * e * 20 + o * 39, F, o, (5, 4, 10), B)
        w.part = "dial"
        for i in range(3):
            w.plate(c + F * e * 10 + UP * (i - 1) * 30, F, S, (28, 6, (62, 88, 62)[i]), W.BLUE)
        w.part = "hand"
        w.plate(c + F * e * 21 + UP * 15, F, UP, (7, 4, 36), A)
        g = -0.95                                                 # there is still ten minutes
        o = UP * math.cos(g) + S * e * math.sin(g)
        w.plate(c + F * e * 25 + o * 12, F, o, (8, 4, 27), A)


def ladies(w):
    for k, (x, z) in enumerate([(0.12, 0.13), (-0.35, 0.39), (0.36, -0.40), (-0.11, -0.66), (0.60, 0.13), (-0.60, -0.13), (0.12, 0.66), (0.36, 0.66), (-0.36, -0.14), (0.60, -0.40)]):
        d = on(x, z)
        f = turned(d, (F if k % 2 else S) * (-1) ** (k // 2))
        s = np.cross(d, f)
        c = d * (R + 3)
        K = 0.92
        w.part = "lady"
        w.plate(c + d * 24 * K, f, d, (32 * K, 26 * K, 44 * K), C if k % 2 else A)
        v = W.unit(d + f * 0.45)
        w.plate(c + (d * 60 + f * 8) * K, W.unit(f - d * 0.45), v, (30 * K, 20 * K, 36 * K), W.BLUE)
        w.plate(c + (d * 85 + f * 21) * K, f, d, (18 * K, 18 * K, 18 * K), W.BLUE)
        for h in range(2):                                        # and a very large hat
            w.plate(c + (d * (95 + 8 * h) + f * 21) * K, d, f, ((46 - 26 * h) * K, 7 * K, (46 - 26 * h) * K), C if k % 2 else A)
        w.part = "shovel"
        g = W.unit(f - d * 0.75)
        for h in range(3):
            w.plate(c + (d * 66 + f * 20 + g * (6 + 27 * h)) * K + s * 5, s, g, (6 * K, 6 * K, 26 * K), W.BLUE)
        w.plate(c + (d * 66 + f * 20 + g * 95) * K + s * 5, W.unit(d + f * 0.75), g, (28 * K, 6 * K, 32 * K), A if k % 2 else C)
        w.part = "lady"
        for m in (-1, 1):
            w.plate(c + (d * 60 + f * 24) * K + s * m * 14 * K, s, W.unit(f - d * 0.3), (9 * K, 9 * K, 34 * K), W.BLUE)


V = 1.72                                                          # it is behind you


def volcano(w):
    v = spot(math.pi, V)
    f = turned(v, UP)
    s = np.cross(v, f)
    for h in range(9):
        r0 = 236 * math.exp(-h / 5.2) + 6
        r1 = 236 * math.exp(-(h + 1) / 5.2) + 6
        z0 = R - 34 + 47 * h
        n = max(9, round(math.tau * r0 / 50))
        for j in range(n):
            g = math.tau * (j + 0.5 * h) / n
            o = f * math.cos(g) + s * math.sin(g)
            r = (r0 + r1) / 2
            w.part = "cone"
            t = W.unit(v * 47 + o * (r1 - r0))
            run = (j * 5 + 0) % n in (0, 7, 8) and h > 2
            w.plate(v * (z0 + 23) + o * r, W.unit(np.cross(t, np.cross(v, o)) * -1), t, (math.tau * r / n * 0.93, 10, 54), C if run else B if (j + h) % 4 else W.BLUE)
    top = R - 34 + 47 * 9
    for j in range(9):
        g = math.tau * j / 9
        o = f * math.cos(g) + s * math.sin(g)
        w.part = "lava"
        w.plate(v * (top + 6) + o * 42, W.unit(v + o * 0.3), o, (16, 9, 34), C if j % 2 else A)
    for i in range(6):                                            # nothing to worry about
        c = v * (top + 34 + 32 * i) + UP * (9 * i * i * 0.5) + s * 15 * math.sin(1.4 * i)
        r = 24 + 11 * i
        for j in range(5 + i):
            g = math.tau * j / (5 + i) + i
            o = f * math.cos(g) + s * math.sin(g)
            w.part = "smoke"
            w.plate(c + o * r, W.unit(o + v * 0.4 * (-1) ** j), W.unit(np.cross(v, o)), (33, 16, math.tau * r / (5 + i) * 0.86), W.BLUE if (i + j) % 3 else B)


def shore(w):
    HERE.append(spot(math.pi, V))
    for k in range(320):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.60 or d @ spot(math.pi, V) > math.cos(0.60) or any(d @ q > math.cos(0.225) for q in HERE):
            continue
        HERE.append(d)
        n = len(HERE)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        if d @ F > 0.12:                                          # the sea comes up as far as their toes
            for i in range(3):
                for j in range(2):
                    w.part = "wave"
                    w.plate(c + d * (13 + 11 * j) + s * (i - 1) * 40 + f * (15 * j - 9 + 6 * math.sin(i)), W.unit(d + f * (0.7 if j else -0.3)), s, (28, 8, 38), W.BLUE if j else A)
        else:
            for h in range(3):
                w.part = "pine"
                w.plate(c + d * (17 + 31 * h) + s * 7 * h * math.sin(n), f, d, (13, 13, 30), W.BLUE if h % 2 else C)
            for h in range(3):
                for j in range(6):
                    g = math.tau * (j + 0.5 * h) / 6
                    o = f * math.cos(g) + s * math.sin(g)
                    w.part = "pine"
                    w.plate(c + d * (84 + 25 * h) + s * 14 * math.sin(n) + o * (34 - 9 * h), W.unit(d + o * 0.35), W.unit(o - d * 0.35), (30 - 5 * h, 7, 33 - 5 * h), A if n % 2 else B)

    def paint(d, i, h):
        if d @ F > 0.70 or (d @ UP < 0.35 and d @ F > 0.05):
            return ("sea", A if (i + 2 * h) % 5 else W.BLUE, d @ UP < -0.1 and (i + 2 * h) % 3 == 0, 0)
        if d @ UP > 0.3:
            return ("sand", B if (i + h) % 5 else W.BLUE, False, 0)
        return ("hill", (B, C, W.BLUE, C)[(i // 2 + h) % 4], d @ spot(math.pi, V) < 0.75 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 6, 46, paint)


def rows(w):
    HERE.clear()
    sleepers(w)


HERE = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    rows(w)
    clock(w)
    ladies(w)
    volcano(w)
    shore(w)
    core(w)
    air.fill(w, "shell", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="crab")
    land.first(w, "face", "hand", "head", "towel", "toes", "dial", "rim", "post", "stick", "brolly", "shovel", "lady", "mound", "lava", "smoke", "cone", "wave", "pine", "sand", "sea", "hill", "core")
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
    "whole": look(F * 760 + S * 420 + UP * 860, UP * 480 - F * 60, 104, UP),
    "heads": look(on(0.98, 0.13) * 610, on(0.1, 0.0) * 500, 104, on(0.6, 0.1)),
    "under": look(on(-0.58, 0.13) * 500, on(0.05, 0.13) * 500, 104, on(-0.3, 0.13)),
    "clock": look(on(0.36, 0.40) * 690, UP * 690, 104, UP),
    "crater": look(spot(math.pi, V - 0.42) * 1010, spot(math.pi, V) * 830, 104, spot(math.pi, V - 0.2)),
    "far": look(F * -640 + S * 900 + UP * 200, F * -160 + UP * 120, 104, UP),
}
PARTS = {"nucleus": "Parasols", "membrane": "Brollies", "cytoplasm": ("Downpour", "clumps"), "sky": "Perfectlysafe"}
FLORA = [
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "SpiralAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Vinegaroon", "Time", 4), ("Deathstalker", "Space", 4), ("Litocranius", "Charge", 4), ("AntLion", "Mass", 4), ("Oryx", "Time", 2))]
HIVES = []
