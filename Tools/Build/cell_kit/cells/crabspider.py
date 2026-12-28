"""A crab spider sitting in a flower with its front four arms open round the core, waiting for somebody to come and be hugged.

It's the same colour as the flower.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "crabspider"
SEED = 1432
NAME = "It Has Gone Yellow Specially"
DESCRIPTION = "It hasn't made a web. It thinks webs are a lot of work. It found a yellow daisy and got in it and went yellow, it took about ten days, and it's put its arms out and it's going to wait. If the daisy had been white it'd have gone white, which only takes six. It walks sideways, like a crab, and holds its two front pairs of arms like somebody about to catch a beach ball. Here's a bee. The bee can't see it. What's rather clever is that the bee can see something, it's a bit brighter than the rest of the flower, and bees like that, so it's come to this flower and not the one next to it. There's a very small husband standing on her back. He's been there since Sunday. She hasn't noticed him either."
SUBJECT = "A crab spider (goldenrod spider) in a daisy ambushing a bee."
PARTS = {"nucleus": "Thecoral", "membrane": "Thirdonedown", "cytoplasm": ("Orchard", "even"), "sky": "Nearlygotone"}
ORIGIN = {
    "maker": "living crab spiders, and a living flower for one to match",
    "today": "an animal that waits with its arms open",
    "needs": "a flower with somebody in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PETAL, STEM, SPIDER = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


def tube_(w, P, V, part, pane, thick, look, back=Y):
    b = B.Body(B.path(P), V, V, back=back); skin(w, b, len(P), pane, thick, lambda t, f, i, q: (part, look(t, f, i, q))); return b


def leg_(w, K, V, part, C, foot=None, pane=30, thick=15):
    Q = curve(K, 500, 1090, 25); tube_(w, Q, V, part, pane, thick, lambda t, f, i, q: foot if foot is not None and t > 0.86 else W.BLUE if i % 6 == 5 else C, Z); return Q


def face_(w, c, f, k, part, C, NOSE, long=5, wide=1.0):
    """A head: a ball, a muzzle, two eyes that can be found. Gives back its own three directions."""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part + " head"; ball(w, c, (s, u, f), (100 * k * wide, 98 * k, 112 * k), int(100 * k ** 1.3), (32 * k ** 0.4, 18, 32 * k ** 0.4), lambda i, d: W.BLUE if i % 9 == 0 else C)
    w.part = part + " nose"; w.rod([hold(c + f * (112 * k + 6 + 23 * i) - u * (10 + 4 * i) * k, 474, 1140) for i in range(long)], 66 * k * wide + 6, 56 * k + 6, 22, lambda i, *_: NOSE if i == long - 1 else W.BLUE if i % 3 == 2 else C, taper=lambda t: 1.15 - 0.45 * t)
    for m in (-1, 1):
        e = c + (W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * [106 * wide, 106, 116] if False else W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * 110) * k; o = W.unit(e - c); w.part = part + " eye"; w.plate(hold(e, 474, 1145), o, u, (38 * k + 6, 22, 38 * k + 6), NOSE); w.plate(hold(e + o * 22, 474, 1145), o, u, (17, 17, 17), W.BLUE)
    return s, u


def spider(w):
    c = at(0, 640, 110)                                                    # a face over the top, a fat back end behind that
    for i, d in enumerate(W.fibonacci(300)):
        d = at(*d); p = at(0, 640, -330) + X * (d @ X) * 330 + Y * (d @ Y) * 270 + Z * (d @ Z) * 280; band = abs(d @ X) > 0.52 and abs(d @ X) < 0.72 and d @ Y > -0.2; w.part = "abdomen"
        if 480 < np.linalg.norm(p) < 1112:
            w.plate(p, W.unit(X * (d @ X) / 330 + Y * (d @ Y) / 270 + Z * (d @ Z) / 280), W.unit(np.cross(d, at(0.3, 0.2, 0.9))), (62, 14, 62), PETAL if band else W.BLUE if i % 10 == 0 else SPIDER)
    f = W.unit(at(0, -0.16, 1)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (188, 142, 160), 210, (36, 16, 36), lambda i, d: PETAL if abs(d[0]) > 0.72 else W.BLUE if i % 12 == 0 else SPIDER)
    for x, y, r in ((-44, 34, 21), (44, 34, 21), (-118, 48, 25), (118, 48, 25), (-60, 84, 16), (60, 84, 16), (-134, 96, 18), (134, 96, 18)):
        d = W.unit(s * x / 188 + u * y / 142 + f * 0.8); p = c + s * d @ s * 0 + (s * (d @ s) * 188 + u * (d @ u) * 142 + f * (d @ f) * 160) * 1.13; w.part = "eye"
        for q in range(7):
            a = q / 7 * math.tau; t = W.unit(np.cross(Y, d)); b = np.cross(d, t)
            w.plate(hold(p + (t * math.cos(a) + b * math.sin(a)) * r, 474, 1140), d, b, (r * 0.9, 20, r * 0.9), PETAL)
        w.plate(hold(p + d * 12, 474, 1140), d, u, (r * 0.9, 24, r * 0.9), W.BLUE)
    for m in (-1, 1):
        w.part = "fang"; w.rod([hold(c + f * (128 - 6 * i) + s * m * (46 - 4 * i) - u * (110 + 22 * i), 474, 1135) for i in range(4)], 46, 44, 22, lambda i, *_: STEM if i == 3 else SPIDER, taper=lambda t: 1.2 - 0.6 * t); w.part = "feeler"; w.rod([hold(c + f * (150 + 12 * i) + s * m * (104 - 6 * i) - u * (60 + 22 * i - 1.5 * i * i), 474, 1140) for i in range(6)], 28, 28, 22, lambda i, *_: W.BLUE if i == 5 else SPIDER)
        for K, r in (([at(m * 160, 600, 130), at(m * 470, 740, 190), at(m * 760, 560, 260), at(m * 840, 220, 380), at(m * 740, -110, 500), at(m * 540, -330, 580)], 50),
                     ([at(m * 180, 570, 60), at(m * 540, 610, 60), at(m * 860, 380, 100), at(m * 910, 40, 220), at(m * 800, -270, 330), at(m * 590, -500, 400)], 47),
                     ([at(m * 170, 560, -60), at(m * 480, 480, -240), at(m * 650, 260, -420), at(m * 760, -20, -520)], 34),
                     ([at(m * 130, 560, -110), at(m * 380, 420, -420), at(m * 470, 120, -640), at(m * 520, -160, -720)], 34)):
            Q = curve(K, 560, 1060, 25); tube_(w, Q, [(0, r), (0.45, r * 1.05), (0.8, r * 0.62), (1, r * 0.36)], "leg", 27, 15, lambda t, f1, i, q: PETAL if i % 8 in (5, 6) else W.BLUE if i % 8 == 7 else SPIDER, Z)
            for i in range(4, len(Q) - 3, 2):                              # bristles, on the inside of the hug
                if r > 40:
                    w.part = "bristle"; w.rod([hold(Q[i] - W.unit(Q[i]) * (r + 4 + 14 * j), 474, 1120) for j in range(2)], 11, 12, 14, STEM)
    h = at(120, 940, -260); w.part = "husband"                             # since Sunday
    for i, d in enumerate(W.fibonacci(22)):
        w.plate(hold(h + d * 34, 474, 1130), d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (24, 14, 24), W.BLUE if i % 7 == 0 else STEM)
    for q in range(8):
        a = q / 8 * math.tau + 0.2; w.part = "husband leg"; w.rod([hold(h + at(math.cos(a), 0, math.sin(a)) * (42 + 17 * j) + Y * (10 - 7 * j), 474, 1125) for j in range(4)], 10, 11, 17, STEM)


def flower(w):
    for L, (n, r0, ln, y0, C) in enumerate(((17, 330, 13, -400, PETAL), (17, 380, 12, -520, PETAL))):
        for q in range(n):                                                 # a daisy underneath, open flat
            a = (q + 0.5 * L) / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); s = at(-math.sin(a), 0, math.cos(a)); w.part = "petal"
            for i in range(ln):
                rr = r0 + 48 * i; hw = 74 * math.sin(math.pi * min(1, 0.22 + 0.70 * i / ln)); y = y0 + 6 * i - 1.9 * i * i
                for j in (-1, 0, 1):
                    p = o * rr + Y * (y - 14 * abs(j)) + s * j * hw * 0.68
                    if 480 < np.linalg.norm(p) < 1108:
                        w.plate(p, W.unit(Y - s * j * 0.25), o, (hw * 0.62, 13, 44), W.BLUE if i == ln - 1 or (i % 5 == 4 and j == 0) else C)
    for i in range(170):
        a = i * W.GOLDEN; r = 25 * math.sqrt(i + 0.5); p = at(r * math.cos(a), -470 - 0.0007 * r * r, r * math.sin(a)); w.part = "middle"; w.plate(hold(p, 474, 1100), W.unit(Y + 0.002 * at(p @ X, 0, p @ Z)), X, (30, 32, 30), W.BLUE if i % 9 == 0 else STEM)
    P = curve([at(0, -600, 0), at(20, -800, 20), at(-20, -1000, 0), at(0, -1080, 0)], 590, 1085, 24); tube_(w, P, [(0, 74), (1, 60)], "stem", 30, 15, lambda t, f, i, q: W.BLUE if i % 5 == 4 else STEM, Z)
    for q in range(26):
        a = q / 26 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "sepal"; w.rod([o * (110 + 34 * i) + Y * (-640 + 3.2 * i * i) for i in range(8)], 52, 16, 34, lambda i, *_: W.BLUE if i == 7 else STEM, normal=Y)


def bee(w):
    c = at(-300, -170, 830); f = W.unit(at(0.93, 0.20, -0.30)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s)
    for i, d in enumerate(W.fibonacci(84)):
        p = c + s * d[0] * 60 + u * d[1] * 58 + f * d[2] * 96; w.part = "bee"; w.plate(hold(p, 474, 1130), W.unit(s * d[0] + u * d[1] + f * d[2] * 0.6), f if abs(d[2]) < 0.9 else u, (24, 15, 24), STEM if int((d[2] + 1) * 2.5) % 2 else SPIDER)
    for m in (-1, 1):
        for j in range(3):
            w.part = "bee wing"; w.rod([hold(c + u * (60 + 17 * i) + s * m * (26 + 25 * i) + f * (22 - 27 * j), 474, 1140) for i in range(7)], 28, 14, 27, lambda i, *_: W.BLUE if i >= 5 else PETAL, normal=W.unit(u - s * m * 0.5))


def build(w):
    spider(w)
    bee(w)
    flower(w)
    B.first(w, "eye", "fang", "feeler", "husband", "husband leg", "bee wing", "bee", "bristle", "head", "leg", "abdomen", "middle", "petal", "sepal", "stem")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(0, 600, 1100).tolist(), "target": at(0, 640, 160).tolist(), "fov": 78},
    "bee": {"pos": at(-420, -60, 1080).tolist(), "target": at(-240, -240, 760).tolist(), "fov": 70},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Butterfly", "Time"), ("Ladybird", "Charge"), ("Beetle", "Space"))]
HIVES = []
