"""He has been told twice about the washing lines.
"""
import math

import numpy as np

import land
import world as W

KEY = "stilts"
SEED = 2063
NAME = "How Is the Weather Up There"
DESCRIPTION = "Six stilt walkers have come to a small town, and the tallest house comes up to their knees. There is one in a top hat, one in a hooped skirt, one with wings, one all in a ruff, one with an umbrella and one who is mostly beak. Everybody is out in the street looking up. Fly between the striped trousers, and up inside the skirt, which is only hoops."
ORIGIN = {
    "maker": "a carpenter, a tailor, and no sense at all",
    "today": "the tall things here have roots",
    "needs": "a way of walking that starts a long way off the ground",
}
G0 = 456.0
H = W.frame([0.26, 0.90, 0.34], [0.93, -0.28, 0.08])
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 0.10, 0.08), (0.06, 1, 0.10), (0.10, 0.06, 1), (-1, 0.05, 0.12), (0.08, -1, 0.05), (0.05, 0.10, -1))]
KINDS = ("hat", "skirt", "wings", "ruff", "umbrella", "beak")
LEG = 250.0                                                      # from the ground to the hip
K = 2.05                                                         # how big the part above that is


def tube4(w, a, b, r0, r1, hues, rows, side):
    """A trouser leg, or a sleeve, in hoops of four."""
    v = W.unit(b - a)
    x = W.unit(side - v * (side @ v))
    y = np.cross(v, x)
    n = np.linalg.norm(b - a)
    for j in range(rows):
        t = (j + 0.5) / rows
        r = r0 + (r1 - r0) * t
        for i in range(4):
            e = math.pi / 2 * i + math.pi / 4
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(a + v * n * t + o * r, o, v, (r * 1.72, 5, n / rows * 0.93), hues[j % len(hues)])


def ring(w, c, u, r, m, wide, deep, hue, tilt=0.0, hue2=None):
    """A hoop of m plates round c, standing up along u or leaning out by tilt."""
    x, _ = W.tangent_pair(u)
    y = np.cross(u, x)
    for i in range(m):
        e = math.tau * (i + 0.5) / m
        o = x * math.cos(e) + y * math.sin(e)
        n = W.unit(o * math.cos(tilt) + u * math.sin(tilt))
        w.plate(c + o * r, n, W.unit(u * math.cos(tilt) - o * math.sin(tilt)), (math.tau * r / m * wide, 5, deep), hue2 if hue2 is not None and i % 2 else hue)


