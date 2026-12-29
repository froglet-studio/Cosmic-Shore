"""A big one and two small ones, not in a line, and everything wet comes of that.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "itisbent"
SEED = 2700
NAME = "It Is Bent, and That Is Why There Is Anybody"
DESCRIPTION = "Water is one big one and two small ones, and it is bent. If it were straight it would be a gas and there would be no sea. Because it is bent it has a front and a back, and every one of them reaches for the backs of its neighbours, and lets go, and reaches for somebody else, a million million times a second. That is all that wet is. It climbs up trees by it, and holds up a pond skater, and pulls itself round into drops. There is one here with its hands full who has never once let go of anybody."
SUBJECT = "A water molecule, bent, one oxygen and two hydrogens, holding on to its neighbours by hydrogen bonds."
ORIGIN = {
    "maker": "one big one and two small ones, and a bend",
    "today": "a million million changes of partner a second",
    "needs": "for it not to have been straight",
}
SMALL, HOLD, BIG = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far

BEND = math.radians(104.5) / 2


def molecule(w, c, back, side, s, name="water"):
    """A big one, and two small ones sunk a little way into the front of it, at the angle that made all the difference."""
    if np.linalg.norm(c) - s > 458 and np.linalg.norm(c) + s < 1120:
        n = 40 if s > 60 else 26
        for i, q in enumerate(W.fibonacci(n)):
            if all(float(q @ (-back * math.cos(BEND) + side * e * math.sin(BEND))) < 0.80 for e in (-1, 1)):
                w.part = name
                w.plate(c + q * s, q, W.tangent_pair(q)[0], (s * 3.0 / math.sqrt(n), 12, s * 3.0 / math.sqrt(n)), W.BLUE if i % 9 == 4 else BIG)
    out = []
    for e in (-1, 1):
        d = -back * math.cos(BEND) + side * e * math.sin(BEND)
        h = c + d * s * 1.22
        out.append((h, d))
        t = s * 0.60
        for i, q in enumerate(W.fibonacci(18)):
            x = h + q * t
            if float(q @ d) > -0.45 and fits(x, 455, 1135):
                w.part = name + ", small ones"
                w.plate(x, q, W.tangent_pair(q)[0], (t * 0.70, 13, t * 0.70), SMALL)
    return out


def great(w):
    """The one in the middle is the core, with its two small ones up like ears."""
    for e in (-1, 1):
        d = W.unit(np.array([e * math.sin(BEND), math.cos(BEND), -0.10]))
        c = d * 735
        for j in range(9):
            lat = -1.32 + 2.64 * j / 8
            r = 212
            n = max(4, int(math.tau * r * math.cos(lat) / 58))
            p, q = W.tangent_pair(d)
            for i in range(n):
                f = math.tau * (i + 0.5 * (j % 2)) / n
                o = (p * math.cos(f) + q * math.sin(f)) * math.cos(lat) + d * math.sin(lat)
                if fits(c + o * r, 468):
                    w.part = "ear"
                    w.plate(c + o * r, o, np.cross(d, o), (49, 12, math.tau * r * math.cos(lat) / n * 0.84), SMALL if j % 4 else W.BLUE)
        for k in range(5):                                                   # what goes round them, more on the big one than on them
            a = 0.5 + 0.13 * k
            for i in range(16):
                f = math.tau * i / 16 + 0.2 * k
                p, q = W.tangent_pair(d)
                o = W.unit(d * math.cos(a) + (p * math.cos(f) + q * math.sin(f)) * math.sin(a))
                w.part = "shared"
                w.plate(o * (474 + 9 * k), o, np.cross(d, o), (13, 9, 44), BIG)


def crowd(w):
    """All the rest, each reaching for the backs of its neighbours."""
    rng = np.random.default_rng(17)
    spots = []
    ears = [W.unit(np.array([e * math.sin(BEND), math.cos(BEND), -0.10])) * 735 for e in (-1, 1)]
    for _ in range(40000):
        if len(spots) == 34:
            break
        c = W.unit(rng.normal(size=3)) * rng.uniform(600, 1010)
        if c[2] < -330 and math.hypot(c[0], c[1] - 60) < 560:
            continue                                                         # keep the way in clear
        if all(np.linalg.norm(c - o) > 268 for o in spots) and all(np.linalg.norm(c - o) > 390 for o in ears):
            spots.append(c)
    hands = []
    for k, c in enumerate(spots):
        near = sorted(range(len(spots)), key=lambda j: np.linalg.norm(spots[j] - c))[1:3]
        toward = [W.unit(spots[j] - c) for j in near]
        front = W.unit(toward[0] + toward[1] + 0.01 * rng.normal(size=3))
        side = toward[0] - toward[1]
        side = W.unit(side - front * float(side @ front))
        s = 62 + 9 * (k % 3)
        for (h, d), j in zip(molecule(w, c, -front, side, s), near):
            hands.append((h + d * s * 0.62, spots[j] - W.unit(spots[j] - h) * 78, k))
    for a, b, k in hands:                                                    # and the hold it has, which it will let go of directly
        long = np.linalg.norm(b - a)
        if long > 420 or long < 40:
            continue
        d = (b - a) / long
        p, q = W.tangent_pair(d)
        for m in range(int(long / 27)):
            c = a + d * (14 + 27 * m)
            for i in range(3):
                f = math.tau * i / 3 + 0.5 * m
                x = c + (p * math.cos(f) + q * math.sin(f)) * 17
                if fits(x):
                    w.part = "hold"
                    w.plate(x, d, np.cross(d, x - c), (17, 14, 22), HOLD)


def surface(w):
    """The top of it, where there is nobody above to hold on to, so they hold on sideways, and that is a skin."""
    for i in range(17):
        for j in range(17):
            x, z = 74.0 * (i - 8) + 37 * (j % 2), 64.0 * (j - 8)
            y = -870 - 26 * math.sin(x / 210) * math.cos(z / 170)
            c = np.array([x, y, z])
            if fits(c, far=1110):
                w.part = "skin"
                w.plate(c, UP, [1, 0, 0], (50, 11, 24), HOLD if (i + j) % 6 else W.BLUE)
                w.plate(c + np.array([0, -14, 30]), UP, [0.5, 0, 0.86], (13, 11, 40), HOLD)


def build(w):
    great(w)
    crowd(w)
    surface(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "water, small ones", "ear", "water", "hold", "shared", "skin")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([90, 330, -1080], [0, 90, 0], 110),
    "among": eye([-900, -200, -560], [0, 0, 0], 106),
    "above": eye([330, 1040, -330], [0, 0, 0], 110),
    "skin": eye([600, -560, -780], [0, -560, 0], 106),
}
PARTS = {"nucleus": "Cementmixer", "membrane": "Swimmingbaths", "cytoplasm": ("Cordial", "streams"), "sky": "Nearmoon"}
FLORA = [
    {"species": "Fuchsia", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Artichoke", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Otter", "Mass", 2), ("Daphne", "Charge", 4), ("Tardigrade", "Time", 3), ("FlyingFrog", "Space", 3))]
HIVES = []
