"""A water spider in its house, which is a bell of silk full of air, and the core is the air.

It goes up for more, a skin of it at a time, and strokes it off its legs into the bell.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "waterspider"
SEED = 787
NAME = "It Brought the Air Down Itself"
DESCRIPTION = "A spider that lives under water, and breathes air. It has spun a bell between the weeds and filled it, one trip at a time, and the core is what it has carried down so far. Fly up inside the bell from below, along the threads that hold it, and round the spider, which is bringing some more."
PARTS = {"nucleus": "Divingbell", "membrane": "Bigjelly", "cytoplasm": ("Cobweb", "globes"), "sky": "Itwasthisbig"}
ORIGIN = {
    "maker": "a living water spider and a pond with good weed in it",
    "today": "a crystal stays where it was born until somebody takes it",
    "needs": "a carrier: a creature that brings small crystals to one place, a trip at a time, until there is something there worth guarding",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SILK, WEED, SPIDER = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def bell(w):
    """The dome: threads over the top, rounds of silk between them, open at the bottom."""
    n = 18
    def p(e, f, r=0.0):
        """e is the angle down from the top."""
        k = 505 + 26 * math.cos(3 * f) * math.sin(e) + r
        return hold((Y * math.cos(e) + (X * math.sin(f) + Z * math.cos(f)) * math.sin(e)) * k, 482, 700)
    for j in range(n):
        f = math.tau * (j + 0.5) / n
        w.part = "thread"
        w.rod(W.resample(np.array([p(e, f) for e in np.linspace(0.20 if j % 2 else 0.42, 1.72, 26)]), 42), 24, 15, 42, W.BLUE if j % 3 == 0 else SILK, normal=lambda q: q)
    for k, e in enumerate((0.46, 0.74, 1.02, 1.30, 1.56)):
        for j in range(n):
            for t in (0.28, 0.72):
                f = math.tau * (j + 0.5 + t) / n
                q = p(e + 0.045 * math.sin(math.pi * t), f)
                w.part = "round"
                g = W.unit(p(e, f + 0.02) - p(e, f - 0.02))
                w.plate(q, q, g, (17, 13, math.tau * 505 * math.sin(e) / n * 0.34), SILK)
    w.part = "hem"
    for j in range(46):
        f = math.tau * j / 46
        q = p(1.80 + 0.05 * math.sin(5 * f), f, 10)
        w.plate(q, q, W.unit(p(1.8, f + 0.02) - p(1.8, f - 0.02)), (30, 24, 52), SILK)
    for j, (x, y, z) in enumerate(((-820, 560, -300), (830, 520, -260), (-300, 900, -500), (380, 940, -380), (-900, 130, 340), (930, 60, 260), (-80, 960, 380), (560, 700, 560))):
        a = hold(at(x, y, z), 480, 1060)                                   # the guys that hold it to the weed
        b = W.unit(a) * 540
        w.part = "guy"
        w.rod(W.resample(np.array([b + (a - b) * t - Y * 60 * math.sin(math.pi * t) for t in np.linspace(0, 1, 12)]), 46), 17, 14, 46, SILK, normal=Z)


def spider(w):
    """Climbing in at the bottom, with its back to you."""
    up = W.unit(Z * 0.86 - Y * 0.50 + X * 0.10)                           # its back
    c = at(40, -560, 330)
    g = W.unit(Y * 0.90 + X * 0.16 + Z * 0.30)
    g = W.unit(g - up * (g @ up))
    s_ = np.cross(up, g)
    w.part = "head"
    ball(w, c, (s_, up, g), (122, 88, 140), 126, (36, 18, 38), lambda q, d: W.BLUE if d[1] > 0.4 and abs(d[0]) < 0.18 else SPIDER)
    for m in (-1, 1):
        for j in range(4):
            w.part = "eye"
            w.plate(c + g * (134 - 14 * (j // 2)) + s_ * m * (22 + 34 * (j % 2)) + up * (34 + 34 * (j // 2)), g, up, (24, 16, 24), WEED)
        w.part = "fang"
        w.rod([hold(c + g * t + s_ * m * 34 - up * (30 + 0.004 * t * t) , 480, 1130) for t in (140, 174, 206)], 36, 32, 34, SPIDER, normal=up, taper=lambda t: 1.2 - 0.6 * t)
        w.part = "palp"
        w.rod([hold(c + g * t + s_ * m * (70 + 0.2 * t) + up * 0.1 * t, 480, 1130) for t in (90, 124, 158, 192, 226)], 24, 22, 33, SPIDER, normal=up)
    e = c - g * 300 + up * 10                                              # the tail, silver with the air it is carrying
    w.part = "tail"
    ball(w, e, (s_, up, g), (150, 138, 176), 150, (42, 20, 44), lambda q, d: W.BLUE if q % 3 == 0 else SPIDER, lambda d: d[2] < 0.86)
    w.part = "air"
    ball(w, e - g * 14, (s_, up, g), (196, 184, 224), 74, (44, 12, 44), SILK, lambda d: d[2] < 0.55)
    feet = {(1, 0): (430, -40, 380), (1, 1): (790, -180, 400), (1, 2): (820, -600, 330), (1, 3): (520, -960, 180),
            (-1, 0): (-380, -20, 400), (-1, 1): (-760, -160, 430), (-1, 2): (-790, -610, 330), (-1, 3): (-470, -980, 180)}
    if s_ @ X < 0:
        feet = {(-m, j): v for (m, j), v in feet.items()}
    for (m, j), foot in feet.items():
        r = c + s_ * m * 92 + g * (66 - 44 * j)
        f = hold(at(*foot), 500, 1090)
        k = hold((r + f) / 2 + up * 150 + s_ * m * 60, 520, 1090)
        tube(w, (r, r + (k - r) * 0.6 + up * 60, k, f + (k - f) * 0.35, f), [(0, 32), (0.45, 22), (1, 11)], [(0, 32), (0.45, 22), (1, 11)], 17, 24, lambda s, h, i, q: ("leg", W.BLUE if i in (5, 11) else SPIDER), back=up, lo=490, hi=1118, thick=13)


def pond(w):
    """Weed, in whorls, and what got away."""
    for k in range(11):
        f = math.tau * k / 11 + 0.35
        if math.cos(f) > 0.10:
            continue
        S = B.bezier([at(560 * math.sin(f), -900, 560 * math.cos(f)), at(960 * math.sin(f), -420, 960 * math.cos(f)), at(1060 * math.sin(f + 0.15), 160, 1060 * math.cos(f + 0.15)), at(640 * math.sin(f + 0.3), 820, 640 * math.cos(f + 0.3))], 40)
        S = np.array([hold(p, 800, 1010) for p in S])
        w.part = "stem"
        w.rod(W.resample(S, 48), 28, 24, 48, W.BLUE, normal=lambda q: q)
        R = W.resample(S, 112)
        for i in range(1, len(R) - 1):
            g = W.unit(R[i + 1] - R[i - 1])
            a, b = W.tangent_pair(g)
            for j in range(7):
                h = math.tau * j / 7 + 0.4 * i
                d = W.unit(a * math.cos(h) + b * math.sin(h) + g * 0.45)
                q = [R[i] + d * r for r in (38, 84, 126)]
                if max(np.linalg.norm(x) for x in q) < 1130:
                    w.part = "leaf"
                    w.rod(q, 26, 11, 42, WEED, normal=g, taper=lambda t: 1.2 - 0.7 * t)
    for k in range(9):                                                     # bubbles that got away
        c = hold(at(760 + 60 * math.sin(k * 2.3), -420 + 150 * k, 300 + 90 * math.cos(k * 1.9)), 640, 1040)
        w.part = "bubble"
        ball(w, c, (X, Y, Z), (24 + 5 * k,) * 3, 14 + 3 * k, (15 + 2 * k, 9, 15 + 2 * k), W.BLUE if k % 2 else SILK)


def build(w):
    spider(w)
    bell(w)
    pond(w)
    B.first(w, "eye", "fang", "palp", "leg", "head", "tail", "air", "hem", "thread", "round", "guy", "bubble", "stem", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-60, -120, 1160).tolist(), "target": at(20, -60, 0).tolist(), "fov": 114},
    "spider": {"pos": at(-420, -760, 800).tolist(), "target": at(30, -560, 280).tolist(), "fov": 92},
    "above": {"pos": at(520, 930, 480).tolist(), "target": at(0, 200, 0).tolist(), "fov": 104},
    "inside": {"pos": at(-620, -900, -240).tolist(), "target": at(0, -60, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "WaterHyacinth", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Horsetail", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Backswimmer", "Charge"), ("WaterStrider", "Time"), ("Tadpole", "Mass"), ("Mayfly", "Space"))]
HIVES = []
