"""Now. No, wait.
"""
import math

import numpy as np

import land
import world as W

KEY = "letgonow"
SEED = 2351
NAME = "Let Go Now"
DESCRIPTION = "Twelve trapezes hang from a great ring round the core, and you see each of them everywhere it goes, all at once, like the spokes of a fan. Between every two of them somebody has let go, and is turning over in the air on the way to a pair of hands. One of the catchers has stopped to look at the time. The core is the safety net, and it is already in use. Go through between the ropes and out into the gap, where the flyers are."
ORIGIN = {
    "maker": "a family act, five generations, still speaking",
    "today": "plenty of things here swing, and none of them has ever let go on purpose",
    "needs": "a high ring, long ropes, and trust",
}
G0 = 456.0
H = W.frame([0.50, 0.28, 0.82], [0.10, 0.92, -0.37])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]                              # Y is the axle of the ring
A, B, C = W.TEAMS
N = 12
TOP = 1092.0
ROPE = 300.0
SWING = 0.82


def at(e, r, y=0.0):
    """(place, up, on round the ring, across it)"""
    g = X * math.cos(e) + Z * math.sin(e)
    return g * r + Y * y, g, Z * math.cos(e) - X * math.sin(e), Y


def turn(v, k, a):
    return v * math.cos(a) + np.cross(k, v) * math.sin(a) + k * (k @ v) * (1 - math.cos(a))


def bar(k, a):
    """Where the bar of trapeze k is when its ropes stand at a: (place, the way the ropes go up, the way it is moving)"""
    p, u, f, s = at(math.tau * k / N, TOP)
    up = u * math.cos(a) - f * math.sin(a)
    return p - up * ROPE, up, f * math.cos(a) + u * math.sin(a), s


def body(w, c, up, f, hue, trim, arms, tuck, K=1.35):
    """Somebody in a leotard, with the hands at c + arms. tuck runs from nought, straight, to one, a ball."""
    up = W.unit(up)
    f = W.unit(f - up * (f @ up))
    s = np.cross(up, f)
    P = lambda x, y, z: c + (s * x + f * y + up * z) * K
    w.plate(P(0, 0, 0), f, up, (27 * K, 15 * K, 40 * K), hue)
    w.plate(P(0, 0, 30), f, up, (15 * K, 15 * K, 16 * K), W.BLUE)
    w.plate(P(0, -1, 41), up, f, (17 * K, 6 * K, 17 * K), trim)
    leg = W.unit(-up * (1 - 1.1 * tuck) + f * tuck)
    shin = W.unit(-up * (1 - 0.5 * tuck) - f * tuck * 0.9)
    for x in (-1, 1):
        k0 = P(x * 8, 3, -21)
        k1 = k0 + leg * 27 * K
        w.plate((k0 + k1) / 2, s, leg, (10 * K, 10 * K, 26 * K), hue)
        w.plate(k1 + shin * 14 * K, s, shin, (9 * K, 9 * K, 27 * K), trim)
        h0 = P(x * 17, 0, 15)
        v = W.unit(arms + s * x * 0.12)
        w.plate(h0 + v * 21 * K, s, v, (8 * K, 8 * K, 40 * K), W.BLUE)


def swings(w):
    for k in range(N):
        hue = W.TEAMS[k % 3]
        w.part = "rope"
        m = 9
        for i in range(m):
            a = -SWING + 2 * SWING * i / (m - 1)
            c, up, f, s = bar(k, a)
            for x in (-1, 1):
                for j in range(3):
                    w.plate(c + s * x * 34 + up * ROPE * (0.10 + 0.27 * (j + 0.5)), s, up, (6, 6, ROPE * 0.25), hue)
            w.plate(c, up, s, (9, 9, 84), C if hue is not C else B)
        w.part = "flyer"
        side = 1 if k % 2 == 0 else -1
        a = side * SWING
        c, up, f, s = bar(k, a)
        if k % 2:                                                # the catchers hang by the knees
            late = k == 5
            body(w, c - up * 58, -up, f * side, hue, C if hue is not C else A, W.unit(up * 0.8 + f * 0.6) if late else -up, 0.0)
            if late:
                w.plate(c - up * 70 + f * 40, f, s, (15, 6, 15), C)
        for b in (-0.4, 0.05):                                   # and on the way there, holding on
            c, up, f, s = bar(k, side * b * SWING)
            body(w, c - up * 86, up, f * side, hue, C if hue is not C else A, up, 0.15 + 0.3 * abs(b))


