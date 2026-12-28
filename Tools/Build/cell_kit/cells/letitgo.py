"""It is red, with a dent in both sides, and it is full of hands.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "letitgo"
SEED = 2730
NAME = "They Carry Four Each and They Do Not Like to Let Go"
DESCRIPTION = "There is a red one with a dent in both sides, and in it there are nearly three hundred million of the same thing, four hands folded round four bits of rust. In the lung the first hand takes hold of some air, and the other three feel it, and open. Then it goes all the way down to a toe that is running for a bus. It is warm there and a bit sour. The hands do not like it, and one lets go, and then they all do. A baby that is not born yet has better hands than its mother, and that is how it gets any."
SUBJECT = "Haemoglobin in a red blood cell, a disc with a dent on both sides, four iron haems carrying oxygen from lung to toe."
ORIGIN = {
    "maker": "a red cell, for a hundred and twenty days, and then another one",
    "today": "somewhere about the ankle",
    "needs": "a toe that is running for a bus",
}
HAND, OTHER, AIR = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def dented(w):
    """The red one it is all in: a round thing with a dent in both sides, seen from in front."""
    turn = W.unit([0.0, 0.16, -1.0])
    u, v = W.tangent_pair(turn)
    for m in range(24):
        g = math.tau * m / 24                                                # round the rim, inside out
        r = 810 + 205 * math.cos(g)
        h = 205 * math.sin(g)
        n = int(math.tau * r / 84)
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            o = u * math.cos(f) + v * math.sin(f)
            p = o * r + turn * (h - 230)
            q = W.unit(o * math.cos(g) + turn * math.sin(g))
            if fits(p, 480, 1130):
                w.part = "skin"
                w.plate(p, q, np.cross(turn, o), (50, 9, 78), AIR if (i + m) % 9 == 0 else W.BLUE)


def hands(w):
    """Four hands round four bits of rust. Two of them have some air, one is thinking about it, and one has let go."""
    for k, (x, y) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
        c = np.array([500.0 * x, 335.0 * y + 40, -520.0])
        dom = HAND if k in (0, 3) else OTHER
        inn = W.unit(-c * [1, 1, 0.0])                                       # the way that the palm faces
        n = np.array([0, 0, -1.0])
        side = np.cross(inn, n)
        loose = (0.0, 0.12, 0.55, 1.0)[k]
        palm = c - inn * 90
        for i in range(-2, 3):
            for j in range(-2, 3):
                w.part = "palm"
                w.plate(palm + inn * 42 * i + side * (42 + 4 * i) * j + n * 4 * j * j, W.unit(n - 0.10 * j * side), inn, (40, 26, 40), dom if (i + j) % 4 else W.BLUE)
        T.limb(w, [palm - inn * 120, palm - inn * 270], 58, dom, 36)
        for i in range(4):                                                   # four fingers, folded as far as they are folded
            s = side * (-1.5 + i)
            b = palm + inn * 122 + s * 50
            d = W.unit(inn + s * (0.10 + 0.22 * loose) + n * 0.9 * (1 - loose))
            m = b + d * (92 + 16 * (i in (1, 2)))
            e = m + W.unit(inn * (loose - 0.45) + s * 0.10 * loose + n * (1.0 - 0.9 * loose)) * 84
            T.limb(w, [b, m, e], 21, dom, 28, lambda t: 1.1 - 0.3 * t)
        hand = 1 if k in (0, 3) else -1
        b = palm - inn * 30 + side * 112 * hand
        m = b + W.unit(inn * 0.8 + side * hand * (0.35 + 0.6 * loose) + n * 0.7 * (1 - loose)) * 92
        T.limb(w, [b, m, m + W.unit(inn * 0.9 - side * hand * (0.6 - 0.9 * loose) + n * 0.5 * (1 - loose)) * 74], 25, dom, 29, lambda t: 1.1 - 0.3 * t)
        rust = palm + n * 44                                                 # the rust: a flat square ring with a dot in it
        for i in range(-1, 2):
            for j in range(-1, 2):
                w.part = "rust"
                w.plate(rust + inn * 29 * i + side * 29 * j, n, inn, (26, 20 if i or j else 40, 26), W.BLUE if i or j else AIR)
        a = rust + n * 62 if k < 2 else rust + inn * 300 + n * 40 + side * 60
        if k != 2:
            for e in (-1, 1):                                                # the air: two together, always
                T.ball(w, a + side * 31 * e, 33, UP, lambda o: AIR, 21, 11)


def crowd(w):
    """And there are nearly three hundred million more of them."""
    for i, q in enumerate(W.fibonacci(230)):
        if q[2] < 0.12:
            continue
        c = q * (900 + 90 * math.sin(2.1 * i))
        t = W.tangent_pair(W.fibonacci(230)[(i * 37) % 230])
        for a in (-1, 1):
            for b in (-1, 1):
                p = c + t[0] * 27 * a + t[1] * 27 * b
                if fits(p, far=1130):
                    w.part = "crowd"
                    w.plate(p, np.cross(t[0], t[1]), t[0], (48, 34, 48), HAND if a * b > 0 else OTHER)


def toe(w):
    """The toe, a long way down."""
    c = np.array([0.0, -860.0, -430.0])
    for i in range(5):
        r = (74, 52, 48, 43, 37)[i]
        p = c + np.array([-190.0 + (0, 128, 222, 312, 392)[i], -10 * i, 6.0 * i])
        T.limb(w, [p + np.array([0, 20.0, 190]), p + np.array([0, 0, 10.0])], r, AIR, 34)
        T.ball(w, p + np.array([0, 0, -16.0]), r * 1.04, np.array([0, 0, -1.0]), lambda o: AIR, 26, 11)
        for j in (-1, 0, 1):
            w.part = "nail"
            w.plate(p + np.array([r * 0.36 * j, r * 1.02 + 8, -28.0]), W.unit([0.3 * j, 1, -0.3]), [0, 0, 1], (r * 0.33, 10, r * 0.8), W.BLUE)


def build(w):
    hands(w)
    toe(w)
    dented(w)
    crowd(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "rust", "palm", "nail", "skin", "crowd")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1130], [0, 0, 0], 112),
    "hand": eye([-100, 330, -1040], [-480, 370, -480], 92),
    "let go": eye([120, -200, -1090], [480, -300, -480], 96),
    "ring": eye([-620, 160, -760], [260, 0, 200], 108),
}
PARTS = {"nucleus": "Itwentineasilyenough", "membrane": "Hospital", "cytoplasm": ("Redrag", "streams"), "sky": "Gullet"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Lantern", "Charge", 4), ("Moth", "Space", 3), ("Kitten", "Mass", 3), ("Hare", "Time", 3))]
HIVES = []
