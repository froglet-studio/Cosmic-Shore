"""Eight dishes on five mountains all looked at one place on the same night.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "allthesamenight"
SEED = 2696
NAME = "They Had to Have Good Weather in Eight Places at Once"
DESCRIPTION = "To see something that small you would need a dish as wide as the world, and nobody has one. So they used eight that they had already, on a volcano and in a desert and at the bottom of the world, and turned them all to the same place on the same night, each with a clock that loses a second in ten million years. The world went round and the eight of them drew lines across it. It was too much to send, so it went in crates by aeroplane. After two years there was a picture, and it was a ring, a bit thicker at the bottom."
SUBJECT = "The first picture of a black hole, taken by eight radio telescopes round the world working as one, a bright ring round a shadow."
ORIGIN = {
    "maker": "eight dishes that were already there",
    "today": "four nights in April, and all of them clear",
    "needs": "good weather in eight places at once",
}
WORLD, SEEN, DISH = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
THERE = W.unit([-0.46, 0.40, -0.79])                                        # the way they are all looking
GROUND = 560.0
WHERE = ((0.95, 0.4), (0.62, 1.55), (0.80, 2.7), (0.42, 3.55), (0.98, 4.35), (0.55, 5.2), (0.20, 0.6), (0.08, 3.3))
P, Q = W.tangent_pair(THERE)


def spot(a, f):
    """A place on the side of the world that is turned that way: a from the middle of it, f round."""
    a = 1.30 * (1 - a) + 0.10
    return W.unit(THERE * math.cos(a) + (P * math.cos(f) + Q * math.sin(f)) * math.sin(a))


def world(w):
    """The world, in its own lines, and lumps of land."""
    for i, d in enumerate(W.fibonacci(900)):
        land_here = math.sin(3.1 * d[0] + 1.2) + math.sin(4.3 * d[1] - 0.7) + math.sin(3.7 * d[2] + 2.0 * d[0]) > 0.35
        w.part = "land" if land_here else "sea"
        t = W.cross(d, UP) if abs(d[1]) < 0.97 else P
        w.plate(d * (GROUND - 32 if land_here else GROUND - 62), d, t, (46, 13, 46) if land_here else (10, 8, 50), WORLD)


def dish(w, d, k):
    """One of the eight: a bowl on a stalk, tipped over until it looks where the others look."""
    s = (1.0, 0.86, 1.12, 0.9, 1.0, 0.94, 0.8, 0.8)[k] * 1.12
    foot = d * (GROUND + 10)
    top = d * (GROUND + 118 * s)
    a, b = W.tangent_pair(d)
    for i in range(4):
        f = math.tau * i / 4 + 0.5
        w.part = "stalk"
        w.rod([foot + (a * math.cos(f) + b * math.sin(f)) * 52 * s, top], 15, 15, 42, DISH)
    p, q = W.tangent_pair(THERE)
    hub = top + THERE * 26
    for m in range(5):
        r = (22 + 27 * m) * s
        n = max(6, int(math.tau * r / 33))
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            o = p * math.cos(f) + q * math.sin(f)
            c = hub + o * r + THERE * (r * r / (270 * s))
            if fits(c):
                w.part = "dish"
                w.plate(c, W.unit(THERE - o * r / (135 * s)), np.cross(THERE, o), (25 * s, 14, math.tau * r / n * 0.84), W.BLUE if m == 4 else DISH)
    tip = hub + THERE * 122 * s
    for i in range(3):
        f = math.tau * i / 3
        rim = hub + (p * math.cos(f) + q * math.sin(f)) * 122 * s + THERE * 54 * s
        w.part = "ear"
        w.rod([rim, tip], 10, 10, 40, DISH)
    w.plate(tip, THERE, p, (30, 30, 30), W.BLUE)
    return tip


def looking(w, tips):
    """The line each of them has to it, and the lines between them, which is what makes them one."""
    for k, tip in enumerate(tips):
        for m in range(26):
            c = tip + THERE * (40 + 34 * m) + (P * math.sin(m * 0.9 + k) + Q * math.cos(m * 0.9 + k)) * 5
            if fits(c, far=1010):
                w.part = "line of sight"
                w.plate(c, P, THERE, (12, 12, 22), SEEN)
    for i in range(len(tips)):
        for j in range(i + 1, len(tips)):
            a, b = tips[i], tips[j]
            if np.linalg.norm(a - b) > 860 or (i + j) % 3 == 0:
                continue
            pts = [W.unit(a + (b - a) * t) * (np.linalg.norm(a) * (1 - t) + np.linalg.norm(b) * t + 60 * math.sin(math.pi * t)) for t in np.linspace(0.08, 0.92, 40)]
            w.part = "pretending to be one"
            w.rod([x for x in pts if fits(x)], 14, 12, 42, SEEN, fill=0.6)


def picture(w):
    """What they got: a ring, a bit thicker at the bottom."""
    c = THERE * 1030
    p = W.unit(UP - THERE * float(UP @ THERE))
    q = np.cross(THERE, p)
    for m in range(7):
        r = 92 + 21 * m
        n = int(math.tau * r / 26)
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            o = q * math.cos(f) + p * math.sin(f)
            thick = 0.42 - 0.50 * math.sin(f) + 0.12 * math.sin(3 * f)
            if abs(m - 3) / 3.4 < 0.26 + thick * 0.8:
                x = c + o * r - THERE * r * r / 2100
                if fits(x, far=1130):
                    w.part = "the picture"
                    w.plate(x, -THERE, np.cross(THERE, o), (17, 20 + 20 * max(0, thick), 22), W.BLUE if m == 3 and math.sin(f) < -0.3 else SEEN)


def crates(w):
    """It was too much to send, so it went by aeroplane, in crates."""
    d = W.unit([0.80, 0.30, -0.52])
    c = d * 950
    f = W.unit(np.cross(UP, d))
    n = W.unit(np.cross(d, f))
    n = n if n[1] > 0 else -n
    s = np.cross(n, f)
    for i in range(-4, 5):
        for e in range(8):
            g = math.tau * e / 8
            o = n * math.cos(g) + s * math.sin(g)
            r = 40 - (9 if i == 4 else 2.4 * max(0, -i) ** 1.5)
            w.part = "aeroplane"
            w.plate(c + f * 46 * i + o * r, o, f, (27, 12, 39), DISH if i % 4 else W.BLUE)
    for e in (-1, 1):
        for i in range(5):
            w.plate(c + s * e * (66 + 40 * i) - f * (14 + 22 * i), n, f, (36, 12, 70 - 8 * i), DISH)
        for i in range(2):
            w.plate(c + s * e * (30 + 32 * i) - f * (190 + 10 * i), n, f, (29, 11, 34), DISH)
    for i in range(2):
        w.plate(c - f * (190 + 10 * i) + n * (40 + 32 * i), s, f, (29, 11, 34), DISH)
    for i in range(7):                                                       # the crates, let down on a rope behind
        x = c - f * (270 + 62 * i) - n * (12 * i)
        if fits(x, far=1140):
            for a, g in ((n, s), (s, n)):
                for e in (-1, 1):
                    w.part = "crate"
                    w.plate(x + a * e * 22, a, g, (38, 9, 38), DISH if (i + (e > 0)) % 2 else W.BLUE)


def build(w):
    tips = [dish(w, spot(a, f), k) for k, (a, f) in enumerate(WHERE)]
    picture(w)
    crates(w)
    looking(w, tips)
    world(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the picture", "dish", "ear", "stalk", "aeroplane", "crate", "land", "pretending to be one", "line of sight", "sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([620, 300, -930], [-140, 60, -120], 112),
    "dishes": eye([-900, 260, -640], [-60, 200, -120], 104),
    "picture": eye([60, -60, -830], [-474, 412, -814], 92),
    "above": eye([420, 1010, -160], [-40, 100, -60], 108),
}
PARTS = {"nucleus": "Sixtyfoursixtyfive", "membrane": "Therightwayup", "cytoplasm": ("Nightwatch", "disc"), "sky": "Itranatme"}
FLORA = [
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Saguaro", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Vulture", "Time", 3), ("Lantern", "Charge", 3), ("Bear", "Mass", 2), ("Fennec", "Space", 3))]
HIVES = []
