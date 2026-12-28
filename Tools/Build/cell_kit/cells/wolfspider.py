"""A wolf spider with all her children on her back, and the core underneath them for the rest of her.

If one falls off she waits.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "wolfspider"
SEED = 1320
NAME = "Has Everybody Got Somebody to Hold"
DESCRIPTION = "She carried them about in a silk bag for three weeks, and bit it open when they knocked. Then they all climbed up her legs and on to her back, about a hundred of them, two and three deep, and that is where they live now. They hold on to her and they hold on to each other. She still has to go to work. If you brush them off by accident she stops, and puts her legs out flat, and doesn't move until they have all come back up. They don't eat. After a week they get down, one at a time, and go."
SUBJECT = "A mother wolf spider, Lycosidae, carrying her spiderlings on her abdomen."
PARTS = {"nucleus": "Allthebettertohear", "membrane": "Witchhouse", "cytoplasm": ("Webbing", "even"), "sky": "Notbythehair"}
ORIGIN = {
    "maker": "living wolf spiders with somebody to carry",
    "today": "a creature that carries a hundred small ones, which get off one at a time",
    "needs": "young that ride until they are ready",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
EYE, BABY, SPIDER = W.TEAMS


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


def leg(w, K, r0, C, part, step=29):
    P = curve([at(*p) for p in K], 500, 1130, step); n = len(P); b = B.Body(B.path(P), [(0, r0), (0.45, r0 * 0.86), (1, r0 * 0.36)], [(0, r0), (0.45, r0 * 0.86), (1, r0 * 0.36)], back=Z)
    skin(w, b, n, 29, 9, lambda s, f, i, q: (part, W.BLUE if i % 7 in (5, 6) else C))
    for i in range(2, n - 2, 2):                                           # bristles
        g = W.unit(P[i + 1] - P[i - 1]); o = W.unit(np.cross(g, Z)); w.part = "hair"
        for m in (-1, 1):
            rr = r0 * (1 - 0.6 * i / n)
            w.rod([hold(P[i] + W.unit(o * m + g * 0.6) * (rr + 14 + 24 * h), 474, 1150) for h in range(2)], 13, 13, 24, W.BLUE)


def mother(w):
    c = at(0, -640, 70); w.part = "front"                                 # the front half of her, looking down the hill
    for d in W.fibonacci(330):
        p = c + X * d[0] * 210 + Y * d[1] * 205 + Z * d[2] * 150; n = W.unit(X * d[0] / 210 + Y * d[1] / 205 + Z * d[2] / 150)
        stripe = abs(d[0]) < 0.17 or 0.55 < abs(d[0]) < 0.72; w.part = "front"
        w.plate(hold(p, 474, 1130), n, W.unit(np.cross(n, X)), (36, 22, 36), W.BLUE if stripe and d[2] > -0.2 else SPIDER)
    for x, y, z, r in ((66, -150, 104, 44), (150, -96, 92, 36), (30, -186, 52, 20), (84, -182, 40, 20)):     # eight eyes, and two of them for looking at you
        for m in (-1, 1):
            n = W.unit(at(m * x * 0.004, y * 0.003, 0.8)); p = c + at(m * x, y, z + 18); a = W.unit(np.cross(Y, n)); b = np.cross(n, a); w.part = "eye"
            w.plate(hold(p + n * 14, 474, 1140), n, a, (r * 0.62, 24, r * 0.62), W.BLUE)
            k = max(6, int(math.tau * r / 25))
            for q in range(k):
                t = q / k * math.tau
                w.plate(hold(p + n * 6 + (a * math.cos(t) + b * math.sin(t)) * r, 474, 1140), n, -a * math.sin(t) + b * math.cos(t), (r * 0.5, 23, math.tau * r / k * 0.88), EYE)
    for m in (-1, 1):
        for i in range(4):
            w.part = "fang"
            w.plate(hold(c + at(m * (48 - 5 * i), -222 - 27 * i, 44 + 6 * i), 474, 1140), Z, Y, (54 - 9 * i, 50 - 8 * i, 25), W.BLUE if i == 3 else SPIDER)
        w.part = "palp"
        w.rod([hold(c + at(m * (120 + 12 * i - 3.4 * i * i), -180 - 27 * i, 60), 474, 1140) for i in range(8)], 34, 34, 28, lambda i, *_: W.BLUE if i in (3, 7) else SPIDER)
        for K, r0 in ((((m * 170, -700, 60), (m * 420, -830, 250), (m * 620, -780, 230), (m * 760, -760, 20)), 46), (((m * 200, -640, 60), (m * 520, -560, 300), (m * 800, -500, 250), (m * 1000, -440, 0)), 48),
                      (((m * 200, -580, 40), (m * 580, -260, 280), (m * 860, -40, 250), (m * 1060, 120, 0)), 48), (((m * 150, -520, 20), (m * 560, 120, 260), (m * 720, 480, 230), (m * 700, 830, 0)), 52)):
            leg(w, K, r0, SPIDER, "leg")


def baby(w, p, f, k, q):
    o = W.unit(p); f = W.unit(f - o * (f @ o)); s = np.cross(o, f); C = BABY; w.part = "baby"
    for (x, y, h, wd, ln) in ((0, -26, 16, 44, 40), (0, -22, 34, 28, 26), (0, 20, 12, 34, 32)):
        w.plate(hold(p + (f * y + o * h) * k, 440, 1130), o, f, (wd * k, 22, ln * k), W.BLUE if h == 34 else C)
    w.plate(hold(p + (f * 40 + o * 20) * k, 440, 1130), W.unit(f + o * 0.6), s, (18, 18, 28 * k), EYE)
    for m in (-1, 1):
        for a in (-0.9, 0.0, 0.9):
            e = W.unit(s * m * math.cos(a) + f * math.sin(a)); w.part = "baby leg"
            w.plate(hold(p + (e * 46 + o * 12 + f * 6) * k, 440, 1130), W.unit(o + e * 0.4), e, (12, 14, 40 * k), C)


def children(w):
    n = 150
    for q, d in enumerate(W.fibonacci(n)):                                 # all over her, holding on
        p = at(*d) ; e = np.array(d)
        if e[1] < -0.72 or (e[2] > 0.80):
            continue
        lift = 454 + (52 if q % 5 == 0 else 0)
        baby(w, W.unit(p) * lift, at(math.sin(q * 2.4), math.cos(q * 2.4), math.sin(q * 1.3)), 0.92, q)
    for q in range(16):                                                    # some that fell off, coming back up
        m = 1 if q % 2 else -1; t = (q // 2) / 8
        p = at(m * (1000 - 420 * t), -430 + 200 * t - 60 * math.sin(q), 330 - 20 * math.cos(q * 2)); w.part = "baby"
        if np.linalg.norm(p) < 1090:
            baby(w, p, at(-m, 0.4, 0), 1.0, q)


def ground(w):
    for i in range(-13, 14):                                               # leaves, on the way down
        for j in range(-13, 14):
            x, y = 82 * i, 82 * j; r = math.hypot(x, y); z = -math.sqrt(max(0, 1010 ** 2 - r * r)) if r < 1010 else 0
            if r > 980 or (i * 7 + j * 5) % 3:
                continue
            a = (i * 3 + j * 11) * 0.7; g = at(math.cos(a), math.sin(a), 0); p = at(x, y, z)
            for h in range(-1, 2):
                w.part = "litter"
                w.plate(p + g * 40 * h, W.unit(at(0.3 * math.sin(3 * a), 0.3 * math.cos(2 * a), 1)), g, (58 - 24 * abs(h), 17, 37), W.BLUE if h == 0 and i % 2 else EYE)


def build(w):
    mother(w)
    children(w)
    ground(w)
    B.first(w, "eye", "fang", "palp", "front", "leg", "baby", "baby leg", "hair", "litter")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(0, -880, 700).tolist(), "target": at(0, -700, 60).tolist(), "fov": 84},
    "babies": {"pos": at(620, 420, 860).tolist(), "target": at(180, 140, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Earwig", "Charge"), ("Mouse", "Space"))]
HIVES = []
