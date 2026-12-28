"""Nobody is pulling it back. It is only that there are so many more ways of being in a mess.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onlyamess"
SEED = 2761
NAME = "It Would Sooner Be in a Mess"
DESCRIPTION = "It is a rubber band, off the post. Inside it is all string, very long bits, and nobody has wound them up. They lie about in heaps. When you pull it they have to get into line, all of them, side by side, like children in a corridor. They do not mind. There is nothing in there like a spring. But there is only one way to be straight, and there are more ways of being in a mess than there are stars, and they are all of them jiggling, all the time. So the moment that you let go they will be in one of the others. If you hold it to your lip when you stretch it, it is warm."
SUBJECT = "A rubber band stretched, long tangled polymer molecules pulled into line, elasticity from entropy."
ORIGIN = {
    "maker": "a tree in Brazil that had been cut",
    "today": "the postman dropped it on the path",
    "needs": "somebody to let go",
}
LONG, MESS, HAND = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def way(f):
    """The band: a long loop on its edge round the core, pulled out at the top and slack underneath."""
    return np.array([math.cos(f) * 800, math.sin(f) * 705 + 20, 110 * math.sin(2 * f)])


def pull(f):
    """How hard it is being pulled here, 1 at the top, 0 at the bottom."""
    s = (math.sin(f) + 0.30) / 0.75
    return max(0.0, min(1.0, s)) ** 1.3


def strands(w):
    rng = np.random.default_rng(11)
    for s in range(26):
        gx, gz = (s % 5 - 2) * 44, (s // 5 - 2) * 62
        ph = rng.uniform(0, math.tau, 6)
        last = None
        f = -math.pi / 2 - math.pi
        n = 0
        while f < math.pi / 2 - 0.02 + 0.0:
            f += 0.016 + 0.014 * pull(f)
            n += 1
            c = way(f)
            u = W.unit(way(f + 0.01) - c)
            o = W.unit(c - u * (c @ u))
            b = np.cross(u, o)
            k = 1 - pull(f)
            amp = 118 * k
            g = f * 26
            p = c + o * (gx * (1 + 0.9 * k) + amp * math.sin(g + ph[0]) * math.cos(0.37 * g + ph[1]) + 60 * k) + b * (gz * (1 + 0.8 * k) + amp * math.cos(0.83 * g + ph[2])) + u * amp * 0.9 * math.sin(1.31 * g + ph[3])
            if last is not None and fits(p, 455, 1150) and fits(last, 455, 1150):
                q = p - last
                long = np.linalg.norm(q)
                if 8 < long < 130:
                    w.part = "straight" if k < 0.35 else "mess"
                    w.plate((p + last) / 2, W.unit(np.cross(q, b + 0.01 * o)), q, (17 if k < 0.35 else 14, 13 if k < 0.35 else 5.6, long - 2), W.BLUE if n % 9 == 0 else LONG if k < 0.35 else MESS)
            last = p
    for i in range(130):                                                     # where one has hold of another
        f = rng.uniform(-math.pi, math.pi)
        k = 1 - pull(f)
        c = way(f)
        u = W.unit(way(f + 0.01) - c)
        o = W.unit(c - u * (c @ u))
        b = np.cross(u, o)
        p = c + o * (rng.uniform(-100, 100) * (1 + 0.9 * k)) + b * rng.uniform(-150, 150) * (1 + 0.8 * k)
        if fits(p, 470, 1130):
            for q in W.fibonacci(9):
                w.part = "tie"
                w.plate(p + q * 16, q, W.tangent_pair(q)[0], (17, 10, 17), W.BLUE)


def fingers(w):
    """Two hands at the top, with a finger each through it, pulling."""
    for e in (-1, 1):
        c = np.array([e * 665.0, 470.0, 0.0])
        out = W.unit([e * 0.82, 0.57, 0])
        w.part = "finger"
        T.limb(w, [c + np.array([-70.0 * e, -40, -235]), c + np.array([-60.0 * e, -36, -80]), c + np.array([-60.0 * e, -36, 110])], 47, HAND, 38)
        w.part = "nail"
        w.plate(c + np.array([-70.0 * e, 14, -205]), UP, [0, 0, 1.0], (50, 13, 60), W.BLUE)
        for k in range(3):                                                   # the other fingers, folded
            p = c + out * (92 + 0 * k) + np.array([0, 0, 40.0 + 74 * k])
            for q in W.fibonacci(30):
                if fits(p + q * 58, 470, 1160):
                    w.part = "hand"
                    w.plate(p + q * 58, q, W.tangent_pair(q)[0], (36, 12, 36), HAND)


def letters(w):
    """What it was round: this morning's letters, with a stamp each."""
    for m in range(4):
        n = W.unit([0.12 * (m - 1.5), 0.94, -0.42])
        a = W.unit(np.cross(n, [0.15 * (m - 1.5), 0, 1.0]))
        b = np.cross(n, a)
        c = np.array([30.0 * (m - 1.5), -960 + 33.0 * m, -200])
        for i in range(-5, 6):
            for j in range(-3, 4):
                p = c + a * 48 * i + b * 48 * j
                stamp = i in (3, 4) and j in (1, 2)
                if fits(p, 470, 1165):
                    w.part = "letter"
                    w.plate(p, n, a, (44, 11, 44), HAND if stamp or (j in (-1, 0) and abs(i) < 3 and (i + m) % 4) else W.BLUE)


def build(w):
    fingers(w)
    letters(w)
    strands(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "nail", "finger", "hand", "letter", "tie", "straight", "mess")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([100, 180, -1165], [0, 0, 0], 114),
    "mess": eye([-420, -330, -960], [0, -640, 0], 96),
    "hand": eye([-360, 620, -940], [-560, 420, 0], 88),
    "side": eye([1060, 220, -420], [0, 60, 0], 106),
}
PARTS = {"nucleus": "Finishedwithpeas", "membrane": "Lace", "cytoplasm": ("Snowflake", "layers"), "sky": "Spooks"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
