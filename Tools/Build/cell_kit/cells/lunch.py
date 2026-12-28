"""The lining of the small intestine, an hour after lunch.

It is made to have as much of itself as it can. The wall is thrown up into fingers, and the fingers are covered in cells, and the cells are covered in
smaller fingers. Each has a loop of blood in it for the sugar and one blunt pipe up the middle for the fat. The skin is born at the bottom, in the pits,
and rides up, and falls off the tip five days later. Nobody in there has ever met anyone from last week.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "lunch"
SEED = 1033
NAME = "An Hour After Lunch"
DESCRIPTION = "The lining of a gut, which is all fingers. They stand in from the wall on every side, soft and close as velvet, and lean the way lunch is going. Some are open down one side, and you can see the loop of blood and go up inside. Sugar drifts past in rings. Fly the valleys, down among the roots."
ORIGIN = {
    "maker": "an animal that wanted to be bigger on the inside",
    "today": "a grazer eats a prism and the prism is gone at once",
    "needs": "a creature you can be swallowed by, and a slow way out of it",
}
SKIN, BLOOD, FOOD = W.TEAMS
WALL = 1112.0
AX = W.unit(np.array([0.26, 0.20, 0.94]))                                 # lunch goes round this


def flow(d):
    """Which way things are moving, past a point on the wall."""
    t = np.cross(AX, d)
    return t / max(np.linalg.norm(t), 0.25) + 0.35 * (AX - d * (AX @ d))


def build(w):
    rng = w.rng
    seats = [d for d in W.fibonacci(38)]
    for n, d in enumerate(seats):
        lean = flow(d)
        a = W.unit(np.cross(d, W.unit(lean)))                             # broad across the stream, thin along it
        long = 470 + 80 * math.sin(n * 2.4) + 30 * rng.random()
        opened = n % 4 == 1
        rows = int(long / 58)

        def mid(s):
            return d * (WALL - 20 - long * s * (1 - 0.10 * s)) + lean * 230 * s ** 2.0 + a * 14 * math.sin(5 * s + n)

        for m in range(rows + 1):
            s = (m + 0.35) / (rows + 0.6)
            c = mid(s)
            ax = W.unit(mid(s + 0.02) - mid(s - 0.02))
            x = W.unit(a - ax * (a @ ax))
            y = np.cross(ax, x)
            swell = (1 + 0.30 * math.exp(-(s / 0.10) ** 2)) * math.sqrt(max(1 - max(0, (s - 0.62) / 0.40) ** 2, 0.05)) * (1 + 0.05 * math.sin(9 * s + n))
            wide, thin = 142 * swell, 84 * swell
            k = max(int(math.tau * math.sqrt((wide ** 2 + thin ** 2) / 2) / 58), 6)
            for i in range(k):
                q = math.tau * (i + 0.5 * (m % 2)) / k
                o = x * math.cos(q) * wide + y * math.sin(q) * thin
                nrm = W.unit(x * math.cos(q) * thin + y * math.sin(q) * wide + ax * 0.35 * max(0, (s - 0.6)) * 60)
                if opened and math.sin(q) > 0.35 and 0.12 < s < 0.86:     # cut open down the lee side
                    continue
                cup = (i * 5 + m * 3 + n) % 13 == 0
                w.part = "cup" if cup else "skin"
                w.plate(c + o, nrm, ax, (54, 14, 53), W.BLUE if cup or m == 0 else BLOOD if s > 0.78 else SKIN)    # it reddens as it nears the end
                if s > 0.66 and not cup:                                  # and the fingers on the fingers, thickest at the end
                    w.part = "brush"
                    for f in (-1, 1):
                        w.plate(c + o + nrm * 20 + np.cross(nrm, ax) * 13 * f, ax, nrm, (7, 7, 22), W.BLUE)
        tip = mid(1.0)
        ax = W.unit(mid(1.0) - mid(0.96))
        w.part = "skin"
        w.plate(tip, ax, a, (56, 14, 56), BLOOD)
        if n % 3 == 0:                                                    # five days up, it lets go
            w.part = "shed"
            for j in range(3):
                p = tip + W.unit(lean) * (74 + 62 * j) + ax * 22 * (j + 1) + rng.normal(size=3) * 9
                w.plate(p, W.unit(rng.normal(size=3)), rng.normal(size=3), (44, 12, 44), BLOOD)
        S = np.linspace(0.02, 0.88, 16)
        w.part = "loop"                                                   # up one side, over, and down the other, with rungs between
        up = [mid(s) + a * 68 for s in S]
        down = [mid(s) - a * 68 for s in S[::-1]]
        if opened:
            w.rod(np.array(up + [mid(0.93)] + down), 26, 26, 52, BLOOD, fill=0.96)
            for s in np.linspace(0.16, 0.80, 7):
                p, t = mid(s), W.unit(mid(s + 0.02) - mid(s - 0.02))
                w.plate(p + np.cross(t, a) * 12, np.cross(t, a), W.unit(a + t * 0.5 * (-1) ** int(s * 10)), (11, 11, 112), BLOOD)
            w.part = "pipe"
            w.rod(np.array([mid(s) - np.cross(ax, a) * 22 for s in np.linspace(0.0, 0.74, 12)]), 30, 30, 56, FOOD, fill=0.95)
    w.part = "pit"                                                        # between them, the pits where the skin is made
    pits = 0
    for d in W.fibonacci(120):
        near = max(float(d @ e) for e in seats)
        if near > math.cos(0.20):
            continue
        pits += 1
        x, y = W.tangent_pair(d)
        for m in range(2):
            for i in range(7):
                q = math.tau * (i + 0.5 * m) / 7
                o = x * math.cos(q) + y * math.sin(q)
                w.plate(d * (WALL - 2 + 30 * m) + o * (50 - 9 * m), W.unit(o - d * 0.5 * (1 - m)), np.cross(d, o), (48, 14, 36), W.BLUE if m else FOOD)
    w.part = "floor"                                                      # and the muscle behind it, going round, one plain floor
    x, y = W.tangent_pair(AX)
    for m in range(38):
        lat = (m + 0.5) * math.pi / 38 - math.pi / 2
        k = int(math.tau * 1145 * math.cos(lat) / 128)
        for i in range(k):
            q = math.tau * (i + 0.5 * (m % 2)) / k
            u = (x * math.cos(q) + y * math.sin(q)) * math.cos(lat) + AX * math.sin(lat)
            w.plate(u * 1145, u, np.cross(AX, u), (86, 9, 121), W.BLUE)
    w.part = "sugar"                                                      # lunch, by now: six-sided rings, by twos and threes, and one long chain not yet cut
    def ring(c, nrm, r, dom=FOOD):
        a, b = W.tangent_pair(nrm)
        for i in range(6):
            q = math.tau * i / 6
            o = a * math.cos(q) + b * math.sin(q)
            w.plate(c + o * r, o, np.cross(nrm, o), (r * 0.44, r * 0.34, r * 0.92), W.BLUE if i == 0 else dom)
    x, y = W.tangent_pair(AX)
    for i in range(30):
        q = math.tau * i / 30 * 0.80
        c = (x * math.cos(q) + y * math.sin(q)) * (520 + 26 * math.sin(3 * q)) + AX * (95 * math.sin(2.2 * q) - 30)
        ring(c, W.unit(AX + 0.6 * np.array([math.sin(i), math.cos(i), 0])), 38)
    for i, d in enumerate(W.fibonacci(15)):
        p = d * (505 + 70 * rng.random())
        nrm = W.unit(rng.normal(size=3))
        ring(p, nrm, 27)
        if i % 2:
            ring(p + W.tangent_pair(nrm)[0] * 58, W.unit(nrm + 0.4 * rng.normal(size=3)), 27)
    k = 0
    for n, d in enumerate(seats):
        if k >= 24:
            continue
        w.sow(d * (WALL - 40) + W.unit(np.cross(d, flow(d))) * 180, -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
        k += 1
    land.first(w, "loop", "pipe", "sugar", "cup")
    room.open_starts(w)


def eye(p, q, fov=92, up=None):
    s = {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov}
    if up is not None:
        s["up"] = np.asarray(up, float).round(3).tolist()
    return s


_x, _y = W.tangent_pair(AX)
_open = [d for n, d in enumerate(W.fibonacci(38)) if n % 4 == 1]
_d = min(_open, key=lambda d: abs(d @ AX - 0.1))
SHOTS = {
    "whole": eye(AX * 640 - _x * 120, -AX * 500 + _x * 60, 116, _x),
    "valley": eye(W.unit(_x + 0.13 * _y) * 960 + AX * 70, W.unit(_x + 1.0 * _y) * 980 + AX * 40, 104, -_x),
    "open": eye(_d * 690 + W.unit(flow(_d)) * 420, _d * 880 + W.unit(flow(_d)) * 60, 92),
    "sugar": eye(_y * 620 + AX * 190, W.unit(_y - 0.9 * _x) * 640, 100, AX),
}
PARTS = {"nucleus": "Everythingisfreshtoday", "membrane": "Hospital", "cytoplasm": ("Burr", "streams"), "sky": "Gullet"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "GlowThreads", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pineapple", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
    {"species": "Artichoke", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Paramecium", "Space"), ("Phage", "Time"), ("Tripos", "Charge"), ("VelvetWorm", "Mass"))]
HIVES = []
