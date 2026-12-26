"""It took nine days.
"""
import math

import numpy as np

import land
import world as W

KEY = "sweepitup"
SEED = 2371
NAME = "And Then They Sweep It Up"
DESCRIPTION = "A great picture made of coloured sand lies flat round the core, wider than a town, laid a line at a time by people on their knees with little metal funnels. It has gates and lotuses and rings of flame, and every quarter answers the one across from it. It took them nine days and there is not a grain out of place. It is finished, so one of them has fetched a broom. Fly out over it from the middle, while there is still some left."
ORIGIN = {
    "maker": "eight patient people, on purpose",
    "today": "the patterns here are grown, and nobody has ever made one in order to let it go",
    "needs": "a flat place, steady hands, and no regrets",
}
G0 = 456.0
H = W.frame([0.92, 0.16, 0.36], [-0.26, 0.94, 0.22])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]                              # Y stands up out of the picture
A, B, C = W.TEAMS
IN, OUT = 496.0, 1074.0
SWEPT = (0.42, 1.10)                                             # from here round to here it has gone
BROOM = 0.38


def at(e, r, h=0.0):
    """(place, up, on round the picture, outward)"""
    g = X * math.cos(e) + Z * math.sin(e)
    return g * r + Y * h, Y, Z * math.cos(e) - X * math.sin(e), g


def gone(e, r):
    a = (e - SWEPT[0]) % math.tau
    edge = SWEPT[1] - SWEPT[0] + 0.05 * math.sin(r / 21) + 0.03 * math.sin(r / 9)
    return a < edge


def tile(w, e, r, wide, long, hue, h=0.0, tall=9.0, twist=0.0):
    """One line of sand, on both sides of the sheet at once. wide is out from the core and long is round it."""
    if gone(e, r):
        return
    p, u, f, g = at(e, r, h)
    v = f * math.cos(twist) + g * math.sin(twist)
    w.plate(p, u, v, (wide, tall, long), hue)


def band(w, r, wide, n, hue, h=0.0, tall=9.0, fill=0.94):
    for i in range(n):
        e = math.tau * (i + 0.5) / n
        tile(w, e, r, wide, math.tau * r / n * fill, hue(i) if callable(hue) else hue, h, tall)


def lotus(w, r0, r1, n, hue, trim, h=8.0):
    """A ring of petals, each an outline with a heart in it."""
    for i in range(n):
        e = math.tau * (i + 0.5) / n
        half = math.tau * 0.46 / n
        pts = []
        for t in np.linspace(-1, 1, 9):
            r = r0 + (r1 - r0) * (1 - t * t)
            pts.append((e + half * t, r))
        for (a0, q0), (a1, q1) in zip(pts, pts[1:]):
            am, qm = (a0 + a1) / 2, (q0 + q1) / 2
            if gone(am, qm):
                continue
            c0, c1 = at(a0, q0, h)[0], at(a1, q1, h)[0]
            L = np.linalg.norm(c1 - c0)
            w.plate((c0 + c1) / 2, Y, c1 - c0, (9, 12, L * 0.94), hue)
        for j in range(3):
            x = (j + 0.6) / 3.6
            tile(w, e, r0 + (r1 - r0) * x, (r1 - r0) * 0.21, math.tau * r0 * 0.55 / n * (1 - x * 0.75), trim, h - 2, 9)


