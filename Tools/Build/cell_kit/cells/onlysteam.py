"""Six cooling towers at a power station, with their clouds joining up over the top.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onlysteam"
SEED = 4074
NAME = "It Is Only Steam"
DESCRIPTION = "It is only steam. People come from miles around to say that it is not."
ORIGIN = {
    "maker": "everybody putting the lights on at the same time",
    "today": "six towers with nothing in them at all, except rain",
    "needs": "people fishing, because the water is lovely and warm",
}
G0 = 456.0
H = W.frame([0.23, 0.93, 0.29], [0.89, 0.02, -0.46])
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
S1, S2 = X, Z
R = 470.0
TALL = 372.0


def at(a, b, r=1.0):
    return (UP * math.cos(a) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(a)) * r


SITES = [at(0.0, 0.0), at(0.98, 0.3), at(0.98, 0.3 + math.tau / 5), at(0.98, 0.3 + 2 * math.tau / 5), at(0.98, 0.3 + 3 * math.tau / 5), at(0.98, 0.3 + 4 * math.tau / 5)]


def frame(k):
    u = SITES[k]
    f = turned(u, S1 * 0.4 + S2)
    return u, f, np.cross(u, f)


def waist(z):
    """How far out the wall is, z of the way up. It is a hyperbola, which is the thinnest way of standing up."""
    return 86 * math.sqrt(1 + ((z - 0.74) / 0.60) ** 2)


def tower(w, k):
    u, f, s = frame(k)
    n, m = 24, 9
    for i in range(12):                                           # it stands on its toes, so that the wind can get in
        for x in (-1, 1):
            g0, g1 = math.tau * (i + 0.5) / 12, math.tau * (i + 0.5 + 0.42 * x) / 12
            p = u * (R + 2) + (f * math.cos(g0) + s * math.sin(g0)) * waist(0) * 1.06
            q = u * (R + 46) + (f * math.cos(g1) + s * math.sin(g1)) * waist(0.05)
            w.part = "toe"
            w.plate((p + q) / 2, W.unit(p - u * (p @ u)), W.unit(q - p), (9, 9, np.linalg.norm(q - p) * 0.94), W.BLUE)
    for h in range(m):
        z0, z1 = 0.08 + 0.92 * h / m, 0.08 + 0.92 * (h + 1) / m
        r0, r1 = waist(z0), waist(z1)
        for i in range(n):
            if k == 1 and h < 4 and i in (4, 5, 6):               # one has a bit out of it, so you can see that there is nothing there
                continue
            g = math.tau * (i + 0.5 * (h % 2)) / n
            o = f * math.cos(g) + s * math.sin(g)
            p, q = u * (R + 46 + (TALL - 46) * (z0 - 0.08) / 0.92) + o * r0, u * (R + 46 + (TALL - 46) * (z1 - 0.08) / 0.92) + o * r1
            v = W.unit(q - p)
            w.part = "wall"
            hue = (B, W.BLUE, A)[(k + (h == m - 1)) % 3] if h not in (6,) else C
            w.plate((p + q) / 2, W.unit(np.cross(np.cross(u, o), v)), v, (math.tau * min(r0, r1) / n * 0.93, 8, np.linalg.norm(q - p) * 0.94), hue)
    for j in range(40):                                           # the rain
        b = 2.399963 * j
        r = 84 * math.sqrt((j + 0.5) / 40)
        w.part = "rain"
        w.plate(u * (R + 12 + 86 * ((j * 0.618) % 1.0)) + (f * math.cos(b) + s * math.sin(b)) * r, f, u, (4, 4, 26), A)


def towers(w):
    for k in range(6):
        tower(w, k)


def puff(w, c, u, r, hue, seed):
    f = turned(u, S1 * math.cos(seed) + S2 * math.sin(seed) + UP * 0.1)
    s = np.cross(u, f)
    w.part = "cloud"
    for h in range(5):
        a = math.pi * (h + 0.5) / 5
        n = max(4, round(math.tau * math.sin(a) * r / 46))
        for j in range(n):
            g = math.tau * (j + 0.5 * (h % 2)) / n
            o = u * math.cos(a) + (f * math.cos(g) + s * math.sin(g)) * math.sin(a)
            if o @ u < -0.75:
                continue
            w.plate(c + o * r, o, np.cross(u, f * math.cos(g) + s * math.sin(g)), (r * math.pi / 5 * 0.84, 7, math.tau * math.sin(a) * r / n * 0.86), hue if (h + j) % 5 else A)


def clouds(w):
    wind = S1 * 0.9 + S2 * 0.35                                   # and then it goes over to somebody else's house
    for k in range(6):
        u, f, s = frame(k)
        v = turned(u, wind)
        for j in range(4):
            c = u * (R + TALL + 44 + 34 * j) + v * (6 + 34 * j + 15 * j * j)
            puff(w, c, W.unit(c), (52, 62, 70, 60)[j] * (1 - 0.05 * (k % 3)), W.BLUE, k + j)


def chimney(w):
    d = at(0.52, 0.3 + math.tau * 0.5 / 5)
    f = turned(d, UP)
    s = np.cross(d, f)
    for h in range(12):
        r = 25 - 0.9 * h
        for j in range(8):
            g = math.tau * j / 8
            o = f * math.cos(g) + s * math.sin(g)
            w.part = "chimney"
            w.plate(d * (R + 22 + 41 * h) + o * r, o, d, (math.tau * r / 8 * 0.92, 6, 39), C if h % 2 else W.BLUE)


def hall(w):
    for k in range(5):                                            # where the noise is
        d = at(1.62, 0.3 + math.tau * (k + 0.5) / 5)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 2)
        for h in range(3):
            for x in range(-2, 3):
                for m in (-1, 1):
                    w.part = "hall"
                    w.plate(c + f * m * 52 + s * x * 42 + d * (22 + 40 * h), f, s, (37, 8, 39), C if h == 1 and x % 2 else B)
            for m in (-1, 1):
                w.plate(c + s * m * 104 + d * (22 + 40 * h), s, f, (37, 8, 92), B)
        for x in range(-2, 3):
            w.part = "roof"
            for m in (-1, 1):
                w.plate(c + f * m * 27 + s * x * 42 + d * 133, W.unit(d + f * m * 0.4), s, (56, 7, 39), W.BLUE if x % 2 else A)


def pond(w):
    for k in range(9):                                            # they say that some of them are this long
        b = math.tau * k / 9
        d = at(math.pi - 0.52, b)
        f = turned(d, -UP)
        s = np.cross(d, f)
        c = d * (R + 6)
        w.part = "person"
        person(w, c, d, f, (B, C, A)[k % 3], (C, A, B)[k % 3], (1.3, 1.3) if k != 4 else (2.4, 2.4), 0.95)
        if k != 4:
            v = W.unit(f + d * 0.55)
            w.part = "rod"
            w.plate(c + d * 62 + f * 22 + v * 60, s, v, (4, 4, 122), C)
            e = c + d * 62 + f * 22 + v * 121
            w.plate(e - d * 58, s, d, (3, 3, 110), W.BLUE)
        w.part = "box"
        w.plate(c + s * 42 + d * 14, d, s, (24, 26, 30), C)
        w.plate(c + s * 42 + d * 62 - f * 10, W.unit(d - f * 0.5), s, (62, 5, 62), (C, A, B)[k % 3])
    for k in range(5):
        d = at(math.pi - 0.27 * (k % 2) - 0.08, 1.3 * k)
        f = turned(d, S1 * math.cos(2 * k) + S2 * math.sin(2 * k))
        w.part = "fish"
        w.plate(d * (R + 30), np.cross(d, f), W.unit(f + d * 0.5), (22, 11, 44), C)
        w.plate(d * (R + 16) - f * 26, np.cross(d, f), d, (24, 6, 17), C)


def yard(w):
    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        if a > math.pi - 0.46:
            return ("pond", A, False, 0)
        if min(np.linalg.norm(d - q) for q in SITES) < 0.22:
            return ("pool", A, False, 0)
        if a > 1.95:
            return ("grass", B if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("yard", W.BLUE if (i + h) % 3 else B, (i * 3 + h) % 5 == 0, 0)
    ground(w, lambda d: R, 42, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    chimney(w)
    towers(w)
    clouds(w)
    hall(w)
    pond(w)
    yard(w)
    core(w)
    air.fill(w, "cloud", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="gulls")
    land.first(w, "person", "rod", "box", "fish", "rain", "toe", "wall", "chimney", "cloud", "roof", "hall", "pond", "pool", "grass", "yard", "core")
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
    "whole": look(at(1.15, 1.1, 1130), UP * 380, 104, UP),
    "inside": look(frame(0)[0] * (R + 22) + frame(0)[1] * 30, frame(0)[0] * (R + TALL), 104, S1),
    "between": look(at(0.50, 0.3 + math.tau * 2.5 / 5, 640), at(0.55, 0.3 + math.tau * 0.6 / 5, 720), 104, UP),
    "over": look(at(0.42, 4.2, 1120), at(0.7, 1.0, 780), 104, UP),
    "fish": look(at(math.pi - 0.72, 0.5, 600), at(math.pi - 0.2, 2.2, 520), 104, at(math.pi - 0.5, 1.0)),
    "far": look(S2 * 1080 - UP * 300, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Steam", "cytoplasm": ("Drop", "layers"), "sky": "Pylons"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Monstera", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Rhamphorhynchus", "Charge", 4), ("Nyctosaurus", "Mass", 4), ("Archaeopteryx", "Time", 4), ("Drongo", "Space", 4), ("Hornet", "Mass", 4))]
HIVES = []