def flights(w):
    """From trapeze k over to the next, turning all the way."""
    w.part = "flyer"
    for k in range(0, N, 2):
        hue = W.TEAMS[(k // 2) % 3]
        a, _, _, s = bar(k, SWING)
        b, _, _, _ = bar(k + 1, -SWING)
        _, u, f, s = at(math.tau * (k + 0.5) / N, 1)
        m = 4
        for i in range(m):
            t = (i + 0.5) / m
            c = a + (b - a) * t + u * (70 * 4 * t * (1 - t) - 40) + s * (150 * (t - 0.5))
            r = -math.tau * (1.0 * t + 0.10)
            body(w, c, turn(u, s, r), turn(f, s, r), hue, C if hue is not C else A, turn(f, s, r) if 0 < i < m - 1 else f, 1.0 if 0 < i < m - 1 else 0.25, 1.25)
        for i in range(12):                                      # the line of it
            t = (i + 0.5) / 12
            c = a + (b - a) * t + u * (70 * 4 * t * (1 - t) - 40) + s * (150 * (t - 0.5) + 44)
            w.plate(c, s, W.unit((b - a) + u * 280 * (1 - 2 * t) + s * 150), (5, 5, 13), W.BLUE)


def ring(w):
    w.part = "ring"
    n = 72
    for i in range(n):
        for x in (-1, 1):
            for r in (TOP + 8, TOP + 44):
                p, u, f, s = at(math.tau * (i + 0.5) / n, r, x * 46)
                w.plate(p, u, f, (10, 10, math.tau * r / n * 0.95), W.BLUE if r > TOP + 20 else W.TEAMS[(i // 6) % 3])
            p, u, f, s = at(math.tau * (i + 0.5) / n, TOP + 26, x * 46)
            w.plate(p, s, W.unit(f * 90 + u * (30 if i % 2 else -30)), (6, 6, 78), W.BLUE)
        if i % 2 == 0:
            p, u, f, s = at(math.tau * (i + 0.5) / n, TOP + 8)
            w.plate(p, u, s, (9, 9, 80), W.BLUE)
    w.part = "platform"                                          # somewhere to stand and chalk your hands
    for k in range(4):
        for y in (-1, 1):
            e = math.tau * (k + 0.25) / 4
            p, u, f, s = at(e, 800, y * 330)
            w.plate(p, u, f, (92, 9, 92), C)
            for i in range(9):
                w.plate(p - u * (24 + 36 * i), f, u, (10, 10, 34), W.BLUE)
                w.plate(p - u * (24 + 36 * i) + s * y * 17, u, s, (7, 6, 24), W.BLUE)
            person(w, p + u * 5, u, -s * y, W.TEAMS[k % 3], W.BLUE, (2.4, 0.4), 1.2)


def give(d, spots):
    """How far the net has gone down."""
    return sum(-58 * math.exp(-(math.acos(max(-1, min(1, float(d @ p)))) / 0.17) ** 2) for p in spots)


FELL = [W.unit(at(1.9, 1)[1] + Y * 0.34), W.unit(at(4.2, 1)[1] - Y * 0.30)]


def net(w):
    w.part = "net"
    lines, m = 26, 84
    for z in range(3):
        ax = H[:, (2, 0, 1)[z]]
        p1, p2 = W.tangent_pair(ax)
        for j in range(lines):
            b = -1.25 + 2.5 * (j + 0.5) / lines
            if z and j % 2:
                continue
            r = math.cos(b)
            n = max(10, round(m * r))
            for i in range(n):
                q = math.tau * (i + 0.5) / n
                f = lambda t: (lambda d: d * (G0 + 44 + 4 * z + give(d, FELL)))(ax * math.sin(b) + (p1 * math.cos(t) + p2 * math.sin(t)) * r)
                a, c = f(q - math.pi / n), f(q + math.pi / n)
                w.plate((a + c) / 2, W.unit(a + c), c - a, (7, 4, np.linalg.norm(c - a) * 0.95), W.TEAMS[z] if j % 4 == 0 else W.BLUE)
    w.part = "sawdust"
    m = 22
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = 446 * math.cos(lat)
        n = max(5, round(math.tau * r / 82))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t = Z * math.cos(q) - X * math.sin(q)
            deep = -give(d, FELL)
            w.plate(d * (436 - 0.3 * deep), d, t, (math.pi * 446 / m * 0.93, 8, math.tau * r / n * 0.93), C if (j // 2) % 3 == 0 else W.BLUE)
            if (3 * i + 5 * j) % 8 == 0 and deep < 5:
                w.sow(d * 441, d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    w.part = "missed"
    for k, d in enumerate(FELL):
        s, f = W.tangent_pair(d)
        body(w, d * (G0 + 44 - 58 + 24), W.unit(s + d * 0.25), d, (B, A)[k], C, W.unit(s + f * 0.8), 0.35, 1.5)


def build(w):
    swings(w)
    flights(w)
    ring(w)
    net(w)
    land.first(w, "flyer", "missed", "platform", "rope", "ring", "net", "sawdust")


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
    "whole": look(Y * 1010 + X * 260, Y * 0.0, 96, X),
    "gap": look(at(math.tau * 2.5 / N, 800, 400)[0], at(math.tau * 2.5 / N, 850, 0)[0], 94, at(math.tau * 2.5 / N, 1)[1]),
    "through": look(at(math.tau * 6.9 / N, 850, 30)[0], at(math.tau * 8.4 / N, 850, 0)[0], 96, at(math.tau * 7.6 / N, 1)[1]),
    "late": look(at(math.tau * 4.5 / N, 800, 300)[0], at(math.tau * 5.0 / N, 790, 0)[0], 86, at(math.tau * 5 / N, 1)[1]),
    "net": look(FELL[0] * 780 + Y * 260, FELL[0] * 440, 84, FELL[0]),
    "platform": look(at(math.tau * 0.20 / 4 - 0.35, 930, 560)[0], at(math.tau * 0.25 / 4, 830, 250)[0], 88, at(math.tau * 0.25 / 4, 1)[1]),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Lampions", "cytoplasm": ("Dart", "streams"), "sky": "Verypatient"}
FLORA = [
    {"species": "Tendril", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Firefly", "Charge", 5), ("Silkmoth", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
