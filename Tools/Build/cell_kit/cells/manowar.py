"""A Portuguese man o' war under sail, with the core inside the float.

It is built like a boat, and like a boat it leans. Half of them lean the other way.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "manowar"
SEED = 1188
NAME = "Some of Them Go Left"
DESCRIPTION = "It is not one animal, it is a committee. One is the float, and some do the stinging, and some do the eating, and they have never had a meeting. It cannot swim. It puts up its sail and goes where the wind takes it, a little to one side, and some are made to go a little to the left, and some to the right, so that whatever happens they will not all end up on the same beach. Come up through the strings, in at the side of the float, past the core, and out along the sail."
PARTS = {"nucleus": "Jellies", "membrane": "Krakenattack", "cytoplasm": ("Regattaday", "streams"), "sky": "Leaningonit"}
ORIGIN = {
    "maker": "a living Portuguese man o' war on the open sea",
    "today": "a creature is one creature",
    "needs": "a creature that is a crew, with a sail",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FLOAT, STRING, SAIL = W.TEAMS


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


F = W.unit(at(0.95, 0.20, 0.24)); V = W.unit(at(-0.16, 0.95, 0.20) - F * (at(-0.16, 0.95, 0.20) @ F)); S_ = np.cross(V, F)
LONG = 1010


def girth(s):
    """s runs from the blunt end to the pointed one."""
    return 525 * math.sin(math.pi * min(1, 0.10 + 0.86 * s ** 0.88)) ** 0.62


def spine(s):
    x = (s - 0.47) * 2 * LONG
    return F * x + V * (62 + 60 * ((s - 0.45) * 2) ** 2)


def bladder(w):
    N = 27
    for i in range(N):
        s = (i + 0.5) / N
        r = girth(s); c = spine(s)
        big = i % 3 == 0
        m = max(8, int(math.tau * r / 62))
        for q in range(m):
            a = q / m * math.tau
            o = V * math.cos(a) + S_ * math.sin(a)
            front = o @ Z
            if not big and (front > 0.25 and abs(s - 0.47) < 0.34) and q % 4:
                continue                                                   # clear as glass on the side you look in at
            p = c + o * r
            if 474 < np.linalg.norm(p) < 1128:
                w.part = "float"
                w.plate(p, o, F, (56, 9 if not big else 18, 30 if big else 58), W.BLUE if big else FLOAT)


def sail(w):
    """Blown up stiff, and pleated."""
    N = 25
    for i in range(N):
        s = 0.12 + 0.74 * i / (N - 1)
        r = girth(s); c = spine(s)
        L = 330 * math.sin(math.pi * (i + 1.2) / (N + 1.4)) ** 0.7
        n = max(1, int(L / 40))
        for k in range(n):
            t = (k + 0.5) / n
            p = c + V * (r + 16 + L * t) + S_ * (26 * (-1) ** i * (1 - 0.3 * t) - 90 * t * t)
            if np.linalg.norm(p) > 1128:
                continue
            w.part = "sail"
            w.plate(p, W.unit(S_ + F * 0.75 * (-1) ** i), V, (50, 52, L / n * 0.92), W.BLUE if k == n - 1 else SAIL)


def strings(w):
    for q in range(26):
        s = 0.16 + 0.60 * ((q * 0.7549) % 1)
        az = q * W.GOLDEN
        side = math.sin(az)
        a0 = math.pi + side * 0.55
        o = V * math.cos(a0) + S_ * math.sin(a0)
        c = spine(s) + o * (girth(s) + 24)
        reach = 0.45 + 0.45 * ((q * 0.5698) % 1)
        e = at(math.cos(az) * reach, 0, math.sin(az) * reach) * 1085
        e = e - Y * math.sqrt(1085 ** 2 - e @ e)
        d = W.unit(at(e @ X, 0, e @ Z)); t_ = np.cross(Y, d)
        T = [c, c - Y * 120 + t_ * 40]
        for k in range(1, 6):
            t = k / 6
            T.append(c + (e - c) * t - Y * 90 * math.sin(math.pi * t) + t_ * 62 * (-1) ** (k + q))
        T = curve(T + [e], 500, 1090, 32)
        w.part = "string"
        w.rod(list(T), 38, 32, 30, lambda j, *_: SAIL if j % 6 == 3 else W.BLUE if j % 6 == 0 else STRING, taper=lambda t: 1.15 - 0.4 * t)
        if q % 2:                                                          # and a mouth beside it, short and fat
            M = curve([c + t_ * 70, c + t_ * 90 - Y * 110, c + t_ * 60 + d * 60 - Y * 210], 500, 1090, 30)
            w.part = "mouth"
            w.rod(list(M), 74, 60, 29, lambda j, *_: W.BLUE if j % 3 == 2 else STRING, taper=lambda t: 1.2 - 0.5 * t)


def build(w):
    sail(w)
    bladder(w)
    strings(w)
    B.first(w, "sail", "string", "mouth", "float")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "sail": {"pos": at(-420, 860, 640).tolist(), "target": at(120, 420, 0).tolist(), "fov": 108},
    "strings": {"pos": at(300, -900, 640).tolist(), "target": at(0, -200, 0).tolist(), "fov": 112},
    "bow": {"pos": at(-1080, 260, 300).tolist(), "target": at(0, 60, 0).tolist(), "fov": 110},
}
FLORA = [
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.0},
    {"species": "Salvinia", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Turtle", "Mass"), ("Glaucus", "Charge"), ("Flyingfish", "Time"), ("BlanketOctopus", "Space"))]
HIVES = []
