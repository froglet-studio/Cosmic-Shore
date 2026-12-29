"""Honey coming off a dipper: the core is the end of it with its rings cut round, and one long rope of honey runs down and piles up in coils.

A thick thing falling in a thin rope does not land in a heap. It winds round, always the same way, and builds a small tower, and the tower falls over.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "goesonpouring"
SEED = 1913
NAME = "That Is Plenty, Thank You"
DESCRIPTION = "It was for a small piece of toast. The core is on the end of the dipper, in the middle of the grooves, and it is all coming off one side in a rope as smooth as glass. Look down. It does not land in a heap. It winds itself round and round, always the same way, and builds a little tower, and the tower gets tall and leans and lies down, and it starts another one. You could watch that all day. Twelve bees worked their whole lives for a spoonful, and they are watching it as well, and nobody has the heart to say anything. Turn the dipper. It will stop if you keep turning it. Nobody ever remembers that until afterwards."
ORIGIN = {
    "maker": "twelve bees, over one whole summer",
    "today": "the toast has gone out of sight",
    "needs": "a road that winds down in coils, one on another, until it falls over",
}
WOOD, BEE, HONEY = W.TEAMS
AX = W.unit([-0.50, 0.80, 0.33])
S = W.unit(np.cross(AX, [0.0, 0.0, 1.0]))
T = np.cross(S, AX)
UP = np.array([0.0, 1.0, 0.0])


def at(a, r, h=0.0):
    return (S * math.sin(a) + T * math.cos(a)) * r + AX * h


def ok(p, lo=450, hi=1128):
    return lo < np.linalg.norm(p) < hi


def dipper(w):
    """Seven rings of wood round the core with deep grooves between, honey still in some, and the stick going up."""
    for i in range(7):
        h = -390 + 130 * i
        R = 700 * math.sqrt(max(0.05, 1 - (h / 560) ** 2))
        inner = math.sqrt(max(0.0, 470 ** 2 - h * h)) if abs(h) < 470 else 60
        for q in range(4):
            r = R - 20 - 62 * q
            if r < inner:
                continue
            m = max(6, int(math.tau * r / 80))
            for j in range(m):
                a = math.tau * (j + 0.5 * (q % 2)) / m
                front = float(at(a, 1.0) @ np.array([0.0, 0.0, 1.0]))
                if front > 0.55 and abs(h) < 420 and q:                      # the front is only rims, so the core shows
                    continue
                if front > 0.72 and abs(h) < 200:
                    continue
                for s in (-1, 1):
                    p = at(a, r, h + s * (27 - 0 * q))
                    if ok(p):
                        w.part = "ring"
                        w.plate(p, AX, at(a, 1.0), (math.tau * r / m * 0.92, 6, 58), W.BLUE if q == 0 and j % 3 == 0 or q == 2 else WOOD)
                if q == 0:
                    p = at(a, R + 14, h)
                    if ok(p):
                        w.part = "rim"
                        w.plate(p, at(a, 1.0), AX, (math.tau * R / m * 0.92, 6, 44), WOOD)
    for i in range(10):
        for j in range(9):
            a = math.tau * j / 9
            p = at(a, 66, 520 + 62 * i)
            if ok(p):
                w.part = "stick"
                w.plate(p, at(a, 1.0), AX, (43, 11, 58), W.BLUE if i % 4 == 1 else WOOD)


FOOT = np.array([250.0, -800.0, 270.0])


def rope(w, P, r, turn=0.0, sides=9):
    """A smooth rope of honey along the points of P, `r` its half thickness along the way."""
    P = np.asarray(P, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = max(1, int(s[-1] / 50))
    u = None
    for i in range(n):
        q = (i + 0.5) / n * s[-1]
        j = min(len(P) - 2, max(0, int(np.searchsorted(s, q)) - 1))
        g = W.unit(P[j + 1] - P[j])
        c = P[j] + g * (q - s[j])
        u = W.tangent_pair(g)[0] if u is None else W.unit(u - g * float(u @ g))
        v = np.cross(g, u)
        R = r(q / s[-1])
        for e in range(sides):
            a = math.tau * e / sides
            d = u * math.cos(a) + v * math.sin(a)
            p = c + d * R
            if ok(p, 450, 1150):
                w.part = "honey"
                w.plate(p, d, g, (math.tau * R / sides * 0.93, 8, s[-1] / n * 0.94), W.BLUE if e == 0 else HONEY)


def honey(w):
    """The sheet hanging off the low side of the rings, gathering into a rope, and the coils it makes at the bottom."""
    low = W.unit(-UP - AX * float(-UP @ AX))
    top = low * 575 + AX * -190
    mouth = FOOT + UP * 400
    P = []
    a, b = top + np.array([40.0, 30, 60]), (top + mouth) / 2 + np.array([70.0, 30, 70])
    for t in np.linspace(0, 1, 40):
        P.append(a * (1 - t) ** 2 + 2 * b * t * (1 - t) + mouth * t * t)
    rope(w, P, lambda t: 120 * (1 - t) ** 1.7 + 42)
    P = []
    for t in np.linspace(0, 1, 520):                                         # the tower: turns laid one on another, wider below
        f = -math.tau * 4.3 * t
        P.append(FOOT + UP * (380 - 390 * t) + np.array([math.cos(f), 0, math.sin(f)]) * (250 * t ** 0.75) * min(1, t * 9))
    rope(w, P, lambda t: 40.0)
    P = []
    for t in np.linspace(0, 1, 420):                                         # the tower before, lying down, its coils sliding apart
        f = -math.tau * 4 * t
        c = np.array([-90.0 - 560 * t, -850 + 60 * t, 330 - 200 * t])
        P.append(c + np.array([math.cos(f) * 150, 60 * math.sin(f), math.sin(f) * 165]))
    rope(w, P, lambda t: 38 * min(1.0, 6 * (1 - t) + 0.2, 6 * t + 0.4))
    for k, (f, h, long) in enumerate(((1.0, -260, 330), (-0.75, 0, 420), (1.35, 130, 260), (-1.5, -130, 380), (2.5, -130, 460))):
        o = at(f, 700 * math.sqrt(1 - (h / 560) ** 2) + 34, h)               # drips from the rims, each with a bead at its end
        rope(w, [o - UP * long * t for t in np.linspace(0, 1, 14)], lambda t: 26 - 12 * t + 34 * math.exp(-((t - 0.93) / 0.07) ** 2), sides=7)


def bees(w):
    """Bees, with nothing to say: striped bodies in five bands, two pairs of wings, hanging about on the other side of the core."""
    rng = np.random.default_rng(SEED)
    spots = [(-760, 420, 240), (-860, 60, 90), (-640, -330, 520), (-330, 760, -430), (120, 880, 260), (690, 560, 180), (840, 180, 120), (820, -230, -260), (-560, 560, -520), (560, 420, -640), (-800, -240, -380), (240, -300, -960)]
    for k, c in enumerate(spots):
        c = np.asarray(c, float)
        g = W.unit(FOOT * 0.6 - c + rng.normal(size=3) * 120)
        u = W.unit(np.cross(g, UP))
        v = np.cross(u, g)
        for i in range(8):
            t = (i - 3.5) / 4
            R = 70 * math.sqrt(max(0.1, 1 - t * t)) * (0.62 if i == 5 else 1.0)
            for e in range(7):
                f = math.tau * e / 7
                d = u * math.cos(f) + v * math.sin(f)
                p = c + g * t * 160 + d * R
                if ok(p):
                    w.part = "bee"
                    w.plate(p, W.unit(d + g * t * 0.6), g, (math.tau * R / 7 * 0.9, 17, 37), W.BLUE if i in (1, 3) else BEE)
        for s in (-1, 1):
            for q, (long, back) in enumerate(((230, 0.25), (165, 0.85))):
                o = W.unit(u * s + v * 0.55 - g * back)
                for i in range(int(long / 36)):
                    p = c + v * 56 + o * (70 + 38 * i) + g * (26 - 40 * q)
                    if ok(p):
                        w.part = "wing"
                        w.plate(p, W.unit(np.cross(o, g)), o, (84 - 12 * abs(i - 2), 6, 36), W.BLUE)


def toast(w):
    """What it was for, if you can find it."""
    for i in range(-7, 8):
        for j in range(-6, 7):
            p = np.array([i * 72.0 - 60, -985 + 0.0, j * 72.0 + 80])
            if ok(p) and abs(i) + abs(j) < 12:
                w.part = "toast"
                w.plate(p, UP, [1.0, 0, 0], (66, 9, 66), WOOD if (i * 3 + j * 5) % 4 else W.BLUE)


def build(w):
    honey(w)
    bees(w)
    dipper(w)
    toast(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "honey", "bee", "wing", "rim", "ring", "stick", "toast")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([120, 60, 1130], [40, -60, 0], 116),
    "coils": eye([700, -330, 880], [80, -680, 200], 100),
    "rings": eye([-300, 760, 760], [0, 120, 0], 104),
    "behind": eye([-520, 300, -940], [60, -120, 0], 112),
}
PARTS = {"nucleus": "Helterskelter", "membrane": "Welldeep", "cytoplasm": ("Bee", "streams"), "sky": "Parting"}
FLORA = [
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Ladybird", "Charge", 4), ("Hummingbird", "Time", 3), ("Moth", "Space", 3), ("Giraffe", "Mass", 1))]
HIVES = []
