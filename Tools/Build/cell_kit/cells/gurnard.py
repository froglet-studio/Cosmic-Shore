"""A gurnard walking along the bottom on its fingers, with its wings open round the core.

The fingers come out of the front of the fin. It tastes with them.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "gurnard"
SEED = 1178
NAME = "It Walks on Its Fingers"
DESCRIPTION = "It has perfectly good fins, and they are enormous, and it keeps them for showing to people. For getting about it uses its fingers. There are three on each side, and it goes along the sea bed on them like somebody playing a piano, tasting everything as it goes. When something surprises it, it throws both wings open, and there are the colours. It also grunts. Come up between the fingers, past the core, and along the inside of a wing to the last spot."
PARTS = {"nucleus": "Theysaidwhen", "membrane": "Breach", "cytoplasm": ("Minnow", "streams"), "sky": "Firebreathers"}
ORIGIN = {
    "maker": "a living gurnard on a sandy bottom",
    "today": "a fish swims",
    "needs": "a fish with fingers, which it walks on and tastes with",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BOTTOM, WING, FISH = W.TEAMS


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


def body(w):
    P = curve([at(0, 520, 620), at(20, 640, 400), at(60, 730, 60), at(160, 760, -300), at(330, 680, -600), at(520, 520, -800)], 640, 1050, 40)
    n = len(P)
    k = [(0, 190), (0.18, 232), (0.5, 180), (0.85, 84), (1, 46)]
    b = B.Body(B.path(P), k, [(s, r * 0.9) for s, r in k], back=Y)
    skin(w, b, n, 58, 11, lambda s, f, i, q: ("body", W.BLUE if i % 5 == 4 or abs(f) > 2.5 else FISH))
    g = W.unit(P[-1] - P[-3])
    for q in range(-2, 3):
        d = W.unit(g + Y * q * 0.42)
        w.part = "tail"
        w.rod([hold(P[-1] + d * (30 + 36 * j), 480, 1150) for j in range(6)], 34, 16, 34, lambda j, *_, q=q: W.BLUE if j == 5 or q % 2 else FISH, normal=np.cross(Y, d))
    path = B.path(P)
    for i in range(11):                                                    # the sail
        s = 0.20 + 0.055 * i
        r = b.at(s, 0.0, 0); d = W.unit(b.out(s, 0.0) - W.unit(path(min(1, s + .01)) - path(s - .01)) * -0.5)
        L = 1 + int(4 * math.sin(math.pi * (i + 1.5) / 13))
        w.part = "sail"
        w.rod([hold(r + d * (24 + 36 * j), 480, 1134) for j in range(L + 1)], 30, 16, 34, lambda j, *_, L=L: W.BLUE if j == L else FISH, normal=X)


H0 = at(0, 610, 590)
FW = W.unit(at(0, -0.88, 0.36)); UP = W.unit(at(0, 0.36, 0.88))


def head(w):
    """All bone, with a flat steep front, and the eyes up on top of it."""
    N = 11
    for i in range(N):
        s = i / (N - 1)
        wd = 205 - 88 * s ** 1.3; tl = 165 - 78 * s
        c = H0 + FW * (26 * i - 40) - UP * 30 * s
        m = 22
        for q in range(m):
            a = q / m * math.tau
            o = X * math.sin(a) / wd + UP * math.cos(a) / tl
            p = c + X * math.sin(a) * wd + UP * math.cos(a) * tl
            w.part = "head"
            ridge = q % 11 in (2, 9) or i % 5 == 4
            w.plate(hold(p, 480, 1130), W.unit(o + FW * 0.0012), FW, (math.tau * (wd + tl) / 2 / m * 0.88, 14, 24), W.BLUE if ridge else FISH)
    e = H0 + FW * (26 * N - 34) - UP * 34
    w.part = "lip"
    for q in range(18):
        a = q / 18 * math.tau
        w.plate(hold(e + X * math.sin(a) * 116 + UP * math.cos(a) * 70, 474, 1130), FW, X * math.cos(a) - UP * math.sin(a), (30, 34, 34), WING if q % 3 else W.BLUE)
    for k, r in enumerate((74, 34)):                                       # and the mouth it closes with
        for q in range((14, 7)[k]):
            a = q / (14, 7)[k] * math.tau
            w.plate(hold(e + FW * (14 + 12 * k) + X * math.sin(a) * r * 1.1 + UP * math.cos(a) * r * 0.62, 474, 1130), FW, X * math.cos(a) - UP * math.sin(a), (30, 22, 30), W.BLUE if k else FISH)
    for m in (-1, 1):
        o = W.unit(X * m * 0.75 + UP * 0.9)
        w.part = "eye"
        c = H0 + FW * 70 + X * m * 150 + UP * 124
        for k in range(8):
            a = k / 8 * math.tau; u = FW; v = np.cross(o, u)
            w.plate(hold(c + (u * math.cos(a) + v * math.sin(a)) * 56 + o * 16, 480, 1134), o, u * -math.sin(a) + v * math.cos(a), (34, 40, 38), BOTTOM)
        w.plate(hold(c + o * 24, 480, 1134), o, u, (52, 34, 52), W.BLUE)


def wings(w):
    """Two fans hung from the shoulders, that come down and forward on either side of the core."""
    for m in (-1, 1):
        root = at(m * 235, 470, 470)
        R = 17
        for q in range(R):
            t = q / (R - 1)                                                # from over the back round to under the chin
            th = 1.05 - 2.55 * t
            L = int(17 + 5 * math.sin(math.pi * (0.15 + 0.75 * t)))
            d = X * m * math.cos(th) + Y * math.sin(th)
            for j in range(1, L):
                r = 42 * j
                p = root + d * r - Z * (0.00038 * r * r) * (1 - 0.4 * t) + Z * 60 * math.sin(math.pi * t) * (j / L)
                if not 470 < np.linalg.norm(p) < 1132 or np.linalg.norm(p - (p @ Z) * Z) < 455:
                    continue
                g = W.unit(d - Z * 0.00076 * r * (1 - 0.4 * t))
                n_ = W.unit(Z + d * 0.00076 * r - (Z + d * 0.00076 * r) @ g * g)
                gap = r * 2.55 / (R - 1)
                w.part = "ray"
                w.plate(p, n_, g, (min(26, gap * 0.45), 24, 38), W.BLUE)
                s_ = np.cross(g, n_)
                if gap > 34 and q < R - 1:
                    w.part = "web"
                    spot = (j * 7 + q * 3) % 13 < 2 and j > 6
                    w.plate(p + s_ * m * -gap / 2 * (1 if m > 0 else 1), n_, g, (gap - 26, 24, 38), BOTTOM if spot or j > L - 3 else WING)


def fingers(w):
    for m in (-1, 1):
        for k in range(3):
            a = at(m * (190 + 30 * k), 330, 600 - 60 * k)
            F = curve([a, at(m * (430 + 40 * k), 130 - 60 * k, 700 - 170 * k), at(m * (560 + 70 * k), -240, 700 - 260 * k), at(m * (470 + 80 * k), -620, 640 - 300 * k), at(m * (420 + 100 * k), -930, 520 - 300 * k)], 520, 1085, 34)
            w.part = "finger"
            w.rod(list(F), 46, 34, 31, lambda j, *_: W.BLUE if j % 7 == 6 else FISH, taper=lambda t: 1.25 - 0.5 * t)
            w.plate(F[-1] - Y * 14, Y, Z, (60, 34, 84), FISH)


def bottom(w):
    for q, d in enumerate(W.fibonacci(2100)):
        if d @ Y > -0.72:
            continue
        rip = math.sin(12 * (d @ Z) + 3 * (d @ X))
        w.part = "sand"
        w.plate(d * (1104 + 14 * rip), -d, W.unit(np.cross(d, X)), (64, 18, 64), W.BLUE if rip > 0.75 else BOTTOM)


def build(w):
    head(w)
    body(w)
    fingers(w)
    wings(w)
    bottom(w)
    B.first(w, "eye", "lip", "head", "finger", "body", "sail", "tail", "ray", "web", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(330, 420, 1080).tolist(), "target": at(-20, 420, 640).tolist(), "fov": 100},
    "wing": {"pos": at(-560, -60, 960).tolist(), "target": at(-420, 300, 200).tolist(), "fov": 112},
    "below": {"pos": at(120, -560, 960).tolist(), "target": at(0, 200, 100).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaPen", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Halimeda", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gurnard", "Mass"), ("Minnow", "Charge"), ("Crab", "Time"), ("Stingray", "Space"))]
HIVES = []
