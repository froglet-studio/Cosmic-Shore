"""A crab standing on top of itself, with the core inside the one underneath.

It is a very good likeness. It has got the claw a bit wrong.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "moultcrab"
SEED = 1227
NAME = "That Used to Be Me"
DESCRIPTION = "A crab cannot grow, because it is wearing its bones, so once a year it undoes itself along the back and climbs out. All of it comes out, every leg out of every leg, and the eyes out of the eyes, and what is left behind is a whole crab with nobody in it. For a day or two the new one is as soft as butter, and it stands about swelling up and hoping that nobody has noticed. Come in under the lid where the old one is open, round the core, down the inside of an empty leg, and up over the top to meet the owner."
PARTS = {"nucleus": "Satonawall", "membrane": "Kelpforest", "cytoplasm": ("Rockpool", "streams"), "sky": "Colony"}
ORIGIN = {
    "maker": "a living crab, a day out of its shell",
    "today": "a creature gets bigger",
    "needs": "a creature that has to leave itself behind to grow",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SAND, OLD, NEW = W.TEAMS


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


def shell(w):
    """The old one: a lid propped open over the core, a tray under it, and ten empty legs."""
    for q, d in enumerate(W.fibonacci(1500)):
        x, y, z = d @ X, d @ Y, d @ Z
        if y < 0.16 or (z > 0.30 and y < 0.62 + 0.10 * abs(x)):
            continue
        p = X * x * 790 + Y * (y * 560 + 70 * max(0, z)) + Z * z * 610
        if not 474 < np.linalg.norm(p) < 1110:
            continue
        o = W.unit(X * x / 790 + Y * y / 560 + Z * z / 610); w.part = "lid"
        w.plate(p, o, W.unit(np.cross(o, X) + Y * 1e-3), (50, 24, 50), W.BLUE if abs(abs(x) - 0.42 - 0.12 * math.sin(4 * z)) < 0.035 or q % 11 == 0 else OLD)
    for q in range(31):                                                    # the saw edge of it
        a = -math.pi / 2 - 0.35 + (math.pi + 0.70) * q / 30; o = X * math.sin(a) - Z * math.cos(a)
        p = X * math.sin(a) * 800 - Z * math.cos(a) * 620 + Y * 96
        for j in range(3):
            w.part = "saw"
            w.plate(hold(p + o * (14 + 28 * j), 480, 1130), Y, o, (58 - 18 * j, 30, 27), W.BLUE if j == 2 else OLD)
    for i in range(9):                                                     # the tray, in plates
        for q in range(15):
            x = (q - 7) / 7; z = (i - 4) / 4.4
            if x * x + z * z > 1.05:
                continue
            w.part = "tray"
            w.plate(hold(at(x * 640, -505 + 60 * (x * x + z * z), z * 460), 484, 1000), W.unit(at(-x * 0.2, 1, -z * 0.2)), Z, (80, 22, 90), W.BLUE if q == 7 else OLD)
    for m in (-1, 1):
        for k in range(4):
            a = 0.30 + 0.42 * k - 0.5; o = at(m * math.cos(a), 0, math.sin(a) * -1)
            Q = curve([o * 640 - Y * 330, o * 900 - Y * 60, o * 1000 - Y * 330, o * 880 - Y * 640], 560, 1090, 36)
            n = len(Q)
            skin(w, B.Body(B.path(Q), [(0, 62), (0.45, 50), (1, 16)], [(0, 62), (0.45, 50), (1, 16)], back=Z), n, 34, 20, lambda s, f, i, q: None if abs(f) < 0.5 and 0.1 < s < 0.5 else ("old leg", W.BLUE if i % 7 == 6 else OLD))
        claw(w, [at(m * 560, -330, 330), at(m * 800, -250, 520), at(m * 720, -330, 740), at(m * 520, -400, 850)], 1.0, OLD, "old claw", m)


def claw(w, pts, k, dom, part, m):
    Q = curve(pts, 480, 1080, 34)
    skin(w, B.Body(B.path(Q), [(0, 54 * k), (0.6, 74 * k), (1, 112 * k)], [(0, 50 * k), (0.6, 66 * k), (1, 90 * k)], back=Y), len(Q), 34, 24, lambda s, f, i, q: (part, W.BLUE if i % 6 == 5 else dom))
    e = Q[-1]; g = W.unit(Q[-1] - Q[-3]); u = W.unit(Y - g * (Y @ g))
    for v in (-1, 1):
        for j in range(6):
            t = j / 5; w.part = part + " finger"
            w.plate(hold(e + g * (30 + 38 * j) * k + u * v * (62 + 26 * math.sin(math.pi * t) - 40 * t * t) * k, 480, 1132), u, g, ((92 - 62 * t) * k, (56 - 26 * t) * k, 35 * k), W.BLUE if j == 5 else dom)


def owner(w):
    """The new one, on the roof, soft and rather bigger than it was."""
    c = at(0, 800, 40); rad = (330, 130, 230); w.part = "new"
    ball(w, c, (X, Y, Z), rad, 460, (42, 22, 42), lambda q, d: W.BLUE if q % 8 == 0 else NEW, keep=lambda d: np.linalg.norm(c + X * d[0] * 330 + Y * d[1] * 130 + Z * d[2] * 230) < 1120)
    for m in (-1, 1):
        w.part = "stalk"
        b = c + at(m * 92, 70, 205)
        w.rod([b + at(m * 6, 28, 12) * j for j in range(4)], 32, 30, 27, NEW)
        w.part = "eye"
        ball(w, b + at(m * 22, 132, 48), (X, Y, Z), (50, 54, 50), 30, (30, 24, 30), lambda q, d: W.BLUE if d[2] > 0.45 else SAND, keep=lambda d: True)
        for k in range(4):
            a = -0.55 + 0.40 * k; o = at(m * math.cos(a), 0, -math.sin(a))
            Q = curve([c + o * 270 - Y * 20, c + o * 430 + Y * 80, c + o * 580 - Y * 60, c + o * 640 - Y * 270], 560, 1100, 32); w.part = "new leg"
            skin(w, B.Body(B.path(Q), [(0, 44), (0.5, 36), (1, 14)], [(0, 44), (0.5, 36), (1, 14)], back=Z), len(Q), 30, 22, lambda s, f, i, q: ("new leg", W.BLUE if i % 6 == 5 else NEW))
        claw(w, [c + at(m * 230, 0, 160), c + at(m * 420, 40, 260), c + at(m * 400, 10, 390), c + at(m * 230, -30, 440)], 0.86, NEW, "new claw", m)
    for q in range(-3, 4):
        w.part = "smile"
        w.plate(hold(c + at(q * 30, -22 + 2.6 * q * q, 236 - 1.5 * q * q), 480, 1130), Z, X, (22, 26, 27), W.BLUE)


def shore(w):
    for q, d in enumerate(W.fibonacci(2500)):
        if d @ Y > -0.72 + 0.05 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        k = math.sin(13 * (d @ Z) + 2 * math.sin(3 * (d @ X))); w.part = "shore"
        w.plate(d * (1098 + 15 * k), -d, W.unit(np.cross(d, X)), (60, 24, 60), W.BLUE if k > 0.93 else SAND)


def build(w):
    owner(w)
    shell(w)
    shore(w)
    B.first(w, "eye", "smile", "stalk", "new claw finger", "new claw", "old claw finger", "old claw", "new leg", "new", "old leg", "saw", "lid", "tray", "shore")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "owner": {"pos": at(-260, 900, 1000).tolist(), "target": at(0, 800, 120).tolist(), "fov": 92},
    "inside": {"pos": at(520, -120, 1000).tolist(), "target": at(0, 60, -60).tolist(), "fov": 108},
    "side": {"pos": at(1040, 360, 420).tolist(), "target": at(0, 240, 0).tolist(), "fov": 114},
}
FLORA = [
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPen", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("SpiderCrab", "Mass"), ("Krill", "Charge"), ("Gull", "Time"), ("Seal", "Space"))]
HIVES = []
