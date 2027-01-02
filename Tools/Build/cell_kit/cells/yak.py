"""A yak, which is a tent with a cow in it, and the core indoors.

It has never been to a barber. The hair goes nearly to the ground on every side.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "yak"
SEED = 1059
NAME = "Room for One More Under Here"
DESCRIPTION = "It is blowing hard, and a yak has stood still so that something can come in under it. The hair hangs down all the way round like curtains, and on this side they are parted. Go in and round the core where it is warm. Then come out, go up the shaggy shoulder, and take the horns one at a time."
PARTS = {"nucleus": "Threeofthem", "membrane": "Wildwest", "cytoplasm": ("Luck", "streams"), "sky": "Nursery"}
ORIGIN = {
    "maker": "a living yak on a high pass, and the small birds that ride on it",
    "today": "shelter is a place, and it stays where it is",
    "needs": "shelter that walks: a creature with a space beneath it where the wind does not reach and small things are left alone, and which now and then moves on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HAIR, INSIDE, HORN = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def beast(w):
    b = tube(w, (at(-700, 470, 0), at(-420, 700, 0), at(60, 800, 0), at(440, 860, 0), at(700, 640, 40)), [(0, 150), (0.3, 250), (0.7, 270), (1, 170)], [(0, 130), (0.3, 190), (0.7, 230), (1, 170)], 18, 60,
             lambda s, f, i, q: ("back", W.BLUE if (3 * i + q) % 9 == 0 else HAIR), back=Y, lo=640, hi=890, thick=7)
    rng = np.random.default_rng(3)
    for m in (1, -1):                                                      # the long hair: a row of locks down either side
        n = 27
        for i in range(n):
            x = -740 + 1420 * (i + 0.5) / n
            j = rng.uniform(-1, 1)
            top = at(x, 660 - 0.00022 * x * x, m * 250)
            if m > 0:                                                      # near side, parted like a curtain
                side = 1 if x > -20 else -1
                pull = max(0.0, 1 - abs(x + 20) / 640)
                xm, xb = x + side * 330 * pull, x + side * 470 * pull
            else:
                xm = xb = x * 1.04
            P = (top, at(x * 0.98, 520, m * 560), at(xm, 60, m * 700), at(xb, -480 + 26 * j, m * 610), at(xb * 1.02, -690 + 50 * j, m * 560))
            R = W.resample(np.array([hold(p, 520, 1115) for p in B.bezier(P, 40)]), 58)
            nn = [W.unit(Z * m + W.unit(p) * 0.3) for p in R]
            for k_, p in enumerate(R[1:-1]):
                g = W.unit(R[k_ + 2] - R[k_])
                w.part = "lock" if m > 0 else "far lock"
                w.plate(p, W.unit(nn[k_ + 1] + X * 0.25 * (-1) ** i), g, (47 * (1.12 - 0.35 * k_ / len(R)), 7, 53), W.BLUE if (i * 2 + k_) % 13 == 0 else HAIR if m > 0 else INSIDE)
    for x in (-560, 470):                                                  # four feet
        for m in (-1, 1):
            tube(w, (at(x, -560, m * 300), at(x, -720, m * 310), at(x + 10, -880, m * 320)), [(0, 74), (0.7, 60), (1, 84)], [(0, 74), (0.7, 60), (1, 84)], 6, 40, lambda s, f, i, q: ("foot", HORN if i > 3 else INSIDE), back=X, lo=560, hi=1060, thick=34)
    tube(w, (at(560, 700, 260), at(600, 560, 560), at(550, 330, 690)), [(0, 190), (1, 140)], [(0, 150), (1, 120)], 8, 50, lambda s, f, i, q: ("neck", W.BLUE if (3 * i + q) % 9 == 0 else HAIR), back=Y, lo=560, hi=980, thick=8)
    # the head, carried low, looking round at whoever has come in
    h = at(530, 150, 690)
    g = W.unit(at(-0.10, -0.25, 0.95))
    o = W.unit(Y - g * (Y @ g))
    s_ = np.cross(o, g)
    w.part = "head"
    ball(w, h, (s_, o, g), (160, 160, 130), 190, (45, 20, 45), lambda q, d: W.BLUE if q % 10 == 0 else HAIR)
    w.part = "muzzle"
    ball(w, hold(h + g * 128 - o * 96, 480, 1080), (s_, o, g), (112, 88, 74), 70, (36, 20, 36), lambda q, d: W.BLUE if q % 8 == 0 else INSIDE)
    for m in (-1, 1):
        w.part = "nostril"
        w.ring(hold(h + g * 206 - o * 84 + s_ * m * 48, 480, 1140), g, 24, 18, 24, 16, HORN, face="axis")
        w.part = "eye"
        e = h + s_ * m * 112 + g * 104 + o * 48
        n_ = W.unit(s_ * m * 0.7 + g)
        w.ring(e, n_, 40, 26, 32, 14, HORN, face="axis")
        w.plate(e + n_ * 6, n_, o, (38, 28, 38), W.BLUE)
        H = (h + s_ * m * 96 + o * 100, h + s_ * m * 340 + o * 70 - g * 40, h + s_ * m * 400 + o * 290 - g * 130, h + s_ * m * 240 + o * 440 - g * 200)
        R = W.resample(np.array([hold(p, 480, 1128) for p in B.bezier(H, 36)]), 38)
        for q in range(3):
            f = q * math.tau / 3
            v = W.unit(o * math.cos(f) + g * math.sin(f))
            w.part = "horn"
            w.rod([p + v * 26 * (1.1 - 0.9 * i / len(R)) for i, p in enumerate(R)], 50, 44, 35, HORN, normal=v, taper=lambda t: 1.2 - 0.85 * t)
        w.part = "ear"
        w.rod([hold(h + s_ * m * (130 + L) + o * (40 - 0.25 * L), 480, 1130) for L in (20, 56, 92)], 46, 20, 33, HAIR, normal=g, taper=lambda t: 1.1 - 0.5 * t)
    for i in range(12):                                                    # fringe and beard
        x = -110 + 20 * i
        w.part = "fringe"
        w.rod([hold(h + s_ * x + o * (128 - L) + g * (96 + 0.35 * L), 480, 1125) for L in (0, 40)] if i % 2 else [hold(h + s_ * x * 0.8 - o * (120 + L) + g * 70, 480, 1125) for L in (0, 42, 84, 126)], 30, 16, 37, HORN if i % 2 else HAIR, normal=g)
    # a tail like a fly whisk
    for i in range(9):
        a = i / 9 * math.tau
        v = at(0, math.sin(a), math.cos(a))
        P = (at(-740, 520, 0) + v * 24, at(-1000, 420, 60) + v * 40, at(-1010, 40, 120) + v * 90, at(-920, -360, 160) + v * 60)
        w.part = "tail"
        w.rod(W.resample(np.array([hold(p, 560, 1125) for p in B.bezier(P, 30)]), 52), 40, 18, 47, W.BLUE if i % 4 == 0 else HAIR, normal=X, taper=lambda t: 0.7 + 0.6 * t)


def pass_(w):
    """Stones on the way over, and snow in the lee of them."""
    for q, d in enumerate(W.fibonacci(420)):
        p = d * 1080
        if d @ Y < -0.80:
            w.part = "stone"
            w.plate(p, d, W.unit(np.cross(d, X + Z * math.sin(q))), (92, 26 + 8 * (q % 3), 92), INSIDE if q % 3 == 1 else W.BLUE)


def build(w):
    beast(w)
    pass_(w)
    B.first(w, "eye", "nostril", "horn", "muzzle", "fringe", "ear", "head", "neck", "foot", "lock", "tail", "back", "far lock", "stone")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 40, 0).tolist(), "fov": 120},
    "face": {"pos": at(300, 60, 1130).tolist(), "target": at(530, 200, 600).tolist(), "fov": 100},
    "inside": {"pos": at(160, -420, 560).tolist(), "target": at(-80, 160, -200).tolist(), "fov": 116},
    "back": {"pos": at(-820, 760, 460).tolist(), "target": at(200, 520, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Edelweiss", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "WindPine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("MuskOx", "Mass"), ("Siskin", "Time"), ("Vulture", "Charge"), ("Hare", "Space"))]
HIVES = []
