"""It is only where the cup was.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "wherethecupwas"
SEED = 2825
NAME = "It Came in From the Edges and Met in the Middle"
DESCRIPTION = "Somebody spilt the tea. It is a ring. You would think that it would be a brown patch, just as brown all over, but it has gone and put itself all round the outside, and there is hardly anything in the middle. The tea is held on to by its edge. It can't pull it in. So it dries from there, and more has to come out from the middle to fill it up, and it brings everything with it. All the little brown bits are being walked out to the edge and left there. They go out in a crowd. They are packed in like people at a barrier, and there are more behind. If they had been long and thin, like little sausages, it would not have worked, and they would have got themselves in a tangle on the top and dried where they were. But they are round. So it is a ring, and it has gone on the good table, and nobody is going to say who did it."
SUBJECT = "The coffee ring effect, stain ring from an evaporating drop, capillary flow carries particles to the pinned contact line, tea stain, Deegan, ellipsoidal particles suppress the ring"
ORIGIN = {
    "maker": "somebody who spilt their tea on the good table",
    "today": "it has nearly dried, and they have all been walked out to the edge",
    "needs": "a cloth, an hour ago",
}
TEA, WATER, CUP = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
TILT = W.unit(np.array([0.10, 0.80, -0.60]))      # the table is tipped up towards you
A = W.unit(np.cross(TILT, X))
B = np.cross(TILT, A)


def edge(g):
    """Where the tea stopped. It is not quite round."""
    return 905 + 34 * math.sin(2 * g + 0.4) + 22 * math.sin(3 * g + 1.9) + 9 * math.sin(7 * g)


def on(r, g, y=0.0):
    return A * r * math.cos(g) + B * r * math.sin(g) + TILT * y


def bit(w, p, k, dom, out, legs, step):
    """One little brown bit. It is round, and it has got to go where it is taken."""
    w.part = "bit"
    for q in W.fibonacci(14):
        w.plate(p + q * 25 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ out > 0.72 else dom)
    if legs:
        s = np.cross(TILT, out)
        for e in (-1, 1):
            w.part = "leg"
            w.plate(p - TILT * 43 * k + s * 11 * k * e + out * 11 * k * e * step, s, TILT - out * 0.35 * e * step, (9, 10, 25 * k), dom)


def build(w):
    rng = np.random.default_rng(30)
    laid = []

    def clear(p, r):
        if any(np.linalg.norm(p - q) < r + s for q, s in laid):
            return False
        laid.append((p, r))
        return True
    n = 104                                                                  # packed in at the edge, three and four deep
    for row in range(4):
        for i in range(n):
            g = math.tau * (i + 0.5 * (row % 2)) / n
            r = edge(g) - 20 - 50 * row
            if row > 1 and rng.random() < (0.35, 0.72)[row - 2]:
                continue
            k = rng.uniform(0.82, 1.04)
            p = on(r, g, 30 + rng.uniform(0, 13))
            if clear(p, 25 * k):
                bit(w, p, k, TEA, W.unit(on(1, g)), False, 1)
    for i in range(420):                                                     # and more coming, all from the middle
        lane = i % 18
        t = rng.random()
        r = 470 + 260 * t
        g = math.tau * (lane + 0.18 * math.sin(r / 60 + lane)) / 18
        p = on(r, g, 46 + 5 * rng.normal())
        if not fits(p, 490, 1140) or not clear(p, 37):
            continue
        bit(w, p, 0.92, TEA, W.unit(on(1, g)), True, 1 if i % 2 else -1)
    for lane in range(18):                                                   # the way the water is going
        for m in range(9):
            r = 480 + 34 * m
            g = math.tau * (lane + 0.5 + 0.18 * math.sin(r / 60 + lane)) / 18
            for e in (-1, 1):
                w.part = "water"
                w.plate(on(r, g, 4) + B * 0, TILT, on(1, g + 0.5 * e), (13, 9, 30), WATER) if m % 2 else None
    for i in range(150):                                                     # where it is held on to, and can't be pulled in
        g = math.tau * i / 150
        t = on(edge(g + 0.02), g + 0.02) - on(edge(g - 0.02), g - 0.02)
        for m in range(3):
            w.part = "rim"
            w.plate(on(edge(g) + 34 + 9 * m, g, 34 - 23 * m), W.unit(on(1, g) + TILT * (0.9 - 0.3 * m)), t, (25, 11, 36), WATER)
    for i in range(16):                                                      # the good table, what you can see of it: a cloth with a fringe
        for m in range(11):
            g = math.tau * (i + 0.5 + (m - 5) * 0.066) / 16
            r = edge(g) + 92 + (22 if m % 2 else 0)
            p = on(r, g, -14)
            if fits(p, 470, 1150):
                w.part = "table"
                w.plate(p, TILT, on(1, g), (15, 9, 58), W.BLUE if m % 3 else CUP)
    c = on(700, 2.2, 0) * 0 + np.array([-560.0, 700.0, 260.0]) * 0.98        # and the cup
    ax = W.unit(np.array([0.45, 0.75, -0.5]))
    a = W.tangent_pair(ax)[0]
    b = np.cross(ax, a)
    for y, r in ((-92, 66), (-60, 92), (-26, 112), (8, 126), (42, 134), (76, 139)):
        k = int(r / 5.6)
        for i in range(k):
            g = math.tau * (i + 0.5 * (y // 34 % 2)) / k
            o = a * math.cos(g) + b * math.sin(g)
            w.part = "cup"
            w.plate(c + ax * y + o * r, W.unit(o - ax * 0.45), ax + o * 0.45, (math.tau * r / k * 0.92, 11, 33), CUP if y not in (8,) or i % 2 else W.BLUE)
    for i in range(9):
        g = -1.3 + 2.6 * i / 8
        w.part = "cup"
        w.plate(c + a * (128 + 62 * math.cos(g)) + ax * (4 + 62 * math.sin(g)), a * math.cos(g) + ax * math.sin(g), ax * math.cos(g) - a * math.sin(g), (21, 13, 22), CUP)
    for r, k in ((60, 9), (102, 15), (146, 22), (188, 28)):
        for i in range(k):
            g = math.tau * i / k
            o = a * math.cos(g) + b * math.sin(g)
            w.part = "cup"
            w.plate(c - ax * (118 - 0.0011 * r * r) + o * r, ax, o, (math.tau * r / k * 0.9, 11, 38), CUP if r != 146 else W.BLUE)
    for i in range(26):                                                      # the spoon
        p = on(1010, 5.3 + 0.013 * (i - 13), 40) + W.unit(on(1, 5.3 + math.pi / 2)) * 0
        if fits(p, 480, 1150):
            w.part = "spoon"
            w.plate(p, TILT, on(1, 5.3 + math.pi / 2), (22, 14, 14), CUP)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "cup", "bit", "leg", "spoon", "rim", "water", "table")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 300, -1120], [0, 0, 0], 118),
    "edge": eye([260, 120, -1120], [120, -430, -620], 84),
    "above": eye([80, 960, -660], [0, 0, 0], 112),
    "side": eye([-1100, 260, -200], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Allofthem", "membrane": "Hewashesyoudry", "cytoplasm": ("Supper", "even"), "sky": "Teapots"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
