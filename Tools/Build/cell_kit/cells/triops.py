"""A tadpole shrimp in a puddle in the desert, with the core under its shield.

The puddle was not there on Monday. It will not be there next Monday either.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "triops"
SEED = 1131
NAME = "It Has Waited Years for This Puddle"
DESCRIPTION = "Its egg lay in the dust for twenty years and was trodden on by camels. Then it rained. It has about two weeks, to hatch and eat and grow up and lay some eggs, before the sun drinks the lot, and it is not wasting any of them. It has three eyes and more legs than anybody has the patience for. The core is under the shield with the legs. Go in at the back where the tail comes out, along the legs, and out under the eyes."
PARTS = {"nucleus": "Stingtail", "membrane": "Caravan", "cytoplasm": ("Croaking", "streams"), "sky": "Umbrellas"}
ORIGIN = {
    "maker": "a living tadpole shrimp the week after the rain",
    "today": "a creature dies when its water does",
    "needs": "a creature that can wait for years as a speck of dust, and does everything it has to in the fortnight that it rains",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TAIL, LEG, SHIELD = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


F = W.unit(at(0.93, 0.18, 0.32))                                          # the way it swims
U = W.unit(at(-0.20, 0.97, 0.02) - F * (at(-0.20, 0.97, 0.02) @ F))
S_ = np.cross(U, F)
C = U * 60


def dome(a, c):
    """The shield. c is 0 at the top and 1 at the hem; a goes round from the front, with a notch at the back."""
    th = c * 1.26
    L = 830 if math.cos(a) > 0 else 850
    return C + (F * math.cos(a) * L + S_ * math.sin(a) * 760) * math.sin(th) + U * (690 * math.cos(th) - 40)


def shield(w):
    rows = 15
    for j in range(rows):
        c = (j + 0.6) / rows
        n = max(6, int(math.tau * 780 * math.sin(c * 1.26) / 86))
        for q in range(n):
            a = (q + 0.5 * (j % 2)) / n * math.tau
            back = abs(math.remainder(a - math.pi, math.tau))
            if c > 0.62 and back < 0.55 * (c - 0.62) / 0.38 + 0.05:
                continue
            p = dome(a, c); g = W.unit(dome(a, c + 0.02) - p); t = W.unit(dome(a + 0.02, c) - dome(a - 0.02, c))
            wide = np.linalg.norm(dome(a + math.pi / n, c) - dome(a - math.pi / n, c))
            w.part = "shield"
            w.plate(hold(p, 480, 1130), W.unit(np.cross(t, g)), g, (wide * 0.87, 9, 1.26 * 780 / rows * 0.86), W.BLUE if j in (5, 10) and q % 2 else SHIELD)
    for q in range(62):                                                    # the hem
        a = (q + 0.5) / 62 * math.tau
        if abs(math.remainder(a - math.pi, math.tau)) < 0.58:
            continue
        w.part = "hem"
        w.plate(hold(dome(a, 1.03), 480, 1134), U, W.unit(dome(a + 0.02, 1.03) - dome(a - 0.02, 1.03)), (40, 24, 66), W.BLUE if q % 2 else SHIELD)
    R = [hold(dome(math.pi, c) + U * 26, 480, 1130) for c in np.linspace(0.02, 0.60, 13)]
    w.part = "keel"
    w.rod(W.resample(np.array(R), 44), 36, 40, 42, TAIL, normal=U)
    for m, a, c in ((1, 0.26, 0.80), (-1, 0.26, 0.80), (0, 0.0, 0.62)):    # three
        k = 100 if m else 54
        e = hold(dome(a * m, c) + W.unit(dome(a * m, c)) * 40, 480, 1060)
        o = W.unit(e)
        s1 = W.unit(np.cross(o, S_)); s2 = np.cross(o, s1)
        w.part = "eye"
        ball(w, e, (s1, s2, o), (k * 1.3, k, k * 0.7), 46 if m else 18, (46 if m else 30, 24, 46 if m else 30), lambda q, d: W.BLUE if d[2] > 0.72 else TAIL, keep=lambda d: d[2] > -0.2)


def tail(w):
    P = [C - F * 560 + U * 190, C - F * 800 + U * 60, C - F * 960 - U * 240, C - F * 800 - U * 560, C - F * 480 - U * 780]
    b = B.Body(B.path([hold(p, 560, 1050) for p in B.bezier(P, 60)]), [(0, 128), (0.5, 98), (1, 64)], [(0, 110), (0.5, 86), (1, 58)], back=S_)
    skin(w, b, 26, 40, 30, lambda s, f, i, q: ("tail", W.BLUE if i % 3 == 2 else TAIL))
    e = P[-1]
    for m in (-1, 1):                                                      # and a fork, as long again
        Q = [e, e + F * 260 - U * 110 + S_ * m * 90, e + F * 620 - U * 60 + S_ * m * 330, e + F * 980 + U * 190 + S_ * m * 480]
        w.part = "fork"
        w.rod(W.resample(np.array([hold(p, 620, 1120) for p in B.bezier(Q, 60)]), 38), 34, 32, 36, lambda i, *_: W.BLUE if i % 3 == 2 else TAIL, normal=U, taper=lambda t: 1.5 - 1.0 * t)


def legs(w):
    """Nobody has the patience."""
    n = 21
    for i in range(n):
        x = 470 - 960 * i / (n - 1)
        for m in (-1, 1):
            r = C + F * x + S_ * m * 90 + U * 300
            y0 = math.sqrt(max(1.0, 560 ** 2 - x * x))
            for j in range(6):
                t = (j + 0.5) / 6
                th = 0.30 + 1.42 * t * (1.0 if m > 0 else 1.0)
                rad = 520 + 34 * math.sin(i * 0.8 + j * 0.5)
                ax = min(0.92, abs(x) / 560) * (1 if x > 0 else -1)
                q = math.sqrt(1 - ax * ax)
                front = (S_ * m) @ Z > 0
                if front and t > 0.42:
                    continue
                p = F * ax * rad + (U * math.cos(th) + S_ * m * math.sin(th)) * q * rad
                o = W.unit(p)
                g = W.unit(-U * math.sin(th) + S_ * m * math.cos(th))
                w.part = "leg"
                w.plate(hold(p, 486, 1100), W.unit(np.cross(g, o) + o * 0.35), g, (74 - 26 * t, 16, 1.42 * rad / 6 * 0.82), W.BLUE if j == 5 or (i % 5 == 4 and j == 2) else LEG)
    for m in (-1, 1):                                                      # and three long ones each side to feel with
        for j in range(3):
            P = [C + F * 520 + S_ * m * 240 - U * 60, C + F * 760 + S_ * m * (300 + 50 * j) - U * (170 + 70 * j), C + F * (900 - 240 * j) + S_ * m * (400 + 40 * j) - U * (420 + 130 * j), C + F * (760 - 420 * j) + S_ * m * (330 + 40 * j) - U * (760 + 70 * j)]
            w.part = "feeler"
            w.rod(W.resample(np.array([hold(p, 560, 1120) for p in B.bezier(P, 50)]), 38), 26, 24, 36, lambda i, *_: W.BLUE if i % 4 == 3 else LEG, normal=U, taper=lambda t: 1.4 - 0.8 * t)


def build(w):
    shield(w)
    legs(w)
    tail(w)
    B.first(w, "eye", "keel", "tail", "hem", "fork", "shield", "leg", "feeler")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "eyes": {"pos": at(980, 560, 520).tolist(), "target": at(500, 420, 120).tolist(), "fov": 102},
    "under": {"pos": at(420, -760, 760).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
    "back": {"pos": at(-900, 520, -480).tolist(), "target": at(-120, 120, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clubmoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Llareta", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Triops", "Mass"), ("Backswimmer", "Charge"), ("Copepod", "Time"), ("Egret", "Space"))]
HIVES = []
