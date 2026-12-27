"""A very small one is being born, and it is the same age as its mother, and there will be another in twenty minutes.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "twentyminutes"
SEED = 2745
NAME = "By Tomorrow Night There Would Be More of Them Than Us"
DESCRIPTION = "It gets a bit longer. It has one long loop to copy out, and it begins on the next copy before it has done with this one, so that its granddaughter is already begun. Then it puts a belt on, round the middle, and pulls it in, and there are two. Neither of them is the old one. It takes twenty minutes. If there was enough to eat then by tomorrow night they would weigh as much as the world. There never is enough to eat. There is one scar on it, at the end, and if you count those you can tell who is older after all."
SUBJECT = "A bacterium dividing in two, binary fission, copying its loop of DNA, with a ring pulling tight round its middle."
ORIGIN = {
    "maker": "its mother, who is also it",
    "today": "minute nineteen",
    "needs": "breakfast",
}
SKIN, LOOP, BELT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
HALF, R = 470.0, 610.0
X = W.unit([0.97, 0.16, -0.12])
U = W.unit(np.cross([0, 0, 1.0], X))
V = np.cross(X, U)


def door(p):
    """The window that has been left in the side of each half."""
    return p[2] < -330 and abs(p[1]) < 330 and abs(p[0]) < 820


def skin(w):
    """The two halves, each of them round at its old end, with a scar on it, and pulled in where the belt is."""
    for s in (-1, 1):
        c = X * HALF * s
        for m in range(26):
            a = math.pi * (m + 0.5) / 26                                     # from the old end to the middle
            x = math.cos(a) * R
            if x < -HALF + 6:
                continue
            r = math.sin(a) * R
            n = max(5, int(math.tau * r / 70))
            for i in range(n):
                f = math.tau * (i + 0.5 * (m % 2)) / n
                o = U * math.cos(f) + V * math.sin(f)
                q = X * s * math.cos(a) + o * math.sin(a)
                p = c + q * R
                if door(p) or not fits(p, 440, 1130):
                    continue
                scar = m in (2, 4)
                w.part = "scar" if scar else "skin"
                w.plate(p, q, np.cross(q, W.unit(np.cross(q, X))), (math.tau * r / n - 6, 26 if scar else 12, 66), BELT if scar else SKIN if (i + 2 * m) % 5 < 3 else W.BLUE)
                if (i * 5 + m * 3) % 11 == 0 and fits(p + q * 48, 440, 1140):   # short hairs
                    w.part = "hair"
                    w.plate(p + q * 46, W.tangent_pair(q)[0], q, (8, 8, 62), W.BLUE)


def belt(w):
    """The belt, being pulled in."""
    r0 = math.sqrt(R * R - HALF * HALF)
    for m in range(3):
        r = r0 + 54 + 30 * m
        n = 54
        for i in range(n):
            f = math.tau * (i + 0.33 * m) / n
            o = U * math.cos(f) + V * math.sin(f)
            for s in ((0,) if m == 1 else (-1, 1)):
                p = o * r + X * s * (25 + 13 * m)
                if fits(p, 440, 1130):
                    w.part = "belt"
                    w.plate(p, o, np.cross(X, o), (22, 24, math.tau * r / n - 6), BELT if (i // 3 + m) % 4 else W.BLUE)


def loops(w):
    """The one long loop, and the copy of it, and in each of them the next one already begun."""
    for s in (-1, 1):
        c = X * (HALF + 90) * s
        last = None
        for i in range(330):
            t = math.tau * i / 330
            g = np.array([math.sin(7 * t) * (0.62 + 0.3 * math.cos(3 * t)), math.cos(5 * t) * 0.92, math.sin(4 * t + 0.6) * 0.9])
            p = c + (X * g[0] * 250 + U * g[1] * 430 + V * g[2] * 430)
            if last is not None:
                m = (p + last) / 2
                d = W.unit(p - last)
                u, v = W.tangent_pair(d)
                if fits(m, 456, 1100):
                    twin = 105 < i < 185
                    for e in ((-1, 1) if twin else (0,)):
                        w.part = "loop"
                        w.plate(m + u * 17 * e, u, d, (19 if twin else 25, 19 if twin else 25, max(12, np.linalg.norm(p - last) * 0.88)), LOOP if i % 9 else W.BLUE)
            last = p


def tails(w):
    for s in (-1, 1):
        for k in range(3):
            g = 1.9 + 0.62 * k
            a = X * s * (HALF + 0.72 * R) + (U * math.cos(g) + V * math.sin(g)) * 0.66 * R
            d = W.unit(X * s * 0.5 + U * math.cos(g) + V * math.sin(g) * 1.0)
            u, v = W.tangent_pair(d)
            for i in range(24):
                p = a + d * 20 * i + (u * math.cos(0.75 * i) + v * math.sin(0.75 * i)) * min(30, 7 * i)
                q = a + d * 20 * (i + 1) + (u * math.cos(0.75 * (i + 1)) + v * math.sin(0.75 * (i + 1))) * min(30, 7 * (i + 1))
                if fits((p + q) / 2, 440, 1150):
                    w.part = "tail"
                    w.plate((p + q) / 2, W.tangent_pair(W.unit(q - p))[0], W.unit(q - p), (13, 13, np.linalg.norm(q - p) * 0.9), LOOP)


def small(w, c, d, long, r, dom):
    """One of the others."""
    d = W.unit(d)
    u, v = W.tangent_pair(d)
    n = 9
    for m in range(-3, 4):
        x = m / 3 * long
        q = r * (1 if abs(m) < 3 else 0.62) * (0.72 if m == 0 else 1)
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            o = u * math.cos(f) + v * math.sin(f)
            if fits(c + d * x + o * q, 440, 1150):
                w.part = "small"
                w.plate(c + d * x + o * q, W.unit(o + d * (0.8 * np.sign(m) if abs(m) == 3 else 0)), d, (math.tau * q / n - 3, 11, long / 3 - 4), BELT if m == 0 else dom if i % 3 else W.BLUE)


def others(w):
    """Two, and four, and eight, going away over the top."""
    for row, (n, y, z, long, r) in enumerate(((2, 800, -470, 84, 38), (4, 900, -200, 66, 30), (8, 960, 60, 48, 23), (14, 960, 290, 32, 16))):
        for i in range(n):
            f = (i + 0.5) / n - 0.5
            c = np.array([f * (560 + 150 * row), y - 0.0006 * (f * (560 + 150 * row)) ** 2, z])
            small(w, c, [1, 0.35 * math.sin(3 * i + row), 0.5 * math.cos(5 * i + row)], long, r, SKIN if (i + row) % 2 else LOOP)


def build(w):
    others(w)
    belt(w)
    loops(w)
    tails(w)
    skin(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "small", "belt", "loop", "scar", "skin", "tail", "hair")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 160, -1150], [0, 20, 0], 114),
    "belt": eye([-60, 700, -860], [0, 260, -100], 100),
    "inside": eye([760, 60, -900], [500, 0, 40], 104),
    "others": eye([100, 640, -1010], [0, 900, 60], 92),
}
PARTS = {"nucleus": "Splash", "membrane": "Hospital", "cytoplasm": ("Rod", "streams"), "sky": "Owlposts"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 3), ("Hare", "Time", 3))]
HIVES = []
