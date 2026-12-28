"""A turkey at full display, with the core for its chest.

He has been standing like this since five in the morning.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "turkey"
SEED = 1237
NAME = "He Has Been Practising"
DESCRIPTION = "First the tail goes up, and then the wings go down until the ends scrape, and then he holds his breath and everything else gets bigger. His head changes colour while you look at it. The thing over his nose fills up and hangs down past his bill like a sock, and he cannot see round it. He turns slowly on the spot so that everybody gets a side. There is nobody there. Come in low between his feet, up the front of him, round his face, over the top of the fan where the light comes through the feathers, and down his back."
PARTS = {"nucleus": "Peacock", "membrane": "Roots", "cytoplasm": ("Crackofdawn", "even"), "sky": "Peacocks"}
ORIGIN = {
    "maker": "a living turkey in a clearing in a wood",
    "today": "a creature is the size it is",
    "needs": "a creature that can be three times as big when it wants to",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FAN, PLUME, FLESH = W.TEAMS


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


def fan(w):
    """The tail, standing straight up behind him. Eighteen feathers, and each has the same three stripes."""
    n = 19
    for q in range(n):
        a = -1.72 + 3.44 * q / (n - 1); g = X * math.sin(a) + Y * math.cos(a); s = np.cross(Z, g); m = 17
        for j in range(m):
            r = 400 + 38 * j; wd = r * 0.155; p = at(0, -20, 330 - 26 * (q % 2)) + g * r - Z * 0.00030 * r * r
            if np.linalg.norm(p) > 1108:
                break
            if np.linalg.norm(p) < 500:
                continue
            last = np.linalg.norm(p + g * 50) > 1100; dom = FAN if last or j == m - 1 else W.BLUE if j in (m - 5, m - 4) or np.linalg.norm(p) > 985 else PLUME if j % 4 == 3 else FAN
            for h in (-1, 1):
                w.part = "fan"
                w.plate(p + s * h * wd * 0.25, W.unit(Z + s * h * 0.25), g, (wd * 0.46, 18, 35), dom)
    for ring, (r0, n) in enumerate(((455, 26), (560, 30))):                 # the short feathers in front of the long ones
        for q in range(n):
            a = -1.95 + 3.9 * (q + 0.5 * (ring % 2)) / (n - 1); g = X * math.sin(a) + Y * math.cos(a); s = np.cross(Z, g)
            for j in range(3):
                w.part = "covert"
                w.plate(hold(at(0, -20, 350 - 40 * ring) + g * (r0 - 80 + 34 * j), 470, 1110), W.unit(Z + g * 0.3), g, ((66, 74, 52)[j], 20, 32), W.BLUE if j == 2 else PLUME)


def body(w):
    """All puffed out round the core, and open in front to let it show."""
    for i in range(13):
        t = -1.25 + 2.35 * i / 12; R = 505 + 26 * (i % 2); n = int(math.tau * R * math.cos(t) / 62) + 3
        for q in range(n):
            a = (q + 0.5 * (i % 2)) / n * math.tau; d = at(math.sin(a) * math.cos(t), math.sin(t), math.cos(a) * math.cos(t))
            if d @ Z > 0.52 or d @ Z < -0.2 and d @ Y > 0.3:
                continue
            w.part = "plume"
            w.plate(d * R, W.unit(d + Y * 0.35), W.unit(-Y - d * (-Y @ d)), (56, 18, 66), W.BLUE if (i + q) % 5 == 0 else PLUME)
    for m in (-1, 1):                                                      # wings let down until the ends drag
        for q in range(9):
            a = at(m * (520 + 14 * q), 170 - 20 * q, 250 - 66 * q); b = at(m * (660 + 22 * q), -640 + 20 * q, 330 - 88 * q); w.part = "wing"
            w.rod(curve([a, (a + b) / 2 + X * m * 60, b], 500, 1112, 38), 56, 16, 35, lambda j, *_: W.BLUE if j % 3 == 1 else FAN, normal=X * m + Z * 0.4)
        T = curve([at(m * 170, -520, 60), at(m * 210, -760, 100), at(m * 200, -940, 130)], 520, 1120, 28); w.part = "leg"
        w.rod(T, 48, 44, 26, FLESH)
        for k in (-1, 0, 1, 3):
            g = W.unit(at(0.6 * k, -0.12, 1) if k < 3 else at(0, -0.1, -1)); w.part = "foot"
            w.rod([hold(at(m * 200, -950, 130) + g * (24 + 30 * j), 520, 1130) for j in range(5 if k < 3 else 3)], 34, 28, 28, lambda j, *_: W.BLUE if j == 4 else FLESH)
    for j in range(9):                                                     # the beard he is proud of
        w.part = "beard"
        w.rod([hold(at((j - 4) * 20, -420 - 30 * i, 470 + 12 * i - 4 * abs(j - 4)), 480, 1120) for i in range(7)], 15, 15, 27, W.BLUE)


def face(w):
    """Bare, bumpy, and three colours at once."""
    P = curve([at(0, 330, 330), at(0, 500, 400), at(0, 640, 400), at(0, 730, 440)], 480, 1100, 26)
    skin(w, B.Body(B.path(P), [(0, 130), (0.4, 88), (1, 72)], [(0, 120), (0.4, 84), (1, 72)], back=-Z), len(P), 30, 30, lambda s, f, i, q: ("neck", W.BLUE if (i + q) % 6 == 0 else FLESH))
    c = at(0, 800, 470); f = W.unit(at(0.72, -0.12, 0.70)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (88, 92, 112), 120, (30, 26, 30), FLESH)
    for m in (-1, 1):
        n_ = W.unit(s * m + f * 0.25 + u * 0.15); w.part = "eye"
        w.plate(c + n_ * 112, n_, u, (40, 28, 40), W.BLUE)
        for q in range(10):
            t = q / 10 * math.tau; g = W.unit(np.cross(n_, u)) * math.cos(t) + u * math.sin(t)
            w.plate(c + n_ * 104 + g * 42, n_, g, (27, 30, 24), FAN)
    for j in range(4):
        w.part = "bill"
        w.plate(hold(c + f * (124 + 26 * j) - u * (8 + 5 * j * j), 470, 1130), u, f, (62 - 13 * j, 48 - 9 * j, 28), W.BLUE if j == 3 else FAN)
    w.part = "snood"                                                       # hanging over the bill, and in his way
    w.rod(curve([c + f * 104 + u * 64, c + f * 176 + u * 60 + s * 20, c + f * 200 - u * 40 + s * 46, c + f * 186 - u * 210 + s * 50], 480, 1130, 25), 44, 42, 24, lambda j, *_: W.BLUE if j % 4 == 3 else FLESH, taper=lambda t: 0.8 + 0.4 * t)
    for q in range(15):                                                    # wattles
        a = q * 2.4; p = at(46 * math.cos(a), 610 - 20 * q, 500 + 7 * q + 24 * math.sin(a))
        for j in range(5):
            e = W.unit(at(math.sin(2.4 * j + q), math.cos(1.9 * j), 0.6 + math.sin(3.1 * j))); w.part = "wattle"
            w.plate(hold(p + e * 34, 480, 1130), e, W.unit(np.cross(e, X + 0.2 * Y)), (36, 30, 36), FLESH if j else W.BLUE)


def ground(w):
    for q, d in enumerate(W.fibonacci(2700)):
        if d @ Y > -0.80 + 0.06 * math.sin(5 * math.atan2(d @ X, d @ Z)):
            continue
        k = math.sin(11 * (d @ X)) + math.cos(9 * (d @ Z)); w.part = "ground"
        w.plate(d * (1126 + 8 * k), -d, W.unit(np.cross(d, X)), (56, 18, 56), W.BLUE if k > 1.3 else FLESH if q % 3 else FAN)


def build(w):
    face(w)
    fan(w)
    body(w)
    ground(w)
    B.first(w, "eye", "bill", "snood", "head", "wattle", "neck", "beard", "foot", "leg", "wing", "covert", "fan", "plume", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(330, 820, 1040).tolist(), "target": at(20, 700, 420).tolist(), "fov": 84},
    "side": {"pos": at(920, -80, 640).tolist(), "target": at(120, 120, 60).tolist(), "fov": 112},
    "fan": {"pos": at(-420, 960, 480).tolist(), "target": at(0, 500, -60).tolist(), "fov": 108},
}
FLORA = [
    {"species": "CottonGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Peafowl", "Mass"), ("Grasshopper", "Charge"), ("Beetle", "Time"), ("Fox", "Space"))]
HIVES = []
