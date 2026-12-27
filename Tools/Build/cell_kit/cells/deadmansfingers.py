"""Dead man's fingers, a black hand up out of the leaf litter with the core held in it, quite gently, to have a look.

He is only stretching.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "deadmansfingers"
SEED = 3169
NAME = "He Is Only Stretching"
DESCRIPTION = "They come up beside a beech stump in the autumn, four or five together, black, with knuckles. They have pale ends, like nails. Now, it is a mushroom. It says so in the book, there is a picture, it is a mushroom called dead man's fingers and it lives on old wood and it would not hurt anybody. It is just that there were four of them yesterday and there are five of them today, and one is a thumb. And he has got hold of something. He has it very lightly, the way you would pick up an egg, and he is turning it round. He has been down there for a long time. He only wanted to see what it was that was so bright. Fly in between the fingers, across the palm, once round, and out past the thumb. He will not close it. He is nearly sure."
ORIGIN = {
    "maker": "a beech stump, a wet October, and nobody saying anything",
    "today": "a flora does not hold on to what lands in it",
    "needs": "a flora that closes, very slowly, round anything bright that is left in it overnight, and opens again when it is asked",
}
U = W.unit(np.array([-0.05, 0.99, -0.02]))
G = W.unit(np.array([0.7, 0.05, 0.71]) - U * (np.array([0.7, 0.05, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 930.0


def land(s, g):
    r = math.hypot(s, g)
    return -min(DEEP + 14 * math.sin(s / 105) * math.cos(g / 95), math.sqrt(max(1.0, 1135 ** 2 - r * r)))


def fern(w, p, up, m, L, dom):
    """A shuttlecock of fronds, each with its pinnae in pairs."""
    for q in range(6):
        h = T.round_about(up, 1.047 * q + m)
        b = [p + up * L * 0.8 * math.sin(1.9 * t) + h * L * t for t in np.linspace(0.05, 1, 6)]
        if max(np.linalg.norm(x) for x in b) > 1140 or min(np.linalg.norm(x) for x in b) < 450:
            continue
        w.rod(b, 11, 11, L * 0.25, dom)
        for k, (x, y) in enumerate(zip(b[1:], b)):
            for z in (-1, 1):
                d = W.unit(np.cross(up, h) * z + W.unit(x - y) * 0.5)
                e = L * 0.21 * (1 - 0.13 * k)
                w.plate(x + d * e, W.unit(np.cross(d, x - y)), d, (L * 0.075, 11, e), dom)


def floor(w, turf, n=560, seed=0.0, skip=0.0):
    for m in range(n):
        a, r = m * W.GOLDEN + seed, 1105 * math.sqrt((m + 0.5) / n)
        s, g = r * math.cos(a), r * math.sin(a)
        if r < skip:
            continue
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 780 else 0.1))
        p = P(s, land(s, g), g)
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 6, 66), turf)
        if m % 50 == 0:
            w.sow(p + up * 14, up, W.BED)


def tree(w, foot, H, girth, bark, leaves, k, low=0.45, n=22, L=230):
    """A broad tree of the wood's edge: a trunk, boughs, and leaves in sprays."""
    lean = T.round_about(U, k * 2.1) * 0.10
    f = lambda t: foot + (U + lean * t) * H * t + T.round_about(U, k) * 18 * math.sin(5 * t)
    path = [p for p in (f(t) for t in np.linspace(0, 1, 13)) if np.linalg.norm(p) < 1120]
    T.stem(w, path, lambda t: girth * (1 - 0.62 * t), 8, 64, bark, thick=15, furrow=0.10)
    m = len(path) - 1
    for q in range(n):
        x = low + (0.99 - low) * q / (n - 1)
        p = path[int(m * x)]
        o = T.round_about(U, q * W.GOLDEN + k)
        d = W.unit(o + U * 0.55)
        e = L * (1.15 - 0.6 * abs(x - 0.72) / 0.3)
        b = [p + d * e * t - U * e * 0.22 * t * t for t in np.linspace(0, 1, 5)]
        if any(not 640 < np.linalg.norm(y) < 1135 or not clear(y, 280) for y in b):
            continue
        w.rod(b, 15, 13, e / 4.2, bark)
        for j, y in enumerate(b[1:]):
            for z in (-1, 1):
                h = W.unit(np.cross(U, o) * z + d * 0.6)
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=8)


def finger(w, pts, r, n, step, skin, nail, part, thick=13):
    """One finger along a line, fat at the knuckles, with a nail on the end."""
    pts = [p for p in W.resample(pts, step) if 446 < np.linalg.norm(p) < 1096 and clear(p, 190)]
    if len(pts) < 5:
        return
    w.part = part
    bump = lambda t: r * (1 - 0.30 * t) * (1 + 0.17 * math.exp(-((t - 0.36) / 0.055) ** 2) + 0.17 * math.exp(-((t - 0.69) / 0.055) ** 2) - 0.45 * max(0, t - 0.93) / 0.07)
    T.stem(w, pts, bump, n, step - 1, skin, thick=thick)
    w.part = part + " nails"
    a, b = pts[-3], pts[-1]
    go = W.unit(b - a)
    o = W.unit(a); o = W.unit(o - go * (o @ go))
    T.leaf(w, a + o * r * 0.98 - go * 26, W.unit(go - 0.10 * o), o, 132, 86, nail, fold=-0.15, thick=13)


