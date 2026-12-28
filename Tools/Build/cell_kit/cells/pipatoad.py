"""A Surinam toad with her children coming out of her back, and the core in the middle of them.

She is as flat as a leaf that has been stood on. They have been in there four months.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pipatoad"
SEED = 1069
NAME = "I Thought I Felt Something"
DESCRIPTION = "Some toads leave their eggs in a pond and go away. This one had hers pressed into her back, and the skin grew over them, and there they stayed for four months. This morning the first of them put its head out. The core is in the middle of her back, and there is somebody looking out all the way round it. Fly round and say hello."
PARTS = {"nucleus": "Itsaysitonthemenu", "membrane": "Kingofthepond", "cytoplasm": ("Hatchery", "layers"), "sky": "Croakers"}
ORIGIN = {
    "maker": "a living Surinam toad and the pond weed that she lies under",
    "today": "a young creature starts somewhere else, by itself",
    "needs": "a parent that is the nest: young that grow inside its own skin and leave when they are ready, each one a small copy of it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HIDE, PIT, YOUNG = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def on(x, y, up=0.0):
    r2 = x * x + y * y
    n = W.unit(at(-0.00120 * x, -0.00120 * y, 1.0))
    return at(x, y, -570 + 0.00060 * r2) + n * up, n


def outline(a):
    """How far out her edge is. She is nearly square, with a pointed end for a head."""
    c, s = abs(math.cos(a)), abs(math.sin(a))
    sq = 745 / (c ** 4 + s ** 4) ** 0.25
    if math.sin(a) > 0:
        sq += 330 * min(1.0, 1.5 * max(0.0, 1 - abs(math.cos(a)) / 0.52))
    return min(sq, 1035)


PITS = []
for ring_, (r, n, ph) in enumerate(((610, 15, 0.1), (752, 17, 0.27))):
    for i in range(n):
        a = (i + ph) / n * math.tau
        if math.sin(a) > 0.86 and r > 700:
            continue
        PITS.append((r * math.cos(a), r * math.sin(a), 52 + 6 * math.sin(i * 2.7), ring_, i))


def her(w):
    for row in range(19):
        r = 90 + 54 * row
        n = int(math.tau * r / 52)
        for i in range(n):
            a = (i + 0.5 * (row % 2)) / n * math.tau
            top = outline(a)
            if r > top:
                continue
            x, y = r * math.cos(a), r * math.sin(a)
            if min(math.hypot(x - p[0], y - p[1]) / p[2] for p in PITS) < 1.35:
                continue
            p, nn = on(x, y, 12 * math.sin(3 * a + row))
            if not 480 < np.linalg.norm(p) < 1130:
                continue
            q, _ = on(x * 1.03, y * 1.03)
            w.part = "hem" if top - r < 54 else "back"
            w.plate(p, nn, W.unit(q - p), (47, 26 if top - r < 54 else 6, 48), PIT if top - r < 54 else W.BLUE if (row * 5 + i * 3) % 11 == 0 else HIDE)
    # hardly any eyes, and a star on every finger
    for m in (-1, 1):
        p, nn = on(m * 190, 900, 62)
        w.part = "eye"
        ball(w, p, (X, Y, Z), (58, 58, 58), 40, (31, 20, 31), YOUNG)
        for P, r0, hand in (((( 620, 560), (820, 640), (840, 800), (690, 860)), 62, 3), (((640, -520), (930, -430), (960, -700), (640, -900)), 96, 4)):
            pts = [on(m * x, y, 40)[0] for x, y in P]
            tube(w, pts, [(0, r0), (0.5, r0 * 0.8), (1, r0 * 0.45)], [(0, r0 * 0.7), (0.5, r0 * 0.6), (1, r0 * 0.4)], 13, 38, lambda s, f, i, q: ("limb", W.BLUE if i % 5 == 0 else HIDE), back=Z, lo=560, hi=1118, thick=7)
            e, d0 = pts[-1], W.unit(pts[-1] - pts[-2])
            up = np.cross(Z, d0)
            for j in range(hand + 1):
                f = -0.8 + 1.6 * j / hand
                d = W.unit(d0 * math.cos(f) + up * math.sin(f))
                L1 = 130 if hand == 3 else 220
                w.part = "finger"
                w.rod([hold(e + d * L, 560, 1130) for L in range(24, L1, 38)], 22, 22, 34, HIDE, normal=Z)
                c = hold(e + d * (L1 + 6), 560, 1120)
                if hand == 3:
                    for k_ in range(4):
                        v = W.unit(d * math.cos(-0.9 + 0.6 * k_) + up * math.sin(-0.9 + 0.6 * k_))
                        w.part = "star"
                        w.plate(hold(c + v * 20, 560, 1130), Z, v, (11, 14, 32), YOUNG)


def them(w):
    for x, y, r, ring_, i in PITS:
        p, nn = on(x, y, 14)
        w.part = "pit"
        w.ring(p, nn, r + 8, 26, 36, 22, PIT, face="axis")
        out = 0 if (i + ring_) % 4 == 3 else 1 if (i * 7 + ring_) % 3 else 2     # still in, looking out, or half way out
        away = W.unit(on(x * 1.05, y * 1.05)[0] - on(x, y)[0])
        s_ = np.cross(away, nn)
        if out == 0:
            w.part = "egg"
            ball(w, p + nn * 4, (s_, away, nn), (34, 34, 22), 18, (24, 16, 24), lambda q, d: W.BLUE, keep=lambda d: d[2] > -0.2)
            continue
        h = p + nn * (34 if out == 1 else 96)
        w.part = "child"
        ball(w, h, (s_, away, nn), (48, 46, 44), 34, (28, 26, 28), YOUNG)
        for m in (-1, 1):
            w.part = "child eye"
            w.plate(h + s_ * m * 31 + nn * 40 + away * 14, W.unit(nn + s_ * m * 0.6), away, (16, 18, 16), W.BLUE)
            w.part = "small hand"
            for j in range(2 if out == 1 else 3):
                w.plate(p + s_ * m * (r + 2) + nn * (22 + 12 * j) - away * (18 - 18 * j), nn, W.unit(s_ * m + away * (0.5 - 0.5 * j)), (11, 12, 38), YOUNG)
        if out == 2:
            w.part = "child"
            ball(w, p + nn * 34, (s_, away, nn), (32, 30, 40), 20, (22, 16, 24), YOUNG)


def build(w):
    them(w)
    her(w)
    B.first(w, "child eye", "child", "small hand", "egg", "eye", "star", "pit", "finger", "limb", "hem", "back")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "children": {"pos": at(560, 260, 560).tolist(), "target": at(560, 80, -300).tolist(), "fov": 108},
    "head": {"pos": at(-160, 620, 760).tolist(), "target": at(0, 760, -200).tolist(), "fov": 106},
    "side": {"pos": at(-980, -160, 560).tolist(), "target": at(-300, -60, -300).tolist(), "fov": 110},
}
FLORA = [
    {"species": "WaterHyacinth", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "LotusPod", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Pipa", "Mass"), ("Tadpole", "Time"), ("Backswimmer", "Charge"), ("Pike", "Space"))]
HIVES = []
