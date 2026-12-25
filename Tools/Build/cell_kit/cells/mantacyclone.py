"""Sixteen great manta rays feeding nose to tail in a spiral round the core, and the sea drawn into it.

They wind up from below in a widening column, each banked into the turn with its mouth open. The plankton they chase is
combed into long curved streams, so the whole cell turns one way. Two have broken off to turn alone, one over each pole.
"""
import math

import numpy as np

import detail as D
import land
import world as W

KEY = "mantacyclone"
SEED = 36
NAME = "Manta Cyclone"
DESCRIPTION = "Sixteen great manta rays circle the core nose to tail, spinning the water into a feeding cyclone. Join the line, ride the streams of plankton between their wings, and climb the spiral to its open top."
PARTS = {"nucleus": "Radiolarian", "membrane": "Cilia", "cytoplasm": ("Dust", "layers"),
         "sky": "Abyss"}
ORIGIN = {
    "maker": "living mantas feeding together: the ring they swim pulls their food into the middle",
    "today": "schools steer by their neighbours (the schooling fauna); none makes a current or feeds in formation",
    "needs": "a flock that settles into a ring when there is enough to eat, and whose turning draws small things inward",
}
AXIS = W.unit(np.array([0.28, 0.93, -0.24]))
_U, _V = W.tangent_pair(AXIS)
RAYS, TURNS = 14, 2.15


def around(a):
    return _U * math.cos(a) + _V * math.sin(a)


def line(t):
    """The spiral they swim, t from the bottom (0) to the top (1)."""
    a = t * TURNS * math.tau
    h = -500 + 1000 * t
    r = 800 - 70 * abs(2 * t - 1) ** 2 + 18 * math.sin(3 * a)
    return around(a) * r + AXIS * h


def manta(w, c, go, up, size, k, beat):
    """Wings that beat, a mouth with a scoop each side, gills, and a whip of a tail."""
    go = W.unit(go)
    up = W.unit(up - go * float(up @ go))
    s = np.cross(go, up)
    own = k % 3
    p = lambda x, y=0.0, z=0.0: c + (go * x + up * y + s * z) * size

    def edge(v):                                                 # half the depth of the wing, front and back, v out along it
        return 62 * (1 - v) ** 0.75 + 5 - 40 * v ** 1.6, -(66 * (1 - v) ** 1.5 + 6) - 52 * v ** 1.3
    n = 15
    for m in (-1, 1):
        for j in range(n):
            v = (j + 0.5) / n
            z = 16 + 176 * v
            y = beat * 62 * v ** 1.7 + 5 * math.sin(math.pi * v)
            tilt = beat * 0.80 * v ** 0.8
            front, back = edge(v)
            k_ = max(2, int(round((front - back) / 19)))
            for i in range(k_):
                q = (i + 0.5) / k_
                x = back + (front - back) * q
                lift = 6 * math.sin(math.pi * q) * (1 - v)
                mark = 0.10 < v < 0.52 and abs(q - 0.80 + 0.55 * v) < 0.13          # the pale mark on each shoulder
                w.part = "edge" if i == k_ - 1 or j == n - 1 else "mark" if mark else "wing"
                w.plate(p(x, y + lift, z * m), up - s * m * tilt, go, (176 / n * 0.95 * size, 3.2 * size, (front - back) / k_ * 0.92 * size), W.BLUE if w.part == "edge" else W.TEAMS[0])
                if i < k_ - 1 and j < n - 2 and i:
                    w.part = "belly"
                    w.plate(p(x, y - 7 - lift, z * m), up - s * m * tilt, go, (176 / n * 0.95 * size, 2.4 * size, (front - back) / k_ * 0.92 * size), W.TEAMS[0])
    w.part = "body"
    for i in range(8):
        x = 60 - 19 * i
        half = (17, 21, 22, 21, 18, 14, 10, 6)[i]
        w.plate(p(x, 9), up, go, (2 * half * size, 7 * size, 16.5 * size), W.TEAMS[(own + 1) % 3] if i % 3 else W.BLUE)
        w.plate(p(x, -8), up, go, (1.8 * half * size, 5 * size, 16.5 * size), W.TEAMS[(own + 2) % 3])
        if 1 < i < 6:
            for m in (-1, 1):
                w.plate(p(x, -12, (half + 6) * m), up, s * m + go * 0.3, (4 * size, 3 * size, 18 * size), W.BLUE)
    for m in (-1, 1):                                            # the two scoops beside the mouth
        w.rod([p(66, 2, 19 * m), p(84, -2, 23 * m), p(98, -10, 20 * m)], 15 * size, 5 * size, 17 * size, W.TEAMS[own], normal=s)
        w.add(p(58, 6, 27 * m), W.frame(s * m, up), (7 * size, 7 * size, 7 * size), W.BLUE)
    w.part = "tail"
    w.rod([p(-92 - 24 * i, 8 + 3 * math.sin(i + k), 7 * math.sin(i * 0.9 + k)) for i in range(8)], 5 * size, 5 * size, 27 * size, lambda i, n: W.BLUE if i % 3 == 2 else W.TEAMS[own], normal=up, taper=lambda t: 1.2 - 0.7 * t)
    w.sow(p(-20, 24), up, W.LEDGE)


