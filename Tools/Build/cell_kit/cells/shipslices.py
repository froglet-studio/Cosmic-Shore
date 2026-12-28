"""A ship being put together out of slices, like a loaf the wrong way round.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "shipslices"
SEED = 3972
NAME = "It Goes On the End of That One"
DESCRIPTION = "A big ship on blocks in six slices with a crane holding the seventh, and you can see everybody's bedroom."
ORIGIN = {
    "maker": "steel plate, a drawing and somebody very brave with a saw",
    "today": "a ship like a loaf, going together",
    "needs": "the slice with the kitchen in it",
}
G0 = 456.0
H = W.frame([0.96, -0.12, 0.26], [0.14, 0.97, 0.18])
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


SLICE = 104.0
BEAM = 118.0


def rise(d):
    return 464 + 3 * math.sin(7 * (d @ X)) * math.sin(6 * (d @ Y))


def hull(z):
    """How wide she is, that far up. She has a very good figure."""
    t = max(0.0, min(1.0, z / 236))
    return BEAM * (0.52 + 0.48 * math.sin(min(1.0, t * 1.5) * math.pi / 2) ** 0.8)


def slice_(w, c, f, g, u, k, narrow=1.0):
    """You can see everybody's bedroom."""
    hue = (C, B)[k % 2]
    for i in range(4):
        z = 236 * (i + 0.5) / 4
        b = hull(z) * narrow
        db = (hull(z + 28) - hull(z - 28)) * narrow / 56
        for s in (-1, 1):
            w.part = "hull"
            for j in (-0.25, 0.25):
                w.plate(c + g * s * b + u * z + f * SLICE * j, W.unit(g * s - u * db), f, (59 * math.hypot(1, db) * 0.93, 12, SLICE * 0.5 * 0.92), C if i < 1 else (hue if i < 3 else W.BLUE))
    for j in (-1, 0, 1):
        w.part = "keel"
        w.plate(c + g * j * BEAM * 0.35 * narrow - u * 4, W.unit(u - g * j * 0.1), f, (BEAM * 0.33 * narrow, 13, SLICE * 0.93), B)
    for i in range(1, 5):
        z = 59 * i - 2
        b = hull(z) * narrow - 13
        for j in (-1, 1):
            w.part = "deck"
            w.plate(c + u * z + g * j * b / 2, u, f, (b * 0.95, 8, SLICE * 0.90), W.BLUE if i < 4 else A)
    for i in range(3):
        for j in (-1, 1):
            q = c + u * (59 * (i + 1) + 5) + g * j * hull(59 * i + 80) * narrow * 0.5
            what = (i + k + (j > 0)) % 4
            w.part = "room"
            if what == 0:                                         # a bed
                w.plate(q + u * 13, u, f, (31, 12, 66), A)
                w.plate(q + u * 22 + f * 24, u, f, (24, 8, 14), W.BLUE)
            elif what == 1:                                       # a table and two chairs
                w.plate(q + u * 21, u, f, (32, 5, 34), C)
                w.plate(q + u * 10, g, u, (8, 8, 17), C)
                for s in (-1, 1):
                    w.plate(q + u * 12 + f * s * 32, u, f, (15, 20, 13), A)
            elif what == 2:                                       # an engine, by the look of it
                for s in (-1, 0, 1):
                    w.plate(q + u * 20 + f * s * 24, f, u, (30, 18, 34), B)
            else:                                                 # a bath, and somebody in it
                w.plate(q + u * 11, u, f, (30, 16, 60), A)
                w.plate(q + u * 27 + f * 14, u, f, (13, 15, 13), C)


