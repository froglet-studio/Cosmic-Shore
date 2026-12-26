"""The birth of the moon: a world the size of Mars hitting the young Earth a glancing blow, both of them splashing, and the splash pulled out in an arm that will come round and be the moon.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "upthespout"
SEED = 2657
NAME = "Somebody Has Pulled the Moon Out"
DESCRIPTION = "There were two of them, on the same road round the sun, and one of them was late. It was not a straight hit. If it had been a straight hit there would be nobody to tell. It caught the edge. They both went soft, like two eggs, and the iron out of one went down into the other and stayed there, and a great long arm of what was left went out and round, all glowing, and it could not get away and it could not come down. By the end of the week it had started to be round. It has been keeping its face to us since, as well it might."
ORIGIN = {
    "maker": "two worlds on the same road, and one of them was late",
    "today": "about six hours after",
    "needs": "a hit that is not quite straight, and a week",
}
GROUND, IRON, GLOW = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
HIT = W.unit([0.72, 0.52, -0.46])
AXIS = W.unit(np.cross(HIT, [-0.5, 0.75, 0.25]))
SIDE = np.cross(AXIS, HIT)
def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def soft(w):
    """The big one, gone soft: its skin in rafts, pushed into waves that start from where it was hit."""
    for i, d in enumerate(W.fibonacci(300)):
        ang = math.acos(max(-1, min(1, float(d @ HIT))))
        if ang < 0.60:
            continue
        r = 482 + 40 * math.cos(ang * 9) * math.exp(-ang / 1.5) + 14 * math.sin(i * 1.9)
        if (i * 7) % 10 < 2:
            continue
        w.part = "rafts"
        w.plate(d * r, d + W.tangent_pair(d)[0] * 0.18 * math.sin(i), W.tangent_pair(d)[0], (72, 20, 72), GROUND if i % 6 else W.BLUE)
    for j in range(5):                                                       # the splash round the place, like a crown
        ang = 0.62 + 0.05 * j
        r = 520 + 74 * j
        n = 26
        for i in range(n):
            f = math.tau * i / n
            if math.sin(f * 4 + 1) < -0.75 + 0.33 * j:
                continue
            o = W.tangent_pair(HIT)[0] * math.cos(f) + W.tangent_pair(HIT)[1] * math.sin(f)
            d = HIT * math.cos(ang) + o * math.sin(ang)
            w.part = "crown"
            w.plate(d * r, o - HIT * 0.35, HIT + o * 0.35, (math.tau * r * math.sin(ang) / n * 0.88, 24, 66), GLOW if j else GROUND)


def other(w):
    """The one that was late, coming to pieces: half of it still round, and the iron out of the middle of it going down into the big one."""
    c = HIT * 880
    for i, q in enumerate(W.fibonacci(170)):
        if q @ HIT < -0.35 or (q @ SIDE > 0.45 and i % 2):
            continue
        r = 218 + 26 * math.sin(q[0] * 9 + q[1] * 5)
        p = c + q * r
        if np.linalg.norm(p) < 1130:
            w.part = "the other"
            w.plate(p, q, W.tangent_pair(q)[0], (52, 19, 52), IRON if i % 6 else W.BLUE)
    a, b = W.tangent_pair(HIT)
    for i in range(16):
        f = i * W.GOLDEN
        o = a * math.cos(f) + b * math.sin(f)
        r = 118 * math.sqrt((i + 0.5) / 16)
        w.part = "iron"
        w.rod([HIT * (790 - 62 * k) + o * (r * (1 + 0.16 * k)) for k in range(6)], 32, 32, 56, IRON)


def arm(w):
    """The arm: everything that could not get away and could not come down, going round in a long bright curl, in lumps, with the lumps already finding each other."""
    n = 74
    for i in range(n):
        t = i / n
        f = 0.40 + 4.5 * t
        r = 700 + 330 * t ** 0.8
        d = HIT * math.cos(f) + SIDE * math.sin(f)
        wide = 116 * (1 - t) ** 0.6 + 26
        for k in range(5):
            u = (k - 2) / 2
            p = d * (r + 30 * math.sin(i * 0.9 + k)) + AXIS * (u * wide + 16 * math.sin(i * 0.5 + k * 2))
            if np.linalg.norm(p) > 1110 or np.linalg.norm(p - HIT * 880) < 290 or (t > 0.45 and (i * 3 + k * 5) % 7 < 7 * (t - 0.35)):
                continue
            along = np.cross(AXIS, d)
            w.part = "arm"
            s = 50 - 20 * t
            w.plate(p, d + AXIS * 0.5 * math.sin(i + k * 2), along + AXIS * 0.3 * math.sin(i * 1.7), (s * 0.72, s * 0.52, s * 1.35), GLOW if (i + k) % 5 else GROUND)
    for t, s in ((0.55, 40), (0.70, 54), (0.86, 70), (1.0, 118)):           # by the end of the week
        f = 0.40 + 4.5 * t
        d = HIT * math.cos(f) + SIDE * math.sin(f)
        ball(w, d * (700 + 330 * t ** 0.8 - (40 if s > 100 else 0)), s, W.BLUE if s > 100 else GLOW, "moon" if s > 100 else "lumps", 44 if s > 100 else 14, 15)


def build(w):
    other(w)
    arm(w)
    soft(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "moon", "lumps", "iron", "crown", "the other", "arm", "rafts")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-300, 420, -1050], [40, 30, 0], 110),
    "the hit": eye([420, 960, -420], [330, 260, -150], 102),
    "moon": eye([-960, -200, -520], [-60, 0, 0], 108),
    "below": eye([330, -860, -620], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Shattered", "membrane": "Constellation", "cytoplasm": ("Ash", "layers"), "sky": "Starfield"}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Banksia", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tern", "Space", 4), ("Firefly", "Charge", 5), ("Hippo", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