def rays(w):
    for k in range(RAYS):
        t = (k + 0.5) / RAYS
        c, go = line(t), line(t + 0.004) - line(t - 0.004)
        out = W.unit(c - AXIS * float(c @ AXIS))
        manta(w, c, go, W.unit(AXIS * 0.75 - out * 0.66), 1.85 + 0.10 * math.sin(k * 2.2), k, math.sin(k * 1.35))
    for m in (-1, 1):                                            # and one alone over each pole
        c = AXIS * 860 * m + around(0.8 * m) * 60
        manta(w, c, around(0.8 * m + math.pi / 2), AXIS * m, 1.5, 40 + m, 0.7)


def plankton(w):
    """Thirty streams, each a dashed line that starts wide and is wound in toward the core."""
    w.part = "stream"
    for k in range(30):
        a0 = k * W.GOLDEN
        h0 = -620 + 1240 * (k + 0.5) / 30
        P = []
        for q in np.linspace(0, 1, 46):
            a = a0 + 2.1 * q
            r0 = math.sqrt(max(1.0, 1090 ** 2 - h0 * h0))
            r1 = math.sqrt(max(80.0 ** 2, 505 ** 2 - (h0 * 0.65) ** 2))
            r = r1 + (r0 - r1) * (1 - q) ** 1.35
            P.append(around(a) * r + AXIS * (h0 * (1 - 0.35 * q) + 22 * math.sin(6 * q + k)))
        P = W.resample(P, 34)
        for i in range(len(P) - 1):
            f = P[i + 1] - P[i]
            if (i * 5 + k) % 7 == 0:                             # a larger drifter now and then: a small hoop with a spark in it
                w.ring(P[i], f, 13, 5, 5, 6, W.TEAMS[(k + 1) % 3])
                w.add(P[i], W.frame(W.unit(f)), (6, 6, 6), W.BLUE)
            else:
                grow = 0.6 + 0.6 * math.sin(math.pi * i / len(P))
                w.plate(P[i], P[i], f, (8 * grow, 4, 22 * grow), W.TEAMS[k % 3])


def station(w):
    """The ground below is a cleaning station: low coral heads in rings, swept round the way the water turns."""
    w.part = "coral"
    for j in range(1, 17):
        th = math.pi * j / 17
        n = int(math.tau * math.sin(th) * 424 / 62)
        for k in range(n):
            a = (k + 0.5 * (j % 2)) * math.tau / n + 0.9 * math.cos(th)
            d = around(a) * math.sin(th) + AXIS * math.cos(th)
            e = around(a + math.pi / 2)
            if (j * 3 + k) % 9 == 0:
                w.sow(d * 424, d, (W.BED, W.CLIMB, W.BASKET)[(j + k) % 3])
                continue
            dom = W.TEAMS[int((a / math.tau * 6 + 0.5 * j) % 3)]
            for q in range(3):                                   # three blades, bent over by the current
                o = W.unit(d + e * (0.30 + 0.30 * q))
                tall = (25, 40, 30)[q]
                w.plate(d * (420 + tall * 0.5) + e * (17 * q - 17) + o * 3, e - d * 0.4, o, (26 - 5 * q, 4, tall), dom if q != 1 or k % 3 else W.BLUE)


def build(w):
    rays(w)
    plankton(w)
    station(w)
    a, b, c = W.TEAMS
    D.paint(w, wing=b, tail=b, body=b, mark=c, belly=a, stream=c, coral=a)
    land.first(w, "mark", "edge", "wing", "body")


_t = 0.42
SHOTS = {
    "whole": {"pos": (AXIS * 1120 + around(1) * 330).tolist(), "target": (AXIS * 250).tolist(), "fov": 112},
    "line": {"pos": (W.unit(line(_t) + AXIS * 190) * 1130).tolist(), "target": (line(_t + 0.10) * 0.96).tolist(), "fov": 96},
    "face": {"pos": (line(0.62) * 1.0 + AXIS * -60).tolist(), "target": line(0.53).tolist(), "fov": 96},
    "side": {"pos": (W.unit(around(0.6) + AXIS * 0.75) * 1172).tolist(), "target": [0, 0, 0], "fov": 108},
}
FLORA = [
    {"species": "GiantKelp", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 2.2},
    {"species": "Coral", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.0},
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "BrainCoral", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.9},
    {"species": "Frond", "element": "Space", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.7},
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Reed", "element": "Mass", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ray", "Time"), ("Ray", "Space"), ("Copepod", "Time"), ("Salp", "Time"), ("Clawfish", "Mass"), ("Tern", "Charge"))]
HIVES = []
