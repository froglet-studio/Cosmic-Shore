"""A thorny devil on the red sand with its real head tucked down, and the false one up where you will go for it.

It drinks through its feet: water runs up between the thorns to the corners of its mouth.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import Bigger, ball, skin
import room
import world as W

KEY = "thornydevil"
SEED = 797
NAME = "That Is Not Its Head"
DESCRIPTION = "A thorny devil has seen you. It has put its head down between its feet, and held up the other one, which is a lump on the back of its neck with nothing in it. Fly down its back between the thorns, round the false head, and under it to find the real one, looking at you. It has climbed the core to get wet."
PARTS = {"nucleus": "Snakecharmer", "membrane": "Dinoswamp", "cytoplasm": ("Saltroad", "even"), "sky": "Sundown"}
ORIGIN = {
    "maker": "a living thorny devil and one cold night, with dew",
    "today": "a creature's crystal sits where a pilot expects it to be",
    "needs": "a decoy: a creature that shows a second crystal with nothing in it, and pays for being believed with one good look at where you came from",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SAND, PATCH, HIDE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def thorn(w, p, d, L, r, dom, name="thorn"):
    """A cone, three stories high."""
    a, b = W.tangent_pair(d)
    for i in range(3):
        t = (i + 0.5) / 3
        rr = r * (1.0 - 0.86 * t)
        w.part = name
        if np.linalg.norm(p + d * L * (t + 0.17)) > 1128 or np.linalg.norm(p) < 474:
            continue
        if i == 2:
            w.plate(p + d * L * t, a, d, (r * 0.44, r * 0.44, L / 3 * 0.9), dom)
            continue
        for j in range(3):
            f = math.tau * (j + 0.5 * i) / 3
            o = a * math.cos(f) + b * math.sin(f)
            w.plate(p + d * L * t + o * rr * 0.55, W.unit(o + d * 0.4), d, (rr * 1.35, rr * 0.42, L / 3 * 0.88), dom)


def lizard(w):
    P = (at(-900, 60, 150), at(-790, 330, 80), at(-470, 600, 0), at(0, 700, 0), at(440, 570, 0), at(730, 220, 0), at(840, -200, 20), at(900, -480, 90), at(960, -500, 230))
    b = B.Body(B.path([hold(p, 540, 1080) for p in P], 80), [(0, 112), (0.08, 120), (0.20, 236), (0.36, 270), (0.50, 170), (0.62, 104), (1, 34)], [(0, 92), (0.08, 98), (0.20, 134), (0.36, 146), (0.50, 118), (0.62, 88), (1, 30)], back=Y)
    def look(s, f, i, q):
        if abs(f) > 2.0:
            return ("belly", W.BLUE)
        return ("line", W.BLUE) if i % 7 == 3 or abs(f) < 0.13 else ("hide", HIDE)
    skin(w, b, 50, 46, 20, look)
    for i in range(23):                                                    # thorns, big ones along the sides
        s = 0.135 + 0.037 * i
        for k, f in enumerate((-1.45, -0.86, -0.30, 0.30, 0.86, 1.45)):
            if (i + k) % 2:
                continue
            p, d = b.at(s, f, 4), b.out(s, f)
            big = (1.25 if abs(f) > 1.2 else 1.0) * (1.0 - 0.55 * s) * (0.85 + 0.25 * math.sin(i * 1.7 + k))
            thorn(w, p, d, 176 * big, 54 * big, PATCH)
    # the lump on its neck
    n = b.path(0.115)
    o = b.out(0.115, 0.0)
    c = hold(n + o * 208, 480, 1000)
    g = W.unit(b.path(0.10) - b.path(0.13))
    w.part = "stalk"
    w.rod([n + o * t for t in (110, 140)], 90, 80, 30, HIDE, normal=g)
    w.part = "false"
    ball(w, c, (np.cross(o, g), o, g), (112, 100, 116), 100, (36, 18, 36), PATCH)
    for m in (-1, 1):
        thorn(w, c + np.cross(o, g) * m * 84 + o * 66, W.unit(np.cross(o, g) * m * 0.8 + o * 0.7), 170, 50, PATCH, "false")
    return b


def head(w, b):
    """The real one, down between its feet, looking up."""
    h = hold(b.path(0.0), 480, 1000)
    w = Bigger(w, h, 1.28)
    g = W.unit(-X * 0.22 - Y * 0.62 + Z * 0.74)
    up = W.unit(Y - g * (Y @ g))
    s_ = np.cross(up, g)
    c = h + g * 90
    w.part = "head"
    ball(w, c, (s_, up, g), (118, 88, 128), 130, (36, 18, 36), lambda q, d: W.BLUE if d[1] < -0.45 else HIDE, lambda d: d[2] > -0.6)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, c + s_ * m * 92 + up * 44 + g * 50, (s_, up, g), (34, 38, 36), 22, (24, 12, 24), SAND)
        thorn(w, c + s_ * m * 74 + up * 86 + g * 10, W.unit(up * 0.9 + s_ * m * 0.55), 170, 46, PATCH, "brow")
        thorn(w, c + s_ * m * 118 - g * 20, W.unit(s_ * m + up * 0.2 - g * 0.3), 110, 36, PATCH, "brow")
        w.part = "lip"
        w.rod(W.resample(np.array([hold(c + (g * math.cos(t) * 142 + s_ * m * math.sin(t) * 132) - up * 26, 480, 1130) for t in np.linspace(0.08, 1.35, 12)]), 34), 20, 18, 34, W.BLUE, normal=up)


def legs(w, b):
    for s, reach in ((0.17, -150), (0.42, 120)):
        for m in (-1, 1):
            p = b.at(s, m * 1.75, -20)
            lift = 170 if (s < 0.2) == (m > 0) else 0                      # it rocks before it steps
            k = hold(p + Z * m * 150 - Y * 70 + X * reach * 0.4, 500, 1090)
            f = hold(p + Z * m * 130 - Y * (400 - lift) + X * reach, 500, 1080)
            leg = tube(w, (p, k, k + (f - k) * 0.5 + Z * m * 30, f), [(0, 74), (0.5, 52), (1, 32)], [(0, 74), (0.5, 52), (1, 32)], 10, 36, lambda u, h, i, q: ("leg", W.BLUE if i == 5 else HIDE))
            for i in range(4):
                u = 0.22 + 0.2 * i
                thorn(w, leg.at(u, 0.5 * (-1) ** i, 2), leg.out(u, 0.5 * (-1) ** i), 74, 25, PATCH)
            for j in range(4):
                d = W.unit(Z * m * 0.6 - X * 0.8 + X * 0.5 * j - Y * 0.15)
                w.part = "toe"
                w.rod([hold(f + d * t, 480, 1120) for t in (36, 66, 96)], 19, 17, 28, SAND, normal=Y)


def sand(w):
    """Ripples, wet where it is standing."""
    for i in range(-10, 11):
        for j in range(-9, 10):
            x, z = 100 * i + 50 * (j % 2), 100 * j
            r2 = x * x + z * z
            if r2 > 640 ** 2:
                continue
            y = -math.sqrt(1096 ** 2 - r2) + 14 * math.sin(x * 0.012 + 0.6 * math.sin(z * 0.006))
            p = at(x, y, z)
            w.part = "sand"
            w.plate(p, W.unit(Y * 0.7 - W.unit(p) * 0.5 + X * 0.22 * math.cos(x * 0.012)), Z, (92, 20, 92), W.BLUE if (i * 3 + j) % 7 == 0 else SAND)


def build(w):
    b = lizard(w)
    head(w, b)
    legs(w, b)
    sand(w)
    B.first(w, "eye", "brow", "lip", "head", "false", "stalk", "toe", "leg", "thorn", "line", "hide", "belly", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-330, 330, 1060).tolist(), "target": at(-20, 120, 0).tolist(), "fov": 112},
    "heads": {"pos": at(-1010, 330, 480).tolist(), "target": at(-640, 330, 80).tolist(), "fov": 90},
    "back": {"pos": at(330, 960, 560).tolist(), "target": at(40, 420, 0).tolist(), "fov": 96},
    "tail": {"pos": at(760, -160, 860).tolist(), "target": at(420, 120, 0).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Cholla", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ocotillo", "element": "Space", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moloch", "Mass"), ("Ant", "Time"), ("Hopper", "Charge"), ("Monitor", "Space"))]
HIVES = []
