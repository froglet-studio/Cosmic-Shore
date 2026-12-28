"""A safety pin holding a torn hem together, with the core in the coil at the end of it.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "untiltonight"
SEED = 1889
NAME = "It Will Do Until Tonight"
DESCRIPTION = "It went on the bus, on the way there. There was a noise, and a draught. Somebody very kind had this in the bottom of a bag, and has said that nobody will notice. The core is in the coil at the end of the pin, where the spring is. One arm goes along the outside. The other goes in through the cloth and out again, and in, and out, and under the little tin cap, and that cap is all there is between you and the worst evening of your life. Go along the seam and see what has let go. All the threads are waving. Do not lift your arms up. Do not dance to the next one."
ORIGIN = {
    "maker": "a stranger in a queue",
    "today": "they have just started playing the one that everybody knows",
    "needs": "a road that goes in and out of the cloth beside the pin",
}
PIN, CLOTH, THREAD = W.TEAMS
X = W.unit([0.95, 0.24, 0.18])
Y = W.unit(np.array([0.0, 1.0, 0.0]) - X * X[1])
Z = np.cross(X, Y)
UP = np.array([0.0, 1.0, 0.0])


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def ok(p, lo=446, hi=1130):
    return lo < np.linalg.norm(p) < hi


def rod(w, P, r, part, colour, sides=7, step=46, every=6):
    """A round wire along the points of P, with a pale ring now and then where the light catches it."""
    P = np.asarray(P, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = max(1, int(s[-1] / step))
    u = None
    for i in range(n):
        q = (i + 0.5) / n * s[-1]
        j = min(len(P) - 2, max(0, int(np.searchsorted(s, q)) - 1))
        g = W.unit(P[j + 1] - P[j])
        c = P[j] + g * (q - s[j])
        u = W.tangent_pair(g)[0] if u is None else W.unit(u - g * float(u @ g))
        v = np.cross(g, u)
        rr = r(q / s[-1]) if callable(r) else r
        for e in range(sides):
            a = math.tau * e / sides
            d = u * math.cos(a) + v * math.sin(a)
            if ok(c + d * rr):
                w.part = part
                w.plate(c + d * rr, d, g, (math.tau * rr / sides * 0.92, 6, s[-1] / n * 0.93), W.BLUE if i % every == every - 1 else colour)


def fold(x):
    """How far the cloth stands off the line of the pin, along it: over, under, over, under."""
    return 92 * math.sin(x / 118.0)


def pin(w):
    """The coil round the core, then two arms going the same way: a plain one above, a sharp one below it, and the tin cap on both."""
    P = []
    for t in np.linspace(0, 1, 260):                                         # two and a half turns round the core
        a = math.radians(105) + math.tau * 2.42 * t
        P.append(at(500 * math.cos(a), 500 * math.sin(a), 170 - 340 * t))
    rod(w, P, 40, "coil", PIN)
    top = [P[0], at(60, 540, 175), at(300, 620, 160), at(700, 640, 110), at(860, 610, 90)]
    low = [P[-1], at(0, -540, -170), at(330, -590, -110), at(900, -420, 60)]
    rod(w, land_line(top), 40, "arm", PIN)
    rod(w, land_line(low), lambda t: 36 * min(1.0, 4.0 * (1 - t) + 0.15), "arm", PIN)
    for i in range(7):                                                       # the cap, a bent tin shield joining the two
        for j in range(-2, 3):
            y = -470 + 178 * i
            p = at(940 - 0.00012 * y * y - 14 * j * j, y, 74 + 58 * j)
            if ok(p, 446, 1135):
                w.part = "cap"
                w.plate(p, W.unit(X + Z * 0.25 * j), Y, (54, 9, 164), W.BLUE if abs(j) == 2 else PIN)


def land_line(points, n=90):
    """A smooth line through a few points."""
    P = [np.asarray(q, float) for q in points]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for k in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n // (len(P) - 3), endpoint=k == len(P) - 3):
            a, b, c, d = P[k - 1:k + 3]
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - 3 * c + d - a) * t ** 3))
    return out


def cloth(w):
    """Two pieces of weave under the core, one each side of the tear, folded over and under the pin; loose threads along the edges."""
    rng = np.random.default_rng(SEED)

    def y0(x, z):
        return -590 + 0.10 * (x - 200) * (x > 200) + fold(x) * math.exp(-((z + 40) / 430) ** 2) * (x > 60) - 0.00012 * z * z

    def edge(x):
        return -330 + 0.10 * x + 20 * math.sin(x / 60), 40 - 0.02 * x + (120 if x < 60 else 0) * 0 + 20 * math.sin(x / 75 + 2)
    for i in range(-15, 16):
        for j in range(-14, 14):
            x, z = i * 64.0, j * 64.0 + 30
            lo, hi = edge(x)
            if x < 60 and lo < z < hi:                                       # the tear is open where the pin has not got to
                continue
            for q in (0, 1):
                p = at(x, y0(x, z) + (16 if q == (i + j) % 2 else -16), z)
                if ok(p):
                    sl = (y0(x + 6, z) - y0(x - 6, z)) / 12
                    g = W.unit(X + Y * sl)
                    n = np.cross(Z, g)
                    w.part = "weave"
                    w.plate(p, n, Z if q else g, (44, 8, 61 * (1 if q else math.sqrt(1 + sl * sl))), CLOTH if q else W.BLUE)
    for k in range(210):                                                     # sequins, some hanging by their last thread
        x, z = rng.uniform(-900, 940), rng.uniform(-760, 800)
        lo, hi = edge(x)
        if x < 90 and lo - 60 < z < hi + 60 or 60 < x and -120 < z < 60:
            continue
        sl = (y0(x + 6, z) - y0(x - 6, z)) / 12
        tilt = rng.normal(size=2) * 0.22
        n = W.unit(Y - X * (sl + tilt[0]) + Z * tilt[1])
        c = at(x, y0(x, z) + 52, z)
        u, v = W.tangent_pair(n)
        if ok(c):
            w.part = "sequin"
            w.plate(c, n, W.unit(u + v * rng.normal()), (47, 18, 47), W.BLUE if k % 6 == 0 else THREAD)
    for i in range(-27, 3):
        x = i * 34.0
        for s, z in zip((1, -1), edge(x)):
            ph, long = rng.uniform(0, math.tau), rng.uniform(140, 330)
            rise = rng.uniform(0.35, 1.2)
            last = None
            for k in range(9):
                t = k / 8
                q = at(x + 34 * math.sin(4 * t + ph) * t, y0(x, z) + long * rise * t * (1.3 - 0.5 * t), z + s * long * 0.45 * t)
                if last is not None:
                    p, d = (q + last) / 2, q - last
                    if ok(p):
                        g = W.unit(d)
                        w.part = "thread"
                        w.plate(p, W.unit(np.cross(X, g)), g, (30 - 14 * t, 14, np.linalg.norm(d) * 0.93), THREAD)
                last = q


def build(w):
    pin(w)
    cloth(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "coil", "arm", "cap", "thread", "sequin", "weave")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 1120 + Y * 120, Y * -20, 116),
    "cloth": eye(at(620, -160, 900), at(420, -560, 0), 104),
    "tear": eye(at(-1000, -120, 380), at(200, -520, -60), 104),
    "coil": eye(at(-700, 520, 720), at(100, 0, 0), 106),
}
PARTS = {"nucleus": "Pincushion", "membrane": "Throughtheeye", "cytoplasm": ("Hemming", "streams"), "sky": "Moonring"}
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Charge", 4), ("Silkmoth", "Time", 2), ("Swallow", "Space", 3), ("Kitten", "Mass", 1))]
HIVES = []
