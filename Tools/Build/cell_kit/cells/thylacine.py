"""A thylacine opening its mouth as far as it goes, with the core inside.

Nobody else could open their mouth so far.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "thylacine"
SEED = 1348
NAME = "Somebody Forgot to Let It in for the Night"
DESCRIPTION = "It looked like a dog from the front and a tiger from the back and it was not anything to do with either, it had a pouch. It could open its mouth nearly as wide as a snake can. When it did that at you, it meant it. The last one lived in a zoo, in a yard with a shed, and there is a film of it that goes on for about a minute. It walks up and down. It lies down, and gets up. One very cold night the door of the shed was shut and it was on the wrong side. They'd passed a law to protect it, and it had been the law for fifty-nine days."
SUBJECT = "A thylacine, the Tasmanian tiger, with its jaws gaping wide; the last one died in Hobart Zoo in 1936."
PARTS = {"nucleus": "Whoiswalkingwho", "membrane": "Doorwasopen", "cytoplasm": ("Waiting", "even"), "sky": "Wideopen"}
ORIGIN = {
    "maker": "thylacines, which nobody has been quite sure about since",
    "today": "a creature that opens wider than anybody expects",
    "needs": "a place that is only there while somebody remembers it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TOOTH, STRIPE, COAT = W.TEAMS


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


def jaw(w, up):
    """One half of the yawn, from the corner of the mouth to the lip."""
    s = 1 if up else -1
    P = curve([at(-790, -40 + 90 * s, 60), at(-640, 60 + 460 * s, 90), at(-330, 30 + 700 * s, 110), at(80, 20 + 750 * s, 120), at(480, 60 + 640 * s, 120), at(700, 90 + 470 * s, 120)], 560, 1080, 27); n = len(P)
    W_ = [(0, 150), (0.22, 210 if up else 120), (0.45, 190 if up else 100), (0.7, 118 if up else 80), (1, 82 if up else 64)]
    b = B.Body(B.path(P), W_, [(t, r * 0.92) for t, r in W_], back=Y * s); skin(w, b, n, 38, 9, lambda t, f, i, q: ("jaw", W.BLUE if i % 7 == 6 else COAT))
    for k in range(15):                                                    # and all its teeth, forty-six of them
        t = 0.36 + 0.61 * k / 14; long_ = k == 12; c = P[int(t * (n - 1))]; o = W.unit(-at(c @ X, c @ Y, 0)); R = float(np.interp(t, *zip(*W_))) * 0.92
        for m in (-1, 1):
            w.part = "tooth"
            w.rod([hold(c + o * (R + 16 + 23 * i) + Z * m * (R * 0.55), 446, 1130) for i in range(6 if long_ else 3)], 60 if long_ else 44, 34, 24, lambda i, *_: TOOTH, taper=lambda t_: 1.15 - 0.6 * t_)
    return P


def head(w):
    P = jaw(w, True); Q = jaw(w, False); e = P[-1]
    for i in range(3):
        for j in range(-2, 3):
            w.part = "nose"; w.plate(hold(e + at(62 + 6 * i, 44 - 27 * i, 27 * j), 474, 1135), W.unit(at(1, 0.4 - 0.3 * i, 0.2 * j)), Z, (26, 30, 25), W.BLUE if abs(j) == 1 and i == 1 else STRIPE)
    c = P[int(0.40 * (len(P) - 1))]; u = W.unit(at(c @ X, c @ Y, 0))
    for r, h, C in ((0, 34, W.BLUE), (30, 24, STRIPE), (58, 8, TOOTH)):
        for q in range(max(1, int(math.tau * r / 29))):
            t = q / max(1, int(math.tau * r / 29)) * math.tau; w.part = "eye"
            w.plate(hold(c + u * (70 + r * math.sin(t)) + np.cross(Z, u) * r * math.cos(t) + Z * (176 + h), 474, 1140), W.unit(Z + u * 0.3), u, (27, 24, 27), C)
    for m in (-1, 1):                                                      # round ears, like a bear's
        c = at(-690, 640, 60 + 120 * m)
        for i in range(6):
            hw = [2, 3, 3, 3, 2, 1][i]
            for j in range(-hw, hw + 1):
                p = c + W.unit(at(-0.75, 0.66, 0.2 * m)) * 26 * i + W.unit(at(0.66, 0.75, 0)) * 27 * j; w.part = "ear"
                if np.linalg.norm(p) < 1130:
                    w.plate(p, Z, W.unit(at(-0.75, 0.66, 0)), (25, 20, 24), STRIPE if abs(j) < hw and i < 5 else COAT)
    T = curve([at(-690, -20, -60), at(-560, -20, -300), at(-250, -20, -520), at(180, -30, -640), at(560, -60, -560)], 540, 1060, 30); w.part = "tongue"
    for i in range(12):
        for j in (-1, 0, 1):
            p = at(-560 + 74 * i, -470 - 70 * math.sin(math.pi * i / 11) + 10 * abs(j), 40 * j + 80)
            if 474 < np.linalg.norm(p) < 1120:
                w.plate(p, Y, X, (36, 24, 64), W.BLUE if j == 0 else STRIPE)
    n = len(T); V = [(0, 190), (0.4, 230), (0.8, 200), (1, 120)]              # the rest of it, going round the back, with the stripes on
    b = B.Body(B.path(T), V, V, back=Y); skin(w, b, n, 48, 14, lambda t, f, i, q: ("body", STRIPE if i % 4 in (0, 1) and i > 6 else W.BLUE if i % 4 == 3 else COAT))


def yard(w):
    for i in range(-13, 14):                                               # the wire
        for a, b_ in ((at(80 * i, -560, -800), at(80 * i + 40, 560, -800)), (at(80 * i, 560, -800), at(80 * i + 40, -560, -800))):
            Q = [v for v in W.resample(np.array([a, b_]), 31) if np.linalg.norm(v) < 1120]; w.part = "wire"
            if len(Q) > 3:
                w.rod(Q, 13, 13, 29, lambda i_, *_: W.BLUE if i_ % 3 == 1 else TOOTH)
    for i in range(-10, 11):
        for j in range(-8, 9):
            p = at(94 * i, -1010 + 0.00006 * (94 * i) ** 2, 94 * j); w.part = "floor"
            if np.linalg.norm(p) < 1125:
                w.plate(p, Y, X, (84, 18, 84), W.BLUE if (i + j) % 4 == 0 else STRIPE)


def build(w):
    head(w)
    yard(w)
    B.first(w, "eye", "tooth", "nose", "ear", "tongue", "jaw", "body", "wire", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "eye": {"pos": at(-420, 760, 980).tolist(), "target": at(-460, 560, 160).tolist(), "fov": 80},
    "teeth": {"pos": at(760, 60, 960).tolist(), "target": at(120, 360, 100).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Skua", "Space"))]
HIVES = []