def build(w):
    leaf_, nail, skin = W.TEAMS
    ball = lambda x, f, R: P(x, math.sqrt(max(0, R * R - x * x)) * math.sin(f), math.sqrt(max(0, R * R - x * x)) * math.cos(f))
    rad = math.radians
    for i, (x0, x1, end, R, r) in enumerate(((-300, -470, 64, 590, 74), (-105, -165, 44, 600, 84), (95, 150, 40, 604, 86), (290, 440, 52, 594, 80))):
        fs = np.linspace(rad(212), rad(end), 34)
        pts = [ball(x0 + (x1 - x0) * t ** 0.8, f, R + 34 * math.sin(3 * math.pi * t) * (t < 0.9)) for t, f in zip(np.linspace(0, 1, 34), fs)]
        finger(w, pts, r, 12, 34, skin, nail, "great fingers")
    finger(w, [P(-250, -560, -160), P(-430, -470, 30), P(-590, -260, 210), P(-560, -30, 330), P(-450, 170, 430)], 94, 12, 34, skin, nail, "great thumb")
    w.part = "great palm"
    us, vs = np.linspace(-1, 1, 17), np.linspace(rad(262), rad(202), 13)
    def palm(u, f):
        return ball(40 + 370 * u, f, 640 + 40 * abs(u) ** 3 - 26 * math.exp(-((u - 0.3) / 0.12) ** 2))
    T.sheet(w, palm, us, vs, lambda i, j: skin, thick=26, skip=lambda i, j: not clear(palm(us[i], vs[j]), 190))
    w.part = "great wrist"
    wrist = [p for p in W.resample([P(10, -640, -120), P(30, -800, -170), P(60, -1010, -240)], 34)]
    T.stem(w, wrist, lambda t: 226 - 40 * math.sin(math.pi * t) + 26 * t, 24, 33, skin, thick=16)
    w.part = "cuff"                                             # the earth he came up through, still on his sleeve
    for i in range(26):
        a = math.tau * i / 26
        o = S * math.cos(a) + G * math.sin(a)
        p = P(50, -960, -225) + o * (290 + 50 * math.sin(3 * i))
        if np.linalg.norm(p) < 1090:
            w.plate(p, W.unit(U + 0.7 * o), o, (62, 24, 96), leaf_)
    w.part = "others"                                           # and his friends
    for q, (s, g, n, k) in enumerate(((-760, 330, 5, 1.0), (780, 280, 4, 1.0), (-880, -240, 5, 1.2), (860, -330, 5, 1.2), (-420, -820, 4, 1.25), (420, -860, 5, 1.25), (0, 900, 3, 0.55), (-520, 720, 4, 0.7), (560, 700, 5, 0.7))):
        b = P(s, land(s, g), g)
        for j in range(n):
            o = W.unit(S * (j - (n - 1) / 2) * 0.32 + G * 0.16 * math.sin(2 * j + q))
            L = (330 + 90 * math.sin(1.3 * j + q)) * k * (0.62 if j == n - 1 else 1)
            pts = [b + S * (j - (n - 1) / 2) * 62 * k + U * L * t + o * (70 * t + 120 * t * t) * k + G * 46 * k * math.sin(2.2 * t + j) * t for t in np.linspace(0, 1, 9)]
            pts = [p for p in W.resample(pts, 46) if 560 < np.linalg.norm(p) < 1108 and clear(p, 300)]
            if len(pts) < 5:
                continue
            w.part = "others"
            T.stem(w, pts, lambda t: 30 * k * (1 + 0.2 * math.sin(9 * t)) * (1 - 0.35 * t), 6, 44, skin, thick=12)
            w.part = "others nails"
            go = W.unit(pts[-1] - pts[-2])
            w.plate(pts[-1] + go * 40 + G * 14 * k, G, go, (34 * k, 12, 62), nail)
    w.part = "litter"
    for i in range(120):
        a, r = i * W.GOLDEN + 0.4, 1000 * math.sqrt((i + 0.5) / 120)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g) + 30, g)
        if 500 < np.linalg.norm(p) < 1130 and clear(p, 220) and math.hypot(s - 50, g + 225) > 380:
            w.plate(p, W.unit(U + 0.5 * T.round_about(U, i)), T.round_about(U, 2.2 * i), (40 + 9 * (i % 4), 13, 62), leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, nail, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 960 or p @ G > 200):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(60, 120, 1110).tolist(), "target": P(0, -10, 0).tolist(), "fov": 122},
    "side": {"pos": P(860, 150, 720).tolist(), "target": P(0, -20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-440, 860, 590).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-330, -430, 990).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Skullgarden", "membrane": "Toadstools", "cytoplasm": ("Haunting", "layers"), "sky": "Timeofitslife"}
FLORA = [
    {"species": "StarMoss", "element": "Mass", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kabuto", "Mass"), ("Wisp", "Time"), ("Nightjar", "Charge"), ("ViolinBeetle", "Space"), ("Wisp", "Mass"), ("MoonMoth", "Time"))]
HIVES = []
