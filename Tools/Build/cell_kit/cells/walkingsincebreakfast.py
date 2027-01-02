"""A crane on top of a cathedral that is worked by two people walking inside a big wooden wheel.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "walkingsincebreakfast"
SEED = 4109
NAME = "They Have Been Walking Since Breakfast"
DESCRIPTION = "Two men walk inside a wooden wheel all day, and never get anywhere, and the stone goes up. The tower has no top yet and they are nine hundred feet from the ground."
ORIGIN = {
    "maker": "a town that wanted a taller one than the next town",
    "today": "a wheel with a floor that keeps coming round",
    "needs": "the last stone, going up",
}
G0 = 456.0
H = W.frame([0.23, 0.93, 0.29], [0.90, 0.05, 0.43])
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
F, S = X, Z                                                       # the long end of it goes away along -F
R = 466.0
HALF = 118.0
SHELF = 868.0
HUB = UP * (SHELF + 142)
RIM = 122.0


def floor(x, z):
    return math.sqrt(max(0.0, R * R - x * x - z * z))


def run(w, p, q, wide, team, face, step=56, thick=None):
    v = q - p
    L = np.linalg.norm(v)
    n = max(1, round(L / step))
    for i in range(n):
        w.plate(p + v * (i + 0.5) / n, turned(W.unit(v), face), W.unit(v), (wide, thick or wide, L / n * 0.95), team)


def tower(w):
    for h in range(9):
        y = 428 + 50 * h
        for n in (F, -F, S, -S):
            t = np.cross(UP, n)
            for i in range(5):
                x = (i - 2) * 47
                if (n is F or h < 6 and i in (1, 2, 3) and n @ F < -0.5) and (h < 5 and abs(i - 2) <= 1 - (h == 4)):
                    continue                                      # the big door, and the way through
                if h in (6, 7) and i in (1, 3):
                    w.part = "bell"
                    w.plate(UP * y + n * HALF + t * x, n, UP, (9, 9, 48), C)
                    continue
                w.part = "tower"
                w.plate(UP * y + n * HALF + t * x, n, t, (48, 12, 45), B if (i + h) % 4 == 0 else W.BLUE)
    for a in (-1, 1):
        for b in (-1, 1):
            for h in range(9):
                w.part = "corner"
                g = 12 if h < 8 else 0
                w.plate(UP * (428 + 50 * h) + F * a * (HALF + g) + S * b * (HALF + g), W.unit(F * a + S * b), UP, (38, 22, 48), C if h % 2 else B)
    for i in range(16):                                           # as far as they have got
        g = math.tau * i / 16
        n = F * math.cos(g) + S * math.sin(g)
        r = HALF / max(abs(math.cos(g)), abs(math.sin(g)))
        w.part = "tower"
        w.plate(UP * (SHELF + 2 + 14 * (i % 3)) + n * r * 0.99, F if abs(math.cos(g)) > 0.71 else S, UP, (38, 13, 22 + 26 * (i % 3)), W.BLUE if i % 2 else C)


def wheel(w):
    """Its axle goes along S. They take turns to be the one in front."""
    n = 22
    for i in range(n):
        g = math.tau * i / n
        o = UP * math.cos(g) + F * math.sin(g)
        t = np.cross(S, o)
        L = math.tau * RIM / n * 0.95
        for m in (-1, 1):
            w.part = "wheel"
            w.plate(HUB + o * RIM + S * m * 47, S, t, (19, 10, L), C)
        w.plate(HUB + o * (RIM + 3), o, S, (L * 0.72, 7, 78), W.BLUE if i % 2 else B)
    for j in range(8):
        g = math.tau * j / 8 + 0.2
        o = UP * math.cos(g) + F * math.sin(g)
        for m in (-1, 1):
            w.part = "spoke"
            run(w, HUB + o * 17 + S * m * 47, HUB + o * (RIM - 13) + S * m * 47, 10, C, S, 48, 8)
    w.part = "axle"
    for i in range(4):
        w.plate(HUB + S * (i - 1.5) * 52, UP, S, (22, 22, 50), B)
    for m, g in ((-1, math.pi + 0.22), (1, math.pi - 0.16)):
        o = UP * math.cos(g) + F * math.sin(g)
        w.part = "walker"
        p = HUB + o * (RIM - 7) + S * m * 21
        person(w, p, -o, turned(-o, F), (C, A)[m > 0], (A, C)[m > 0], (1.4, 1.0), 0.92)
    for m in (-1, 1):
        for e in (-1, 1):
            w.part = "frame"
            run(w, UP * (SHELF - 4) + F * e * 88 + S * m * 84, HUB + S * m * 84, 16, B, S)
    a = HUB + S * 84
    tip = UP * (SHELF + 178) + F * 250
    w.part = "jib"
    run(w, HUB + F * 14 + UP * 62, tip, 19, B, S, 58)
    run(w, UP * (SHELF + 20) + F * 104, HUB + F * 190 + UP * 42, 14, B, S, 58)
    w.plate(tip, S, UP, (32, 12, 32), C)
    w.plate(tip, S, W.unit(UP + F), (32, 13, 32), C)
    lo = tip - UP * 262
    w.part = "rope"
    run(w, tip - UP * 14, lo, 7, A, S, 54)
    w.part = "stone"                                              # the last one. It has a face on it, and it is not pleased
    w.plate(lo - UP * 34, F, UP, (60, 54, 58), A)
    for m in (-1, 1):
        w.plate(lo - UP * 24 + F * 30 + S * m * 14, F, S, (12, 7, 14), W.BLUE)
        w.plate(lo - UP * 3 + S * m * 20, W.unit(UP + S * m), W.unit(S * m - UP), (7, 7, 40), W.BLUE)
    w.plate(lo - UP * 47 + F * 30, F, S, (9, 7, 32), C)


def nave(w):
    """The rest of it, which was finished in their grandfathers' time."""
    n = 7
    for i in range(n):
        x = -HALF - 38 - 68 * i
        for m in (-1, 1):
            lo = floor(x, 104)
            w.part = "wall"
            for h in range(6):
                y = 664 - 52 * h
                if y + 26 < lo:
                    break
                if h in (1, 2, 3) and True:                       # a tall window, with a colour in it
                    w.plate(F * (x - 27) + S * m * 108 + UP * y, S, UP, (13, 12, 50), W.BLUE)
                    w.part = "glass"
                    w.plate(F * (x + 6) + S * m * 108 + UP * y, S, UP, (40, 6, 42), (A, C, B)[(i + h + (m > 0)) % 3])
                    w.part = "wall"
                else:
                    w.plate(F * x + S * m * 108 + UP * y, S, F, (50, 12, 65), W.BLUE if (i + h) % 3 else B)
            P = [F * (x - 34) + S * m * 108 + UP * 640, F * (x - 34) + S * m * 172 + UP * 598, F * (x - 34) + S * m * 206 + UP * 520, F * (x - 34) + S * m * 212 + UP * max(330, floor(x - 34, 212) - 4)]
            for p, q in zip(P, P[1:]):                            # legs, for leaning on
                w.part = "buttress"
                run(w, p, q, 22, C if p is P[0] else B, F, 54)
            for j in range(5):
                g0, g1 = math.pi / 2 * j / 5, math.pi / 2 * (j + 1) / 5
                p = UP * (690 + 78 * math.sin(g0)) + S * m * 104 * math.cos(g0)
                q = UP * (690 + 78 * math.sin(g1)) + S * m * 104 * math.cos(g1)
                w.part = "rib"
                v = q - p
                w.plate(F * (x - 34) + (p + q) / 2, F, W.unit(v), (15, 13, np.linalg.norm(v) * 0.95), C)
            if i > 1:
                for j in range(3):
                    w.part = "roof"
                    t = (j + 0.5) / 3
                    w.plate(F * x + S * m * 122 * (1 - t) + UP * (694 + 142 * t), W.unit(UP * 122 + S * m * 142), F, (56, 8, 65), B if (i + j) % 4 else W.BLUE)


