"""A young froghopper at home on a stalk, in a great heap of bubbles of its own making, with the core in the middle where it is dry.

It is upside down, and it is drinking. That is all that is going on.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "froghopper"
SEED = 1093
NAME = "Somebody Has Left the Bath Running"
DESCRIPTION = "Every summer morning there is froth on the grass, and nobody saw who did it. It was somebody the size of a grain of rice, sitting head down in the middle and blowing bubbles so as not to dry out. Birds do not like it and the sun cannot get in. The core is the big bubble. Go in between the small ones and look for two eyes."
PARTS = {"nucleus": "Onewilldoit", "membrane": "Allotments", "cytoplasm": ("Lawn", "clumps"), "sky": "Reedtip"}
ORIGIN = {
    "maker": "a living froghopper, its froth and the grass it lives on",
    "today": "a creature lives in what the cell gives it",
    "needs": "a creature that builds a wet house round itself, one bubble at a time, that others cannot see into",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FROTH, HOPPER, GRASS = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def bubbles():
    """Big ones against the core and small ones further out, none inside another."""
    rng = np.random.default_rng(1093)
    out = []
    for r, lo, hi, tries, most in ((170, 590, 700, 500, 14), (120, 560, 860, 900, 34), (84, 540, 930, 900, 50), (56, 500, 980, 900, 26)):
        have = len(out)
        for _ in range(tries):
            if len(out) - have >= most:
                break
            d = W.unit(rng.normal(size=3))
            d2 = d.copy()
            R = rng.uniform(lo, hi)
            if d @ Y > 0.55 and R > 760 or (d @ W.unit(at(0.1, 0.05, 1))) > 0.90:
                continue
            p = d2 * R
            if r + 430 > R or R + r > 1090:
                continue
            if all(np.linalg.norm(p - q) > (r + s) * 0.97 for q, s in out) and np.linalg.norm(p - EYES) > r + 210 and stalk(p) > r + 74:
                out.append((p, r))
    return out


EYES = at(-250, 520, 520)


def stem(t):
    return at(-640 + 210 * math.sin(2.4 * t + 0.2), -1040 + 2080 * t, 150 + 160 * math.sin(3.0 * t))


STEM = np.array([hold(stem(t), 560, 1120) for t in np.linspace(0, 1, 60)])


def stalk(p):
    return float(np.min(np.linalg.norm(STEM - p, axis=1)))


def froth(w):
    for k, (p, r) in enumerate(bubbles()):
        d = W.unit(p)
        u = W.unit(np.cross(d, Y + X * 0.2)); v = np.cross(d, u)
        w.part = "bubble"
        wd = 16 + 0.13 * r
        seg = int(max(13, r * 0.17))
        for ax in (d, W.unit(u + d * 0.3), W.unit(v - d * 0.3)):
            w.ring(p, ax, r * 0.93, wd, 4 + 0.012 * r, seg, W.BLUE if 90 < r < 150 else FROTH)
        if r > 60:                                                         # the light on it
            for q in range(4):
                e = W.unit(d * 0.5 + Y * 0.6 + u * (0.35 * q - 0.5))
                w.part = "shine"
                w.plate(p + e * r * 0.90, e, W.unit(np.cross(e, d)), (r * 0.24, 12, r * 0.28), W.BLUE)


def grass(w):
    b = B.Body(B.path(STEM), 58, 58, back=X)
    skin(w, b, 50, 38, 16, lambda s, f, i, q: ("stalk", W.BLUE if (i + q) % 9 == 0 else GRASS))

    def blade(root, P, wide):  # one long leaf
        R = W.resample(np.array([hold(p, 600, 1130) for p in B.bezier([root] + P, 50)]), 44)
        for i in range(1, len(R) - 1):
            z = W.unit(R[i + 1] - R[i - 1])
            t = i / len(R)
            n = W.unit(R[i] - z * (R[i] @ z))
            s = np.cross(z, n)
            for m in (-1, 1):
                ww = wide * math.sin(math.pi * (0.10 + 0.89 * t)) ** 0.7
                w.part = "blade"
                w.plate(R[i] + s * m * ww * 0.52, W.unit(n + s * m * 0.4), z, (ww * 0.92, 14, 42), W.BLUE if i % 7 == 0 else GRASS)
    blade(STEM[8], [at(-200, -900, 560), at(420, -760, 700), at(900, -300, 480)], 76)
    blade(STEM[40], [at(-900, 560, -300), at(-560, 700, -800), at(240, 560, -930)], 76)
    blade(STEM[50], [at(-100, 1040, 200), at(500, 960, 260), at(960, 480, 160)], 70)
    blade(at(420, -1000, -240), [at(640, -640, -420), at(880, 0, -420), at(760, 640, -480)], 80)


def hopper(w):
    """There it is."""
    F = W.unit(at(0.25, -0.70, 0.66))                                      # head down
    U = W.unit(at(0.55, 0.45, 0.70) - F * (at(0.55, 0.45, 0.70) @ F))
    S_ = np.cross(U, F)
    c = EYES
    w.part = "hopper"
    for i, (L, a) in enumerate(((-190, 40), (-150, 74), (-104, 96), (-56, 108), (-6, 112), (44, 106))):
        m = max(6, int(math.tau * a / 36))
        for j in range(m):
            f = (j + 0.5 * (i % 2)) / m * math.tau
            o = S_ * math.cos(f) + U * math.sin(f) * 0.82
            w.plate(c + F * L + o * a, W.unit(o), F, (math.tau * a / m * 0.88, 60, 43), W.BLUE if i == 5 or j == 0 else HOPPER)
    w.part = "face"
    ball(w, c + F * 96, (S_, U, F), (104, 80, 66), 62, (32, 18, 32), HOPPER, keep=lambda d: d[2] > -0.2)
    for m in (-1, 1):
        e = c + F * 100 + S_ * m * 104 + U * 40
        w.part = "eye"
        ball(w, e, (X, Y, Z), (56, 56, 56), 40, (28, 18, 28), lambda q, d: W.BLUE if (d @ W.unit(at(0.1, -0.2, 1))) > 0.70 else GRASS)
        for j in range(3):
            r = c + F * (56 - 56 * j) + S_ * m * 96
            P = [r, r + S_ * m * 100 + U * 60, r + S_ * m * 140 - U * 70 + F * (30 - 40 * j)]
            w.part = "leg"
            w.rod(W.resample(np.array([hold(p, 480, 1130) for p in B.bezier(P, 20)]), 34), 30, 26, 32, HOPPER, normal=F, taper=lambda t: 1.2 - 0.6 * t)
        w.part = "feeler"
        w.rod([c + F * 150 + S_ * m * (40 + 0.5 * q) + F * q * 0.6 + U * (40 + 0.3 * q) for q in (0, 36, 72)], 14, 14, 34, GRASS, normal=U)


def drip(w):
    """There is always one."""
    c = at(170, -960, 260)
    for k, (h, r) in enumerate(((-58, 34), (-22, 58), (16, 60), (52, 42), (86, 20))):
        w.part = "drip"
        w.ring(c + Y * h, Y, r, 34, 18, 26, W.BLUE if k == 2 else FROTH)


def clover(w):
    """What the grass is growing with."""
    for c in (at(640, -580, 470), at(-840, -360, -420), at(560, 760, -330)):
        w.part = "clover"
        for i, d in enumerate(W.fibonacci(90)):
            if d @ Y < -0.55:
                continue
            e = W.unit(d + Y * 0.5)
            w.plate(hold(c + d * 84, 480, 1130), W.unit(np.cross(e, np.cross(Y, e) + X * 0.01)), e, (26, 26, 76), W.BLUE if i % 9 == 0 else HOPPER)
        R = W.resample(np.array([hold(p, 480, 1130) for p in (c - Y * 80, c - Y * 200 + W.unit(c) * 40, W.unit(c - Y * 420) * 1110)]), 42)
        w.part = "clover stalk"
        w.rod(R, 32, 32, 40, GRASS, normal=X)


def build(w):
    hopper(w)
    clover(w)
    grass(w)
    drip(w)
    froth(w)
    B.first(w, "eye", "face", "hopper", "leg", "feeler", "drip", "stalk", "clover", "clover stalk", "bubble", "shine", "blade")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "hopper": {"pos": at(-240, 300, 1080).tolist(), "target": at(-240, 460, 400).tolist(), "fov": 95},
    "side": {"pos": at(1010, 120, 560).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
    "under": {"pos": at(-300, -900, 640).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "MorningGlory", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "OakSprig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Grasshopper", "Time"), ("Beetle", "Mass"), ("Hornet", "Charge"), ("Butterfly", "Space"))]
HIVES = []
