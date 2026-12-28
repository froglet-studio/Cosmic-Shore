"""A matamata on the bottom of a river, with its mouth open and the core on the way in.

It is a turtle. It has gone to some trouble not to look like one.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "matamata"
SEED = 1147
NAME = "Some of the Leaves Are Smiling"
DESCRIPTION = "There is a heap of old leaves at the bottom of the river, and it has been there so long that things grow on it. Fish go by it all day. It has a very wide smile. It does not chase anything and it cannot chew. It only waits until something is close, and then it opens, all at once, and the river goes in with whatever is in the river. Today that was the core. Go in over the lip, past the core, and out between the folds of its neck, quickly, before it shuts."
PARTS = {"nucleus": "Hippopool", "membrane": "Crocodiles", "cytoplasm": ("Feeding", "streams"), "sky": "Stillgoing"}
ORIGIN = {
    "maker": "a living matamata in a black river",
    "today": "a creature that hunts has to go and get it",
    "needs": "a creature that is a heap of leaves with a mouth in it, and lets the river bring it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WEED, SHELL, SKIN = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b




def gape(t, s, out=0.0):
    """The mouth. `t` goes round the lips from the right corner over the top; `s` goes back to the throat."""
    c, y_ = math.cos(t), math.sin(t)
    a = (960 + out) * (1 - s) + (560 + out) * s
    b = ((500 if y_ > 0 else 560) + out) * (1 - 0.42 * c * c * (1 - s)) * (1 - 0.06 * s)
    z = (330 + 60 * abs(y_)) * (1 - s) - 760 * s
    lift = (520 * abs(c) ** 2.4 - 40) * (1 - s)                                           # corners turned up, which is the smile
    return at(a * c, b * y_ + lift, z)


def sheet(w, part, ts, ss, out, dom, thick):
    for i in range(len(ts) - 1):
        for j in range(len(ss) - 1):
            t, s = (ts[i] + ts[i + 1]) / 2, (ss[j] + ss[j + 1]) / 2
            col = dom(i, j)
            if col is None:
                continue
            u = gape(ts[i + 1], s, out) - gape(ts[i], s, out); v = gape(t, ss[j + 1], out) - gape(t, ss[j], out)
            n = W.unit(np.cross(u, v)); p = gape(t, s, out)
            n = n if n @ at(p[0] * 0.3, p[1], 0) > 0 else -n
            w.part = part
            w.plate(hold(p, 480, 1130), n, W.unit(v), (np.linalg.norm(u) * 0.88, thick, np.linalg.norm(v) * 0.88), col)


def head(w):
    top = np.linspace(0.10, math.pi - 0.10, 31); low = np.linspace(math.pi + 0.10, math.tau - 0.10, 31)
    sheet(w, "skull", top, np.linspace(0.05, 0.62, 10), 66, lambda i, j: W.BLUE if j % 4 == 3 or i in (9, 20) else SKIN, 11)
    sheet(w, "chin", low, np.linspace(0.05, 0.80, 11), 40, lambda i, j: W.BLUE if i % 5 == 2 else SKIN, 10)
    for out, dom in ((0, W.BLUE), (44, SKIN)):                             # lips, two rows
        n = 64
        for i in range(n):
            t = (i + 0.5) / n * math.tau
            p = gape(t, 0, out); g = W.unit(gape(t + 0.03, 0, out) - p)
            L = np.linalg.norm(gape(t + math.pi / n, 0, out) - gape(t - math.pi / n, 0, out))
            w.part = "lip"
            w.plate(hold(p + Z * (26 if out == 0 else 0), 480, 1130), W.unit(np.cross(g, Z)), g, (44, 30, L * 0.88), dom)
    for k in range(6):                                                     # the roof and floor of it, in folds
        s = 0.16 + 0.15 * k
        for i in range(44):
            t = (i + 0.5) / 44 * math.tau
            p = gape(t, s, -34)
            if np.linalg.norm(p) < 450:
                continue
            g = W.unit(gape(t + 0.03, s, -34) - p)
            w.part = "fold"
            w.plate(p, W.unit(np.cross(g, Z)), g, (26, 20, np.linalg.norm(gape(t + 0.07, s) - gape(t - 0.07, s)) * 0.84), W.BLUE if i % 4 else SHELL)
    n0 = gape(math.pi / 2, 0, 70)
    for j in range(7):                                                     # it breathes through this
        p = n0 + at(0, 24 + 26 * j, 24 + 30 * j)
        g = W.unit(at(0, 26, 30))
        for m in (-1, 1):
            w.part = "snorkel"
            w.plate(hold(p + X * m * 30, 480, 1130), X * m, g, (62 - 3 * j, 26, 38), W.BLUE if j % 3 == 2 else SKIN)
            w.plate(hold(p + np.cross(X, g) * m * 34, 480, 1130), np.cross(X, g) * m, g, (40, 24, 38), W.BLUE if j == 6 else SKIN)
    for m in (-1, 1):
        t = math.pi / 2 - m * 0.42
        c = at(m * 250, 610, 390); o = W.unit(at(m * 0.40, 0.30, 0.86))
        w.part = "eye"
        w.plate(hold(c + o * 22, 480, 1138), o, Y, (130, 34, 130), WEED)
        w.plate(hold(c + o * 48, 480, 1140), o, Y, (58, 24, 58), W.BLUE)
        for k in range(5):                                                 # a flap over each ear, like a dead leaf
            t = math.pi / 2 - m * (1.02 + 0.03 * k)
            q = gape(t, 0.34 + 0.05 * k, 100)
            w.part = "flap"
            w.plate(hold(q + at(m * 34 * k, 40 + 22 * k, 0), 480, 1130), W.unit(at(-m * 0.3, 0.6, 0.7)), W.unit(at(m, 0.6, 0)), (150 - 22 * k, 20, 44), W.BLUE if k == 3 else SHELL)
    for i in range(13):                                                    # and a beard
        t = math.pi + (i + 1) / 14 * math.pi
        p = gape(t, 0.05, 74)
        L = 3 + (i * 5) % 3
        w.part = "beard"
        w.rod([hold(p + at(12 * math.sin(i + j), -34 * j - 14, 10 * j), 480, 1134) for j in range(L)], 44, 20, 32, lambda j, *_: W.BLUE if j == 1 else SHELL, normal=Z, taper=lambda t: 1.25 - 0.8 * t)


def shell(w):
    """Three rows of hills along it. From above it is a small range of mountains, with moss."""
    for i in range(-10, 11):
        for j in range(14):
            x = i * 84; v = j / 13
            z = -170 - 760 * v
            r2 = (x / 900) ** 2 + ((v - 0.42) / 0.62) ** 2
            if r2 > 1:
                continue
            hill = sum(120 * max(0.0, 1 - abs(x - c) / 125) for c in (-430, 0, 430)) * (0.55 + 0.45 * abs(math.cos(v * math.pi * 3)))
            y = 640 + 270 * math.sqrt(1 - r2) * (1 - 0.5 * v) + hill
            p = at(x, y - 120, z)
            lim = np.linalg.norm(p)
            if lim > 1125:
                p = p * (1125 / lim)
            nn = W.unit(at(0.7 * x / 900 + (0.5 if (x % 430) > 215 else -0.5) * (hill > 5), 1, -0.5 * (v - 0.3)))
            w.part = "shell"
            w.plate(p, nn, Z, (74, 24, 56), W.BLUE if j % 4 == 3 else SHELL if hill < 60 else WEED if (i + j) % 3 == 0 else SHELL)
    for i in range(26):                                                    # moss, hanging off the front of it
        x = -800 + 64 * i
        r = (x / 900) ** 2
        p = hold(at(x, 560 + 250 * math.sqrt(max(0, 1 - r)), -160), 600, 1110)
        w.part = "moss"
        w.rod([p + at(8 * math.sin(i + j), -32 * j, 22) for j in range(2 + (i * 3) % 4)], 30, 18, 30, WEED, normal=Z, taper=lambda t: 1.2 - 0.7 * t)


def feet(w):
    for m in (-1, 1):
        P = [at(m * 700, -300, -360), at(m * 960, -330, -160), at(m * 930, -560, 120), at(m * 760, -700, 330)]
        R = W.resample(np.array([hold(p, 620, 1060) for p in B.bezier(P, 50)]), 42)
        b = B.Body(B.path(R), [(0, 120), (0.6, 92), (1, 100)], [(0, 110), (0.6, 82), (1, 52)], back=Y)
        skin(w, b, len(R), 46, 9, lambda s, f, i, q: ("arm", W.BLUE if i % 5 == 3 else SKIN))
        g = W.unit(R[-1] - R[-3]); sd = W.unit(np.cross(g, Y))
        for k in range(5):
            d = W.unit(g + sd * (k - 2) * 0.26)
            w.part = "claw"
            w.rod([hold(R[-1] + sd * (k - 2) * 42 + d * (30 + 30 * j), 480, 1134) for j in range(4)], 34, 28, 29, lambda j, *_: W.BLUE if j else SKIN, normal=Y, taper=lambda t: 1.2 - 0.8 * t)


def litter(w):
    """These really are leaves."""
    k = 0
    for i in range(110):
        a = i * W.GOLDEN; r = 1000 * math.sqrt((i + 0.5) / 150)
        x, z = r * math.cos(a), r * math.sin(a)
        y = -800 + 0.00010 * r * r + 30 * math.sin(i * 1.7)
        c = at(x, y, z)
        if np.linalg.norm(c) > 1085 or np.linalg.norm(c) < 720:
            continue
        k += 1
        g = W.unit(at(math.cos(i * 2.4), 0.16 * math.sin(i * 1.3), math.sin(i * 2.4))); n_ = W.unit(Y + 0.35 * at(math.sin(i * 3.1), 0, math.cos(i * 4.7))); n_ = W.unit(n_ - g * (n_ @ g)); sd = np.cross(n_, g)
        for j in range(5):                                                 # pointed at both ends, with a rib
            wd = (46, 92, 112, 84, 40)[j]
            q = c + g * (j - 2) * 42 + n_ * 3 * (j - 2) ** 2
            for m in (-1, 1):
                w.part = "litter"
                w.plate(hold(q + sd * m * (wd / 4 + 8), 480, 1134), W.unit(n_ + sd * m * 0.3), g, (wd / 2, 16, 38), WEED)
        w.part = "stalk"
        w.rod([hold(c + g * (-130 + 46 * j) + n_ * 16, 480, 1134) for j in range(6)], 14, 14, 42, W.BLUE, normal=n_)


def build(w):
    head(w)
    feet(w)
    shell(w)
    litter(w)
    B.first(w, "eye", "snorkel", "claw", "lip", "beard", "flap", "moss", "skull", "chin", "arm", "fold", "shell", "stalk", "litter")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "grin": {"pos": at(560, 420, 1000).tolist(), "target": at(0, 60, 200).tolist(), "fov": 108},
    "over": {"pos": at(-520, 1060, 480).tolist(), "target": at(0, 200, -100).tolist(), "fov": 112},
    "inside": {"pos": at(760, 120, -520).tolist(), "target": at(0, 0, 100).tolist(), "fov": 116},
}
FLORA = [
    {"species": "GiantPad", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Salvinia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cattail", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StarMoss", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Matamata", "Mass"), ("Minnow", "Charge"), ("Tadpole", "Time"), ("Catfish", "Space"))]
HIVES = []
