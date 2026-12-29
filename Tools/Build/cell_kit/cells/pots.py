"""Nine pots, still turning.

It begins as a lump in the exact middle of a wheel. A thumb goes in, the wall comes up between two fingers, and from then on every mistake goes all
the way round. The painting is done the same way, by holding the brush still.
"""
import math

import numpy as np

import land
import world as W

KEY = "pots"
SEED = 1279
NAME = "Still Wet"
DESCRIPTION = "Nine painted pots as tall as towers turn on their wheels, banded with keys, waves, leaves and staring eyes. Every one is open at the top. Dive in at the lip, circle the dark inside, and come out of the one that broke."
ORIGIN = {
    "maker": "a shell that is laid down in one long turn",
    "today": "shells here coil to a point (Nautilus, Wentletrap)",
    "needs": "a wall that rises on the spot and can be written on",
}
H = W.frame([0.33, 0.81, 0.48], [0.9, -0.3, 0.1])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(9)]
# height up the wall, and how far out, from foot to lip
SHAPES = {
    "amphora": [(0, 44), (0.05, 40), (0.16, 74), (0.42, 116), (0.62, 112), (0.76, 72), (0.84, 48), (0.95, 50), (1, 64)],
    "bowl": [(0, 60), (0.08, 52), (0.25, 104), (0.6, 150), (0.9, 163), (1, 166)],
    "jar": [(0, 70), (0.2, 100), (0.5, 126), (0.78, 118), (0.92, 82), (1, 88)],
    "vase": [(0, 56), (0.06, 50), (0.28, 98), (0.45, 96), (0.65, 60), (0.82, 52), (1, 96)],
    "jug": [(0, 62), (0.10, 72), (0.36, 118), (0.58, 100), (0.74, 58), (0.92, 54), (1, 70)],
}
POTS = [("amphora", 400), ("bowl", 205), ("jar", 300), ("vase", 390), ("jug", 350), ("amphora", 360), ("jar", 270), ("bowl", 190), ("vase", 340)]
# painted bands, one letter to a tile: # and + are the two paints, o the third, . bare clay
BANDS = {
    "key": ("########", "#......#", "#.####.#", "#.#..#.#", "#.#....#", "#.######"),
    "wave": ("..##....", ".#..#...", "#....#.#", "######.."),
    "tooth": ("+.......", "+++.....", "+++++...", "+++++++."),
    "eyes": (".######.", "#......#", "#..oo..#", "#..oo..#", "#......#", ".######."),
    "leaf": ("...++...", "..++++..", ".++++++.", "..++++..", "...++..."),
    "net": ("#...#...", ".#.#.#.#", "..#...#.", ".#.#.#.#"),
}
ORDER = [("tooth", "key", "leaf"), ("wave", "net"), ("leaf", "eyes", "tooth"), ("wave", "key", "tooth"), ("tooth", "eyes", "wave"),
         ("wave", "eyes", "tooth"), ("tooth", "key", "leaf"), ("leaf", "tooth"), ("wave", "leaf", "net")]


