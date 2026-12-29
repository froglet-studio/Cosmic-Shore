"""A polar bear looking down through a seal's breathing hole, with the core coming up for air.

The seal has nine other holes. The bear does not know which one, either.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "polarbear"
SEED = 1206
NAME = "There Is a Nose at the Door"
DESCRIPTION = "There is a hole in the ice about as big as a plate, and he has put his whole face in it to see if anybody is coming. He is very good at this. He covers his nose with his paw sometimes, because it is the only part of him that shows. He has not moved for three days, and from down here, if you did not know, you would say it was a cloud. Come up past the core, right up under his chin, round by one paw, out over the top of the ice, along his back, and down by another hole he has not found."
PARTS = {"nucleus": "Itsaysdrycleanonly", "membrane": "Icebergtall", "cytoplasm": ("Picnicthief", "even"), "sky": "Fjord"}
ORIGIN = {
    "maker": "a living polar bear on the sea ice",
    "today": "a hunter chases",
    "needs": "a hunter that looks in at your door and waits",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ICE, SEA, BEAR = W.TEAMS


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


H = at(0, 640, 370); F = W.unit(at(0, -0.56, 0.83)); U = W.unit(at(0, 0.83, 0.56))
C = W.unit(at(0, 0.80, 0.60))                                              # the middle of the hole


def bear(w):
    w.part = "head"
    ball(w, H, (X, U, F), (290, 240, 215), 370, (46, 24, 46), lambda q, d: W.BLUE if q % 9 == 0 else BEAR, keep=lambda d: np.linalg.norm(H + X * d[0] * 290 + U * d[1] * 240 + F * d[2] * 215) > 500)
    c = H + F * 165 - U * 84
    P = [c, c + F * 44, c + F * 88, c + F * 124]
    r = [(0, 112), (0.6, 92), (1, 62)]
    skin(w, B.Body(B.path(P), r, r, back=U), 6, 34, 26, lambda s, f, i, q: ("muzzle", W.BLUE if i == 3 else BEAR))
    w.part = "nose"
    for i in range(3):
        for q in range(-1, 2):
            w.plate(hold(c + F * 140 + X * q * 42 + U * (52 - 30 * i), 486, 1134), F, U, (38 - 6 * i, 32, 27), SEA)
    for q in range(-2, 3):                                                 # mouth, shut
        w.part = "mouth"
        w.plate(hold(c + F * 134 + X * q * 27 - U * (52 - 5 * q * q), 486, 1134), F, X, (24, 24, 22), W.BLUE)
    for m in (-1, 1):
        n_ = W.unit(F + X * m * 0.35 + U * 0.1); e = H + X * m * 140 + U * 72 + F * 190
        w.part = "eye"
        ball(w, e, (X, U, F), (56, 56, 40), 32, (28, 24, 28), SEA, keep=lambda d: d[2] > -0.4)
        w.plate(hold(e + n_ * 60, 486, 1134), n_, U, (30, 24, 30), W.BLUE)
        w.part = "ear"
        for r in range(4):
            for q in range(5):
                a = (q / 4 - 0.5) * 2.4; g = W.unit(X * m * 0.75 + U * 0.65); o = g * math.cos(a) + W.unit(X * m * 0.65 - U * 0.75) * math.sin(a)
                w.plate(hold(H + X * m * 225 + U * 178 + F * 10 + o * (20 + 26 * r), 486, 1130), F, o, (20 + 9 * r, 24, 25), W.BLUE if r == 3 else BEAR)
        Q = curve([at(m * 420, 880, 0), at(m * 610, 730, 240), at(m * 670, 480, 370), at(m * 640, 220, 400)], 560, 1080, 32)
        r = [(0, 130), (0.7, 116), (1, 128)]
        skin(w, B.Body(B.path(Q), r, r, back=Z), len(Q), 46, 22, lambda s, f, i, q: ("paw", W.BLUE if i % 5 == 4 else BEAR))
        g = W.unit(Q[-1] - Q[-3]); s_ = W.unit(X - g * (X @ g)); v = np.cross(s_, g)
        for e in range(5):
            w.part = "toe"
            b = Q[-1] + s_ * (e - 2) * 54 + g * (52 - 8 * abs(e - 2))
            ball(w, b, (s_, v, g), (32, 48, 44), 16, (28, 24, 28), BEAR)
            w.part = "claw"
            w.rod([hold(b + g * (62 + 27 * j) + v * 0 - Z * 3 * j * j, 486, 1130) for j in range(3)], 23, 23, 25, SEA, taper=lambda t: 1.2 - 0.6 * t)
    P = curve([H - F * 190 + U * 40, at(0, 960, -20), at(0, 900, -360), at(0, 700, -700), at(0, 400, -900)], 800, 1010, 38)
    r = [(0, 190), (0.3, 165), (0.7, 160), (1, 120)]
    skin(w, B.Body(B.path(P), r, r, back=Y), len(P), 54, 20, lambda s, f, i, q: ("back", W.BLUE if i % 5 == 4 else BEAR))


def ice(w):
    """The ceiling: broken plates of it, a ragged hole for him, and two more he has not found."""
    holes = ((C, 0.72), (W.unit(at(0.80, 0.52, -0.25)), 0.20), (W.unit(at(-0.74, 0.55, -0.45)), 0.18))
    for q, d in enumerate(W.fibonacci(1900)):
        if d @ Y < 0.34 + 0.06 * math.sin(5 * math.atan2(d @ X, d @ Z)):
            continue
        if d @ Z > 0.42 and abs(d @ X) < 0.8:
            continue
        if any(math.acos(min(1, d @ h)) < r * (1 + 0.10 * math.sin(7 * math.atan2(d @ X, d @ Z))) for h, r in holes):
            continue
        cell = math.sin(7 * (d @ X) + 1) * math.cos(8 * (d @ Z) + 1)
        w.part = "ice"
        w.plate(d * (1010 - (34 if cell > 0.2 else 0)), -d, W.unit(np.cross(d, X)), (62, 34, 62), W.BLUE if abs(cell) < 0.10 else ICE)
    for h, r in holes:                                                     # a thick clean edge on every hole
        s_ = W.unit(np.cross(h, X)); v = np.cross(h, s_); m = int(math.tau * 960 * math.sin(r) / 62)
        for q in range(m):
            a = q / m * math.tau; o = s_ * math.cos(a) + v * math.sin(a)
            if (h * math.cos(r) + o * math.sin(r)) @ Z > 0.40:               # broken away in front, so you can see him
                continue
            for k in (0, 1):
                w.part = "edge"
                w.plate((h * math.cos(r) + o * math.sin(r)) * (935 - 42 * k), -o, np.cross(h, o), (38, 36, 54), W.BLUE if (q + k) % 6 == 0 else ICE)


def sea(w):
    for q in range(120):                                                   # bubbles going up from the core
        t = (q * 0.7549) % 1; a = q * W.GOLDEN
        p = at(math.cos(a) * (140 + 330 * t), 420 - 1150 * t, math.sin(a) * (140 + 330 * t) + 120 * t)
        if np.linalg.norm(p) < 500 or p @ Y > 330:
            continue
        w.part = "bubble"
        w.plate(p, W.unit(p), at(0.1, 1, 0), (34, 28, 34), W.BLUE if q % 4 == 0 else SEA)
    for q, d in enumerate(W.fibonacci(2100)):
        if d @ Y > -0.80 + 0.05 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "bed"
        w.plate(d * (1106 + 12 * math.sin(8 * (d @ X))), -d, W.unit(np.cross(d, X)), (62, 40, 62), W.BLUE if q % 6 == 0 else SEA)


def build(w):
    bear(w)
    ice(w)
    sea(w)
    B.first(w, "eye", "nose", "mouth", "claw", "toe", "muzzle", "ear", "head", "paw", "back", "edge", "ice", "bubble", "bed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(200, -60, 1080).tolist(), "target": at(0, 560, 440).tolist(), "fov": 104},
    "under": {"pos": at(-240, -760, 760).tolist(), "target": at(0, 420, 160).tolist(), "fov": 114},
    "above": {"pos": at(760, 820, -160).tolist(), "target": at(0, 560, 200).tolist(), "fov": 116},
}
FLORA = [
    {"species": "GiantKelp", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPen", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Seal", "Mass"), ("Krill", "Charge"), ("Narwhal", "Time"), ("Bear", "Space"))]
HIVES = []