def walker(w, k):
    kind = KINDS[k]
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = (0.4, 1.9, 2.7, 0.9, 1.5, 2.2)[k]
    f = a * math.cos(t) + b * math.sin(t)
    s = np.cross(d, f)
    A, B, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    hip = d * (G0 + LEG)
    P = lambda x, y, z: hip + (s * x + f * y + d * z) * K
    w.part = "leg"
    for z, stride in ((1, 0.40), (-1, -0.36)):
        top = P(z * 13, 0, 0)
        v = W.unit(-d + f * stride + s * z * 0.17)
        foot = top + v * (LEG / math.cos(stride) * (1.0 if z > 0 else 0.97))
        tube4(w, top, top + (foot - top) * 0.86, 21, 13, (A, W.BLUE) if kind != "skirt" else (B, W.BLUE), 13, f)
        w.plate(top + (foot - top) * 0.93, s, v, (10, 10, 34), C)
        w.plate(foot, v, f, (30, 12, 46), C)
    w.part = "coat"
    for j, (h, r) in enumerate(((3, 17), (15, 16), (27, 18), (39, 20))):
        ring(w, P(0, 0, h), d, r * K, 8, 0.90, 11.3 * K, B)
    for j in range(3):                                           # buttons
        w.plate(P(0, 21.5, 12 + 13 * j), f, d, (5 * K, 5, 5 * K), C)
    w.part = "head"
    ring(w, P(0, 0, 60), d, 9.5 * K, 7, 0.90, 9 * K, W.BLUE)
    ring(w, P(0, 0, 69), d, 7.5 * K, 7, 0.90, 9 * K, W.BLUE, 0.5)
    for z in (-1, 1):
        w.plate(P(z * 4.4, 12.0, 63), f, d, (4 * K, 5, 5.5 * K), C)
    w.plate(P(0, 12.4, 56), f, s, (3 * K, 5, 9 * K), A)
    arms = {"hat": ((36, 14, 74), (-40, 6, 26)), "skirt": ((44, 10, 34), (-44, 10, 34)), "wings": ((40, 0, 58), (-40, 0, 58)), "ruff": ((44, 8, 62), (-30, 26, 26)),
            "umbrella": ((26, 24, 58), (-46, -4, 40)), "beak": ((38, 24, 30), (-38, 24, 30))}[kind]
    w.part = "arm"
    for z, h in zip((1, -1), arms):
        sh, hand = P(z * 22, 0, 41), P(*h)
        el = (sh + hand) / 2 + (s * z * 6 - d * 7) * K
        for p, q, r in ((sh, el, 6), (el, hand, 5)):
            tube4(w, p + (q - p) * 0.06, q, r * K, r * K * 0.9, (B, ), 1, f)
        w.plate(hand, d, f, (8 * K, 8 * K, 8 * K), W.BLUE)
    if kind == "hat":
        w.part = "dress"
        ring(w, P(0, 0, 78), d, 17 * K, 12, 0.92, 14 * K, C, 1.45)
        for j in range(4):
            ring(w, P(0, 0, 84 + 10.5 * j), d, (11.5 + 1.0 * j) * K, 8, 0.92, 9.6 * K, B if j == 0 else C)
        for z in (-1, 1):                                        # tails
            for j in range(5):
                w.plate(P(z * 10, -20 - 3.5 * j, -4 - 15 * j), W.unit(-f - d * 0.2), W.unit(-d - f * 0.23), ((17 - 2 * j) * K, 5, 14 * K), B)
        for j in range(5):                                       # raised, to the lady at the window
            w.plate(P(-40, 6, 26) - d * (8 + 26 * j) * 1.0 - s * 2 * j, s, d, (7, 7, 25), C if j % 2 else W.BLUE)
    if kind == "skirt":
        w.part = "dress"
        for j in range(8):
            r = (20 + 70 * math.sin(0.5 * math.pi * (j + 0.6) / 8) ** 0.9)
            ring(w, P(0, 0, -6 - 14 * j), d, r * K, max(10, round(r * 0.36)), 0.94, 6 * K, A, 0.55 - 0.05 * j, C if j % 2 else None)
        for i in range(10):
            e = math.tau * i / 10
            o = f * math.cos(e) + s * math.sin(e)
            for j in range(7):
                r0, r1 = (20 + 70 * math.sin(0.5 * math.pi * (q + 0.6) / 8) ** 0.9 for q in (j, j + 1))
                p, q = P(0, 0, -6 - 14 * j) + o * r0 * K, P(0, 0, -20 - 14 * j) + o * r1 * K
                w.plate((p + q) / 2, np.cross(q - p, np.cross(d, o)), q - p, (5, 5, np.linalg.norm(q - p) * 0.62), W.BLUE)
        ring(w, P(0, 0, 80), d, 16 * K, 12, 0.92, 15 * K, C, 1.2)
        for i in range(9):                                       # fruit on it
            e = 2.4 * i
            w.plate(P(0, 0, 87 + 1.6 * (i % 3)) + (f * math.cos(e) + s * math.sin(e)) * 2.6 * math.sqrt(i + 0.4) * K, d, f, (7 * K, 8 * K, 7 * K), W.TEAMS[i % 3])
    if kind == "wings":
        w.part = "dress"
        for z in (-1, 1):
            for wing, (cx, cz, rx, rz, tip) in enumerate(((58, 66, 40, 36, 0.5), (46, 6, 30, 28, -0.5))):
                for j in range(3):
                    m = (4, 10, 16)[j]
                    for i in range(m):
                        e = math.tau * (i + 0.5) / m
                        q = (0.17, 0.50, 0.84)[j]
                        x, h = cx + rx * q * math.cos(e), cz + rz * q * math.sin(e) + 8 * tip * math.cos(e)
                        w.plate(P(z * x, -20 - 0.16 * x, h), W.unit(f + s * z * 0.16), W.unit(s * z * math.cos(e) + d * math.sin(e)), (math.tau * rx * q / m * K * 0.90, 5, rx * 0.30 * K), (C, W.BLUE, A)[j])
        for z in (-1, 1):
            for i in range(4):
                w.plate(P(z * (4 + 4.5 * i), 3 + 2 * i, 78 + 10 * i), f, W.unit(d + s * z * 0.45 + f * 0.2), (4, 4, 10 * K), A)
    if kind == "ruff":
        w.part = "dress"
        for j, (r, h) in enumerate(((22, 49), (33, 51), (44, 54))):
            m = (14, 20, 26)[j]
            for i in range(m):
                e = math.tau * (i + 0.5) / m
                o = f * math.cos(e) + s * math.sin(e)
                g = np.cross(d, o)
                w.plate(P(0, 0, h + (3.2 if i % 2 else -3.2)) + o * r * K, W.unit(d + g * (0.75 if i % 2 else -0.75)), o, (math.tau * r / m * K * 0.80, 5, 10.4 * K), C if j % 2 else W.BLUE)
        for z in (-1, 1):                                        # a cap with two bells
            for i in range(5):
                w.plate(P(z * (5 + 7 * i), 0, 82 + 6 * math.sin(0.9 * i)), f, W.unit(s * z + d * 0.6 * math.cos(0.9 * i)), ((13 - 2 * i) * K, (13 - 2 * i) * K, 8 * K), A if i % 2 else C)
            w.plate(P(z * 41, 0, 72), f, d, (8 * K, 8 * K, 8 * K), C)
        h = P(44, 8, 62)
        for i in range(3):                                       # and three clubs in the air
            e = 0.7 + 1.0 * i
            c = h + (s * 26 * math.cos(e) + d * (34 + 30 * math.sin(e))) * K
            v = W.unit(d * math.cos(2 * i) + s * math.sin(2 * i))
            w.plate(c, f, v, (10 * K, 10 * K, 17 * K), W.TEAMS[i])
            w.plate(c - v * 15 * K, f, v, (4 * K, 4 * K, 12 * K), W.BLUE)
    if kind == "umbrella":
        w.part = "dress"
        h = P(26, 24, 58)
        for j in range(6):
            w.plate(h + d * (-10 + 13 * j) * K, f, d, (6, 6, 12.4 * K), W.BLUE)
        top = h + d * 66 * K
        for j in range(4):
            r = 54 * math.sin((j + 0.6) / 4 * 1.25)
            z = 24 * math.cos((j + 0.6) / 4 * 1.45) - 24
            m = (6, 12, 16, 16)[j]
            x, _ = W.tangent_pair(d)
            for i in range(m):
                e = math.tau * (i + 0.5) / m
                o = f * math.cos(e) + s * math.sin(e)
                w.plate(top + (o * r + d * z) * K, W.unit(o * math.sin((j + 0.6) / 4 * 1.2) + d * math.cos((j + 0.6) / 4 * 1.2)), np.cross(d, o), (14 * K, 5, math.tau * r / m * K * 0.92), A if int(e / math.tau * 8) % 2 else W.BLUE)
        for i in range(9):                                       # it is only raining on this one
            for j in range(3):
                e = 2.4 * i
                w.plate(top + (f * math.cos(e) + s * math.sin(e)) * 17 * math.sqrt(i + 0.5) * K + d * (30 + 25 * j + 8 * (i % 3)) * K, f, d, (4, 4, 15 * K), C)
        ring(w, P(0, 0, 77), d, 13 * K, 10, 0.92, 9 * K, A, 1.3)
        ring(w, P(0, 0, 82), d, 8 * K, 7, 0.92, 8 * K, A, 0.4)
    if kind == "beak":
        w.part = "dress"
        for i in range(6):
            r = 9 - 1.35 * i
            w.plate(P(0, 15 + 9.5 * i, 62 - 0.55 * i * i), d, W.unit(f - d * 0.12 * i), (r * 1.7 * K, r * 1.5 * K, 9 * K), C)
        for i in range(9):
            a2 = 0.25 * (i - 4)
            w.plate(P(20 * math.sin(a2), -5, 74 + 18 * math.cos(a2)), f, W.unit(d * math.cos(a2) + s * math.sin(a2)), (6 * K, 5, 30 * K), A if i % 2 else B)
        for z in (-1, 1):                                        # a cloak of feathers
            for j in range(4):
                for i in range(4):
                    w.plate(P(z * (6 + 9 * i), -19 - 2.5 * j, 44 - 17 * j - 3 * i), W.unit(-f + s * z * 0.25 - d * 0.25), W.unit(-d + s * z * 0.12 * i), (8 * K, 5, 17 * K), A if (i + j) % 2 else W.BLUE)


