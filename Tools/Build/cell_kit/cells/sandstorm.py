"""You can see it coming for an hour. Then you cannot see anything for two.

Did you shut the window?
"""
import math

import numpy as np

import land
import world as W

KEY = "sandstorm"
SEED = 1721
NAME = "Did You Shut the Window"
DESCRIPTION = "A wall of dust stands four streets high and right across the world, and it is rolling over a village. Its front is all billows, heaped up on one another with deep folds between them. Ahead of it the palms lean, doors bang and everybody is running the same way. Go along the front, up over the top, and down into the dim part where the wind is."
ORIGIN = {
    "maker": "cold air falling out of a thunderstorm and running along the ground",
    "today": "storms here turn round an eye or stand in thin columns (Hurricane, Dust Devils)",
    "needs": "a storm with a face",
}
H = W.frame([0.24, 0.55, 0.80], [0.93, -0.36, -0.03])
G0 = 456.0
AXIS = H[:, 1]                                                   # the storm is on this side and going the other way


def place(q, e, h=0.0):
    """q radians from the middle of the storm, on the bearing e: (point, up, the way that it is going, across)."""
    o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
    u = AXIS * math.cos(q) + o * math.sin(q)
    return u * (G0 + h), u, o * math.cos(q) - AXIS * math.sin(q), np.cross(AXIS, o)


def edge(e):
    """How far the front has come on each bearing. It is never level: parts of it get ahead."""
    return 1.36 + 0.13 * math.sin(3 * e + 0.6) + 0.06 * math.sin(7 * e + 2.0)


def rolls():
    """Every roll of dust in the front: (middle, which way it bulges, how large, row, third of the world)."""
    rng = np.random.default_rng(SEED)
    out = []
    for row, (h, back, R, n) in enumerate(((22, 0.02, 74, 34), (112, 0.05, 98, 30), (222, 0.05, 116, 27), (330, 0.11, 108, 27), (408, 0.25, 92, 25))):
        for i in range(n):
            e = math.tau * (i + 0.5 * (row % 2) + 0.22 * rng.normal()) / n
            c, u, g, s = place(edge(e) - back - 0.09 + 0.045 * rng.normal(), e, h + 20 * rng.normal())
            out.append((c, W.unit(g + u * (0.0, 0.1, 0.3, 0.9, 1.8)[row]), R * rng.uniform(0.66, 1.24), row, int(e / math.tau * 6) % 3))
    return out


def front(w):
    """Billows heaped on one another. Only what the air outside can touch is drawn, so that they run together as one wall."""
    w.part = "billow"
    B = rolls()
    C, S = np.array([b[0] for b in B]), np.array([b[2] for b in B])
    for k, (c, out, R, row, third) in enumerate(B):
        a, b = W.tangent_pair(out)
        far = np.linalg.norm(C - c - out * R, axis=1) - S
        far[k] = 1e9
        if far.min() > 3:
            w.plate(c + out * R, out, a, (17, 7, 17), W.TEAMS[third] if (row + k) % 2 == 0 and row > 0 else W.BLUE)
        m = max(3, round(1.75 * R / 37))
        for j in range(m):
            t = 0.10 + 1.65 * (j + 0.5) / m
            r = R * math.sin(t)
            n = max(3, round(math.tau * r / 38))
            for i in range(n):
                e = math.tau * (i + 0.5 * (j % 2)) / n
                o = a * math.cos(e) + b * math.sin(e)
                v = out * math.cos(t) + o * math.sin(t)
                p = c + v * R
                far = np.linalg.norm(C - p, axis=1) - S
                far[k] = 1e9
                if far.min() < 3 or np.linalg.norm(p) < G0 + 4:
                    continue
                lit = (row + k) % 2 == 0 and row > 0             # every other roll catches the light
                w.plate(p, v, np.cross(out, o), (1.75 * R / m * 0.93, 7, math.tau * r / n * 0.93), W.TEAMS[third] if lit else W.BLUE)


