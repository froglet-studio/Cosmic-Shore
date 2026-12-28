"""It grows in one night, on new ice, and only if nobody breathes.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "gonebymorning"
SEED = 2887
NAME = "They Will Be Gone by the Morning"
DESCRIPTION = "On the first really still night of the winter the sea freezes over, black and quite smooth, and where the ice is a little thin a breath of warm air gets out and turns to frost before it has gone an inch. It does that all night, always on the edge of what is there already, so it comes out in feathers, and the feathers curl over, and by midnight the whole sea is covered in white flowers as big as a hat. There is a crack across the ice with the water still dark in it. Somebody has skated all the way out to look, and has stopped just in time. Fly in under the petals, and down along the crack."
ORIGIN = {
    "maker": "warm wet breath from the sea, freezing on itself",
    "today": "the frost here is a thin coat on other things and has no shape of its own",
    "needs": "new ice, air forty degrees colder than the water, and no wind at all",
}
G0 = 456.0
H = W.frame([0.58, 0.10, 0.81], [0.12, 0.98, -0.20])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def crack(a):
    """Where the crack runs, right round, never straight."""
    return 0.16 * math.sin(2 * a + 0.4) + 0.07 * math.sin(5 * a) + 0.03 * math.sin(11 * a + 1)


def spots():
    out = []
    for k, o in enumerate(W.fibonacci(19)):
        d = X * o[0] + Y * o[1] + Z * o[2]
        a, e = math.atan2(d @ Z, d @ X), math.asin(np.clip(d @ Y, -1, 1))
        if abs(e - crack(a)) < 0.26:
            continue
        out.append((d, 0.78 + 0.32 * abs(math.sin(1.9 * k + 0.4)), k))
    return out


def flowers(w):
    for d, big, k in spots():
        s, f = W.tangent_pair(d)
        w.part = "flower"
        hue = (A, C, B)[k % 3]
        for lay in range(2):
            n = (6, 5)[lay]
            for j in range(n):
                a = math.tau * (j + 0.5 * lay) / n + 0.7 * k
                q = s * math.cos(a) + f * math.sin(a)
                t = np.cross(d, q)
                long = (310, 270)[lay] * big
                rise = (0.92, 1.36)[lay]
                p = d * (G0 + 8) + q * (15, 7)[lay]
                m = 7
                for i in range(m):
                    b = rise - (2.0, 1.55)[lay] * (i / m) ** 1.9        # up, over, and the tip comes down
                    v = W.unit(q * math.cos(b) + d * math.sin(b))
                    step = long / m
                    c = p + v * step / 2
                    nrm = np.cross(t, v)
                    r = 46 * big * math.sin(math.pi * (0.16 + 0.78 * (i + 0.5) / m))
                    w.plate(c, nrm, v, (13 * big, 11, step * 0.96), W.BLUE)
                    if i:                                               # the barbs, close enough to make a feather
                        for z in (-1, 1):
                            for y in (-0.25, 0.25):
                                g = W.unit(v * 0.62 + t * z)
                                w.plate(c + v * step * y + g * (r * 0.62 + 7 * big), W.unit(nrm + t * z * 0.25), g, (17 * big, 6, r * 1.10), hue)
                    p = p + v * step
        w.part = "bud"
        for i in range(2):
            for j in range(6):
                a = math.tau * (j + 0.5 * i) / 6
                q = s * math.cos(a) + f * math.sin(a)
                w.plate(d * (G0 + (40 + 52 * i) * big) + q * (19 - 7 * i) * big, W.unit(q + d * 0.3), d, (18 * big, 8, 50 * big), C if hue != C else A)


def water(w):
    """The crack, with its lips turned up, and the steam that makes it all."""
    n = 92
    for i in range(n):
        a = math.tau * i / n
        e = crack(a)
        d = (X * math.cos(a) + Z * math.sin(a)) * math.cos(e) + Y * math.sin(e)
        a1 = a + 0.02
        e1 = crack(a1)
        v = W.unit((X * math.cos(a1) + Z * math.sin(a1)) * math.cos(e1) + Y * math.sin(e1) - d)
        s = np.cross(d, v)
        open_ = 34 + 13 * math.sin(3 * a + 1)
        w.part = "lip"
        for z in (-1, 1):
            w.plate(d * (G0 + 20) + s * z * open_, W.unit(d * 0.8 - s * z * (0.7 + 0.3 * math.sin(4.1 * i))), v, (42, 9, 34), W.BLUE if (i // 3) % 3 else A)
        w.part = "water"
        w.plate(d * (G0 + 5), d, v, (30, 6, 32), B)
        if i % 3 == 0:
            w.part = "steam"
            for j in range(4):
                b = 0.9 * j + i
                w.plate(d * (G0 + 46 + 42 * j) + s * 15 * math.sin(b) + v * 11 * math.cos(b), s, W.unit(d + s * 0.6 * math.cos(b)), (9 - j, 6, 34), A if i % 2 else W.BLUE)


def skater(w):
    a = 0.75
    e = crack(a) + 0.30
    d = (X * math.cos(a) + Z * math.sin(a)) * math.cos(e) + Y * math.sin(e)
    f = W.unit(-Y + d * (Y @ d))
    w.part = "people"
    person(w, d * (G0 + 2), d, W.unit(f + d * 0.0), C, B, (1.57, 1.57), 1.35)
    w.part = "mark"
    last = None
    for i in range(30):                                             # the way they came, side to side, and the stop
        t = i / 29
        e1 = e + 0.02 + 0.92 * t
        a1 = a + 0.10 * math.sin(7.5 * t) * min(1, 4 * t)
        p = ((X * math.cos(a1) + Z * math.sin(a1)) * math.cos(e1) + Y * math.sin(e1)) * (G0 + 6)
        if last is not None:
            w.plate((p + last) / 2, W.unit(p), p - last, (6, 6, np.linalg.norm(p - last) * 0.92), C)
        last = p
    g = np.cross(d, f)
    for j in range(7):
        v = W.unit(f + g * (j - 3) * 0.3 + d * 0.8)
        w.plate(d * (G0 + 14) + f * 34 + g * (j - 3) * 13 + v * 14, np.cross(v, g), v, (6, 5, 26), W.BLUE)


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


def core(w):
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    skater(w)
    flowers(w)
    water(w)
    core(w)
    land.first(w, "people", "mark", "bud", "flower", "lip", "water", "steam", "core")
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


def on(a, e):
    return (X * math.cos(a) + Z * math.sin(a)) * math.cos(e) + Y * math.sin(e)


BIG = max(spots(), key=lambda q: q[1])[0]
SHOTS = {
    "whole": look(on(0.6, 0.35) * 960, X * 0, 92, Y),
    "skater": look(on(1.15, crack(0.75) + 0.05) * 650, on(0.75, crack(0.75) + 0.28) * 520, 90, on(0.9, 0.2)),
    "crack": look(on(2.6, crack(2.6)) * 590, on(3.3, crack(3.3)) * 500, 100, on(2.6, 0.1)),
    "flower": look(BIG * 800 + W.tangent_pair(BIG)[0] * 420, BIG * 600, 92, BIG),
    "under": look(BIG * 500 + W.tangent_pair(BIG)[1] * 330, BIG * 680 - W.tangent_pair(BIG)[1] * 60, 102, BIG),
    "field": look(on(4.6, -0.75) * 640, on(5.6, -0.6) * 500, 98, on(4.6, -0.75)),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Steam", "cytoplasm": ("Snowmen", "layers"), "sky": "Windowopen"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Lupin", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Space", 5), ("Hare", "Time", 3), ("Firefly", "Charge", 4), ("Beetle", "Mass", 3))]
HIVES = []
