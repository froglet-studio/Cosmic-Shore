"""A dyers' yard, with a hundred round vats of colour set in the ground and long wet cloths hung from tall frames.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mindtheblue"
SEED = 3907
NAME = "Mind the Blue"
DESCRIPTION = "You will want to breathe through your mouth. Every one of these is a bath, and every bath is a colour, and there are men standing in them up to the knee, treading. That one is made of roots, and that one is made of beetles, and nobody will tell you what is in that one. The blue is the clever one. It goes in yellow, and it comes out green, and you hold it up in the air and it turns blue while you look at it. Then they carry it up the ladder and hang it over the top, and it comes all the way down, and drips on the cat. You can tell which man does which by his legs. There is a cat here that has been four colours, and prefers orange."
ORIGIN = {
    "maker": "roots, and beetles, and something nobody will tell you",
    "today": "a paintbox that you have to walk round",
    "needs": "a good dry wind",
}
G0 = 456.0
H = W.frame([0.20, 0.95, -0.24], [0.94, -0.13, 0.31])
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


def rise(d):
    return 478 + 3 * math.sin(6 * (d @ X)) * math.sin(5 * (d @ Z) + 1)


VATS = [W.unit(X * v[0] + Y * v[1] + Z * v[2]) for v in W.fibonacci(118)]
FRAMES = [0.3 + math.tau * k / 6 for k in range(6)]


def colour(k):
    """They are not mixed up. All the reds are together, because you would hear about it otherwise."""
    d = VATS[k]
    a = math.sin(2.2 * (d @ X) + 1.6 * (d @ Y) + 0.8) + 0.8 * math.sin(2.7 * (d @ Z) - 1.4 * (d @ Y))
    return A if a > 0.45 else C if a > -0.42 else B


def walls(w):
    """The rims all touch, and they are what you walk on."""
    for k, u in enumerate(VATS):
        x, y = W.tangent_pair(u)
        c = u * rise(u)
        R = 66
        hue = colour(k)
        w.part = "rim"
        n = 13
        for j in range(n):
            a = math.tau * j / n
            e = x * math.cos(a) + y * math.sin(a)
            w.plate(c + e * R + u * 20, e, y * math.cos(a) - x * math.sin(a), (34, 13, math.tau * R / n * 0.95), W.BLUE)
        w.part = "dye"
        w.plate(c + u * 31, u, x, (40, 7, 40), hue)               # and the top of it is never quite flat
        for j in range(8):
            a = math.tau * j / 8
            e = x * math.cos(a) + y * math.sin(a)
            w.plate(c + e * 41 + u * (31 + 3 * math.sin(3 * a + k)), W.unit(u + e * 0.08), y * math.cos(a) - x * math.sin(a), (34, 7, 31), hue)
        if k % 11 == 5:
            w.sow(c + u * 50 + x * R, u, (W.BED, W.CLIMB, W.LEDGE)[k // 11 % 3])
        elif k % 2:
            w.sow(c + u * 50 - y * R, u, (W.BED, W.CLIMB, W.LEDGE)[k // 2 % 3])


def treaders(w):
    for k, u in enumerate(VATS):
        if k % 5 not in (0, 2):
            continue
        x, y = W.tangent_pair(u)
        c = u * (rise(u) + 6)
        a = 2.1 * k
        f = x * math.cos(a) + y * math.sin(a)
        hue = colour(k)
        other = {A: C, B: A, C: B}[hue]
        w.part = "people"
        person(w, c + u * 28, u, f, other, W.BLUE, (1.9, 1.3) if k % 2 else (2.4, 0.4), 0.92)
        w.part = "cloth"                                          # what they are treading, or lifting out
        for j in range(5):
            p = c + f * (20 + 9 * j) + u * (74 - 13 * j) + np.cross(u, f) * 4 * math.sin(2 * j)
            w.plate(p, W.unit(f + u * 0.6), np.cross(u, f), (17, 4, 30), hue)


def frames(w):
    """Tall poles, a beam along the top, and the cloths hung over it so that they come down on both sides."""
    for k, q in enumerate(FRAMES):
        t0 = 0.34 * (1 if k % 2 else -1)
        ends = [dirn(q - 0.30, t0 - 0.30), dirn(q + 0.30, t0 + 0.30)]
        high = 262 + 40 * (k % 3)
        tops = [e * (rise(e) + 30 + high) for e in ends]
        for e, p in zip(ends, tops):
            s = W.tangent_pair(e)[0]
            for h in range(5):
                w.part = "pole"
                w.plate(e * (rise(e) + 48 + high * (h + 0.5) / 5), s, e, (15, 15, high / 5 * 0.97), W.BLUE)
        n = 9
        L = np.linalg.norm(tops[1] - tops[0])
        t = W.unit(tops[1] - tops[0])
        for i in range(n):
            p = tops[0] + t * L * (i + 0.5) / n
            v = W.unit(p)
            o = np.cross(t, v)
            w.part = "pole"
            w.plate(p, v, t, (13, 13, L / n * 0.98), W.BLUE)
            if i in (0, n - 1):
                continue
            hue = (A, C, B)[(i + k) % 3]
            low = np.linalg.norm(p) - rise(v) - 66
            for z in (-1, 1):
                long_ = low * (0.92 if (i + z) % 3 else 0.62)
                m = max(4, round(long_ / 32))
                for h in range(m):                                # it moves about more the further down you go
                    g = (h + 0.5) / m
                    off = z * (12 + 3 * g) + (30 * g * g) * math.sin(4.2 * g + 0.8 * i + k)
                    w.part = "cloth"
                    w.plate(p - v * (6 + long_ * g) + o * off, W.unit(o + v * 0.5 * g * math.cos(4.2 * g + 0.8 * i + k)), v, (L / n * 0.86, 4, long_ / m * 0.98), hue if h != m - 2 else W.BLUE)
        w.part = "ladder"
        p = tops[0]
        e = ends[0]
        s = W.unit(np.cross(e, t))
        for z in (-1, 1):
            w.plate(e * (rise(e) + 40 + high * 0.48) - t * 46 + s * z * 12, s, W.unit(e + t * 0.22), (6, 6, high * 0.96), C)
        for h in range(9):
            w.plate(e * (rise(e) + 54 + high * 0.96 * h / 9.5) - t * (46 + high * 0.21 - 0.42 * high * h / 9.5 * 0.5 - high * 0.105), t, s, (5, 5, 22), C)
        w.part = "people"
        person(w, e * (rise(e) + 62 + high * 0.55) - t * 58, e, t, (B, A, C)[k % 3], W.BLUE, (2.5, 2.8), 0.8)


def carts(w):
    for i in range(14):                                           # heaps of what it is made of, and the cat
        k = (i * 8 + 3) % len(VATS)
        u = W.unit(VATS[k] + VATS[(k + 1) % len(VATS)] * 0 + W.tangent_pair(VATS[k])[0] * 0.14)
        c = u * (rise(u) + 50)
        x, y = W.tangent_pair(u)
        if i % 7 == 3:
            f = x
            s = np.cross(u, f)
            w.part = "cat"
            for h, hue in enumerate((A, B, C)):
                w.plate(c + u * 17 + f * (15 * h - 15), f, u, (17, 13, 19), hue)
            w.plate(c + u * 31 + f * 27, f, u, (16, 13, 15), C)
            for z in (-1, 1):
                w.plate(c + u * 42 + f * 27 + s * z * 5, f, u, (5, 5, 9), C)
            w.plate(c + u * 38 - f * 27, f, W.unit(u - f * 0.3), (5, 5, 34), C)
            continue
        hue = (C, B, A)[i % 3]
        w.part = "jar"
        for h, r in ((8, 22), (22, 32), (37, 27), (50, 15), (60, 21)):
            w.plate(c + u * h, x, u, (r, r, 13), hue if h != 37 else W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (B, 0))


def build(w):
    treaders(w)
    carts(w)
    frames(w)
    walls(w)
    core(w)
    air.fill(w, "button", "washing", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="barrel")
    land.first(w, "people", "cat", "jar", "ladder", "pole", "dye", "cloth", "rim", "core")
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
    "whole": look(eye(0.9, 820, 470), Y * 20, 108, Y),
    "vats": look(eye(1.3, 420, 560), VATS[int(len(VATS) * 0.22)] * 480, 100, Y),
    "cloth": look(dirn(FRAMES[1] - 0.62, 0.28) * 700, dirn(FRAMES[1], 0.34) * 640, 100, dirn(FRAMES[1], 0.34)),
    "between": look(dirn(FRAMES[2] - 0.32, -0.78) * 560, dirn(FRAMES[2] + 0.02, -0.26) * 660, 104, dirn(FRAMES[2], -0.34)),
    "rims": look(dirn(2.9, 0.75) * 575, dirn(3.5, 0.50) * 500, 104, dirn(3.1, 0.7)),
    "far": look(eye(4.3, 760, -420), eye(4.3, 440, -40), 108, Y),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Scales", "cytoplasm": ("Drop", "clumps"), "sky": "Verylikeher"}
FLORA = [
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "PowderPuff", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Clawfish", "Mass", 4), ("Betta", "Time", 4), ("Salamander", "Space", 4), ("Catfish", "Charge", 4), ("Heron", "Space", 4))]
HIVES = []