def inside(w):
    """The dim part: long lines of flying sand, low and thick at the front and thinning out behind."""
    w.part = "gust"
    for i in range(46):
        e = math.tau * (i * 0.618 % 1)
        h = 20 + 330 * ((i * 0.37) % 1) ** 1.6
        q0 = edge(e) - 0.34 - 0.5 * ((i * 0.71) % 1)
        for j in range(8):
            q = q0 - 0.052 * j
            if q < 0.12:
                break
            c, u, g, s = place(q, e + 0.05 * math.sin(4 * q + i), h + 12 * math.sin(9 * q + i))
            w.plate(c, u, W.unit(g + s * 0.12 * math.cos(4 * q + i)), (13 - j, 4, 0.045 * (G0 + h)), W.TEAMS[i % 3] if j < 2 else W.BLUE)


def person(w, base, u, f, tall, hue, trim, stride=0.3, reach=(0.2, 0.2)):
    """Somebody, standing at base and facing f. `reach` is how far forward each arm is held, in radians from hanging down."""
    s = np.cross(u, f)
    q = tall / 100.0
    P = lambda x, y, z: base + (s * x + f * y + u * z) * q
    w.plate(P(0, 0, 60), f, u, (23 * q, 12 * q, 27 * q), hue)
    w.plate(P(0, 0, 88), f, u, (13 * q, 13 * q, 15 * q), trim)
    for x, sign in ((6.5, 1), (-6.5, -1)):
        a = stride * sign
        v = u * math.cos(a) - f * math.sin(a)
        w.plate(P(x, 0, 45) - v * 22 * q, np.cross(v, s), v, (10 * q, 10 * q, 42 * q), trim)
    for x, a in ((17, reach[0]), (-17, reach[1])):
        v = -u * math.cos(a) + f * math.sin(a)
        w.plate(P(x, 0, 73) + v * 17 * q, np.cross(v, s), v, (8 * q, 8 * q, 33 * q), hue)
    return P


def house(w, q, e, n):
    c, u, g, s = place(q, e, -4)
    a = 0.4 * math.sin(2.1 * n)
    f, r = g * math.cos(a) + s * math.sin(a), s * math.cos(a) - g * math.sin(a)
    hue, trim = W.TEAMS[n % 3], W.TEAMS[(n + 1) % 3]
    wide, high = 34 + 8 * (n % 3), 52 + 20 * (n % 3)
    w.part = "house"
    for z in (-1, 1):
        for h in range(2):
            for x in (-0.5, 0.5):
                w.plate(c + f * wide * z + r * wide * x + u * high * (h + 0.5) / 2, f, u, (wide * 0.94, 7, high / 2 * 0.94), W.BLUE)
                w.plate(c + r * wide * z + f * (wide - 5) * x + u * high * (h + 0.5) / 2, r, u, (wide * 0.80, 7, high / 2 * 0.94), W.BLUE)
    w.plate(c + u * (high + 4), u, r, (2 * wide - 6, 7, 2 * wide - 6), hue)
    for z in (-1, 1):
        w.plate(c + f * wide * z + u * (high + 13), f, r, (11, 7, 2 * wide - 9), hue)
        w.plate(c + r * wide * z + u * (high + 13), r, f, (11, 7, 2 * wide - 9), hue)
    w.part = "shutter"                                           # one of each pair has come loose
    for z in (-1, 1):
        x = c - f * (wide + 7) + r * 15 * z + u * high * 0.60
        w.plate(x, W.unit(f + r * (0.9 if z > 0 else 0)), u, (13, 3, 23), trim)
    w.plate(c - f * (wide + 7) + r * 0 + u * 14, W.unit(f + r * 0.6), u, (17, 3, 28), trim)


