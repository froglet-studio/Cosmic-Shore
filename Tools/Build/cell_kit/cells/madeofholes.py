"""Aerogel: a block of frozen smoke, which is nearly all holes, a net of tiny glass beads in strings, with a flower sitting on top of it and a flame underneath, and the flower quite all right.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "madeofholes"
SEED = 2662
NAME = "You Could Post It Through Itself"
DESCRIPTION = "It is a jelly that somebody has taken the water out of without letting it notice. It kept its shape. It is glass, and it is ninety-nine parts nothing. You can pick up a piece as big as yourself with one hand and you are not quite sure you have. There is a blowlamp under it. There is a flower on top of it. The heat goes in and it has to go by the strings, bead to bead to bead, round every hole, and it never gets there. It went to a comet once, with its hands out, and caught some dust, and brought it home without a mark on it."
ORIGIN = {
    "maker": "somebody with a bet on, in 1931, about whether you could take the wet out and leave the jelly",
    "today": "with a blowlamp under it, and a flower on top",
    "needs": "to dry out so slowly that it never notices",
}
SMOKE, FLOWER, FLAME = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
H, V = 590.0, 500.0                                                          # half as wide as it is, and half as high
TURN = 0.42


def world(p):
    """The block, standing a little turned so that you see a corner of it."""
    c, s = math.cos(TURN), math.sin(TURN)
    return np.array([p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c])


def frame(w):
    """The edges of the block, which are as sharp as the box it was poured in."""
    for a in (-1, 1):
        for b in (-1, 1):
            for one, two in (((-H, a * V, b * H), (H, a * V, b * H)), ((a * H, a * b * V, -H), (a * H, a * b * V, H)), ((a * H, -V, b * H), (a * H, V, b * H))):
                w.part = "edges"
                w.rod([world(np.array(one) + (np.array(two) - np.array(one)) * t) for t in np.linspace(0.02, 0.98, 16)], 21, 21, 66, W.BLUE)


def net(w):
    """The strings: beads and beads of glass, touching, going all round every hole to get anywhere."""
    count = 0
    for axis in range(3):
        for i in range(7):
            for k in range(7):
                u, v = -1 + 2 * (i + 0.5) / 7, -1 + 2 * (k + 0.5) / 7
                if (i * 3 + k * 5 + axis) % 4 == 0:
                    continue
                for s in np.linspace(-0.95, 0.95, 21):
                    a = u * 0.94 + 0.12 * math.sin(s * 6.1 + i * 2.1 + k + axis)
                    b = v * 0.94 + 0.12 * math.cos(s * 5.3 + k * 1.7 - i + axis * 2)
                    q = [0, 0, 0]
                    q[axis], q[(axis + 1) % 3], q[(axis + 2) % 3] = s, a, b
                    p = np.array(q) * [H, V, H]
                    if max(abs(a), abs(b)) > 0.98 or np.linalg.norm(p) < 445:
                        continue
                    if max(abs(p[0]) / H, abs(p[1]) / V, abs(p[2]) / H) < 0.66:
                        continue
                    hot = p[1] < -V * 0.62 and math.hypot(p[0], p[2]) < 330 + 90 * math.sin(count)
                    count += 1
                    w.part = "strings"
                    d = W.unit([math.sin(count * 2.4), math.cos(count * 1.7), math.sin(count * 0.9 + 1)])
                    w.plate(world(p), d, W.tangent_pair(d)[0], (31, 10, 31), FLAME if hot else SMOKE if count % 5 else W.BLUE)


def flower(w):
    """The flower on the top, which is quite all right."""
    c = np.array([-30.0, V + 235, -40])
    n = W.unit([-0.10, 0.62, -0.78])
    a, b = W.tangent_pair(n)
    for m in range(9):
        f = math.tau * m / 9
        o = a * math.cos(f) + b * math.sin(f)
        s = np.cross(n, o)
        for j in range(6):
            wide = (52, 78, 92, 90, 70, 38)[j]
            lift = 26 * math.sin(j * 0.6)
            w.part = "petals"
            w.plate(c + o * (92 + 42 * j) + n * (lift + (m % 2) * 20), n - o * 0.12 * (j - 2), o, (wide, 15, 40), FLOWER if j else W.BLUE)
    for i in range(16):
        r = 62 * math.sqrt((i + 0.5) / 16)
        f = i * W.GOLDEN
        w.part = "eye"
        w.plate(c + (a * math.cos(f) + b * math.sin(f)) * r + n * (30 - 0.004 * r * r), n, a, (24, 26, 24), FLAME)
    w.part = "stalk"
    w.rod([c - n * 40 + np.array([240 * t, -205 * math.sin(min(1, t * 1.6) * math.pi / 2), 130 * t]) for t in np.linspace(0, 1, 9)], 26, 26, 44, FLOWER)


def lamp(w):
    """The lamp under it. It has been going since breakfast."""
    for ring, (r0, dom) in enumerate(((58, W.BLUE), (128, FLAME))):
        for j in range(10):
            t = j / 9
            y = -1060 + 500 * t
            r = r0 * (0.55 + 1.1 * math.sin(math.pi * min(1, t * 0.62 + 0.12))) + (230 * max(0, t - 0.72) / 0.28 if ring else 0)
            n = max(5, int(math.tau * r / 52))
            for i in range(n):
                f = math.tau * (i + 0.5 * (j % 2)) / n
                o = np.array([math.cos(f), 0, math.sin(f)])
                w.part = "flame" if ring else "blue flame"
                w.plate(o * r + UP * y, o - UP * (0.7 if ring and t > 0.7 else 0), UP, (math.tau * r / n * 0.72, 14, 56), dom)
    for i in range(34):                                                      # it cannot get in, so it goes along the bottom and round
        f = i * W.GOLDEN
        r = 330 + 210 * ((i * 0.7549) % 1)
        o = np.array([math.cos(f), 0, math.sin(f)])
        w.part = "licks"
        w.plate(o * r + UP * (-V - 62 - 20 * math.sin(i)), UP + o * 0.2, o, (26, 14, 84), FLAME)


def build(w):
    flower(w)
    lamp(w)
    frame(w)
    net(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "petals", "stalk", "blue flame", "flame", "edges", "licks", "strings")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-300, 660, -960], [0, 90, 0], 112),
    "flower": eye([260, 960, -640], [-20, 620, -20], 100),
    "under": eye([420, -900, -560], [0, -420, 0], 104),
    "corner": eye([-1080, 60, -60], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Itsabottletop", "membrane": "Firestation", "cytoplasm": ("Noongun", "layers"), "sky": "Smoke"}
FLORA = [
    {"species": "Hibiscus", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Firefly", "Charge", 5), ("Beetle", "Mass", 3), ("Gecko", "Time", 3))]
HIVES = []
