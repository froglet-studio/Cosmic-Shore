"""It rows, and it does not go anywhere, and that is how you pick up a cup.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "allpulling"
SEED = 2733
NAME = "Two Hundred Oars and No Water"
DESCRIPTION = "If you want to pick up a cup then you have to ask a great many people to row. They sit in the middle in a bundle, back to back, with their oars out all round, and there are ropes on each side of them. Somebody shouts. They take hold of the rope and pull, and let go, and lean out, and take hold again, and the two walls come in. It takes one bit of breakfast each to let go. That is why the dead are stiff. There is nobody to give them any."
ORIGIN = {
    "maker": "somebody who would like a cup of tea",
    "today": "now, all together",
    "needs": "one bit of breakfast each, to let go",
}
OAR, ROPE, WALL = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
X = np.array([1.0, 0, 0])
OPEN = lambda f: math.sin(f) < -0.80                                         # the side that the pilot comes in by


def ring(f, r):
    return np.array([0.0, math.cos(f) * r, math.sin(f) * r])


def crews(w):
    """Nine bundles, each with its crew back to back in the middle and the oars out all round."""
    for k in range(10):
        f = math.tau * k / 10 + 0.31
        if OPEN(f):
            continue
        c = ring(f, 660)
        u, v = ring(f, 1), np.cross(X, ring(f, 1))
        for i in range(-14, 15):                                             # the bundle
            x = 40.0 * i
            for e in range(5):
                g = math.tau * e / 5 + 0.22 * i
                o = u * math.cos(g) + v * math.sin(g)
                p = c + X * x + o * 24
                if fits(p, 440, 1120):
                    w.part = "bundle"
                    w.plate(p, o, X, (27, 11, 37), OAR if i % 5 else W.BLUE)
        for i in range(44):                                                  # the oars: none in the middle, and each side rows the other way
            side = 1 if i % 2 else -1
            x = side * (120 + 22 * (i // 2))
            g = 1.13 * i
            o = u * math.cos(g) + v * math.sin(g)
            a = c + X * x + o * 36
            lean = W.unit(o + X * side * 0.75)
            for j in range(2):
                p = a + lean * (16 + 30 * j)
                if fits(p, 440, 1130):
                    w.part = "oar"
                    w.plate(p, np.cross(lean, W.unit(np.cross(lean, X))), lean, (13, 13, 27), OAR)
            p = a + lean * 74 + X * side * 14
            if fits(p, 440, 1130):
                w.part = "blade"
                w.plate(p, o, W.unit(X * side + 0.35 * o), (28, 26, 46), OAR)


def ropes(w):
    """The ropes they pull on, two strings of beads twisted together, made fast to the wall at either end."""
    for k in range(20):
        f = math.tau * k / 20 + 0.31 + math.tau / 40
        if OPEN(f):
            continue
        c = ring(f, 700 if k % 2 else 560)
        u, v = ring(f, 1), np.cross(X, ring(f, 1))
        for side in (-1, 1):
            for i in range(19):
                x = side * (800 - 33 * i)
                g = 0.52 * i
                for e in (-1, 1):
                    o = (u * math.cos(g) + v * math.sin(g)) * e
                    p = c + X * x + o * 17
                    if fits(p, 440, 1135):
                        w.part = "bead"
                        w.plate(p, o, X, (27, 22, 29), ROPE if (i + (e > 0)) % 6 else W.BLUE)


def walls(w):
    """The two walls, which are coming in."""
    for side in (-1, 1):
        for m in range(11):
            r = 90 + 62.0 * m
            n = int(math.tau * r / 66)
            for i in range(n):
                f = math.tau * (i + 0.5 * (m % 2)) / n
                if OPEN(f) and r > 300:
                    continue
                zig = 24 * (1 if (i + m) % 2 else -1)
                p = X * side * (846 + zig) + ring(f, r)
                if fits(p, 440, 1140):
                    w.part = "wall"
                    w.plate(p, W.unit(X * side + 0.5 * ring(f, 1) * (1 if (i + m) % 2 else -1)), ring(f, 1), (54, 14, 58), WALL if (i + m) % 3 else W.BLUE)


def spring(w):
    """And a spring from the crew to the wall, so that nobody goes too far."""
    for k in range(10):
        f = math.tau * k / 10 + 0.31
        if OPEN(f):
            continue
        for side in (-1, 1):
            for i in range(26):
                g = math.tau * i / 6
                u, v = ring(f, 1), np.cross(X, ring(f, 1))
                p = X * side * (610 + 8.0 * i) + ring(f, 660) + (u * math.cos(g) + v * math.sin(g)) * 30
                if fits(p, 440, 1130):
                    w.part = "spring"
                    w.plate(p, u * math.cos(g) + v * math.sin(g), np.cross(X, u * math.cos(g) + v * math.sin(g)), (8, 9, 29), WALL)


def cup(w):
    """The cup."""
    c = np.array([0.0, -300.0, -690.0])
    for m in range(5):
        r = 62 + 9 * m
        for i in range(14):
            f = math.tau * i / 14
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "cup"
            w.plate(c + o * r + UP * 32 * m, W.unit(o - 0.28 * UP), UP, (math.tau * r / 14 - 4, 12, 29), W.BLUE if m != 3 else WALL)
    for i in range(9):
        f = -1.45 + 2.9 * i / 8
        w.part = "handle"
        w.plate(c + np.array([88 + 50 * math.cos(f), 66 + 52 * math.sin(f), 0]), [math.cos(f), math.sin(f), 0], [-math.sin(f), math.cos(f), 0], (20, 13, 22), WALL)
    for i in range(18):
        f = math.tau * i / 18
        o = np.array([math.cos(f), 0, math.sin(f)])
        w.part = "saucer"
        w.plate(c + o * 122 - UP * 26, W.unit(UP - 0.3 * o), o, (40, 11, 62), W.BLUE if i % 3 else WALL)
    for k in range(3):
        for i in range(7):
            w.part = "steam"
            w.plate(c + np.array([-34 + 34 * k + 15 * math.sin(0.9 * i + k), 168 + 27 * i, 0]), [0, 0, -1], W.unit([0.5 * math.cos(0.9 * i + k), 1, 0]), (9, 9, 25), W.BLUE)


def build(w):
    cup(w)
    ropes(w)
    crews(w)
    walls(w)
    spring(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "cup", "handle", "saucer", "steam", "blade", "bead", "bundle", "oar", "wall", "spring")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-330, 330, -1040], [0, 0, 0], 112),
    "front": eye([0, 40, -1130], [0, 0, 0], 108),
    "crew": eye([-300, 760, -760], [200, 560, 60], 100),
    "cup": eye([200, -160, -1050], [0, -250, -690], 88),
}
PARTS = {"nucleus": "Knot", "membrane": "Rigging", "cytoplasm": ("Rod", "layers"), "sky": "Coal"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Lantern", "Charge", 3), ("Moth", "Space", 3), ("Kitten", "Mass", 3), ("Hare", "Time", 3))]
HIVES = []