def axes(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.9 * k + 0.3
    x = a * math.cos(t) + b * math.sin(t)
    return d, x, np.cross(d, x)


def wall(shape, tall):
    """The outline as points evenly spaced along the clay."""
    S = np.array(SHAPES[shape], float)
    t = np.linspace(0, 1, 200)
    r = np.interp(t, S[:, 0], S[:, 1])
    for _ in range(14):                                          # thumbed smooth, but not at the foot or the lip
        r[1:-1] = (r[:-2] + 2 * r[1:-1] + r[2:]) / 4
    return W.resample(np.column_stack([r, t * tall, 0 * t]), 17.5)[:, :2]


def pot(w, k):
    shape, tall = POTS[k]
    d, x, y = axes(k)
    team, other, third = (W.TEAMS[(k + i) % 3] for i in range(3))
    o = lambda e: x * math.cos(e) + y * math.sin(e)
    base = d * (G0 + 62)
    P = wall(shape, tall)
    m = len(P) - 1
    rows, spare = [], ORDER[k]                                   # which line of which band each row of clay carries
    for name in spare:
        rows += ["line", "bare"] + [(name, i) for i in range(len(BANDS[name]))][::-1] + ["bare"]
    rows = (["bare"] + rows + ["line"] + ["bare"] * 60)[:m]
    if len(rows) > 2:
        rows[-1] = "line"
    wide = max(P[:, 0])
    n = int(math.tau * wide / 18.5)
    n -= n % 24 if n >= 40 else n % 8
    broken = k == 4
    for j in range(m):
        r, h = (P[j] + P[j + 1]) / 2
        g = (P[j + 1] - P[j])
        g = g / np.linalg.norm(g)
        L = np.linalg.norm(P[j + 1] - P[j])
        join = 1 if r > wide * 0.52 else 2                       # two tiles become one where the wall draws in
        what = rows[j]
        for i in range(0, n, join):
            e = math.tau * (i + join / 2) / n
            if broken and h > 90 and abs((e - 1.2 + math.pi) % math.tau - math.pi) < 0.28 + 0.75 * (h - 90) / tall + 0.10 * math.sin(5 * j):
                continue
            if what == "bare":
                hue = W.BLUE
            elif what == "line":
                hue = third
            else:
                row = BANDS[what[0]][what[1]]
                q = row[i % len(row)]
                hue = {"#": team, "+": other, "o": third, ".": W.BLUE}[q]
            u = o(e)
            w.part = "paint" if hue != W.BLUE else "clay"
            w.plate(base + d * h + u * r, u * g[1] - d * g[0], d * g[1] + u * g[0], (math.tau * r / n * join * 0.90, 7, L * 0.90), hue)
    w.part = "lip"
    r, h = P[-1]
    q = int(math.tau * r / 24)
    for i in range(q):
        e = math.tau * i / q
        w.plate(base + d * (h + 9) + o(e) * (r + 2), d, np.cross(d, o(e)), (17, 9, math.tau * r / q * 0.93), team)
    w.part = "handle"
    if shape in ("amphora", "jug"):
        i0, i1 = (0.90, 0.58) if shape == "amphora" else (0.93, 0.45)
        for g in ((0, math.pi) if shape == "amphora" else (math.pi + 1.2,)):
            u = o(g)
            a = u * (np.interp(i0 * tall, P[:, 1], P[:, 0]) + 11) + d * i0 * tall
            b = u * (np.interp(i1 * tall, P[:, 1], P[:, 0]) + 11) + d * i1 * tall
            C = [base + a * (1 - t) ** 3 + (a + u * 95 + d * 40) * 3 * t * (1 - t) ** 2 + (b + u * 80 + d * 25) * 3 * t * t * (1 - t) + b * t ** 3 for t in np.linspace(0, 1, 30)]
            for z in (1, -1):
                w.rod(np.array(C) + np.cross(d, u) * z * 8, 14, 11, 20, team if z > 0 else other, normal=np.cross(d, u), fill=0.93)
    if broken:                                                   # the piece that came out, on its way down
        rng = np.random.default_rng(SEED)
        for q in range(16):
            u = o(1.2 + rng.uniform(-0.8, 0.8))
            c = base + d * rng.uniform(40, 330) + u * rng.uniform(170, 260)
            n1 = W.unit(rng.normal(size=3))
            a = W.tangent_pair(n1)[0]
            b = np.cross(n1, a)
            w.part = "shard"
            for p in range(2):
                for s in range(2):
                    if (p, s) != (1, 1):
                        w.plate(c + a * 17 * p + b * 17 * s, n1, a, (15.5, 7, 15.5), (team, W.BLUE, other)[(p + s + q) % 3])
    # the wheel under it, and the heavy one below that is kicked
    w.part = "wheel"
    for r, h, wide2, thick in ((wide * 0.30, 50, 30, 9), (wide * 0.30 + 33, 50, 30, 9), (wide * 0.30 + 60, 50, 17, 15), (wide * 0.6 + 42, 14, 34, 15)):
        q = max(6, int(math.tau * r / 29))
        for i in range(q):
            e = math.tau * i / q
            w.plate(d * (G0 + h) + o(e) * r, d, np.cross(d, o(e)), (wide2 * 0.92, thick, math.tau * r / q * 0.92), other if i % 4 == 0 else W.BLUE)
    w.plate(d * (G0 + 31), x, d, (20, 20, 22), W.BLUE)


def cups(w):
    """A shelf's worth of small ones, thrown to warm up, in a long line round the world."""
    f = H[:, 2]
    a, b = W.tangent_pair(f)
    for i in range(30):
        e = math.tau * i / 30
        d = W.unit(a * math.cos(e) + b * math.sin(e) + f * 0.30 * math.sin(3 * e))
        c = d * (1010 + 45 * math.sin(4 * e))
        if min(np.linalg.norm(c - s * (G0 + 62 + POTS[k][1])) for k, s in enumerate(SPOTS)) < 150:
            continue
        up = W.unit(d + 0.6 * W.unit(np.cross(d, f)) * math.sin(2.1 * i))
        x, y = W.tangent_pair(up)
        hue = W.TEAMS[i % 3]
        w.part = "cup"
        for j, (r, h) in enumerate(((15, 0), (22, 17), (25, 35))):
            for q in range(8):
                g = math.tau * q / 8
                u = x * math.cos(g) + y * math.sin(g)
                w.plate(c + up * h + u * r, u, up, (math.tau * r / 8 * 0.86, 5, 15.5), hue if j != 1 else W.TEAMS[(i + 1) % 3] if q % 2 else W.BLUE)
        w.plate(c - up * 9, up, x, (22, 5, 22), W.BLUE)
        w.rod([c + x * 28 + up * 34, c + x * 45 + up * 26, c + x * 43 + up * 8, c + x * 23 - up * 1], 5, 6, 12, hue, normal=y, fill=0.92)


def ground(w):
    """One groove from pole to pole, as the finger leaves it, with splashes of slip."""
    turns = 42
    pts = []
    f = H[:, 1]
    a, b = H[:, 0], H[:, 2]
    n = 2300
    SL = [W.unit(H @ v) for v in np.random.default_rng(SEED).normal(size=(22, 3))]
    for i in range(n):                                           # equal steps along the groove
        c = 1 - 2 * (i + 0.5) / n
        q = math.acos(c)
        e = q / math.pi * math.tau * turns
        d = f * c + (a * math.cos(e) + b * math.sin(e)) * math.sin(q)
        pts.append(d)
    for i in range(n):
        d = pts[i]
        g = pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]
        g = W.unit(g - d * (g @ d))
        m = int(np.argmax([s @ d for s in SL]))
        near = math.acos(min(1, SL[m] @ d)) * G0
        slip = near < 46 + 9 * math.sin(5 * i)
        w.part = "slip" if slip else "ridge"
        L = 4 * math.pi * G0 ** 2 / n / (math.pi * G0 / turns)
        w.plate(d * (G0 - 4 + (4 if slip else 0)), W.unit(d + 0.22 * np.cross(g, d)), g, (29, 7, L * 0.88), W.TEAMS[m % 3] if slip else W.BLUE)
        if i % 51 == 0:
            w.sow(d * (G0 + 3), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 51) % 3])


def build(w):
    for k in range(9):
        pot(w, k)
    cups(w)
    ground(w)
    land.first(w, "lip", "handle", "paint", "clay", "wheel", "cup", "shard", "slip", "ridge")


def by(k, h, back, turn, look, fov=82):
    d, x, y = axes(k)
    o = x * math.cos(turn) + y * math.sin(turn)
    return {"pos": (d * h + o * back).tolist(), "target": (d * look).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "amphora": by(0, 760, 390, 1.3, 720),
    "bowl": by(1, 860, 250, 0.4, 620),
    "vase": by(3, 700, 380, 0.9, 710),
    "broken": by(4, 760, 380, 1.2, 690),
    "jar": by(2, 640, 370, 2.0, 660),
}
PARTS = {"nucleus": "Potterswheel", "membrane": "Bicycles", "cytoplasm": ("Drop", "streams"), "sky": "Fourthattempt"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 5), ("Beetle", "Mass", 5), ("Silkmoth", "Charge", 5), ("Swallow", "Space", 5))]
HIVES = []
