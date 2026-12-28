"""A moon moth on its first night, spread out behind the core as if the core were the moon.

It has no mouth. There was not going to be time for lunch.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "moonmoth"
SEED = 1064
NAME = "It Only Has a Week"
DESCRIPTION = "It came out of its case this evening, and it has a week. It has no mouth, because there was never going to be time to stop for lunch. It has two long tails that spin as it flies, so that a bat goes for those and misses the moth. Fly out along a wing, round the eye that is not an eye, and down the twist of a tail."
PARTS = {"nucleus": "Sixtyfoursixtyfive", "membrane": "Webweaver", "cytoplasm": ("Bedtime", "layers"), "sky": "Nearmoon"}
ORIGIN = {
    "maker": "a living moon moth and the walnut leaves that it was made out of",
    "today": "a creature protects all of itself equally",
    "needs": "a part that is made to be lost: a long tail that draws the eye, and that a creature can spare",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WING, EDGE, MARK = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def on(x, y, up=0.0, m=1):
    """A place on the open wings, which are held in a shallow dish behind the core."""
    r2 = x * x + y * y
    p = at(x, y, -560 + 0.00058 * r2)
    return p + W.unit(at(-0.00116 * x, -0.00116 * y, 1.0)) * up, W.unit(at(-0.00116 * x, -0.00116 * y, 1.0))


# outlines from the root, leading edge first, in degrees and distance
FORE = [(86, 470), (76, 760), (66, 930), (55, 1040), (45, 1080), (36, 990), (26, 850), (15, 760), (5, 690), (-3, 610)]
HIND = [(-5, 560), (-16, 690), (-28, 770), (-42, 800), (-56, 780), (-68, 700), (-80, 560)]


def edge(shape, a):
    k = np.array(sorted(shape), float)
    return float(np.interp(a, k[:, 0], k[:, 1]))


def wings(w):
    for m in (-1, 1):
        for name, shape, lift, spot in (("fore", FORE, 34, (47, 720, 88)), ("hind", HIND, 0, (-42, 610, 74))):
            a0, a1 = min(s[0] for s in shape), max(s[0] for s in shape)
            sx, sy = spot[1] * math.cos(math.radians(spot[0])), spot[1] * math.sin(math.radians(spot[0]))
            for row in range(16):
                r = 210 + 56 * row
                n = max(2, int(math.radians(a1 - a0) * r / 54))
                for i in range(n):
                    a = a0 + (a1 - a0) * (i + 0.5) / n
                    top = edge(shape, a)
                    if r > top:
                        continue
                    x, y = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
                    d = math.hypot(x - sx, y - sy)
                    if d < spot[2] + 22:
                        continue
                    p, nn = on(m * x, y, lift + 10 * math.sin(a * 0.35))
                    if not 480 < np.linalg.norm(p) < 1130:
                        continue
                    q, _ = on(m * x * 1.03, y * 1.03, lift)
                    rim = top - r < 60
                    lead = name == "fore" and a > 74 - 0.030 * max(0, r - 470)
                    vein = i % 4 == 0
                    w.part = "rim" if rim or lead else name
                    w.plate(p, nn, W.unit(q - p), (math.radians(a1 - a0) * r / n * 0.90, 26 if rim or lead else 11, 50), EDGE if rim or lead else W.BLUE if vein else WING)
            for rr, dom, th in ((spot[2], MARK, 30), (spot[2] * 0.56, EDGE, 24), (spot[2] * 0.2, W.BLUE, 20)):   # an eye that is not an eye
                p, nn = on(m * sx, sy, lift + 26)
                w.part = "spot"
                w.ring(p, nn, rr, 34, 32, th, dom, face="axis")
        # the tails, long and twisted
        P = np.array(B.bezier([on(m * 330, -610, 10)[0], at(m * 420, -900, -150), at(m * 640, -860, 260), at(m * 380, -880, 560), at(m * 200, -640, 760)], 60))
        R = W.resample(np.array([hold(p, 520, 1120) for p in P]), 46)
        for i in range(1, len(R) - 1):
            t = i / len(R)
            g = W.unit(R[i + 1] - R[i - 1])
            o = W.unit(R[i] - g * (R[i] @ g))
            s = np.cross(g, o)
            f = 4.6 * t * t
            u, v = s * math.cos(f) + o * math.sin(f), o * math.cos(f) - s * math.sin(f)
            half = 62 * (1 - 0.55 * math.sin(math.pi * min(1, t * 1.25))) + 40 * max(0, t - 0.72) / 0.28
            for q in (-1, 0, 1):
                w.part = "tail"
                w.plate(R[i] + u * q * half * 0.68, v, g, (half * 0.62, 18, 42), WING if q == 0 else EDGE if t < 0.7 else MARK)


def moth(w):
    """Fur, and two feathers to smell with. The rest of it is behind the core."""
    b = tube(w, (on(0, 380, 60)[0], on(0, 560, 60)[0], on(0, 700, 80)[0]), [(0, 120), (0.6, 132), (1, 90)], [(0, 90), (0.6, 100), (1, 80)], 8, 40, lambda s, f, i, q: ("fur", W.BLUE if (i + q) % 5 == 0 else MARK), back=Z, lo=520, hi=1000)
    h, nn = on(0, 780, 100)
    w.part = "head"
    ball(w, h, (X, Y, Z), (84, 74, 80), 60, (34, 18, 34), lambda q, d: W.BLUE if q % 7 == 0 else MARK)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h + X * m * 74 + Z * 40, (X, Y, Z), (40, 44, 40), 30, (25, 18, 25), EDGE)
        P = W.resample(np.array([hold(on(m * x, y, 110)[0], 520, 1100) for x, y in B.bezier([np.array(p, float) for p in ((50, 830), (150, 960), (330, 990), (460, 900))], 30)]), 34)
        for i in range(1, len(P) - 1):
            g = W.unit(P[i + 1] - P[i - 1])
            s = W.unit(np.cross(Z, g))
            L = 92 * math.sin(math.pi * (i + 0.5) / len(P)) ** 0.7
            w.part = "feeler"
            w.plate(P[i], Z, g, (12, 20, 31), W.BLUE)
            for k in (-1, 1):
                w.plate(P[i] + s * k * (12 + L / 2) + g * 10, Z, W.unit(s * k + g * 0.45), (13, 13, L), EDGE)


def build(w):
    wings(w)
    moth(w)
    B.first(w, "eye", "head", "feeler", "spot", "fur", "tail", "rim", "fore", "hind")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-260, 640, 720).tolist(), "target": at(20, 760, -160).tolist(), "fov": 104},
    "wing": {"pos": at(900, 120, 660).tolist(), "target": at(420, 260, -260).tolist(), "fov": 112},
    "tails": {"pos": at(-420, -420, 1040).tolist(), "target": at(60, -640, 60).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Birch", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MorningGlory", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("MoonMoth", "Time"), ("Flittermouse", "Charge"), ("Beetle", "Mass"), ("Firefly", "Space"))]
HIVES = []
