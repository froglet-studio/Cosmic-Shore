"""Two hundred million set out, and it is one door, and it is only going to open once.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onlyonedoor"
SEED = 2758
NAME = "Two Hundred Million of Us and One Door"
DESCRIPTION = "They all set off together, two hundred million, and it is about as far for them as from here to the sea. A good many went up the wrong road. Some went round and round. Some stopped to push the others. There are a few hundred left now, and here it is, and it is as big as the moon. They have all got their heads down. There is no telling who, it is not the fastest, it is not the strongest, somebody just happens to be leaning on the right bit when it gives. And then the whole wall goes hard, all the way round, in about a minute, and that is that. It was you."
SUBJECT = "An egg being fertilised, many sperm swimming up to it and one getting in through the wall."
ORIGIN = {
    "maker": "you, very nearly somebody else",
    "today": "somebody is leaning on the right bit",
    "needs": "one, and only one",
}
WALL, SWIM, HARD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
IN = W.unit([-0.50, 0.34, -0.86])
SEE = W.unit([0.62, -0.10, -0.78])


def turn(d, g):
    return math.acos(max(-1.0, min(1.0, float(d @ g))))


def wall(w):
    """The wall, in little hills. It is going hard, starting from where he got in."""
    for i, d in enumerate(W.fibonacci(1150)):
        if turn(d, SEE) < 0.50 or turn(d, IN) < 0.09:
            continue
        a = turn(d, IN)
        hard = a < 1.05 + 0.10 * math.sin(7 * d[0] + 5 * d[1])
        edge = turn(d, SEE) < 0.58
        w.part = "hard" if hard else "wall"
        w.plate(d * (652 + 11 * math.sin(9 * d[0]) * math.sin(8 * d[1] + 6 * d[2])), d, W.tangent_pair(d)[0], (59, 21 if hard else 13, 59) if hard else (44, 13, 44), W.BLUE if edge or i % 8 == 0 else HARD if hard else WALL)


def crown(w):
    """The ones who came with her: round and soft and in the way."""
    for i, d in enumerate(W.fibonacci(82)):
        if turn(d, SEE) < 0.66 or turn(d, IN) < 0.42:
            continue
        r = 50 + 13 * math.sin(3.1 * i)
        for q in W.fibonacci(26):
            if q @ d > -0.55:
                w.part = "crown"
                w.plate(d * (712 + r) + q * r, q, W.tangent_pair(q)[0], (r * 0.60, 11, r * 0.60), WALL if (q @ d) < 0.80 else W.BLUE)


def swimmer(w, head, way, long, k, size=1.0, part="swim"):
    """One of us: a head like a spoon, a neck, and a tail that goes from side to side."""
    a, b = W.tangent_pair(way)
    for q in W.fibonacci(20):
        p = head + way * (q @ way) * 40 * size + a * (q @ a) * 27 * size + b * (q @ b) * 17 * size
        w.part = part + " head"
        w.plate(p, q, W.unit(np.cross(q, b + 0.01 * a)), (19 * size, 10, 19 * size), W.BLUE if q @ way > 0.6 else SWIM)
    last = head - way * 40 * size
    n = int(long / 30)
    for i in range(1, n):
        t = i / n
        s = math.sin(10.5 * t + k) * 62 * t ** 0.7
        p = head - way * (40 * size + long * t) + a * s
        if not fits(p, 460, 1150):
            break
        w.part = part + " tail"
        w.plate((p + last) / 2, b, p - last, (19 * (1.1 - t) * size + 4, 11, np.linalg.norm(p - last) - 2), SWIM if i % 7 else W.BLUE)
        last = p


def crowd(w):
    rng = np.random.default_rng(6)
    swimmer(w, IN * 640, W.unit(-IN + np.array([0.12, 0, 0.05])), 430, 0.4, 1.5, "winner")
    put = [IN * 800, IN * 1000]
    k = 0
    for i, d in enumerate(W.fibonacci(260)):
        d = W.unit(d + 0.05 * rng.normal(size=3))
        far = rng.uniform(770, 960)
        near = turn(d, IN)
        if turn(d, SEE) < 0.44 or rng.random() > (0.95 if near < 0.9 else 0.42):
            continue
        p = d * (700 if near < 0.42 and k % 2 else far)
        if any(np.linalg.norm(p - q) < 98 for q in put):
            continue
        put.append(p)
        k += 1
        swimmer(w, p, W.unit(-d + 0.42 * rng.normal(size=3) * (0.4 if near < 0.5 else 1)), rng.uniform(230, 340), k)


def build(w):
    crowd(w)
    crown(w)
    wall(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "winner head", "winner tail", "swim head", "swim tail", "hard", "wall", "crown")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([80, 220, -1160], [0, 0, 0], 114),
    "door": eye([-860, 520, -760], [-320, 200, -520], 92),
    "inside": eye([720, -60, -900], [0, 0, 0], 96),
    "back": eye([560, 460, 900], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Padlocks", "membrane": "Drizzle", "cytoplasm": ("Snowflake", "layers"), "sky": "Whichwayisit"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
