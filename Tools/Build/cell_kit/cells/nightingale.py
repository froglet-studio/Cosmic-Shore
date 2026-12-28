"""A nightingale singing on top of a cello, and the core is in the middle of the cello where the sound comes from.

There was a lady who used to practise in her garden.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "nightingale"
SEED = 1346
NAME = "It Thought She Was Another One"
DESCRIPTION = "She used to take her cello out into the garden at night in May, because it was warm, and one night when she'd stopped she heard the same tune going on in the hedge. So she told the wireless people. They said that it was a silly idea and it would never sing with all of them standing there, and they came with two vans, and stood in the ditch. It didn't sing, and it didn't sing, and it got to a quarter to eleven. And then it did. A million people were listening. They'd put their sets by the window for the ones next door. Every year after that she asked it again, and it came."
SUBJECT = "A nightingale singing with a cello, the BBC broadcast of Beatrice Harrison in her garden in 1924."
PARTS = {"nucleus": "Itisanutroast", "membrane": "Fourstrings", "cytoplasm": ("Seventyeight", "even"), "sky": "Whoareyou"}
ORIGIN = {
    "maker": "living nightingales, that sing at night",
    "today": "a creature that joins in when it hears a sound it likes",
    "needs": "a hollow thing that hums when it's touched, with a creature answering",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, BIRD, CELLO = W.TEAMS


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


def half(y):
    """How wide the cello is at each height, with its waist."""
    pts = [(-1010, 250), (-960, 420), (-820, 590), (-620, 660), (-420, 630), (-240, 540), (-90, 500), (60, 498), (200, 515), (330, 540), (440, 520), (540, 410), (590, 240)]
    return float(np.interp(y, [a for a, _ in pts], [b for _, b in pts]))


def cello(w):
    for j in range(31):                                                    # the front of it, with a round place in the middle
        y = -990 + 52 * j; hw = half(y); k = max(2, int(2 * hw / 56))
        for i in range(k):
            x = -hw + 2 * hw * (i + 0.5) / k; r = math.hypot(x, y); p = at(x, y, 170 + 40 * (1 - (x / hw) ** 2)); f_ = any(abs(x - m * (395 + 26 * math.sin((y + 60) / 90))) < 28 and -250 < y < 130 for m in (-1, 1))
            if r < 478 or f_ or np.linalg.norm(p) > 1120:
                continue
            w.part = "front"; w.plate(p, W.unit(at(0.00035 * x, 0, 1)), Y, (2 * hw / k * 0.9, 20, 46), W.BLUE if i in (0, k - 1) or (r < 540) else CELLO)
        for m in (-1, 1):                                                  # and the sides
            for h in range(3):
                p = at(m * hw, y, 120 - 66 * h); w.part = "side"
                if 480 < np.linalg.norm(p) < 1120:
                    w.plate(p, at(m, 0, 0), Z, (47, 17, 58), W.BLUE if h == 2 else CELLO)
    for i in range(-3, 4):                                                 # four strings, a bridge, and a neck
        w.part = "bridge"; w.plate(hold(at(38 * i, -488 + 6 * abs(i), 330 - 5 * i * i), 474, 1130), Y, X, (100, 26, 33), W.BLUE if i % 2 else LEAF)
    for s in (-1.5, -0.5, 0.5, 1.5):
        Q = [at(s * 46, y, 398) for y in range(-900, 640, 32)]; w.part = "string"
        w.rod([hold(v, 446, 1130) for v in Q], 12, 12, 29, lambda i, *_: W.BLUE if i % 8 == 7 else LEAF)
    for i in range(12):
        for j in (-1, 0, 1):
            p = at(46 * j, 600 + 34 * i, 330 - 11 * i); w.part = "neck"
            if np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(at(0.2 * j, 0.3, 1)), Y, (41, 30, 30), W.BLUE if i % 4 == 0 else CELLO)
    for i in range(16):                                                    # the scroll
        t = 0.55 * i; r = 74 - 4.0 * i; w.part = "scroll"; p = at(0, 985 + r * math.sin(t), 160 + r * math.cos(t))
        for m in (-1, 1):
            w.plate(hold(p + X * 30 * m, 474, 1130), at(0, math.sin(t), math.cos(t)), X, (26, 24, 40), W.BLUE if i % 4 == 0 else CELLO)
    w.part = "bow"                                                         # and a bow across it
    w.rod([hold(v, 474, 1130) for v in W.resample(np.array([at(-860, -470, 520), at(840, -250, 520)]), 31)], 26, 22, 28, lambda i, *_: W.BLUE if i % 6 == 5 else BIRD)
    w.rod([hold(v, 474, 1130) for v in W.resample(np.array([at(-850, -540, 520), at(830, -318, 520)]), 31)], 14, 30, 28, LEAF)


def bird(w):
    """It has got its whole self into it."""
    P = curve([at(250, 545, 330), at(300, 640, 350), at(390, 740, 360), at(470, 790, 350)], 480, 1100, 25); n = len(P); W_ = [(0, 58), (0.35, 108), (0.7, 104), (1, 66)]
    b = B.Body(B.path(P), W_, W_, back=W.unit(at(-0.6, 0.8, 0))); skin(w, b, n, 30, 16, lambda s, f, i, q: ("body", W.BLUE if i % 4 == 3 else BIRD))
    c = at(520, 850, 350); f = W.unit(at(0.62, 0.76, 0.18)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (76, 76, 82), 84, (28, 21, 28), lambda i, d: W.BLUE if i % 9 == 0 else BIRD)
    for h, a in ((1, 0.34), (-1, -0.34)):                                  # wide open
        g = W.unit(f + u * a); w.part = "bill"
        w.rod([hold(c + g * (84 + 23 * i), 474, 1140) for i in range(5)], 40, 22, 23, lambda i, *_: W.BLUE if i == 4 else LEAF, taper=lambda t: 1.2 - 0.8 * t)
    for m in (-1, 1):
        w.part = "eye"; w.plate(hold(c + s * m * 74 + f * 20 + u * 14, 474, 1140), s * m, f, (24, 24, 24), LEAF)
        w.part = "wing"
        for j in range(5):
            q0 = b.at(0.72 - 0.08 * j, m * (0.9 + 0.25 * j), 22)
            w.rod([hold(q0 + W.unit(at(-0.5, -0.86, 0.10 * m)) * (6 + 27 * i), 474, 1130) for i in range(7)], 26, 15, 26, lambda i, *_: W.BLUE if i == 6 else CELLO, normal=W.unit(at(-0.3, 0.2, m)))
        w.part = "leg"
        w.rod([hold(at(330 - 40 * m, 610 - 24 * i, 330 + 22 * m), 474, 1130) for i in range(4)], 20, 20, 23, LEAF)
    for j in range(-2, 3):
        w.part = "tail"
        w.rod([hold(P[0] + W.unit(at(-0.5 + 0.10 * j, -0.80, 0.15)) * (8 + 28 * i) + Z * (30 + 5 * j), 474, 1130) for i in range(8)], 25, 15, 28, lambda i, *_: W.BLUE if i == 7 else BIRD)


def hedge(w):
    for r in (780, 880, 980):                            # the song goes out in rings from its mouth
        for q in range(26):
            t = -1.75 + 1.5 * q / 25; o = at(math.cos(t), math.sin(t), 0); p = at(590, 900, 330) + o * (r - 480); w.part = "song"
            if np.linalg.norm(p) < 1125 and q % 4 < 3:
                w.plate(p, Z, at(-math.sin(t), math.cos(t), 0), (22, 18, 26), LEAF if q % 4 else W.BLUE)
    for q in range(16):                                                    # hawthorn, round the edge of the garden
        t = 2.0 + 3.0 * q / 15; o = at(math.cos(t), math.sin(t), 0); s = at(-math.sin(t), math.cos(t), 0); L = 11
        P = [o * (1040 - 26 * i) + Z * (-420 + 18 * i) + s * 40 * math.sin(0.6 * i + q) for i in range(L)]; P = [v for v in P if 700 < np.linalg.norm(v) < 1120]
        if len(P) < 4:
            continue
        w.part = "twig"; w.rod(P, 24, 22, 29, lambda i, *_: W.BLUE if i % 4 == 3 else BIRD)
        for i in range(1, len(P)):
            for m in (-1, 1):
                p = P[i] + s * m * 46 + Z * 26 * math.sin(i * 2.1 + q); w.part = "leaf"
                if np.linalg.norm(p) < 1125:
                    w.plate(p, W.unit(Z + s * m * 0.4), W.unit(s * m - o * 0.5), (34, 15, 52), W.BLUE if (i + q) % 5 == 0 else LEAF)


def build(w):
    bird(w)
    cello(w)
    hedge(w)
    B.first(w, "eye", "bill", "leg", "head", "wing", "tail", "body", "string", "bridge", "scroll", "neck", "bow", "song", "front", "side", "leaf", "twig")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "bird": {"pos": at(760, 900, 860).tolist(), "target": at(420, 740, 340).tolist(), "fov": 80},
    "strings": {"pos": at(-460, -360, 1020).tolist(), "target": at(0, -160, 200).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Hare", "Space"))]
HIVES = []
