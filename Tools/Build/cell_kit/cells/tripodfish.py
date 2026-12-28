"""A tripod fish standing on the bottom of the sea on its three long legs, with the core between them.

They are not legs. Nobody has told it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tripodfish"
SEED = 1135
NAME = "It Does Not Go Out to Eat"
DESCRIPTION = "It lives at the bottom, where there is nothing to look at, so it hardly has eyes. It stands on the ends of two fins and its tail, as high off the mud as it can get, with its face into the current, and holds out its hands. Whatever comes along bumps into them. It has been standing in the same place since about Easter. The core has drifted in underneath. Go round between the legs, and up past its hands, and try not to bump into them."
PARTS = {"nucleus": "Anglerfish", "membrane": "Walkingtown", "cytoplasm": ("Seabed", "layers"), "sky": "Curlytails"}
ORIGIN = {
    "maker": "a living tripod fish three miles down",
    "today": "a creature that hunts has to swim about",
    "needs": "a creature that stands still on stilts with its hands out, and lets the sea bring things",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FISH, MUD, STILT = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b




def fish(w):
    P = [at(-560, 560, -40), at(-300, 650, 0), at(40, 720, 40), at(330, 730, 70), at(560, 690, 100)]
    b = B.Body(B.path([hold(p, 560, 1000) for p in B.bezier(P, 60)]), [(0, 36), (0.3, 84), (0.7, 126), (0.9, 122), (1, 92)], [(0, 52), (0.3, 100), (0.7, 142), (0.9, 128), (1, 84)], back=Y)
    skin(w, b, 32, 42, 17, lambda s, f, i, q: ("body", W.BLUE if i % 5 == 4 else FISH))
    e = b.path(1.0); F = W.unit(b.path(1.0) - b.path(0.97)); V = W.unit(Y - F * (Y @ F)); S_ = np.cross(V, F)
    for dn, L in ((1, 3), (-1, 5)):                                        # a mouth that sticks out underneath
        for j in range(L):
            for q in range(5):
                f = (q - 2) / 2
                w.part = "jaw"
                w.plate(hold(e + F * (24 + 36 * j) + V * dn * (54 - 5 * j) - V * 18 + S_ * f * (88 - 13 * j), 480, 1134), V, F, (38 - 5 * j, 22, 33), W.BLUE if j == L - 1 else FISH)
    for m in (-1, 1):
        w.part = "eye"
        q = b.at(0.93, m * 1.0, 16)
        w.plate(hold(q, 480, 1134), b.out(0.93, m * 1.0), F, (30, 24, 34), STILT)
        r = b.at(0.80, m * 1.25, 10)
        for k in range(9):                                                 # its hands
            f = (k - 4) / 4
            Q = [r, r + at(60 + 40 * abs(f), 90, 150 * m) + Y * 60 * f, r + at(190, 150 + 230 * f, 300 * m), at(560 + 40 * math.cos(f), 700 + 250 * f, (560 - 60 * f * f) * m) + X * 160]
            w.part = "ray"
            w.rod(W.resample(np.array([hold(p, 560, 1115) for p in B.bezier(Q, 50)]), 38), 20, 18, 36, lambda i, *_: W.BLUE if i % 6 == 5 else FISH, normal=Z, taper=lambda t: 1.6 - 1.0 * t)
    for part, s0, up, n, L in (("back fin", 0.52, 1, 9, 210), ("belly fin", 0.24, -1, 7, 150)):
        for k in range(n):
            s = s0 - 0.028 * k
            r = b.at(s, 0 if up > 0 else math.pi, 6)
            d = W.unit(Y * up - X * (0.45 + 0.07 * k))
            LL = L * (1 - 0.07 * k)
            w.part = part
            w.rod([hold(r + d * (LL * (j + 0.5) / 4), 490, 1134) for j in range(4)], 34, 12, LL / 4 * 0.9, W.BLUE if k % 3 == 1 else FISH, normal=Z)
    return b


def stilts(w, b):
    feet = []
    for m in (-1, 1):
        r = b.at(0.62, math.pi - m * 0.7, 6)
        f = at(600, -850, 330 * m)
        Q = [r, r + at(120, -70, 170 * m), at(690, 160, 380 * m), at(650, -400, 360 * m), f]
        feet.append((Q, 60))
    r = b.path(0.02)
    feet.append(([r, r + at(-150, -80, 0), at(-840, 100, -60), at(-760, -440, -40), at(-660, -800, -20)], 64))
    for Q, k in feet:
        R = W.resample(np.array([hold(p, 560, 1085) for p in B.bezier(Q, 90)]), 40)
        w.part = "stilt"
        w.rod(R, k, k * 0.85, 39, lambda i, *_: W.BLUE if i % 5 == 4 else STILT, normal=Z, taper=lambda t: 1.35 - 0.55 * t)
        e = R[-1]
        for j in range(6):                                                 # a soft end, so as not to sink
            a = j / 6 * math.tau
            d = W.unit(X * math.cos(a) + Z * math.sin(a) - Y * 0.25)
            w.part = "foot"
            w.plate(hold(e + d * 52 - Y * 14, 500, 1130), W.unit(Y + d * 0.3), d, (44, 24, 72), STILT if j % 2 else W.BLUE)
    for j in range(5):                                                     # the top half of its tail, which is only a tail
        d = W.unit(-X + Y * (0.95 - 0.28 * j))
        w.part = "tail"
        w.rod([hold(r + d * (30 + 50 * q), 500, 1134) for q in range(5 - j // 2)], 42, 14, 46, W.BLUE if j % 2 else FISH, normal=Z)


def mud(w):
    """It has been raining dust here for a very long time."""
    for i in range(34):
        for q in range(13):
            x = (i - 16.5) * 58; z = (q - 6) * 116 + 26 * math.sin(i * 0.6)
            y = -905 - 24 * math.sin(i * 0.9 + 0.5 * math.sin(q * 0.8)) + 0.00018 * (x * x + z * z)
            rr = math.sqrt(x * x + y * y + z * z)
            if rr > 1118 or (i * 5 + q * 7) % 17 == 0:
                continue
            sl = -24 * 0.9 / 58 * math.cos(i * 0.9 + 0.5 * math.sin(q * 0.8))
            w.part = "mud"
            w.plate(at(x, y, z), W.unit(Y - X * sl), Z, (49, 15, 104), W.BLUE if math.sin(i * 0.9 + 0.5 * math.sin(q * 0.8)) < -0.75 else MUD)
    for k in range(9):                                                     # tracks somebody left
        c = at(-420 + 95 * k, -868, -330 + 52 * math.sin(k * 1.1))
        if np.linalg.norm(c) < 1100:
            w.part = "track"
            w.plate(c, Y, X, (40, 34, 52), W.BLUE)


def build(w):
    b = fish(w)
    stilts(w, b)
    mud(w)
    B.first(w, "eye", "jaw", "stilt", "foot", "body", "ray", "tail", "back fin", "belly fin", "track", "mud")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(860, 520, 900).tolist(), "target": at(520, 680, 120).tolist(), "fov": 100},
    "legs": {"pos": at(420, -560, 960).tolist(), "target": at(0, -300, 0).tolist(), "fov": 112},
    "back": {"pos": at(-1000, 460, -420).tolist(), "target": at(0, 100, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPen", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GhostBells", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Brittlestar", "Mass"), ("Copepod", "Charge"), ("Isopod", "Time"), ("Dumbo", "Space"))]
HIVES = []