def picture(w):
    w.part = "picture"
    band(w, IN + 9, 15, 72, lambda i: C if i % 2 else W.BLUE)
    lotus(w, 516, 590, 24, B, A)
    band(w, 512, 7, 60, B, 3)
    band(w, 600, 9, 84, C, 5, 12)
    for i in range(96):                                          # little scrolls
        e = math.tau * (i + 0.5) / 96
        tile(w, e, 621, 11, 30, A if i % 2 else W.BLUE, 0, 9, 0.62 if i % 2 else -0.62)
    band(w, 642, 9, 84, C, 5, 12)
    # the palace: a square with a gate in the middle of each side
    for q in range(4):
        e0 = math.pi / 4 + q * math.pi / 2 + 0.30
        _, u, f, g = at(e0, 0)
        for k, (d, hue) in enumerate(((668, A), (690, W.BLUE), (708, B))):
            for i in range(22):
                x = (i + 0.5) / 22 * 2 - 1
                x *= d * 0.62
                if abs(x) < 74:
                    continue
                p = g * d + f * x
                r, e = np.linalg.norm(p), math.atan2(p @ Z, p @ X)
                if gone(e, r) or r > 850:
                    continue
                w.plate(p + u * (4 + 3 * k), u, f, (17, 10 + 4 * k, d * 1.24 / 22 * 0.94), hue)
        w.part = "gate"                                          # and the gates stand up
        for x in (-1, 1):
            for j in range(4):
                p = g * (688 + 6 * j) + f * x * (52 + 13 * j)
                if gone(math.atan2(p @ Z, p @ X), 700):
                    continue
                for z in (-1, 1):
                    w.plate(p + u * z * (26 + 5 * j), f, u, (30, 11, 44 + 10 * j), (C, A, B, C)[j])
        for j in range(5):
            p = g * (704 + 17 * j)
            if gone(math.atan2(p @ Z, p @ X), 700):
                continue
            for z in (-1, 1):
                w.plate(p + u * z * (56 + 11 * j if j < 3 else 88 - 14 * (j - 2)), u, f, (15, 9, 152 - 26 * j), (B, C, A, C, B)[j])
        w.part = "picture"
    for q in range(4):                                           # what is in the four corners: a wheel, each in its own colour
        e0 = q * math.pi / 2 + 0.30
        c = at(e0, 740)[0]
        _, u, f, g = at(e0, 740)
        if gone(e0, 740):
            continue
        for ring_, (r, n) in enumerate(((66, 20), (44, 14), (14, 6))):
            for i in range(n):
                a = math.tau * (i + 0.5) / n
                d = f * math.cos(a) + g * math.sin(a)
                w.plate(c + d * r + u * 5, u, np.cross(u, d), (10, 12, math.tau * r / n * 0.93), (W.TEAMS[q % 3], W.BLUE, C)[ring_])
        for i in range(8):
            a = math.tau * i / 8
            d = f * math.cos(a) + g * math.sin(a)
            w.plate(c + d * 31 + u * 5, u, d, (7, 10, 13), W.TEAMS[q % 3])
    band(w, 866, 11, 108, lambda i: B if i % 3 else W.BLUE, 4, 12)
    lotus(w, 880, 946, 40, A, C)
    band(w, 957, 10, 120, B, 5, 12)
    for i in range(120):                                         # thunderbolts, end to end
        e = math.tau * (i + 0.5) / 120
        tile(w, e, 978, 9, 34, W.BLUE if i % 2 else C, 0, 9, 0.5 if i % 2 else -0.5)
    band(w, 999, 8, 120, A, 4, 12)
    w.part = "flame"                                             # and fire all the way round the edge
    n = 72
    for i in range(n):
        e = math.tau * (i + 0.5) / n
        for j in range(3):
            tile(w, e + 0.012 * j * j, 1014 + 21 * j, 21, 34 - 10 * j, (C, B, W.BLUE)[j], 0, 12 - 2 * j, 0.35 * j)


def board(w):
    """The table under it, which you can see where it has been swept."""
    w.part = "board"
    for j in range(9):
        r = IN + 32 + 63 * j
        n = max(6, round((SWEPT[1] - SWEPT[0] + 0.1) * r / 74))
        for i in range(n):
            e = SWEPT[0] + 0.02 + (SWEPT[1] - SWEPT[0] - 0.04) * (i + 0.5) / n
            p, u, f, g = at(e, r, 0)
            w.plate(p, u, f, (59, 7, (SWEPT[1] - SWEPT[0]) * r / n * 0.95), W.BLUE)


