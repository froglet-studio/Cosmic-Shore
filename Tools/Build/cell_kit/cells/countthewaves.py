"""Young men jumping off a cliff into a crack in the rocks, which only has enough water in it when a wave comes in.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "countthewaves"
SEED = 4232
NAME = "Go on the Seventh One"
DESCRIPTION = "Young men jumping off a cliff into a crack in the rocks, which only has enough water in it when a wave comes in. So you have to jump when it is empty. You count. By the time you are down there it is full again, if you have counted right. There is a small church at the top, and they all go in there first. The people on the terrace opposite have got a drink with an umbrella in it, and have stopped drinking it."
ORIGIN = {
    "maker": "a crack in a cliff, and a hot afternoon",
    "today": "counting",
    "needs": "the seventh one",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.24], [0.93, 0.05, 0.34])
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


def rise(d):
    if d @ UP > 0.45 and abs(d @ S) < 0.80:
        return R - 5
    return R - 8 + 14 * math.sin(8 * d @ F + 3 * d @ S) + 8 * math.sin(10 * d @ S - 5 * d @ UP)


def edge(x, m, h):
    # it goes in and out. You have to jump past that
    return m * (74 + 17 * math.sin(0.021 * x + 1.3 * m) + 10 * math.sin(0.047 * x + 0.02 * h) - 0.045 * h * (m > 0))


def tall(x, m):
    q = max(0.0, 1 - (abs(x) / 392) ** 4)
    return (378 if m > 0 else 236) * q + 16 * math.sin(0.03 * x + m)


def cliffs(w):
    for m in (-1, 1):
        for i in range(16):
            x = (i - 7.5) * 49
            t = tall(x, m)
            n = max(1, round(t / 47))
            for h in range(n):
                y = (h + 0.5) * t / n
                z = edge(x, m, y)
                slope = (edge(x + 10, m, y) - edge(x - 10, m, y)) / 20
                if math.hypot(x, z, LEV + y) < R + 4:
                    continue
                w.part = "cliff"
                w.plate(P(x, z, y), W.unit(-S * m + F * slope * m), W.unit(F + S * slope), (t / n * 0.96, 15, 50), (C, W.BLUE, C, C)[(h + i // 3) % 4] if m > 0 else (B, W.BLUE, C, W.BLUE)[(h + i // 3) % 4])
            deep = 5
            for j in range(deep):                                 # the top of it
                z = edge(x, m, t) + m * (26 + 50 * j)
                y = t - 0.0022 * (50 * j) ** 2
                w.part = "top"
                if (i, j, m) in ((7, 0, 1), (8, 0, 1)):
                    w.plate(P(x, z - 18, y + 5), UP, F, (82, 11, 48), W.BLUE)
                    continue
                w.plate(P(x, z, y), W.unit(UP + S * m * 0.0044 * 50 * j), F, (49, 12, 47), (A, W.BLUE, A)[(i + j) % 3] if m > 0 else (W.BLUE, B)[(i + j) % 2])
            for h in range(n):                                    # and the back of it
                y = (h + 0.5) * t / n
                z = edge(x, m, t) + m * (262 + 0.16 * (t - y))
                if math.hypot(x, z, LEV + y * 0.75) < R + 4 or h * 47 < 40 and False:
                    continue
                w.part = "back"
                w.plate(P(x, z, y * 0.82), W.unit(S * m + UP * 0.2), F, (t / n * 0.96, 13, 47), W.BLUE if (i + h) % 3 else C)
        for e in (-1, 1):
            for j in range(5):
                x = e * 372
                t = tall(x, m)
                for h in range(3):
                    z = edge(x, m, 0) + m * (26 + 50 * j)
                    y = t * 0.9 - 44 * h
                    if math.hypot(x, z, LEV + y) < R + 4:
                        continue
                    w.part = "back"
                    w.plate(P(x + e * 22, z, y), F * e, UP, (46, 13, 43), B if (j + h) % 2 else W.BLUE)


def diver(w, c, v, u, k, hue, spread):
    # look at the horizon. Not at the water
    s = np.cross(u, v)
    w.part = "man"
    w.plate(c, u, v, (30 * k, 16 * k, 40 * k), W.BLUE)
    w.plate(c - v * 30 * k, u, v, (27 * k, 16 * k, 19 * k), hue)
    w.plate(c + v * 32 * k + u * 5 * k, v, u, (17 * k, 17 * k, 17 * k), W.BLUE)
    for m in (-1, 1):
        stick(w, c - v * 40 * k + s * m * 8 * k, c - v * 92 * k + s * m * 8 * k + u * 5 * k, 11 * k, 11 * k, W.BLUE)
        a = W.unit(s * m * math.cos(spread) + v * math.sin(spread))
        stick(w, c + v * 15 * k + s * m * 15 * k, c + v * 15 * k + s * m * 15 * k + a * 52 * k, 9 * k, 9 * k, hue)


def divers(w):
    y0, z0 = tall(0, 1), edge(0, 1, 378)
    for i, (g, spread, hue) in enumerate(((0.10, 0.1, C), (0.36, 0.0, A), (0.60, 0.2, C), (0.80, 0.9, B), (0.96, 1.45, C))):
        x = (i - 2) * 46
        h = y0 + 42 - (y0 + 14) * g * g + 24 * g
        z = z0 - 14 - 78 * g
        a = 0.35 + 1.1 * g
        v = W.unit(-S * math.cos(a) - UP * math.sin(a))
        u = W.unit(UP * math.cos(a) - S * math.sin(a))
        diver(w, P(x, z, h), v, u, 1.05, hue, spread)
    for i in range(7):                                            # three, four
        x = (i - 3) * 34
        if i == 3:
            person(w, P(0, z0 + 6, y0 + 12), UP, -S, C, W.BLUE, (2.7, 2.7), 1.0)
        else:
            person(w, P(x * 1.35, z0 + 74 + 9 * abs(i - 3), y0 + 7), UP, W.unit(-S + F * 0.2 * (3 - i)), (A, C, B)[i % 3], W.BLUE, ((0.4, 0.4), (0.3, 2.5))[i % 2], 0.78)
    w.part = "splash"
    for q, (x, hh) in enumerate(((150, 1.0), (92, 0.6))):
        for j in range(9):
            a = math.tau * j / 9
            o = F * math.cos(a) + S * math.sin(a)
            w.plate(P(x, -6, 16 + 30 * hh) + o * 26, W.unit(o - UP * 0.4), W.unit(UP + o * 0.4), (15, 6, 68 * hh), A if j % 2 else W.BLUE)


def church(w):
    x, z = -190, 240
    y = tall(x, 1) - 26
    c = P(x, z, y)
    w.part = "church"
    for h in range(2):
        for i in range(3):
            for m in (-1, 1):
                w.plate(c + F * (i - 1) * 40 + S * m * 34 + UP * (22 + 40 * h), S, F, (39, 9, 39), W.BLUE)
        w.plate(c - F * 62 + UP * (22 + 40 * h), F, S, (39, 9, 60), W.BLUE)
    for m in (-1, 1):
        w.plate(c + S * m * 20 + UP * 96, W.unit(UP + S * m * 0.8), F, (50, 9, 126), C)
    for h in range(4):
        for o, g in ((F, S), (-F, S), (S, F), (-S, F)):
            if h == 3:
                w.plate(c + F * 84 + o * 20 + g * 20 + UP * (22 + 41 * h), o, UP, (9, 9, 40), W.BLUE)
                continue
            w.plate(c + F * 84 + o * 24 + UP * (22 + 41 * h), o, UP, (42, 8, 40), W.BLUE if h % 2 else B)
    w.plate(c + F * 84 + UP * 178, UP, F, (56, 10, 56), C)
    w.part = "bell"
    hoop(w, c + F * 84 + UP * 148, UP, F, 11, 6, 21, 6, (C,), 0.35)
    w.part = "cross"
    w.plate(c + F * 84 + UP * 210, F, UP, (8, 8, 52), A)
    w.plate(c + F * 84 + UP * 216, F, S, (8, 8, 30), A)


def terrace(w):
    # with an umbrella in it
    for i in range(12):
        for j in range(2):
            x = (i - 5.5) * 54 + 20 * j
            z = edge(x, -1, 236) - 34 - 62 * j
            y = tall(x, -1) - 0.0022 * (62 * j) ** 2 + 8
            if y < 90:
                continue
            c = P(x, z, y)
            if (i + j) % 3 == 0:
                w.part = "shade"
                stick(w, c, c + UP * 122, 7, 7, W.BLUE)
                hoop(w, c + UP * 126, UP, F, 29, 7, 46, 6, (C, A) if i % 2 else (B, A), 1.9)
                w.part = "table"
                w.plate(c + UP * 38, UP, F, (40, 6, 40), W.BLUE)
                w.plate(c + UP * 50 + F * 9, F, UP, (9, 9, 16), C)
            else:
                person(w, c, UP, W.unit(S + F * 0.2 * math.sin(i)), (B, C, A)[(i + j) % 3], (A, W.BLUE, C)[i % 3], ((0.5, 1.4), (2.6, 0.4), (0.4, 0.4))[(i * 2 + j) % 3], 0.78)


def bay(w):
    for i in range(22):                                           # here comes one
        x = -330 + 30 * i
        k = math.exp(-((x + 235) / 70) ** 2)
        for j in range(3):
            z = (j - 1) * 37
            if abs(x) < 330:
                w.part = "wave"
                p = W.unit(P(x, z, 0)) * (R + 12) + UP * (92 * k)
                sl = -92 * k * -2 * (x + 235) / 70 ** 2 * -1
                w.plate(p, W.unit(UP - F * sl), W.unit(F + UP * sl), (34, 9, 31 * min(1.7, math.hypot(1, sl))), A if k > 0.12 or (i + j) % 4 == 0 else W.BLUE)
    for q in range(3):
        for i in range(17):
            t = math.pi / 2 + 0.95 + 0.42 * q
            a = (i - 8) * 0.155
            d = W.unit((-F * math.sin(t - 0.6) + UP * math.cos(t - 0.6)) * math.cos(a) + S * math.sin(a))
            f = turned(d, F + UP * 0.01)
            w.part = "wave"
            w.plate(d * (R + 26), W.unit(d - f * 0.7), np.cross(d, f), (44, 9, 66), A if i % 3 else W.BLUE)
            w.plate(d * (R + 47) + f * 15, W.unit(d + f * 0.4), np.cross(d, f), (21, 7, 60), W.BLUE)
    n = 0
    for i in range(34):
        z = -0.05 - 0.90 * (i + 0.5) / 34
        a = 2.399963 * i
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        f = turned(d, S * math.cos(i) + F * math.sin(i))
        s = np.cross(d, f)
        c = d * (R - 2)
        if i % 3 == 0:                                            # stacks
            w.part = "stack"
            for h in range(2 + i % 4):
                hoop(w, c + d * (22 + 42 * h), d, f, 42 - 6 * h, 6, 41, 12, (B, W.BLUE, C)[h % 3:] + (B,), 0.12, 0.5 * (h % 2))
            w.plate(c + d * (44 + 42 * (1 + i % 4)), d, f, (52, 10, 52), A)
        else:
            n += 1
            hue, trim = ((C, A), (B, C), (A, B))[n % 3]
            w.part = "boat"
            for x in range(5):
                r = (20, 27, 28, 22, 8)[x]
                for m in (-1, 1):
                    w.plate(c + f * (x - 2) * 34 + s * m * r + d * 20, W.unit(s * m - d * 0.4 + f * 0.15 * x * (x > 2)), W.unit(f - s * m * 0.15 * x * (x > 2)), (32, 8, 33), hue)
            w.part = "sail"
            stick(w, c + d * 14, c + d * 178, 8, 8, W.BLUE)
            for h in range(4):
                w.plate(c + d * (48 + 32 * h) - f * (33 - 7 * h), W.unit(s + f * 0.2), f, (30, 6, 66 - 15 * h), trim if h % 2 else W.BLUE)

    def paint(d, i, h):
        k = math.sin(8 * d @ F + 3 * d @ S) + 0.6 * math.sin(10 * d @ S - 5 * d @ UP)
        return ("sea", A if k > 0.95 else B if k < -1.1 else W.BLUE, (i + 2 * h) % 4 == 0 and d @ UP < 0.3, 0)
    ground(w, rise, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    divers(w)
    church(w)
    terrace(w)
    cliffs(w)
    bay(w)
    core(w)
    air.fill(w, "clock", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="fish")
    land.first(w, "man", "bell", "cross", "splash", "shade", "table", "church", "wave", "cliff", "top", "back", "stack", "boat", "sail", "sea", "core")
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
    "whole": look(-F * 760 - S * 260 + UP * 820, UP * 600, 104, UP),
    "jump": look(P(20, 120, 500), P(0, -10, 60), 104, F),
    "gap": look(P(330, 0, 130), P(-60, 0, 170), 104, UP),
    "terrace": look(P(60, -190, 330), P(0, 60, 260), 104, UP),
    "low": look(spot(3.14, 0.98) * (R + 60), P(0, 0, 180), 104, UP),
    "far": look(F * 860 + S * 560 + UP * 420, UP * 380, 104, UP),
}
PARTS = {"nucleus": "Splash", "membrane": "Greatwave", "cytoplasm": ("Splashing", "clumps"), "sky": "Highboard"}
FLORA = [
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "RockJasmine", "element": "Time", "count": 3, "cap": 5, "sites": W.LEDGE, "scale": 1.2},
    {"species": "RockTripe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.05},
    {"species": "MushroomCoral", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Octopus", "Time", 4), ("Chiton", "Mass", 4), ("Mola", "Charge", 2), ("Torpedo", "Space", 4), ("Guitarfish", "Time", 4))]
HIVES = []
