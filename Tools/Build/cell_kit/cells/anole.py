"""An anole on a branch with its throat out like a flag, and the core is the throat.

It does press-ups first.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "anole"
SEED = 1331
NAME = "It Does the Press-Ups First"
DESCRIPTION = "It owns this branch, and that one, and about half of a fence. Every morning it goes round them. It climbs up to the end where it can be seen, and does some press-ups, about eight, quite fast, and then it lets down a great big coloured flag from under its chin and holds it out in the sun. Then it puts it away again and looks round. A bit further along somebody else does nine. That is the whole of the argument, and it's been going since the trees. Nobody gets hurt. You can join in. It'll answer a thumb."
SUBJECT = "An anole lizard on a branch doing press-ups and extending its dewlap to claim territory."
PARTS = {"nucleus": "Threeyearsrunning", "membrane": "Nearlyhadit", "cytoplasm": ("Longstare", "even"), "sky": "Bothways"}
ORIGIN = {
    "maker": "living anoles, one to a branch",
    "today": "a creature that says whose branch it is by holding up a colour",
    "needs": "a signal that only shows from the side",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BRANCH, FLAG, LIZARD = W.TEAMS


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


def lizard(w):
    P = curve([at(660, -760, 60), at(830, -560, 80), at(900, -300, 100), at(880, -20, 120), at(780, 240, 140), at(600, 440, 150), at(420, 560, 160)], 600, 1100, 29); n = len(P)       # its back, down the side
    W_ = [(0, 34), (0.16, 88), (0.45, 128), (0.72, 112), (0.88, 86), (1, 80)]
    b = B.Body(B.path(P), W_, W_, back=W.unit(at(1, 0.6, 0)))
    skin(w, b, n, 34, 8, lambda s, f, i, q: ("body", W.BLUE if i % 6 == 0 or abs(f) < 0.13 else LIZARD))
    T = curve([at(660, -760, 60), at(460, -880, 40), at(200, -930, 20), at(-80, -900, 20), at(-340, -790, 40), at(-500, -640, 60), at(-520, -520, 80)], 640, 1110, 28); k = len(T)         # and its tail, right round underneath
    skin(w, B.Body(B.path(T), [(0, 40), (0.6, 28), (1, 14)], [(0, 40), (0.6, 28), (1, 14)], back=Y), k, 27, 13, lambda s, f, i, q: ("tail", W.BLUE if i % 5 == 0 else LIZARD))
    c = at(180, 640, 170); f = W.unit(at(-0.985, 0.10, 0.12)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f)     # a long flat head, side on
    H = curve([at(420, 560, 160), at(290, 620, 168), at(120, 660, 172), at(-60, 680, 178), at(-220, 672, 182)], 560, 1080, 27); h = len(H)
    skin(w, B.Body(B.path(H), [(0, 82), (0.35, 108), (0.6, 84), (0.85, 58), (1, 34)], [(0, 88), (0.35, 118), (0.6, 88), (0.85, 56), (1, 30)], back=Y), h, 30, 14, lambda s_, g, i, q: ("head", W.BLUE if abs(abs(g) - 1.75) < 0.16 else LIZARD))
    for m in (-1, 1):
        nn = W.unit(at(0, 0.35, m)); p = at(120, 726, 172 + m * 92); a = X; bb = np.cross(nn, a); w.part = "eye"
        for r, C in ((0, W.BLUE), (30, FLAG), (52, LIZARD)):
            kk = max(1, int(math.tau * r / 27))
            for q in range(kk):
                t = q / kk * math.tau
                w.plate(hold(p + nn * (34 - 0.5 * r) + (a * math.cos(t) + bb * math.sin(t)) * r, 474, 1140), W.unit(nn + (a * math.cos(t) + bb * math.sin(t)) * 0.02 * r), a, (25, 23, 25), C)
        for s0, tgt, el in ((0.80, at(560, 260, 160 + 150 * m), at(800, 330, 160 + 190 * m)), (0.24, at(610, -560, 80 + 150 * m), at(800, -420, 80 + 210 * m))):
            q0 = b.at(s0, m * 1.5, 4); L = curve([q0, el, tgt], 520, 1110, 27); w.part = "leg"
            w.rod(L, 42, 38, 27, lambda i, *_: W.BLUE if i % 5 == 4 else LIZARD, taper=lambda t: 1.25 - 0.4 * t)
            for d in range(5):
                e = W.unit(at(-0.55 + 0.1 * d, -0.9 + 0.42 * d, 0.32 * m)); w.part = "toe"
                w.rod([hold(tgt + e * (22 + 21 * i), 474, 1120) for i in range(4)], 19, 17, 21, lambda i, *_: W.BLUE if i == 3 else LIZARD)


def flag(w):
    """The flag, which is the core, and a spine down the front of it."""
    for ring_ in range(7):
        r = 452 + 23 * ring_; a0, a1 = 0.30 + 0.05 * ring_, math.pi * 1.62 - 0.10 * ring_
        k = int((a1 - a0) * r / 44)
        for q in range(k):
            a = a0 + (q + 0.5) / k * (a1 - a0) + math.pi * 0.10; o = at(math.cos(a + 0.55), math.sin(a + 0.55), 0); g = at(-math.sin(a + 0.55), math.cos(a + 0.55), 0)
            for z in (-1, 1):
                w.part = "flag"
                w.plate(hold(o * r + Z * z * (74 - 10 * ring_), 446, 1130), W.unit(Z * z + o * 0.16 * ring_), g, (21, 21, 39), W.BLUE if ring_ == 6 or (q + ring_ * 2) % 7 == 0 else FLAG)
    for i in range(34):
        a = 1.95 + 0.095 * i; o = at(math.cos(a), math.sin(a), 0); w.part = "rim"
        w.plate(hold(o * 616, 474, 1130), o, at(-math.sin(a), math.cos(a), 0), (44, 24, 52), LIZARD)


def branch(w):
    P = curve([at(-900, -300, -40), at(-640, -760, 0), at(-200, -1010, 10), at(300, -1010, 10), at(660, -800, 80), at(740, -500, 80), at(700, -100, 110), at(600, 200, 140), at(480, 380, 150)], 560, 1090, 32); n = len(P)
    Q = curve([at(-920, 120, -120), at(-760, -480, -60), at(-380, -900, -60), at(120, -1040, -60)], 560, 1100, 32)
    skin(w, B.Body(B.path(Q), [(0, 26), (1, 62)], [(0, 26), (1, 62)], back=Y), len(Q), 34, 24, lambda s, f, i, q: ("bark", W.BLUE if (i * 3 + q * 2) % 9 == 0 else BRANCH))
    for k in range(26):                                                    # leaves on the end of it
        t = k / 26; o = Q[int(t * 0.8 * (len(Q) - 1))]; a = k * 2.4; g = W.unit(at(-0.5 + 0.7 * math.cos(a), 0.5 + 0.5 * math.sin(a), 0.7 * math.sin(a * 1.3))); s = W.unit(np.cross(g, Z + 0.3 * Y)); nn = np.cross(s, g)
        for i in range(7):
            hw = [0, 1, 1, 1, 1, 0, 0][i]
            for j in range(-hw, hw + 1):
                p = o + g * (48 + 31 * i) + s * 27 * j - nn * 5 * abs(j); w.part = "leaf"
                if 500 < np.linalg.norm(p) < 1130:
                    w.plate(p, nn, g, (25, 17, 29), W.BLUE if j == 0 else BRANCH)
    # and the other one, along the fence, doing nine
    o = at(-760, 700, -160); f = W.unit(at(0.8, 0.35, 0.3)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f)
    R = [o + f * 27 * i + u * (8 * math.sin(i * 0.3)) for i in range(-9, 8)]; w.part = "other"
    w.rod([hold(v, 474, 1130) for v in R], 48, 44, 27, lambda i, *_: W.BLUE if i % 5 == 0 else LIZARD, taper=lambda t: 0.35 + 1.1 * math.sin(math.pi * min(1, t * 0.62 + 0.14)))
    for i in range(5):
        for j in range(5 - i):
            w.part = "other flag"
            w.plate(hold(o + f * (132 - 24 * j) - u * (48 + 24 * i), 474, 1130), s, f, (22, 17, 22), FLAG)


def build(w):
    lizard(w)
    flag(w)
    branch(w)
    B.first(w, "eye", "head", "toe", "leg", "rim", "flag", "body", "tail", "other", "other flag", "bark", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, 860, 960).tolist(), "target": at(100, 640, 160).tolist(), "fov": 84},
    "line": {"pos": at(820, -520, 900).tolist(), "target": at(700, -200, 100).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Butterfly", "Time"), ("Ladybird", "Charge"), ("Beetle", "Space"))]
HIVES = []