def house(w, d, turn, wide, deep, tall, hue, roof):
    a, b = W.tangent_pair(d)
    f = a * math.cos(turn) + b * math.sin(turn)
    s = np.cross(d, f)
    base = d * (G0 - 8)
    w.part = "house"
    for z in (-1, 1):
        w.plate(base + f * z * deep / 2 + d * tall / 2, f, d, (wide * 0.94, 6, tall * 0.96), hue)
        w.plate(base + s * z * wide / 2 + d * tall / 2, s, d, (deep * 0.86, 6, tall * 0.96), W.BLUE)
        w.plate(base + s * z * wide * 0.27 + d * (tall + wide * 0.21), W.unit(s * z + d), W.unit(d - s * z), (deep * 1.08, 7, wide * 0.72), roof)
        for i in (-1, 1):
            w.plate(base + f * z * (deep / 2 + 5) + s * i * wide * 0.24 + d * tall * 0.66, f, d, (wide * 0.19, 5, tall * 0.26), W.BLUE if hue != W.BLUE else roof)
    w.plate(base + f * (deep / 2 + 5) + d * tall * 0.21, f, d, (wide * 0.21, 5, tall * 0.40), roof)
    w.plate(base + s * wide * 0.26 + f * deep * 0.25 + d * (tall + wide * 0.48), f, d, (11, 11, 26), W.BLUE)


