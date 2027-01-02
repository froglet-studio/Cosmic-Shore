"""A race down a hill in things that were not made for it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "bathrace"
SEED = 3975
NAME = "It Has No Brakes, It Is a Bath"
DESCRIPTION = "A bath, a piano, a bed and a sofa on wheels coming down a twisty hill between bales of straw."
ORIGIN = {
    "maker": "a very steep hill, and other people's furniture",
    "today": "a bath, going past a piano",
    "needs": "anything at all in the way of a brake",
}
G0 = 456.0
H = W.frame([0.96, -0.20, 0.18], [0.18, 0.95, 0.24])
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


TURNS = 3.1
STEPS = 210


def road(t):
    """It goes down round the hill, and it gets steeper after the church."""
    a = math.tau * TURNS * t
    z = math.cos(0.42 + 2.35 * t)
    m = math.sqrt(1 - z * z)
    d = X * m * math.cos(a) + Y * m * math.sin(a) + Z * z
    return d, 690 - 150 * t + 19 * math.sin(9 * t * math.pi)


PATH = [road((i + 0.5) / STEPS) for i in range(STEPS)]


def at_road(t, side=0.0, up=0.0):
    """A place on the road: where, which way is up, and which way is down."""
    d, r = road(t)
    e, q = road(t + 0.004)
    v = W.unit(e * q - d * r)
    s = W.unit(np.cross(d, v))
    u = W.unit(np.cross(v, s))
    return d * r + s * side + u * up, u, v


def rise(d):
    return 470 + 4 * math.sin(5 * (d @ X) + 2) + 3 * math.sin(7 * (d @ Y))


def track(w):
    for i in range(STEPS):
        t = (i + 0.5) / STEPS
        c, u, v = at_road(t)
        g = np.cross(u, v)
        L = np.linalg.norm(at_road(t + 0.5 / STEPS)[0] - at_road(t - 0.5 / STEPS)[0])
        for k in (-1, 0, 1):
            w.part = "road"
            w.plate(c + g * k * 50, u, v, (48, 13, L * 0.95), W.BLUE if k else (A if i % 4 < 2 else W.BLUE))
        for k in (-1, 1):                                         # straw. A great deal of straw
            if i % 2 == 0:
                w.part = "bale"
                w.plate(c + g * k * 90 + u * 17, u, v, (26, 30, L * 1.75), C if i % 4 else B)
        if i % 9 == 4:
            d = W.unit(c)
            w.part = "post"
            for k in (-1, 1):
                p = c + g * k * 62 - u * 12
                q = W.unit(p) * 466
                bar(w, p, q, 4, 13, B)


def bath(w, c, u, v, K):
    g = np.cross(u, v)
    for i in range(12):
        a = math.tau * i / 12
        for h in range(2):
            o = v * math.cos(a) * (54 + 9 * h) + g * math.sin(a) * (30 + 7 * h)
            w.plate(c + (o + u * (30 + 25 * h)) * K, W.unit(o - u * 12), np.cross(u, W.unit(v * math.cos(a) * 30 + g * math.sin(a) * 54)), (24 * K, 7 * K, 25 * K), W.BLUE if h == 0 else A)
    w.plate(c + u * 18 * K, u, v, (50 * K, 7 * K, 92 * K), A)
    w.plate(c + (v * 66 + u * 78) * K, g, u, (9 * K, 9 * K, 34 * K), C)
    w.plate(c + (v * 58 + u * 94) * K, u, v, (9 * K, 9 * K, 22 * K), C)
    for i in range(9):
        q = W.fibonacci(9)[i]
        w.plate(c + (u * 72 + v * (-38 + 9 * i) + g * 13 * math.sin(4 * i)) * K, q, W.tangent_pair(q)[0], (15 * K, 13 * K, 15 * K), W.BLUE)


def piano(w, c, u, v, K):
    g = np.cross(u, v)
    w.plate(c + (u * 58 - g * 16) * K, g, v, (88 * K, 26 * K, 118 * K), B)
    w.plate(c + (u * 52 + g * 12) * K, u, v, (32 * K, 12 * K, 112 * K), B)
    for i in range(9):
        w.plate(c + (u * 61 + g * 15 + v * (-48 + 12 * i)) * K, u, g, (9 * K, 5 * K, 23 * K), A if i % 2 else W.BLUE)


def bed(w, c, u, v, K):
    g = np.cross(u, v)
    w.plate(c + u * 28 * K, u, v, (66 * K, 13 * K, 136 * K), W.BLUE)
    w.plate(c + (u * 42 + v * 17) * K, u, v, (68 * K, 13 * K, 98 * K), A)
    w.plate(c + (u * 44 - v * 50) * K, u, v, (48 * K, 15 * K, 27 * K), W.BLUE)
    for s in (-1, 1):
        w.plate(c + (u * (44 if s > 0 else 54) + v * s * 74) * K, v, u, (72 * K, 8 * K, (60 if s > 0 else 80) * K), C)


def sofa(w, c, u, v, K):
    g = np.cross(u, v)
    w.plate(c + u * 34 * K, u, g, (56 * K, 28 * K, 112 * K), C)
    w.plate(c + (u * 62 - v * 30) * K, v, u, (112 * K, 18 * K, 72 * K), C)
    for s in (-1, 1):
        w.plate(c + (u * 50 + g * s * 62) * K, g, v, (52 * K, 16 * K, 62 * K), B)


def banana(w, c, u, v, K):
    g = np.cross(u, v)
    for i in range(9):
        a = -0.95 + 1.9 * (i + 0.5) / 9
        r = (11, 18, 22, 24, 24, 23, 20, 15, 8)[i]
        o = v * math.sin(a) - u * math.cos(a)
        w.plate(c + (u * 122 + o * 98) * K, W.unit(o), v * math.cos(a) + u * math.sin(a), (2 * r * K, 1.6 * r * K, 22 * K), C if 0 < i < 8 else B)


def shed(w, c, u, v, K):
    g = np.cross(u, v)
    for s in (-1, 1):
        w.plate(c + (u * 52 + g * s * 36) * K, g, v, (74 * K, 8 * K, 88 * K), A if s > 0 else W.BLUE)
        w.plate(c + (u * 102 + g * s * 21) * K, W.unit(u + g * s * 0.7), v, (54 * K, 8 * K, 104 * K), B)
    w.plate(c + (u * 52 - v * 44) * K, v, g, (74 * K, 8 * K, 64 * K), W.BLUE)


def racers(w):
    """Number four is a banana. There is always one."""
    for k in range(11):
        t = 0.07 + 0.079 * k + 0.012 * math.sin(3 * k)
        if k == 8:
            continue
        c, u, v = at_road(t, 27 * (1 if k % 2 else -1), 21)
        g = np.cross(u, v)
        w.part = "racer"
        (bath, piano, bed, banana, sofa, shed)[k % 6](w, c, u, v, 0.92)
        for a in (-1, 1):
            for b in (-1, 1):
                w.part = "wheel"
                w.plate(c + v * a * 40 + g * b * 40 + u, g, v, (28, 9, 28), W.BLUE if a > 0 else C)
        w.part = "people"
        kind = k % 6
        p = c + u * ((22, 104, 46, 46, 46, 112)[kind]) + v * ((-20, 0, -12, -8, 6, 0)[kind])
        lean = W.unit(u - v * 0.18)
        person(w, p, lean, turned(lean, v), (C, A, B)[k % 3], (A, C, A)[k % 3], ((2.9, 2.9), (0.6, 1.4), (2.6, 1.2))[k % 3], 0.8)
        for i in range(3):                                        # that is how fast
            w.part = "whoosh"
            w.plate(c - v * (104 + 34 * i) + u * (30 + 17 * i) + g * (-24 + 24 * i), u, v, (6, 5, 48), A)


def missed(w):
    """He took the bend perfectly. It was the next one."""
    c, u, v = at_road(0.62, 215, 100)
    n = W.unit(u * 0.4 + np.cross(u, v) * 0.8)
    w.part = "racer"
    bath(w, c, n, turned(n, v), 1.15)
    e = W.unit(c)
    w.part = "people"
    person(w, c + e * 118 + v * 66, W.unit(v * 0.8 + e * 0.6), W.unit(-e * 0.8 + v * 0.6), A, C, (2.2, 2.2), 0.95)
    for i in range(16):
        q = W.fibonacci(16)[i]
        w.part = "straw"
        w.plate(at_road(0.612, 130, 40)[0] + q * (40 + 17 * (i % 3)), q, W.tangent_pair(q)[0], (7, 5, 33), C)


def crowd(w):
    for k in range(34):
        t = 0.045 + 0.915 * k / 34
        s = 1 if (k * 5) % 3 else -1
        c, u, v = at_road(t, s * 132, 0)
        d = W.unit(c)
        q = d * (rise(d) + 4)
        g = np.cross(u, v)
        if k % 3 == 0:                                            # up here, to see
            w.part = "stand"
            w.plate(c - u * 4, u, v, (50, 11, 82), B)
            bar(w, c - u * 12, q, 4, 11, C, B)
            w.part = "people"
            person(w, c + u * 3, u, turned(u, -g * s), (C, A, B)[k // 3 % 3], C if k // 3 % 3 else A, ((2.8, 2.8), (2.9, 1.1), (1.6, 2.9))[k // 3 % 3], 0.8)
        elif k % 3 == 1:
            e = W.unit(d + v * 0.05)
            w.part = "people"
            person(w, e * (rise(e) + 4), e, turned(e, -g * s), (A, B, C)[k // 3 % 3], B if k // 3 % 3 != 1 else C, ((2.8, 1.6), (1.6, 2.8), (2.8, 2.8))[k // 3 % 3], 0.95)
        else:
            w.sow(q, d, (W.BED, W.CLIMB, W.LEDGE)[k // 3 % 3])
    for t, hue in ((0.03, A), (0.965, C)):                        # start, and stop, if you can
        c, u, v = at_road(t)
        g = np.cross(u, v)
        for s in (-1, 1):
            w.part = "gate"
            bar(w, c + g * s * 118, c + g * s * 118 + u * 190, 5, 17, hue, W.BLUE)
        for i in range(9):
            for h in range(2):
                w.part = "banner"
                w.plate(c + g * (-107 + 27 * i) + u * (190 + 26 * h), v, g, (24, 7, 25), hue if (i + h) % 2 else W.BLUE)


def floor(w):
    def paint(d, i, h):
        return ("grass", (B, W.BLUE, B, A)[(i // 3 + h // 2) % 4], False, 0)
    ground(w, rise, 28, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    missed(w)
    racers(w)
    crowd(w)
    track(w)
    floor(w)
    core(w)
    air.fill(w, "duck", "flags", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="cog")
    land.first(w, "people", "racer", "wheel", "whoosh", "straw", "banner", "gate", "stand", "bale", "road", "post", "grass", "core")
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
    "whole": look(X * 860 + Z * 620 - Y * 480, Z * 60, 106, Z),
    "behind": look(at_road(0.20, 0, 120)[0], at_road(0.262, 0, 60)[0], 108, at_road(0.22)[1]),
    "front": look(at_road(0.445, 0, 90)[0], at_road(0.39, 0, 50)[0], 108, at_road(0.42)[1]),
    "missed": look(at_road(0.60, 500, 260)[0], at_road(0.622, 190, 90)[0], 102, at_road(0.62)[1]),
    "start": look(at_road(0.10, 60, 210)[0], at_road(0.035, 0, 60)[0], 104, at_road(0.05)[1]),
    "far": look(-X * 960 - Y * 260 - Z * 300, Y * 0, 108, Z),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Itwasonlydamp", "cytoplasm": ("Prizegiving", "streams"), "sky": "Leavingtown"}
FLORA = [
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("FlyingFrog", "Time", 3), ("Tiger", "Space", 2), ("Symphysodon", "Mass", 4), ("Catfish", "Charge", 4), ("Heron", "Charge", 4))]
HIVES = []