def people(w):
    w.part = "monk"
    for k in range(8):                                           # on their knees, four a side
        e = 1.75 + 0.70 * k + 0.06 * math.sin(3 * k)
        z = 1 if k % 2 else -1
        r = (1000, 860, 640, 960, 700, 1010, 600, 880)[k]
        p, u, f, g = at(e, r, 14 * z)
        u = u * z
        fwd = W.unit(-g if k % 3 else f * z)
        s = np.cross(u, fwd)
        K = 1.75
        P = lambda a, b, c: p + (s * a + fwd * b + u * c) * K
        w.plate(P(0, -14, 10), u, fwd, (34 * K, 15 * K, 46 * K), C)
        w.plate(P(0, 2, 34), W.unit(fwd - u * 0.9), W.unit(u + fwd * 0.9), (30 * K, 17 * K, 38 * K), B if k % 2 else C)
        w.plate(P(0, 28, 54), W.unit(fwd - u * 0.6), W.unit(u + fwd * 0.6), (17 * K, 17 * K, 18 * K), W.BLUE)
        for x in (-1, 1):
            w.plate(P(x * 13, 30, 27), s, W.unit(fwd - u * 0.9), (8 * K, 8 * K, 30 * K), W.BLUE)
        for i in range(3):                                       # the funnel
            w.plate(P(0, 44 + 6 * i, 17 - 5 * i), W.unit(np.cross(s, fwd - u * 0.8)), W.unit(fwd - u * 0.8), ((13 - 4 * i) * K, (13 - 4 * i) * K, 7 * K), A)
        w.part = "bowl"
        for i in range(3):
            q = P(-44, 6 + 26 * (i - 1), 0)
            for m in range(6):
                a = math.tau * m / 6
                d = s * math.cos(a) + fwd * math.sin(a)
                w.plate(q + d * 15 + u * 12, W.unit(d - u * 0.4), np.cross(u, d), (17, 6, 15), W.TEAMS[i])
        w.part = "monk"
    w.part = "sweeper"
    p, u, f, g = at(BROOM + 0.24, 850, 8)
    person(w, p, u, -f, C, B, (0.9, 0.7), 2.3)
    hand, head = p - f * 40 + u * 118, at(BROOM + 0.03, 850, 16)[0]
    v = head - hand
    w.plate((head + hand) / 2, g, W.unit(v), (9, 9, np.linalg.norm(v)), W.BLUE)
    for i in range(9):
        w.plate(head + g * (i - 4) * 17 + u * 12, W.unit(f + u * 0.2), W.unit(u + f * 0.35), (15, 9, 40), A)
    w.part = "heap"                                              # all the colours, in a pile
    rng = np.random.default_rng(SEED)
    c = at(BROOM - 0.04 + 0.12, 740, 0)[0]
    for i in range(120):
        a, r = rng.uniform(0, math.tau), 74 * math.sqrt(rng.random())
        q = c + X * r * math.cos(a) + Z * r * math.sin(a)
        for z in (1, -1) if i % 3 == 0 else (1,):
            t = W.unit(rng.normal(size=3))
            w.plate(q + Y * z * (12 + (74 - r) * 0.72 * rng.random()), t, W.tangent_pair(t)[0], (9, 8, 17), W.TEAMS[i % 3])


def core(w):
    """A lotus, shut, with eight petals to a course."""
    w.part = "core"
    m = 30
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(8, 16 * round(math.tau * r / 40 / 16))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t = Z * math.cos(q) - X * math.sin(q)
            z = abs(lat) / (math.pi / 2)
            k = math.floor(z * 4)
            x = abs(math.remainder(q + (math.pi / 8 if k % 2 else 0), math.pi / 4)) / (math.pi / 8)
            top = (z * 4) % 1
            edge = abs(x - math.sqrt(max(0, 1 - top ** 2))) < 0.13
            hue = B if edge else W.BLUE
            w.plate(d * (G0 - 14 + (6 if edge else 0)), d, t, (math.pi * G0 / m * 0.93, 9, math.tau * r / n * 0.93), hue)
            if (3 * i + 5 * j) % 13 == 0 and z > 0.15:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    people(w)
    core(w)
    picture(w)
    board(w)
    land.first(w, "monk", "sweeper", "bowl", "gate", "core", "heap", "picture", "flame", "board")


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
    "whole": look(Y * 830 + X * 620, X * 120, 96, Y),
    "gate": look(at(math.pi / 4 + math.pi + 0.30 - 0.30, 900, 170)[0], at(math.pi / 4 + math.pi + 0.30, 700, 20)[0], 84),
    "over": look(at(2.6, 560, 150)[0], at(2.95, 930, 0)[0], 94),
    "broom": look(at(0.20, 1010, 330)[0], at(0.66, 800, 20)[0], 86),
    "monk": look(at(1.75 + 0.12, 760, 190)[0], at(1.75, 1000, -10)[0], 80),
    "edge": look(at(5.0, 1110, 90)[0], at(5.35, 860, 0)[0], 94),
}
PARTS = {"nucleus": "Meander", "membrane": "Foam", "cytoplasm": ("Grain", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Lotus", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.35},
    {"species": "Tendril", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Orchid", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 5), ("Firefly", "Charge", 6), ("Hummingbird", "Space", 4), ("Beetle", "Mass", 3))]
HIVES = []
