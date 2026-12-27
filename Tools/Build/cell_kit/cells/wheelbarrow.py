"""A barrow left at the end of a garden, some time in the spring.

It had soil in it. That was all it needed to be told.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "wheelbarrow"
SEED = 1489
NAME = "The Wheelbarrow"
DESCRIPTION = "It was only put down for a minute. Now it is the best bed in the garden, daisies on the near side and tulips on the far one, and the core sitting up in the middle like a prize marrow. Come in low past the wheel, up over the side through the flowers, once round the core, and leave between the handles."
ORIGIN = {
    "maker": "a gardener, by going in to answer the door",
    "today": "a flora is planted where somebody meant it to be",
    "needs": "a living flora that takes over anything left standing still, and makes a better job of it",
}
U = W.unit(np.array([0.05, 0.99, 0.09]))
G = W.unit(np.array([0.9, 0.0, 0.44]) - U * (np.array([0.9, 0.0, 0.44]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())


SOIL = -40.0


def tray(face, x, t, r=0.0):
    """Side `face` of the barrow: x along it from -1 to 1, t from the floor (0) to the lip (1)."""
    v = -545 + 675 * t
    back, front, half = -400 - 230 * t, 430 + 290 * t ** 1.1, 455 + 125 * t
    if face in (0, 1):
        z = 1 if face else -1
        return P(back + (front - back) * (x + 1) / 2, v, z * (half + r))
    s = front + r if face == 2 else back - r
    return P(s, v, x * half)


def daisy(w, c, n, r, petal, eye, m=13, dish=0.25):
    for q in range(m):
        o = T.round_about(n, math.tau * q / m)
        h = W.unit(o + n * dish)
        w.plate(c + h * r * 0.66, W.unit(np.cross(np.cross(n, o), h)), h, (r * 0.30, 11, r * 0.66), petal)
    w.ring(c + n * 12, n, r * 0.17, r * 0.26, 18, 6, eye, face="axis")


def tulip(w, c, n, r, petal):
    for q in range(6):
        o = T.round_about(n, math.tau * q / 6)
        k = 0.88 if q % 2 else 1.0
        w.plate(c + o * r * 0.46 * k + n * r * 0.45, o, n, (r * 0.52, 12, r * 0.86), petal)
        w.plate(c + o * r * 0.42 * k + n * r * 1.12, W.unit(o - n * 0.3), W.unit(n + o * 0.16), (r * 0.30, 12, r * 0.42), petal)


def build(w):
    leafy, red, gold = W.TEAMS
    w.part = "tray"
    for face in range(4):
        long = face in (0, 1)
        n = 20 if long else 14
        T.sheet(w, lambda t, x: tray(face, x, t), np.linspace(0, 1, 11), np.linspace(-1, 1, n + 1), lambda i, j: gold if i == 9 or (i == 4 and 2 < j < n - 3) else red, thick=17, fill=0.94,
                skip=lambda i, j: (face == 1 and i in (2, 3) and j in (12, 13)) or (face == 0 and i in (5, 6) and j in (5, 6)))
    T.sheet(w, lambda s, g: P(s, -560, g), np.linspace(-385, 415, 13), np.linspace(-440, 440, 14), red, thick=17, skip=lambda i, j: i in (3, 8) and j in (3, 4, 8, 9))
    w.part = "lip"
    for face in range(4):
        w.rod(W.resample([tray(face, x, 1.0, 10) + U * 12 for x in np.linspace(-1.0, 1.0, 30)], 52), 44, 44, 52, gold)
    # shafts, legs and the wheel
    w.part = "shaft"
    for z in (-1, 1):
        pts = [P(770, -615, z * 90), P(430, -606, z * 230), P(-400, -520, z * 330), P(-800, -330, z * 380), P(-1030, -190, z * 390)]
        w.rod(W.resample(pts, 54), 60, 48, 54, red)
        w.rod(W.resample([P(-900, -270, z * 385), P(-1075, -165, z * 392)], 42), 74, 70, 42, gold)
        leg = [P(-420, -560, z * 345), P(-470, -700, z * 380), P(-480, -850, z * 390)]
        w.rod(W.resample(leg, 48), 54, 46, 48, red)
        w.rod(W.resample([P(-180, -590, z * 300), P(-450, -760, z * 370)], 46), 34, 30, 46, red)
    w.rod([P(-470, -735, g) for g in np.linspace(-360, 360, 14)], 38, 34, 52, red)
    w.part = "wheel"
    c = P(735, -615, 0)
    w.ring(c, G, 172, 40, 100, 24, gold, face="out")
    w.ring(c, G, 136, 26, 60, 20, red, face="out")
    w.ring(c, G, 40, 34, 120, 9, gold, face="out")
    for q in range(8):
        o = T.round_about(G, q * math.tau / 8 + 0.2)
        w.rod([c + o * x for x in (56, 92, 128)], 24, 24, 36, red)
    # soil, turned over, from the core out to the sides
    w.part = "soil"
    for i in range(-14, 16):
        for j in range(-11, 12):
            s, g = i * 50 + 25 * (j % 2), j * 50
            r = math.hypot(s, g)
            back, front, half = tray(3, 0, 0.75) @ S + 34, tray(2, 0, 0.75) @ S - 34, 455 + 125 * 0.75 - 34
            if r < 462 or not back < s < front or abs(g) > half:
                continue
            w.plate(P(s, SOIL + 14 * math.sin(i * 2.1 + j * 1.3), g), W.unit(U + 0.3 * T.round_about(U, i * 1.7 + j)), T.round_about(U, i + j), (44, 20, 46), leafy if (i + 2 * j) % 5 else red)
    # what came up: daisies at the near side, tulips at the far one, and something that wants to climb out
    w.part = "stem"
    heads = []
    k = 0
    for z in (-1, 1):
        for s in np.linspace(-540, 640, 11):
            for row in (0, 1):
                k += 1
                g = z * (505 - 42 * row) if abs(s) < 480 else z * (190 + 230 * row + 40 * math.sin(k))
                foot = P(s, SOIL + 12, g)
                if math.hypot(s, g) < 470:
                    continue
                o = W.unit(P(s, 0, g))
                H = (250 + 130 * abs(math.sin(k * 1.7))) * (1.25 if row else 0.85)
                lean = o * (0.30 + 0.35 * (1 - row)) + T.round_about(U, k * 2.4) * 0.15
                f = lambda t: foot + U * H * t + lean * H * t * t * 0.8
                w.rod([f(t) for t in np.linspace(0, 1, 7)], 17, 17, H / 6.2, leafy)
                heads.append((f(1.0), W.unit(f(1.0) - f(0.9) + G * z * (0.55 if z > 0 else 0.0) * 0.3 * H), z, k, H))
                for q in range(2):
                    h = W.unit(T.round_about(U, k + q * 2.5) + U * 0.9)
                    T.leaf(w, f(0.18 + 0.2 * q) + h * 20, h, W.unit(U - h * 0.4), 130, 34, leafy, fold=0.3, thick=11)
    w.part = "flower"
    for c, n, z, q, H in heads:
        if not clear(c, 150):
            continue
        if z > 0:
            daisy(w, c + n * 8, n, 84 + 16 * math.sin(q), gold, red)
        else:
            tulip(w, c, W.unit(n + U), 74 + 10 * math.sin(q), red if q % 3 else gold)
    w.part = "trail"
    for z, s in ((1, -330), (1, 180), (-1, 60), (1, 560), (-1, -420)):
        a = P(s, 140, z * 590)
        pts = [a + G * z * 36 * math.sin(math.pi * min(1, t * 1.6)) - U * 640 * t ** 1.2 + S * 70 * math.sin(5 * t + s) for t in np.linspace(0, 1, 22)]
        pts = [p for p in pts if np.linalg.norm(p) < 1130]
        path = W.resample(pts, 38)
        w.rod(path, 14, 14, 38, leafy)
        for i, p in enumerate(path[1:]):
            h = W.unit(G * z + S * (-1) ** i * 0.9 - U * 0.2)
            T.leaf(w, p + h * 12, h, W.unit(G * z * 0.5 + U), 58, 46, leafy, fold=0.25, thick=9)
            if i % 4 == 2:
                daisy(w, p + G * z * 46, G * z, 40, gold, red, 8)
    # the garden it was left in: a lawn, and hollyhocks standing round to look
    w.part = "lawn"
    for k in range(330):
        a, r = k * W.GOLDEN, 760 * math.sqrt((k + 0.5) / 330)
        p = P(r * math.cos(a), -868 + 16 * math.sin(k * 1.1), r * math.sin(a))
        rut = abs(p @ G) < 60 and p @ S > 700
        w.plate(p, W.unit(U + 0.2 * T.round_about(U, k * 1.7)), T.round_about(U, k * 2.2), (54, 15, 66), red if rut else leafy)
    w.part = "hollyhock"
    placed = []
    k = m = 0
    while m < 20 and k < 500:
        a = k * W.GOLDEN
        r = 900 + 130 * ((k * 0.7549) % 1)
        k += 1
        p = P(r * math.cos(a), 0, r * math.sin(a))
        if any(np.linalg.norm(p - q) < 215 for q in placed) or not all(np.linalg.norm(p - np.array(z["pos"]) + U * (np.array(z["pos"]) @ U)) > 470 for z in SHOTS.values()) or p @ S < -760 and abs(p @ G) < 560:
            continue
        placed.append(p)
        m += 1
        half = math.sqrt(1120 ** 2 - (r + 70) ** 2)
        lo, hi = -half, min(half, 90 + 260 * abs(math.sin(m * 1.7)))
        w.rod(W.resample([p + U * lo, p + U * hi], 48), 24, 24, 48, leafy)
        inward = W.unit(-p)
        N = int((hi - lo) / 74)
        for q in range(N):
            t = q / N
            o = W.unit(inward + np.cross(U, inward) * math.sin(q * 2.4) * 1.2)
            c = p + U * (lo + (hi - lo) * (0.04 + 0.94 * t)) + o * 40
            if t < 0.30:
                T.leaf(w, c, W.unit(o + U * 0.2), W.unit(U - o * 0.2), 118, 96, leafy, fold=0.2, thick=10)
            else:
                daisy(w, c, W.unit(o + U * 0.2), 74 * (1.12 - 0.75 * t), red if m % 2 else gold, gold if m % 2 else red, 7, 0.5)
        if m % 4 == 0:
            w.sow(p * 0.94 + U * lo * 0.96, U, W.BED)
    w.part = "bird"
    bird(w, P(-1000, -112, 392), W.unit(S - G * 0.3), U, 116, leafy, gold, -0.7)
    for d in T.spread(14, 153, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(330, 470, 960).tolist(), "target": P(0, -90, 0).tolist(), "fov": 110},
    "wheel": {"pos": P(960, -330, 480).tolist(), "target": P(120, -200, 0).tolist(), "fov": 108},
    "handles": {"pos": P(-1060, 260, 240).tolist(), "target": P(0, -40, 0).tolist(), "fov": 104},
    "above": {"pos": P(-240, 1000, 420).tolist(), "target": P(20, 0, 0).tolist(), "fov": 100},
}
PARTS = {"nucleus": "Shields", "membrane": "Scrollwork", "cytoplasm": ("Bolt", "layers"), "sky": "Twilight"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Butterfly", "Charge"), ("Hummingbird", "Charge"), ("Beetle", "Mass"), ("Beetle", "Time"), ("LeafInsect", "Mass"))]
HIVES = []