def ship(w):
    for k in range(6):
        c = Z * 560 + X * (-338 + SLICE * 1.04 * k)
        slice_(w, c, X, Y, Z, k, 1.0 if k else 0.86)
    for k in range(2):                                            # the front end
        n = (0.62, 0.24)[k]
        c = Z * (560 + 6 * k) + X * (-338 - 92 * (k + 1))
        for i in range(4):
            z = 236 * (i + 0.5) / 4
            for s in (-1, 1):
                a, b = hull(z) * (0.86, 0.62)[k], hull(z) * (0.62, 0.16)[k]
                p, q = c + X * 46 + Y * s * a + Z * z, c - X * (46 + 11 * i) + Y * s * b + Z * z
                v = W.unit(q - p)
                w.part = "hull"
                w.plate((p + q) / 2, W.unit(np.cross(v, Z) * -s), v, (56, 12, np.linalg.norm(q - p) * 0.93), C if i < 1 else (B if i < 3 else W.BLUE))
        w.part = "deck"
        w.plate(c + Z * 234, Z, X, (hull(236) * (1.2, 0.6)[k], 9, 84), A)
    for h in range(3):                                            # where the captain is going to stand
        for i in range(3 - (h == 2)):
            for s in (-1, 1):
                w.part = "bridge"
                w.plate(Z * (826 + 42 * h) + X * (-300 + 62 * i) + Y * s * (70 - 13 * h), Y, X, (38, 8, 58), W.BLUE if i % 2 else A)
        w.part = "bridge"
        w.plate(Z * (847 + 42 * h) + X * -250, Z, X, (146 - 26 * h, 7, 170 - 20 * h), W.BLUE)
    for h in range(4):
        for i in range(8):
            o = X * math.cos(math.tau * i / 8) + Y * math.sin(math.tau * i / 8)
            w.part = "funnel"
            w.plate(Z * (826 + 33 * h) + X * (-60 - 7 * h) + o * 33, o, Z, (25, 8, 31), C if h != 2 else A)


def gantry(w):
    """That one goes on the end of that one. No, the other way up."""
    top = 1010.0
    for x in (150, 420):
        for s in (-1, 1):
            foot = Y * s * 330 + X * x
            z0 = math.sqrt(max(120.0, 468 ** 2 - (foot @ foot))) if foot @ foot < 468 ** 2 else 40.0
            w.part = "crane"
            bar(w, foot + Z * z0, Y * s * 236 + X * x + Z * top, 11, 22, C, W.BLUE)
    for x in (150, 420):
        w.part = "crane"
        bar(w, Y * -250 + X * x + Z * (top + 16), Y * 250 + X * x + Z * (top + 16), 9, 24, C, B)
    for s in (-1, 1):
        w.part = "crane"
        bar(w, Y * s * 120 + X * 138 + Z * (top + 42), Y * s * 120 + X * 432 + Z * (top + 42), 6, 19, B, C)
    c = Z * 672 + X * 364
    f = W.unit(X + Y * 0.20)
    slice_(w, c, f, np.cross(Z, f), Z, 6)
    for s in (-1, 1):
        for t in (-1, 1):
            w.part = "wire"
            bar(w, c + Z * 240 + np.cross(Z, f) * s * 92 + f * t * 36, Z * (top + 30) + X * (364 + 8 * t) + Y * s * 60, 4, 6, A)
    for m in range(2):                                            # and there is the rest of her, on the back of the yard
        d = (W.unit(-Z * 0.35 + X * 0.94), W.unit(-Z * 0.95 + X * 0.05 - Y * 0.3))[m]
        f = turned(d, Y)
        slice_(w, d * 494, f, np.cross(d, f), d, 7 + m)
        for s in (-1, 1):
            w.part = "block"
            w.plate(d * 474 + np.cross(d, f) * s * 36, d, f, (28, 28, 92), C)


def props(w):
    """A great many bits of wood, and a feeling that it will probably be all right."""
    for k in range(7):
        for s in (-1, 0, 1):
            p = X * (-400 + 104 * k) + Y * s * 62
            if p @ p > 462 ** 2:
                continue
            z0 = math.sqrt(466 ** 2 - (p @ p))
            H = 548 - z0
            m = max(1, round(H / 44))
            for i in range(m):
                w.part = "block"
                w.plate(p + Z * (z0 + H * (i + 0.5) / m), Z, X if i % 2 else Y, (32, H / m * 0.90, 58), C if i % 2 else B)
    for k in range(7):
        for s in (-1, 1):
            x = -390 + 104 * k
            a = X * x + Y * s * 215
            if a @ a > 455 ** 2:
                continue
            z0 = math.sqrt(466 ** 2 - (a @ a))
            w.part = "prop"
            bar(w, a + Z * z0, X * x + Y * s * 124 + Z * 690, 5, 12, B)