def town(w):
    n = 0
    for i, d in enumerate(W.fibonacci(112)):
        near = max(float(d @ c) for c in SPOTS)
        if near > math.cos(0.36):
            continue
        house(w, d, 0.5 * round(3 * math.sin(i)) + 0.3, 50 + 12 * (i % 3), 46 + 9 * (i % 2), 48 + 15 * ((i * 5) % 4), W.TEAMS[(i * 2) % 3] if i % 3 else W.BLUE, W.TEAMS[(i * 2 + 1) % 3])
        n += 1
    w.part = "crowd"
    for i, d in enumerate(W.fibonacci(420)):
        near = max(range(6), key=lambda k: SPOTS[k] @ d)
        ang = math.acos(float(SPOTS[near] @ d))
        if not 0.14 < ang < 0.33:
            continue
        g = W.unit(SPOTS[near] - d * (SPOTS[near] @ d))
        s = np.cross(d, g)
        hue = W.TEAMS[(i * 5 + i // 4) % 3]
        p = d * (G0 - 6)
        w.plate(p + d * 15, g, d, (15, 11, 28), W.BLUE)
        w.plate(p + d * 39, g, d, (19, 12, 20), hue)
        w.plate(p + d * 56 - g * 3, W.unit(g + d * 0.7), d, (12, 12, 12), W.BLUE)
        if i % 3 == 0:
            w.plate(p + d * 58 + s * 13 + g * 6, s, W.unit(d + g * 0.6), (6, 6, 28), hue)
    w.part = "street"
    m = 30
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        k = max(3, round(math.tau * r / 54))
        for i in range(k):
            e = math.tau * (i + 0.5 * (j % 2)) / k
            d = H[:, 1] * math.sin(lat) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(lat)
            g = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
            w.plate(d * (G0 - 14), d, g, (math.pi * G0 / m * 0.93, 8, math.tau * r / k * 0.93), W.BLUE)
            if (3 * i + 5 * j) % 17 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    w.part = "bunting"                                           # knee high, and in the way
    for x, y in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (0, 2), (1, 3), (2, 4), (3, 5), (4, 0), (5, 1)):
        p, q = SPOTS[x], SPOTS[y]
        ang = math.acos(float(p @ q))
        if ang > 2.4:
            continue
        for i in range(17):
            t = 0.22 + 0.56 * (i + 0.5) / 17
            c = (p * math.sin((1 - t) * ang) + q * math.sin(t * ang)) / math.sin(ang)
            v = W.unit(q * math.cos(t * ang) - p * math.cos((1 - t) * ang))
            h = G0 + 178 - 52 * math.sin(math.pi * (i + 0.5) / 17)
            w.plate(c * h, c, v, (5, 5, 33), W.BLUE)
            w.plate(c * (h - 17), np.cross(c, v), c, (19, 4, 24), W.TEAMS[(i + x) % 3])


def build(w):
    for k in range(6):
        walker(w, k)
    town(w)
    land.first(w, "head", "arm", "dress", "coat", "leg", "house", "crowd", "bunting", "street")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def meet(k, ahead, across, h, th=300, fov=88):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = (0.4, 1.9, 2.7, 0.9, 1.5, 2.2)[k]
    f = a * math.cos(t) + b * math.sin(t)
    return look(d * (G0 + h) + f * ahead + np.cross(d, f) * across, d * (G0 + th), fov, d)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 24, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 64},
    "hat": meet(0, 300, 260, 260, 290),
    "skirt": meet(1, 330, -240, 250, 280),
    "wings": meet(2, 390, 130, 330, 320),
    "ruff": meet(3, 320, 220, 330, 320),
    "umbrella": meet(4, 280, 330, 260, 350),
}
PARTS = {"nucleus": "Basalt", "membrane": "Bunting", "cytoplasm": ("Petal", "streams"), "sky": "Gauze"}
FLORA = [
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 7), ("Silkmoth", "Space", 4), ("Beetle", "Mass", 4), ("Firefly", "Charge", 5))]
HIVES = []
