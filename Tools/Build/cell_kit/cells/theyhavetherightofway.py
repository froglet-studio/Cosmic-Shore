"""An island where every crab in the forest walks down to the sea on the same day, and the road is shut.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theyhavetherightofway"
SEED = 4226
NAME = "They Have the Right of Way"
DESCRIPTION = "An island where every crab in the forest walks down to the sea on the same day, and the road is shut. They go over the walls and under the gates and through the school. There is a bridge for them, with a net up the side, and some of them use it. A man with a rake is walking in front of a car. The post is late. In the sea they have a dip, and then they all turn round."
ORIGIN = {
    "maker": "an island, and one night of rain",
    "today": "legs",
    "needs": "the road to be shut",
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


def road(q, x, h=0.0):
    # q along it, x towards the sea
    d = W.unit(UP * math.cos(q) + S * math.sin(q) + F * (x / R))
    return d * (R + h)


def beach(d):
    return d @ F - 0.55 - 0.05 * math.sin(5 * math.atan2(d @ S, d @ UP))


def rise(d):
    x = d @ F
    if beach(d) > 0:
        return R - 4
    if x < -0.16:
        return R + 6 + min(1.0, (-0.16 - x) / 0.45) * 46 + 9 * math.sin(7 * d @ S + 4 * d @ UP) * min(1.0, (-0.16 - x) / 0.2)
    return R + 4


def crab(w, c, d, f, k, n):
    # sideways, but it is getting there
    s = np.cross(d, f)
    p = 0.35 * (-1) ** n
    w.part = "crab"
    w.plate(c + d * 17 * k, W.unit(d + f * 0.12), s, (31 * k, 12 * k, 42 * k), C)
    for m in (-1, 1):
        for i in range(3):
            v = W.unit(s * m + f * (0.7 * (i - 1) + p * m) - d * 0.35)
            w.plate(c + s * m * 23 * k + f * (i - 1) * 9 * k + v * 15 * k + d * 13 * k, W.unit(d + v * 0.35), v, (7 * k, 6 * k, 31 * k), C)
        w.part = "claw"
        w.plate(c + s * m * 24 * k + f * 25 * k + d * 19 * k, W.unit(d + s * m * 0.2), W.unit(f - s * m * 0.45), (15 * k, 9 * k, 24 * k), C if n % 5 else A)
        w.part = "eye"
        w.plate(c + s * m * 9 * k + f * 14 * k + d * 30 * k, f, d, (6 * k, 6 * k, 14 * k), W.BLUE)
        w.part = "crab"


def crabs(w):
    # every single one, and all today
    n = 0
    for i in range(620):
        z = 1 - 2 * (i + 0.5) / 620
        a = 2.399963 * i
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        x = d @ F
        if x > 0.70 or x < -0.86:
            continue
        q = math.atan2(d @ S, d @ UP)
        if x < -0.16 and math.sin(5 * q) < 0.05:                  # they come down in rivers
            continue
        if abs(q) < 0.17 and abs(x) < 0.33:
            continue
        if any(abs(q - g) < 0.12 and abs(x) < 0.11 for g in CARS):
            continue
        if abs(x) > 0.13 and x < 0.42 and any(abs(q - g) < 0.13 and (x > 0.12) == (m > 0) and abs(x) < 0.34 for g, m in HOUSES):
            continue
        n += 1
        f = turned(d, F + S * 0.35 * math.sin(4 * i) * (d @ UP) - UP * 0.35 * math.sin(4 * i) * (d @ S))
        if x > 0.50 and n % 3 == 0:
            f = -f                                                # they have had their dip
        crab(w, d * (rise(d) + 7), d, f, 0.92 + 0.22 * ((i * 7) % 5) / 4, n)


CARS = (0.62, -0.72, 2.4, -2.2)
HOUSES = tuple((-2.75 + 0.55 * i, 1 if i % 2 else -1) for i in range(11) if abs(-2.75 + 0.55 * i) > 0.4)


def bridge(w):
    # some of them use it
    hh = 118
    for i in range(13):
        x = (i - 6) * 25
        y = hh * (1 - (abs(x) / 165) ** 2.2) + 12
        d = W.unit(road(0, x))
        slope = -hh * 2.2 * abs(x) ** 1.2 / 165 ** 2.2 * (1 if x > 0 else -1)
        f = W.unit(turned(d, F) + d * slope)
        u = W.unit(np.cross(f, S))
        u = u if u @ d > 0 else -u
        c = d * (R + y)
        w.part = "bridge"
        w.plate(c, u, f, (92, 9, 30), B if i % 2 else W.BLUE)
        for m in (-1, 1):
            w.plate(c + S * m * 49 + u * 21, S, f, (34, 7, 29), B)
        if i % 2 == 0 and i not in (0, 12):
            for m in (-1, 1):
                crab(w, c + S * (21 * m) + u * 6, u, f, 0.78, i + (m > 0))
    for m in (-1, 1):
        for x in (-62, 62):
            d = W.unit(road(0, x))
            w.part = "post"
            w.plate(d * (R + 48) + S * m * 40, S, d, (12, 12, 88), W.BLUE)
    for m in (-1, 1):                                             # this way
        d = W.unit(road(0.24 * m, -120))
        w.part = "sign"
        w.plate(d * (R + 55), F, d, (9, 9, 100), W.BLUE)
        w.plate(d * (R + 122), -F, turned(d, S), (52, 7, 74), A)
        w.plate(d * (R + 122) - F * 8, -F, turned(d, S), (20, 6, 34), C)


def traffic(w):
    for n, q in enumerate(CARS):
        c = road(q, 0, 8)
        d = W.unit(c)
        f = turned(d, UP * -math.sin(q) + S * math.cos(q)) * (1 if q > 0 else -1) * (-1 if abs(q) < 1 else 1)
        s = np.cross(d, f)
        hue, trim = ((A, C), (B, A), (A, B), (B, C))[n]
        w.part = "car"
        for m in (-1, 1):
            w.plate(c + s * m * 27 + d * 26, s, f, (28, 9, 116), hue)
            for x in (-36, 36):
                hoop(w, c + f * x + s * m * 34 + d * 14, s, d, 12, 6, 9, 7, (trim,))
        w.plate(c + f * 38 + d * 41, W.unit(d + f * 0.12), s, (39, 8, 54), hue)
        w.plate(c - f * 50 + d * 40, d, s, (17, 8, 54), hue)
        w.plate(c - f * 14 + d * 74, d, f, (50, 8, 56), hue)
        for m in (-1, 1):
            w.part = "window"
            w.plate(c - f * 14 + s * m * 23 + d * 56, s, f, (26, 6, 50), W.BLUE)
        w.plate(c + f * 17 + d * 57, W.unit(f + d * 0.6), s, (32, 6, 46), W.BLUE)
        if n < 2:                                                 # excuse me. Excuse me. Excuse me
            e = W.unit(c + f * 118)
            person(w, e * (R + 9), e, turned(e, f), C if n else B, A, (0.9, 0.9), 0.95)
            w.part = "rake"
            p = e * (R + 52) + f * 30
            g = p + f * 62 - e * 40
            stick(w, p, g, 7, 7, W.BLUE)
            w.plate(g, W.unit(e + f * 0.3), s, (11, 7, 52), A)


def houses(w):
    for n, (q, m) in enumerate(HOUSES):
        c = road(q, m * 98, 6)
        d = W.unit(c)
        f = turned(d, -F * m)
        s = np.cross(d, f)
        hue = (B, A, W.BLUE)[n % 3]
        w.part = "house"
        for x in (-1, 1):
            for y in (-1, 1):
                w.plate(c + s * x * 38 + d * 52 - f * 12 + d * 0, s, f, (56, 9, 78), hue) if y > 0 else None
            for z in (-1, 1):
                w.plate(c - f * 12 + f * x * 44 + s * z * 19 + d * 52, f, d, (35, 9, 56), hue)
            w.plate(c - f * 12 + f * x * 26 + d * 96, W.unit(d + f * x * 0.65), s, (66, 9, 100), C if n % 2 else (B if hue != B else A))
            for z in (-1, 1):
                w.plate(c - f * 12 + f * x * 36 + s * z * 32 + d * 12, f, d, (10, 10, 24), W.BLUE)
        w.part = "window"
        w.plate(c + f * 40 + d * 50, f, d, (21, 7, 45), A if hue != A else C)
        person(w, c + f * 58 + s * 30 - d * 4, d, f, (A, C, B)[n % 3], W.BLUE, (2.6, 2.6) if n % 2 else (1.3, 0.4), 0.72)


def island(w):
    for i in range(150):
        z = 1 - 2 * (i + 0.5) / 150
        a = 2.399963 * i + 1.1
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        q = math.atan2(d @ S, d @ UP)
        if d @ F > -0.24 or math.sin(5 * q) > -0.15:
            continue
        c = d * (rise(d) - 4)
        f = turned(d, S + UP * math.sin(5 * i))
        k = 0.9 + 0.3 * ((i * 7) % 4) / 3
        lean = f * 0.25
        w.part = "trunk"
        for h in range(3):
            w.plate(c + (d * (24 + 44 * h) + lean * 10 * h * h) * k, np.cross(d, f), W.unit(d + lean * h), (13, 13, 46 * k), B)
        p = c + (d * 142 + lean * 62) * k
        w.part = "palm"
        for j in range(6):
            g = math.tau * j / 6 + i
            o = f * math.cos(g) + np.cross(d, f) * math.sin(g)
            for y in range(2):
                v = W.unit(o - d * (0.1 + 0.75 * y) + d * 0.25 * (1 - y))
                w.plate(p + o * (22 + 34 * y) * k + d * (8 - 14 * y) * k, W.unit(np.cross(v, np.cross(d, o))) * 1.0, v, ((20, 16)[y] * k, 7, 37 * k), A)
    for i in range(3):                                            # in you go
        for j in range(30 - 7 * i):
            q = math.tau * j / (30 - 7 * i)
            d = W.unit(F * (0.70 + 0.10 * i) + (UP * math.cos(q) + S * math.sin(q)) * math.sqrt(1 - (0.70 + 0.10 * i) ** 2))
            if j % 4 == 3:
                continue
            w.part = "wave"
            w.plate(d * (R + 10), W.unit(d - turned(d, F) * 0.5), np.cross(d, turned(d, F)), (22, 8, 60 - 7 * i), A if i % 2 else W.BLUE)

    def paint(d, i, h):
        if beach(d) > 0:
            return ("sea", A if (i + 2 * h) % 4 == 0 else W.BLUE, False, 0)
        x = d @ F
        if abs(x) < 0.10:
            return ("road", W.BLUE, False, 0)
        if x > 0:
            return ("sand", W.BLUE if (i + h) % 4 else C, False, 0)
        return ("earth", B if (i // 2 + h) % 2 else W.BLUE, (i + 2 * h) % 3 == 0 and x < -0.3, 0)
    ground(w, rise, 47, paint, F)
    w.part = "line"
    for i in range(44):
        q = math.tau * i / 44
        c = road(q, 0, 13)
        d = W.unit(c)
        w.plate(c, d, turned(d, S * math.cos(q) - UP * math.sin(q)), (7, 5, 30), W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    bridge(w)
    traffic(w)
    houses(w)
    crabs(w)
    island(w)
    core(w)
    air.fill(w, "crab", "road", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="palm")
    land.first(w, "man", "eye", "claw", "rake", "window", "sign", "bridge", "post", "car", "house", "crab", "line", "trunk", "palm", "wave", "sea", "road", "sand", "earth", "core")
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
    "whole": look(F * 520 + S * 520 + UP * 840, UP * 480, 104, UP),
    "road": look(road(-0.42, -10, 120), road(0.5, 0, 50), 104, UP),
    "bridge": look(road(0.16, 190, 150), road(-0.03, 0, 90), 104, UP),
    "crab": look(road(1.15, 60, 46), road(1.6, 20, 30), 104, W.unit(road(1.15, 60))),
    "sea": look(F * 960 + UP * 260, F * 440 + UP * 60, 104, UP),
    "far": look(-F * 820 - S * 560 + UP * 420, -F * 100 + UP * 260, 104, UP),
}
PARTS = {"nucleus": "Crabs", "membrane": "Kelpforest", "cytoplasm": ("Tideline", "layers"), "sky": "Moonroad"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Shark", "Space", 2), ("WhaleShark", "Time", 2), ("Thunnus", "Charge", 4), ("Cucumaria", "Mass", 4), ("Scallop", "Mass", 4))]
HIVES = []
