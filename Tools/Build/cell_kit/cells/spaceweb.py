"""A web made in space by somebody who couldn't tell which way was down, with the core in the hub.

The first one was a mess. This is the second one.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "spaceweb"
SEED = 1303
NAME = "It Took Her Three Days to Get It Right"
DESCRIPTION = "A girl at school wanted to know if a spider could do it without any down. So they sent two of them up. When she came out of her box she swam. She didn't know what she was. The first web went off at the corners and gave up, and the men on board didn't say anything. She slept on it. The next day she ate it, and she had another go, and it was a web, with thin bits where there oughtn't to be, but anybody could see what it was. She's in a museum in Washington now, in a jar, with a label."
PARTS = {"nucleus": "Spacewalk", "membrane": "Webweaver", "cytoplasm": ("Webbing", "even"), "sky": "Listeners"}
ORIGIN = {
    "maker": "a living spider in a frame a long way up",
    "today": "a creature that has to learn its own trade again",
    "needs": "a place where there isn't any down",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WEB, STATION, SPIDER = W.TEAMS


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


SPOKES = 22


def spoke(q):
    a = q / SPOKES * math.tau + 0.10 * math.sin(q * 2.3); return a, 985 + 40 * math.sin(q * 1.7)


def web(w):
    for q in range(SPOKES):                                                # spokes, not quite evenly
        a, R = spoke(q); o = at(math.cos(a), math.sin(a), 0); w.part = "spoke"
        for i in range(int((R - 440) / 34)):
            r = 456 + 34 * i
            w.plate(o * r + Z * (60 * math.sin(a * 2) * (r - 440) / 560), Z, o, (15, 17, 31), W.BLUE)
    for r_ in range(13):                                                   # and the round ones; some of them wander
        for q in range(SPOKES):
            a0, _ = spoke(q); a1, _ = spoke(q + 1); a1 += math.tau if q == SPOKES - 1 and a1 < a0 else 0
            if (q * 5 + r_ * 3) % 23 == 0 or (q in (4, 5) and r_ > 8):
                continue
            R0 = 490 + 40 * r_ + 13 * math.sin(q * 1.9 + r_ * 0.8); R1 = 490 + 40 * r_ + 13 * math.sin((q + 1) % SPOKES * 1.9 + r_ * 0.8); m = 2 + r_ // 3
            for i in range(m):
                t = (i + 0.5) / m; a = a0 + (a1 - a0) * t; R = (R0 + (R1 - R0) * t) * (1 - 0.018 * math.sin(math.pi * t)); L = R * (a1 - a0) / m; w.part = "round"; thick = 26 if (q // 4 + r_) % 5 == 0 else 14
                w.plate(at(math.cos(a), math.sin(a), 0) * R + Z * (60 * math.sin(a * 2) * (R - 440) / 560), Z, at(-math.sin(a), math.cos(a), 0), (thick, 22, L * 0.94 - 14), WEB)


def frame(w):
    """The box that it was done in, with rounded corners, and a camera looking."""
    N = 64
    for q in range(N):
        a = q / N * math.tau; o = at(math.cos(a), math.sin(a), 0)
        for z in (-1, 1):
            for h in range(2):
                w.part = "frame"
                w.plate(o * (1064 + 0 * h) + Z * (z * (110 + 46 * h)), o, at(-math.sin(a), math.cos(a), 0), (40, 36, 46), W.BLUE if q % 8 == 0 or h else STATION)
    for q in range(8):
        a = q / 8 * math.tau + 0.2; o = at(math.cos(a), math.sin(a), 0); w.part = "strut"
        for h in range(5):
            w.plate(o * 1064 + Z * (-88 + 44 * h), o, Z, (30, 30, 40), STATION)
    for m in (-1, 1):                                                      # two wings of glass, for the sun
        for i in range(9):
            for j in range(5):
                p = at(m * (240 + 78 * i), -360 + 92 * j, -900 + 34 * i)
                if 700 < np.linalg.norm(p) < 1130:
                    w.part = "panel"
                    w.plate(p, W.unit(at(m * 0.3, 0.2, 1)), X, (43, 18, 36), W.BLUE if (i + j) % 6 == 0 else STATION)


def spider(w):
    """Head down, or it might be up."""
    c = at(360, 610, 170); ax = W.unit(at(-0.62, -0.70, 0.05)); u = Z; s = np.cross(ax, u)
    A = c - ax * 160; P = W.resample(np.array([A - ax * 190, A, A + ax * 130]), 28); b = B.Body(B.path(P), [(0, 60), (0.35, 160), (0.65, 156), (1, 56)], [(0, 60), (0.35, 128), (0.65, 124), (1, 50)], back=u)
    skin(w, b, len(P), 36, 26, lambda s_, f_, i, q: ("belly", W.BLUE if abs(f_) < 0.38 and i % 3 == 0 or (abs(abs(f_) - 0.8) < 0.2 and i % 3 == 1) else SPIDER))
    w.part = "head"; h = c + ax * 60
    ball(w, h, (s, u, ax), (98, 78, 104), 120, (34, 26, 34), lambda q, d: SPIDER if q % 7 else W.BLUE)
    for q, (x, y) in enumerate(((-52, 44), (-20, 56), (20, 56), (52, 44), (-34, 20), (34, 20))):
        w.part = "eye"
        w.plate(hold(h + ax * 98 + s * x + u * y, 474, 1140), W.unit(ax + u * 0.5), s, (22, 26, 22), WEB)
    for m in (-1, 1):
        w.part = "fang"
        w.rod([hold(h + ax * (112 + 24 * i) + s * m * (24 - 2 * i) - u * 10 * i, 474, 1140) for i in range(3)], 26, 26, 24, lambda i, *_: W.BLUE if i == 2 else STATION)
        for k_, (f_, o_, bend) in enumerate(((0.95, 0.62, 330), (0.42, 1.0, 270), (-0.30, 1.0, 270), (-0.95, 0.72, 350))):
            g = W.unit(ax * f_ + s * m * o_); q0 = h - ax * (24 * k_) + s * m * 84
            K = [q0, q0 + g * bend * 0.45 + u * 130, q0 + g * bend * 0.95 + u * 80, q0 + g * bend * 1.35 - u * 90]; L = W.resample(np.array([hold(p, 480, 1050) for p in K]), 28); w.part = "leg"
            w.rod(list(L), 30, 34, 28, lambda i, *_: W.BLUE if i % 4 == 3 else SPIDER, taper=lambda t: 1.15 - 0.5 * t)
    T = W.resample(np.array([A - ax * 200, A - ax * 330 + s * 40]), 27); w.part = "thread"
    w.rod([hold(p, 474, 1130) for p in T], 14, 14, 27, WEB)


def first_try(w):
    """Yesterday's, going round on its own at the back."""
    for q in range(9):
        P = [at(-420 + 90 * q + 60 * math.sin(q * 2.2 + 0.7 * i), 500 - 38 * i + 70 * math.sin(1.3 * q + i * 0.5), -640 - 60 * math.cos(q + 0.6 * i)) for i in range(16)]
        P = [p for p in P if 640 < np.linalg.norm(p) < 1120]; w.part = "mess"
        for a, b_ in zip(P, P[1:]):
            if np.linalg.norm(b_ - a) < 120:
                w.plate((a + b_) / 2, Z, W.unit(b_ - a), (15, 15, np.linalg.norm(b_ - a) * 0.8), WEB)


def build(w):
    spider(w)
    web(w)
    frame(w)
    first_try(w)
    B.first(w, "eye", "fang", "head", "belly", "leg", "thread", "round", "spoke", "frame", "strut", "mess", "panel")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(60, 420, 960).tolist(), "target": at(330, 560, 120).tolist(), "fov": 80},
    "side": {"pos": at(960, 240, 620).tolist(), "target": at(0, 0, 0).tolist(), "fov": 104},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sundew", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BeardLichen", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Wisp", "Charge"), ("Lacewing", "Space"))]
HIVES = []