def palm(w, q, e, n):
    """Bent over by the wind that comes first."""
    c, u, g, s = place(q, e, -6)
    P = [c]
    for j in range(6):
        t = 0.10 + 0.17 * j
        P.append(P[-1] + (u * math.cos(t) + g * math.sin(t)) * 21)
    w.part = "palm"
    for j in range(6):
        v = P[j + 1] - P[j]
        w.plate((P[j] + P[j + 1]) / 2, s, v, (11 - j, 11 - j, 19.5), W.BLUE)
    for i in range(7):
        x = (i - 3) / 3
        for j in range(3):
            v = W.unit(g * (1.0 - 0.15 * abs(x)) + s * 0.85 * x + u * (0.42 - 0.38 * j - 0.25 * abs(x)))
            p = P[-1] + W.unit(g + s * 0.85 * x) * (21 + 19 * j) + u * (9 - 7 * j * (j + 1) / 2 * 0.6)
            w.plate(p, W.unit(np.cross(v, np.cross(u, v))), v, (9 - 1.5 * j, 3, 18), W.TEAMS[n % 3])


def village(w):
    n = 0
    put = []
    rng = np.random.default_rng(SEED + 1)
    for d in W.fibonacci(230) @ H.T:
        q = math.acos(np.clip(d @ AXIS, -1, 1))
        e = math.atan2(d @ H[:, 2], d @ H[:, 0])
        gap = q - edge(e)
        if not 0.30 < gap < 1.45 or q > 2.85 or any(d @ p > math.cos(0.27) for p in put):
            continue
        put.append(d)
        kind = n % 5
        if kind in (0, 2):
            house(w, q, e, n)
        elif kind == 1:
            palm(w, q, e, n)
            palm(w, q + 0.07, e + 0.10, n)
        elif kind == 3:
            w.part = "runner"
            for i in range(2):
                c, u, g, s = place(q + 0.09 * i, e + 0.10 * i, -14)
                person(w, c, u, W.unit(g + u * 0.0), 66 - 16 * i, W.TEAMS[n % 3], W.TEAMS[(n + 1) % 3], 0.62, (1.3, -0.7) if i else (2.7, 2.7))
        else:                                                    # a chair, a bucket, a hat: gone
            w.part = "blown"
            for i in range(9):
                c, u, g, s = place(q + 0.022 * i, e + 0.06 * math.sin(2.4 * i), 14 + 9 * i + 12 * rng.uniform())
                t = W.unit(rng.normal(size=3))
                w.plate(c, t, W.tangent_pair(t)[0], (13, 4, 17), W.TEAMS[(n + i) % 3] if i % 2 else W.BLUE)
        n += 1
    return np.array(put)


def ground(w, put):
    m = 45
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 39))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            c, u, g, s = place(q, e, 0)
            gap = q - edge(e)
            ripple = 5 * math.sin(30 * q + 1.5 * math.sin(4 * e))
            w.part = "sand"
            w.plate(c - u * (22 - ripple), u, s, (28.5, 6, math.tau * r / n * 0.95), W.TEAMS[int(e / math.tau * 6) % 3] if 0.05 < gap < 0.30 and ripple > 0 else W.BLUE)
            if (gap > 0.35 or gap < -0.45) and np.max(put @ u) < math.cos(0.13) and (i + 5 * j) % 7 == 0:
                w.sow(c - u * 14, u, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    put = village(w)
    front(w)
    inside(w)
    ground(w, put)
    land.first(w, "runner", "shutter", "blown", "palm", "house", "billow", "gust", "sand")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


SHOTS = {
    "whole": {"azimuth": 150, "elevation": 10, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "coming": look(place(edge(0.7) + 1.0, 0.7, 250)[0], place(edge(0.7), 0.7, 260)[0], 88),
    "along": look(place(edge(2.6) + 0.55, 2.6, 330)[0], place(edge(3.3) + 0.08, 3.3, 190)[0], 90),
    "street": look(place(edge(4.4) + 0.95, 4.4, 130)[0], place(edge(4.2) + 0.1, 4.2, 200)[0], 92),
    "over": look(place(edge(5.4) - 0.40, 5.4, 640)[0], place(edge(5.4) + 0.5, 5.4, 60)[0], 90),
    "behind": look(place(0.42, 1.6, 150)[0], place(edge(1.6), 1.6, 180)[0], 92),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Hourglasses", "cytoplasm": ("Drought", "funnel"), "sky": "Thunderhead"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Blowball", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jerboa", "Time", 6), ("Beetle", "Mass", 5), ("Hare", "Space", 4), ("Firefly", "Charge", 4))]
HIVES = []
