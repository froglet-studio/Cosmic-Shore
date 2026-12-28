"""They are all going away from us, but it is the same whichever of them you ask.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "currantbun"
SEED = 2766
NAME = "It Is Not That They Do Not Like Us"
DESCRIPTION = "Everybody out there is going away. The ones that are twice as far are going twice as fast. You would think that we had said something. But if you went and lived on one of them it would look just the same, they would all be going away from you, and so would we. It is like a bun. The currants do not go anywhere. They sit still in the dough, and the dough gets bigger, and every currant thinks that all the others are leaving. There is not a middle, and there is not an edge that anybody has found. Nobody knows who put it in the oven, and it is rising faster than it was."
SUBJECT = "The universe expanding, galaxies going away from each other like currants in a rising bun, redshift, Hubble's law."
ORIGIN = {
    "maker": "nobody has owned up",
    "today": "it has been in for thirteen thousand eight hundred million years",
    "needs": "watching, or it will burn",
}
NEAR, MID, FAR_ = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def swirl(w, c, n, r, dom, arms=2, part="currant"):
    """One of them: a bright middle and arms that trail."""
    a, b = W.tangent_pair(n)
    for q in W.fibonacci(14):
        w.part = part
        w.plate(c + (q - n * (q @ n) * 0.4) * r * 0.19, q, W.tangent_pair(q)[0], (r * 0.15, 10, r * 0.15), W.BLUE)
    k = int(8 + r / 13)
    for m in range(arms):
        for i in range(k):
            t = (i + 0.5) / k
            g = math.tau * m / arms + 4.1 * t
            q = r * (0.24 + 0.76 * t)
            o = a * math.cos(g) + b * math.sin(g)
            u = -a * math.sin(g) + b * math.cos(g)
            p = c + o * q
            if fits(p, 440, 1155):
                w.part = part
                w.plate(p, W.unit(n + 0.12 * o), W.unit(u + 0.45 * o), (r * 0.30 * (1.15 - 0.6 * t), 13 if dom != MID else 10, r * 4.0 / k), dom if (i + m) % 5 else W.BLUE)


def currants(w):
    """The farther off, the faster: the tail behind each is as long as it is quick, and the far ones have gone red."""
    rng = np.random.default_rng(1929)
    put = []
    for _ in range(9000):
        d = W.unit(rng.normal(size=3))
        far = rng.uniform(560, 985)
        r = 74 + 0.12 * (far - 450) + rng.uniform(0, 40)
        p = d * far
        if d[1] < -0.45 or (d[2] < -0.55 and abs(d[0]) < 0.42 and abs(d[1]) < 0.38):
            continue
        if any(np.linalg.norm(p - q) < (r + z) * 1.12 + 26 for q, z in put):
            continue
        put.append((p, r))
        dom = NEAR if far < 700 else MID if far < 850 else FAR_
        swirl(w, p, W.unit(rng.normal(size=3) + 0.5 * d), r, dom, 2 + len(put) % 2)
        long = int((far - 560) / 75)
        for s in range(2 if far > 850 else 1):
            g = math.pi * s + 0.4
            a, b = W.tangent_pair(d)
            o = a * math.cos(g) + b * math.sin(g)
            for k in range(long):
                q = p - d * (70 + 42 * k) + o * r * 0.22
                if np.linalg.norm(q) > 470:
                    w.part = "going"
                    w.plate(q, o, d, (13 - 1.2 * k, 7, 34), W.BLUE)


def case(w):
    """The paper case that it is in, with pleats, and the sugar on the top of it."""
    n = 66
    for m in range(8):
        t = m / 7
        y = -1010 + 500 * t
        r = 500 + 370 * t ** 0.8
        for i in range(n):
            f = math.tau * i / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            s = np.cross(UP, o)
            e = 1 if i % 2 else -1
            p = o * (r + 14 * e) + UP * y
            if m == 7 and i % 2:
                continue
            if fits(p, 450, 1165):
                w.part = "case"
                w.plate(p, W.unit(o - 0.62 * UP + 0.75 * s * e), W.unit(UP + 0.62 * o), (math.tau * r / n * 1.1, 9, 84), W.BLUE if i % 6 < 5 else MID)
    for m in range(8):
        r = 30 + 61 * m
        k = max(6, int(math.tau * r / 58))
        for i in range(k):
            f = math.tau * i / k
            o = np.array([math.cos(f), 0, math.sin(f)])
            if fits(o * r - UP * 1016, 450, 1165):
                w.part = "case"
                w.plate(o * r - UP * 1016, UP, o, (math.tau * r / k - 5, 10, 56), W.BLUE)
    for i, d in enumerate(W.fibonacci(260)):                                 # the top of the bun, shining
        if d[1] > 0.42:
            w.part = "sugar"
            q = W.tangent_pair(d)[0]
            w.plate(d * 1128, d, W.unit(q + 0.8 * math.sin(3 * i) * np.cross(d, q)), (24, 12, 60 if i % 3 else 30), FAR_ if i % 4 == 0 else W.BLUE)


def build(w):
    currants(w)
    case(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "currant", "sugar", "case", "going")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 220, -1165], [0, 0, 0], 114),
    "currant": eye([-620, 360, -860], [120, 120, 0], 100),
    "case": eye([640, -480, -860], [0, -560, 0], 104),
    "above": eye([200, 1020, -420], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Probablysour", "membrane": "Slices", "cytoplasm": ("Snowflake", "layers"), "sky": "Blackboard"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
