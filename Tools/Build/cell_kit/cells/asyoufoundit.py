"""A cell that has been told it is time, putting itself away: everything cut to one length, wrapped in neat parcels and handed to the neighbour.

Fifty thousand million of them do it in a grown person every day. Nothing spills, and nobody is ever sore.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball, bend, limb

KEY = "asyoufoundit"
SEED = 1489
NAME = "Leave It as You Found It"
DESCRIPTION = "Somebody is moving out, and doing it properly. A letter came saying it was time. So it has switched everything off, cut all its instructions into lengths that will fit in a box, wrapped up the furniture a room at a time and stuck a label on every parcel that says please take. The neighbour has come round with open arms. By tonight there will be a space here, swept, and somebody new. Go out along the row of parcels to the arms at the end, and mind the last few by the door."
ORIGIN = {
    "maker": "a cell that was asked to go, and went nicely",
    "today": "half of it is packed, and the first parcels are being taken in",
    "needs": "a world that can be taken apart into pieces small enough to eat, with nothing spilled",
}
HOUSE, GOODS, NEIGHBOUR = W.TEAMS
UP = W.unit([0.0, 1.0, 0.12])
Z = W.unit(np.array([0.0, 0.0, 1.0]) - UP * 0.12)
X = np.cross(UP, Z)
OUT = W.unit(X + UP * 0.10)                                                  # the way everything is going


def at(x, y, z):
    return X * x + UP * y + Z * z


def shell(w):
    """What is still standing: a round house, blistered all over on the side that is going."""
    m = 15
    for i in range(m):
        b = math.pi * (i + 0.5) / m
        n = max(6, int(math.tau * 560 * math.sin(b) / 78))
        for j in range(n):
            f = math.tau * (j + 0.5 * (i % 2)) / n
            d = -OUT * math.cos(b) + (UP * math.cos(f) + Z * math.sin(f)) * math.sin(b)
            d = W.unit(d)
            if d @ OUT > 0.52 or d @ Z > 0.74:                               # gone already, and the front left open
                continue
            w.part = "house"
            w.plate(d * (560 + 14 * math.sin(5 * f) * math.sin(b)), d, np.cross(d, OUT), (math.tau * 560 * math.sin(b) / n * 0.9, 14, 104), W.BLUE if i % 4 == 3 else HOUSE)


def parcel(w, c, R, what, open_=None):
    """One parcel: a wrapper with a pale band and a label, and something tidy inside it."""
    a = W.unit(c)
    u, v = W.tangent_pair(a)
    ball(w, c, ((a, 1.0), (u, 1.0), (v, 1.0)), R, max(22, int((R / 17) ** 2)), "wrap", GOODS, lambda q: abs(q[1]) < 0.16, 11,
         cut=(lambda q: q[0] * float(a @ open_) + q[1] * float(u @ open_) + q[2] * float(v @ open_) > 0.35) if open_ is not None else None)
    w.part = "goods"
    if what == 0:                                                            # instructions, cut to one length and stacked
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                w.plate(c + u * i * R * 0.30 + v * j * R * 0.30, u, a, (R * 0.20, R * 0.20, R * 0.95), W.BLUE)
    elif what == 1:                                                          # an engine, folded
        for k in range(-2, 3):
            w.ring(c + a * k * R * 0.22, a, R * (0.50 - 0.05 * k * k), 11, R * 0.10, 11, W.BLUE)
    else:                                                                    # small change
        for q in W.fibonacci(11):
            w.plate(c + q * R * 0.42, q, W.tangent_pair(q)[0], (R * 0.23, R * 0.23, R * 0.23), W.BLUE)


def arms(w):
    """The neighbour: a wide wall at the far end, with folds that reach out round whatever is put in front of it."""
    c0 = OUT * 1010
    for r in range(1, 9):
        n = max(5, int(math.tau * r * 78 / 76))
        for j in range(n):
            f = math.tau * (j + 0.5 * (r % 2)) / n
            o = UP * math.cos(f) + Z * math.sin(f)
            p = c0 + o * r * 78 - OUT * (0.00062 * (r * 78) ** 2 + 30 * math.sin(3 * f + r * 0.8))
            if np.linalg.norm(p) > 1130:
                p = W.unit(p) * 1130
            w.part = "wall"
            w.plate(p, W.unit(-p), o, (70, 15, 70), W.BLUE if r % 4 == 0 else NEIGHBOUR)
    for k in range(6):                                                       # six arms, going out between the parcels and closing behind them
        f = math.tau * (k + 0.5) / 6 + math.pi / 2
        o = UP * math.cos(f) + Z * math.sin(f)
        s = np.cross(OUT, o)
        P = bend([W.unit(OUT * 0.78 + o * 0.62) * 1080, OUT * 420 + o * 960, OUT * 60 + o * 980, -OUT * 120 + o * 800 + s * 60, -OUT * 60 + o * 640 + s * 150])
        limb(w, P, (92, 66, 50, 38, 46), 7, 46, 13, "arm", NEIGHBOUR, band=5)


PLACES = []


def pack(w):
    rng = np.random.default_rng(SEED)
    spots = [(OUT * 740 + UP * 20, 190), (OUT * 420 + UP * 610 + Z * 160, 160), (OUT * 400 - UP * 620 + Z * 180, 170), (OUT * 420 + Z * 640 - UP * 60, 130),
             (OUT * 470 - Z * 620 + UP * 60, 160), (OUT * 40 + UP * 800 + Z * 260, 130), (OUT * 20 - UP * 800 + Z * 280, 126), (-OUT * 380 + UP * 700 + Z * 220, 104)]
    for i in range(400):                                                     # and the ones still blistering off the house
        if len(spots) >= 20:
            break
        d = W.unit(rng.normal(size=3))
        R = float(rng.uniform(64, 110))
        c = d * (610 + R)
        if d @ Z > 0.68 or d @ OUT > 0.40 or any(np.linalg.norm(c - q) < R + r + 26 for q, r in spots):
            continue
        spots.append((c, R))
    for k, (c, R) in enumerate(spots):
        parcel(w, c, R, k % 3, open_=W.unit(Z + W.unit(c) * 0.3) if k < 8 else None)
        a = W.unit(c)
        w.part = "label"                                                     # please take
        t = W.unit(np.cross(a, UP) + 1e-6)
        for q in (0, 1, 2):
            w.plate(c + a * (R + 22 + 20 * q), a, t, (30 - 8 * q, 9, 30 - 8 * q), NEIGHBOUR)
    PLACES[:] = [c for c, _ in spots]


def build(w):
    pack(w)
    shell(w)
    arms(w)
    rng = np.random.default_rng(SEED + 1)
    e = setting.Empty(w, Z, 300)
    for k, p in enumerate(e.places(40, 40, 120, low=480)):                   # instructions, cut up, waiting for a box
        d = W.unit(OUT + rng.normal(size=3) * 0.5)
        w.part = "goods"
        w.plate(p, W.tangent_pair(d)[0], d, (20, 20, 88), GOODS if k % 3 else W.BLUE)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 940), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "label", "goods", "wrap", "arm", "house", "wall")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 1140 - X * 60 + UP * 80, X * 110, 112),
    "arms": eye(-X * 520 + Z * 880 + UP * 330, OUT * 500, 100),
    "row": eye(OUT * 640 + Z * 800 + UP * 330, OUT * 420, 104),
    "back": eye(-Z * 1000 - X * 420 + UP * 340, X * 120, 104),
}
PARTS = {"nucleus": "Vampire", "membrane": "Bodyworks", "cytoplasm": ("Samara", "hourglass"), "sky": "Clockface"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 5, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PaperLantern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Isopod", "Mass", 4), ("Raccoon", "Charge", 2), ("Weevil", "Time", 4), ("Pelican", "Space", 2))]
HIVES = []