def yard(w):
    for k in range(13):
        a = math.tau * k / 13
        d = W.unit(X * math.cos(a) * 0.86 + Y * math.sin(a) * 0.95 + Z * (0.32 + 0.10 * math.sin(2 * k)))
        if abs(d @ Y) < 0.25 and d @ Z > 0.3:
            continue
        f = turned(d, Z)
        c = d * (rise(d) + 4)
        w.part = "people"
        person(w, c, d, f, (A, C, B)[k % 3], C if k % 3 != 1 else A, ((2.8, 1.2), (1.4, 1.4), (0.5, 2.7))[k % 3], 0.92)
        if k % 3 == 1:                                            # sparks, and a mask
            m = c + d * 76 + f * 52
            for v in W.fibonacci(16):
                if v @ d < -0.5:
                    continue
                w.part = "spark"
                w.plate(m + v * 38, np.cross(v, W.tangent_pair(v)[0]), v, (5, 5, 26), C if v @ f > 0 else A)
    d = W.unit(-X * 0.93 - Z * 0.12)                              # a lady with a bottle. She has been practising
    f = turned(d, Z)
    g = np.cross(d, f)
    c = d * (rise(d) + 4)
    for i in range(3):
        for j in range(3):
            w.part = "stand"
            w.plate(c + f * (-46 + 46 * i) + g * (-46 + 46 * j) + d * 40, d, f, (44, 9, 44), A if (i + j) % 2 else C)
    for s in (-1, 1):
        for t in (-1, 1):
            w.plate(c + f * s * 56 + g * t * 56 + d * 17, f, d, (10, 10, 38), B)
    w.part = "people"
    person(w, c + d * 45, d, f, C, A, (2.7, 0.6), 1.1)
    w.part = "bottle"
    for i in range(3):
        w.plate(c + d * (196 + 24 * i) + g * 42 + f * 9 * i, f, W.unit(d + f * 0.4), ((23, 21, 10)[i], (23, 21, 10)[i], 23), B if i < 2 else W.BLUE)
    for i, e in enumerate(W.fibonacci(90)):
        if e @ Z < 0.1 and i % 3 == 0 and e @ d < 0.85 and e @ W.unit(-Z * 0.35 + X * 0.94) < 0.86 and e @ W.unit(-Z * 0.95 + X * 0.05 - Y * 0.3) < 0.86:
            w.sow(e * (rise(e) + 3), e, (W.BED, W.CLIMB, W.LEDGE)[i // 3 % 3])


def floor(w):
    def paint(d, i, h):
        if min(abs(d @ Y - 0.42), abs(d @ Y + 0.42)) < 0.035:
            return ("rail", C, False, 0)
        return ("slab", (W.BLUE, B, W.BLUE, W.BLUE)[(i // 2 + h // 2) % 4], False, 0)
    ground(w, rise, 28, paint, Y)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ship(w)
    gantry(w)
    props(w)
    yard(w)
    floor(w)
    core(w)
    air.fill(w, "parcel", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "people", "bottle", "stand", "spark", "wire", "room", "funnel", "bridge", "hull", "deck", "keel", "crane", "block", "prop", "rail", "slab", "core")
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
    "whole": look(Z * 960 + Y * 860 + X * 330, Z * 680, 106, Z),
    "rooms": look(Z * 760 + X * 560 - Y * 60, Z * 680 + X * 100, 106, Z),
    "on": look(Z * 830 + X * 130 - Y * 430, Z * 780 + X * 300, 104, Z),
    "under": look(Z * 520 - X * 420 - Y * 330, Z * 640 - X * 60, 108, Z),
    "bottle": look(-X * 840 + Z * 160 + Y * 260, -X * 540 + Z * 160, 104, Z),
    "far": look(-Z * 760 + X * 700 - Y * 420, X * 200, 108, Z),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Captainsbeard", "cytoplasm": ("Moorings", "clumps"), "sky": "Mostofhim"}
FLORA = [
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TubeSponge", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Guitarfish", "Charge", 4), ("BoxJelly", "Mass", 4), ("SeaDragon", "Time", 4), ("Solaster", "Space", 4), ("CombJelly", "Time", 4))]
HIVES = []
