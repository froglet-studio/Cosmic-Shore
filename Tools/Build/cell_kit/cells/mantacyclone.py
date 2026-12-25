"""Thirty-six manta rays feeding nose to tail in a spiral round the core, and the sea drawn into it.

They wind up from below in a widening column, each banked into the turn with its mouth open. The plankton they chase is
combed into long curved streams, so the whole cell turns one way. Four have broken off to loop over backwards.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "mantacyclone"
SEED = 36
NAME = "Manta Cyclone"
DESCRIPTION = "Dozens of manta rays circle the core nose to tail, spinning the water into a feeding cyclone. Join the line, ride the streams of plankton between their wings, and climb the spiral to its open top."
PARTS = {"nucleus": "Radiolarian", "membrane": "Cilia", "cytoplasm": ("Dust", "layers"),
         "sky": "Abyss"}
ORIGIN = {
    "maker": "living mantas feeding together: the ring they swim pulls their food into the middle",
    "today": "schools steer by their neighbours (the schooling fauna); none makes a current or feeds in formation",
    "needs": "a flock that settles into a ring when there is enough to eat, and whose turning draws small things inward",
}
AXIS = W.unit(np.array([0.28, 0.93, -0.24]))
_U, _V = W.tangent_pair(AXIS)
RAYS, TURNS = 32, 3.35


def around(a):
    return _U * math.cos(a) + _V * math.sin(a)


def line(t):
    """The spiral they swim, t from the bottom (0) to the top (1)."""
    a = t * TURNS * math.tau
    h = -720 + 1440 * t
    r = 640 + 240 * abs(2 * t - 1) ** 1.6 * (1 if t > 0.5 else 0.25) + 26 * math.sin(3 * a)
    r = max(r, math.sqrt(max(0, 640 ** 2 - h * h)))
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
    w.part = "wing"
    for m in (-1, 1):
        for j in range(9):
            v = (j + 0.5) / 9
            z = 20 + 168 * v
            y = beat * 74 * v ** 1.7 + 5 * math.sin(math.pi * v)
            tilt = beat * 0.95 * v ** 0.8
            front, back = edge(v)
            n = max(2, int(round((front - back) / 25)))
            for i in range(n):
                x = back + (front - back) * (i + 0.5) / n
                dom = W.BLUE if i == n - 1 or (j == 8) else W.TEAMS[(own + (1 if abs(j - 3) < 2 and i == n // 2 else 0)) % 3]
                w.plate(p(x, y + 4 * math.sin(math.pi * (i + 0.5) / n), z * m), up - s * m * tilt, go, (17.5 * size, 4, (front - back) / n * 0.86 * size), dom)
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
        manta(w, c, go, W.unit(AXIS * 0.75 - out * 0.66), 1.0 + 0.16 * math.sin(k * 2.2), k, math.sin(k * 0.9))
    for k in range(4):                                           # barrel rolls, high above the spiral's waist
        a0 = k * math.tau / 4 + 0.5
        h = (260, -300, 300, -240)[k]
        e, f = around(a0), around(a0 + math.pi / 2)
        b = (0.5, 2.0, 3.4, 5.0)[k]
        hub = e * 955 + AXIS * h * 0.6
        c = hub + (f * math.cos(b) + AXIS * math.sin(b)) * 105
        manta(w, c, -f * math.sin(b) + AXIS * math.cos(b), hub - c, 0.86, k + 40, 0.5)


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
    D.paint(w, wing=b, tail=b, body=c, stream=c, coral=a)


_t = 0.42
SHOTS = {
    "whole": {"pos": (around(0.6) * 2050 + AXIS * 760).tolist(), "target": (-AXIS * 30).tolist(), "fov": 54},
    "line": {"pos": (line(_t) * 1.10 + AXIS * 80).tolist(), "target": line(_t + 0.05).tolist(), "fov": 82},
    "face": {"pos": (line(0.60) * 1.0 + AXIS * -20).tolist(), "target": line(0.555).tolist(), "fov": 74},
    "top": {"pos": (AXIS * 1250 + around(1) * 420).tolist(), "target": (AXIS * 250).tolist(), "fov": 76},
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
