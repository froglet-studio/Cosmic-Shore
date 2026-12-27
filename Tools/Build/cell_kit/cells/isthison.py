"""A microphone from inside, with the core for the button in the middle: a round cage of wire, a thin skin with a coil on the back, and a word on its way in.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "isthison"
SEED = 1987
NAME = "Is This On"
DESCRIPTION = "One two. One two. Somebody has tapped it, and the whole hall has gone ow. The core is in the middle of the microphone, behind the wire, with a skin in front of it that is thinner than a crisp packet. What comes in through the wire is only air, a push and then a gap and then a push. The skin moves with it, no further than the width of a hair, and there is a coil on the back, and a magnet, and that is the whole trick. Come in with the next word and go through the skin. It is the best man. He has got some cards. He has dropped the cards. He has said that he was not going to tell this one. You could still stop it. You are right there."
ORIGIN = {
    "maker": "a man who does weddings and discos",
    "today": "he has started with the dictionary definition of marriage",
    "needs": "a road that a word could come down, one push after another",
}
WIRE, WORD, COIL = W.TEAMS
AX = W.unit([-0.42, 0.40, 0.82])
S = W.unit(np.cross([0.0, 1.0, 0.0], AX))
T = np.cross(AX, S)
UP = np.array([0.0, 1.0, 0.0])


def at(a, r, h=0.0):
    return (S * math.cos(a) + T * math.sin(a)) * r + AX * h


def ok(p, lo=448, hi=1130):
    return lo < np.linalg.norm(p) < hi


def front(d):
    """The part of the cage that has been taken away, towards the first view and a little below it."""
    v = W.unit([0.10, 0.02, 1.0])
    return float(d @ v) > 0.70


def cage(w):
    """The wire: strands going both ways over a ball, one over and one under, and the flat band round its waist."""
    R = 800.0
    for way in (0, 1):
        for k in range(-8, 9):
            t = k / 9 * 1.16                                                 # each strand is a slice of the ball
            for i in range(60):
                f = math.tau * (i + 0.5) / 60
                x = math.sin(t)
                y, z = math.cos(t) * math.cos(f), math.cos(t) * math.sin(f)
                d = S * x + T * y + AX * z if way == 0 else T * x + S * y + AX * z
                if float(d @ AX) < -0.10 or front(d):
                    continue
                over = 11 * (1 if (k + i // 2 + way) % 2 else -1)
                e = -S * 0 + (T * -math.sin(f) + AX * math.cos(f) if way == 0 else S * -math.sin(f) + AX * math.cos(f))
                p = d * (R + over)
                if ok(p):
                    w.part = "wire"
                    w.plate(p, d, e, (22, 12, math.tau * R * math.cos(t) / 60 * 0.95), W.BLUE if k % 4 == 0 else WIRE)
    for i in range(3):
        for j in range(74):
            a = math.tau * (j + 0.5 * (i % 2)) / 74
            p = at(a, 836 - 6 * abs(i - 1), -130 - 62 * i)
            if ok(p) and not front(W.unit(p)):
                w.part = "band"
                w.plate(p, at(a, 1.0), AX, (65, 7, 58), W.BLUE if i == 1 else WIRE)


def skin(w):
    """The skin: a shallow dome in front of the core with creases round its edge, bent by the word that is going through it."""
    for i in range(9):
        r = 250 + 47 * i
        m = int(math.tau * r / 62)
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            h = 470 - 0.00034 * r * r + 20 * math.cos(3 * a) * (r / 620) ** 2 + (15 if i > 5 and i % 2 else 0)
            p = at(a, r, h)
            if ok(p) and not front(W.unit(p)):
                w.part = "skin"
                w.plate(p, W.unit(AX + at(a, 0.00068 * r)), at(a, 1.0), (math.tau * r / m * 0.92, 7, 43), W.BLUE if i % 3 == 0 else WORD)


def coil(w):
    """The coil on the back of the skin, turn upon turn, and the round magnet that it sits in, then the stem and its lead."""
    for i in range(12):
        for j in range(50):
            a = math.tau * (j + 0.5 * (i % 2)) / 50
            p = at(a, 512, 240 - 34 * i)
            if ok(p) and not (front(W.unit(p)) and i > 2):
                w.part = "coil"
                w.plate(p, at(a, 1.0), np.cross(AX, at(a, 1.0)), (27, 16, math.tau * 512 / 50 * 0.95), W.BLUE if i in (0, 11) else COIL)
    for i in range(4):
        for j in range(40):
            a = math.tau * (j + 0.5 * (i % 2)) / 40
            p = at(a, 624, -40 - 78 * i)
            if ok(p) and not front(W.unit(p)):
                w.part = "magnet"
                w.plate(p, at(a, 1.0), AX, (90, 10, 72), WIRE if i % 2 else W.BLUE)
    for i in range(11):
        r = 330 - 9 * i
        for j in range(17):
            a = math.tau * (j + 0.5 * (i % 2)) / 17
            p = at(a, r, -420 - 62 * i)
            if ok(p):
                w.part = "stem"
                w.plate(p, at(a, 1.0), AX, (math.tau * r / 17 * 0.92, 6, 58), W.BLUE if i in (3, 7) else WIRE)


def word(w):
    """The word: sheets of pushed air, one behind the next, each a cap of short strokes with the shape of a voice in it."""
    c = AX * 1500
    rng = np.random.default_rng(SEED)
    for q, r in enumerate((560, 626, 706, 772)):
        for i in range(5):
            th = 0.09 + 0.105 * i + 0.012 * q
            m = int(math.tau * r * math.sin(th) / 58)
            for j in range(m):
                a = math.tau * (j + 0.5 * (i % 2)) / m
                rr = r + 20 * math.sin(4 * a + 1.3 * q) * math.sin(9 * th)
                d = -AX * math.cos(th) + (S * math.cos(a) + T * math.sin(a)) * math.sin(th)
                p = c + d * rr
                if ok(p, 860) and not front(W.unit(p)):
                    w.part = "word"
                    w.plate(p, d, np.cross(AX, d), (30, 18, 50), WORD if (i + q) % 3 else W.BLUE)
    for k in range(260):                                                     # and what else gets in: crumbs, breath, somebody's icing
        d = W.unit(rng.normal(size=3))
        p = d * rng.uniform(880, 1110)
        if front(d):
            continue
        n = W.unit(rng.normal(size=3))
        z = rng.uniform(12, 26)
        w.part = "crumb"
        w.plate(p, n, W.tangent_pair(n)[0], (z, z * 0.5, z * 1.2), COIL)


def build(w):
    coil(w)
    skin(w)
    cage(w)
    word(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "coil", "skin", "magnet", "wire", "band", "stem", "word", "crumb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([110, 30, 1140], [0, 0, 0], 116),
    "skin": eye(at(-0.75, 700, 640), at(2.0, 300, 330), 104),
    "coil": eye([460, -300, 900], [-60, 40, 0], 100),
    "behind": eye(-AX * 960 + S * 540, UP * 0, 114),
}
PARTS = {"nucleus": "Moire", "membrane": "Suits", "cytoplasm": ("Filament", "layers"), "sky": "Robots"}
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Cicada", "Time", 4), ("Starling", "Space", 4), ("Penguin", "Mass", 2), ("Moth", "Charge", 3))]
HIVES = []