HOMES = []


def town(w):
    HOMES.clear()
    for k in range(160):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        x, y = d @ F * R, abs(d @ S) * R
        if z > 0.1 and ((-690 < x < 330 and y < 285)) or z > -0.05 and x < -330 and y < 285 or any(d @ g > math.cos(0.215) for g in HOMES):
            continue
        HOMES.append(d)
        n = len(HOMES)
        f = turned(d, UP + F * 0.2)
        s = np.cross(d, f)
        c = d * (R + 1)
        H = 1 + n % 2
        col = (W.BLUE, C, W.BLUE, A)[n % 4]
        for h in range(H):
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 25 + d * (21 + 42 * h), f, s, (40, 7, 62), col)
                w.plate(c + s * m * 30 + d * (21 + 42 * h), s, f, (40, 7, 42), W.BLUE if col is not W.BLUE else B)
        for m in (-1, 1):
            w.part = "thatch"
            w.plate(c + f * m * 18 + d * (42 * H + 20), W.unit(d + f * m * 1.0), s, (58, 9, 78), (B, C, A)[n % 3])
    for k in range(12):                                           # stones, and the people who are cutting them
        a = -1.25 + 0.23 * k
        d = W.unit(UP * (0.62 if k % 2 else 0.42) + F * math.cos(a) + S * math.sin(a) * 1.1)
        f = turned(d, F * math.sin(a) - S * math.cos(a))
        s = np.cross(d, f)
        c = d * (R + 1)
        w.part = "block"
        w.plate(c + d * 19 + f * 38, d, s, (38, 36, 44), A if k % 3 else W.BLUE)
        if k % 3 == 0:
            w.plate(c + d * 54 + f * 38, d, f, (34, 32, 34), A)
        w.part = "mason"
        person(w, c, d, f, (B, C, A)[k % 3], (C, A, B)[k % 3], (2.3, 1.2), 0.74)

    def paint(d, i, h):
        if d @ UP > 0.55 and abs(d @ S) < 0.5:
            return ("paving", W.BLUE if (i + h) % 2 else B, abs(d @ S) > 0.32 and (i + h) % 4 == 0, 0)
        return ("grass", A if (i + 2 * h) % 4 else W.BLUE, (i + 2 * h) % 4 == 0, 0)
    ground(w, lambda d: R - 3, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    wheel(w)
    tower(w)
    nave(w)
    town(w)
    core(w)
    air.fill(w, "wheel", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bell")
    land.first(w, "walker", "stone", "rope", "axle", "wheel", "spoke", "jib", "frame", "bell", "glass", "rib", "corner", "tower", "buttress", "wall", "roof", "mason", "block", "thatch", "house", "paving", "grass", "core")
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
    "whole": look(F * 760 + S * 640 + UP * 600, UP * 700 - F * 40, 104, UP),
    "wheel": look(HUB + S * 210 + F * 120 + UP * 20, HUB - UP * 45, 104, UP),
    "in": look(HUB + S * 4 + F * 62 + UP * 30, HUB - F * 70 - UP * 40, 104, UP),
    "nave": look(F * -40 + UP * 590, F * -520 + UP * 560, 104, UP),
    "stone": look(F * 330 + S * 70 + UP * 640, F * 60 + UP * 900, 104, UP),
    "far": look(-F * 820 - S * 560 + UP * 580, UP * 600 - F * 60, 104, UP),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Contraption", "cytoplasm": ("Carpentry", "layers"), "sky": "Nave"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Banana", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Rupicola", "Charge", 4), ("Diplodocus", "Mass", 2), ("Dimetrodon", "Space", 2), ("Tyrannosaurus", "Time", 2), ("Llama", "Time", 2))]
HIVES = []
