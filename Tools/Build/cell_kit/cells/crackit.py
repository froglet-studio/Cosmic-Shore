"""A glow stick just after it was bent: the thin glass inside has snapped, and what was in it is meeting what was not.

Neither of them shines on its own. The light is made only along the line where the two touch, and it stays cold.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "crackit"
SEED = 1613
NAME = "Crack It and Shake It"
DESCRIPTION = "Bend it until you hear it go. Inside the soft tube there is a thin glass one, and inside that there is something that has been kept away from everything else on purpose. They have now met. It does not get warm. It only gets bright, all along the edge where one is curling into the other, and it will go on until some time after your bedtime and be on the floor of the car in the morning. Go in through the snapped end, past the teeth of the glass, and ride a curl out of the other side."
ORIGIN = {
    "maker": "a fairground, a long drive home, and two thumbs",
    "today": "it has been cracked and has not been shaken yet",
    "needs": "two waters that are dull apart and bright wherever they touch",
}
SHELL, DARK, BRIGHT = W.TEAMS
A = W.unit([0.80, 0.34, 0.48])
S = W.unit(np.cross([0.0, 1.0, 0.0], A))
T = np.cross(A, S)
UP = np.array([0.0, 1.0, 0.0])


def turn(a):
    return S * math.cos(a) + T * math.sin(a)


def tube(w):
    """The soft outside, left off over a third of the way round, with a rounded cap and a loop to hang it by."""
    for i, h in enumerate(np.arange(-690, 700, 74.0)):
        R = 850
        n = int(math.tau * R / 82)
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            o = turn(a)
            if o[2] > 0.05 + 0.14 * math.sin(h / 160):
                continue
            p = A * h + o * R
            if np.linalg.norm(p) < 1125:
                w.part = "tube"
                w.plate(p, o, A, (74, 12, 68), SHELL if i % 4 == 1 else W.BLUE)
    for s in (-1, 1):
        for r in range(5):
            b = 0.30 + 0.21 * r
            R = 850 * math.cos(b * 0.96)
            h = 700 + 330 * math.sin(b)
            n = max(6, int(math.tau * R / 82))
            for j in range(n):
                o = turn(math.tau * (j + 0.5 * (r % 2)) / n)
                if o[2] > 0.12:
                    continue
                p = A * s * h + o * R
                if np.linalg.norm(p) < 1130:
                    w.part = "tube"
                    w.plate(p, W.unit(o * math.cos(b) + A * s * math.sin(b)), np.cross(A, o), (76, 12, math.tau * R / n * 0.88), W.BLUE if r == 2 else SHELL)


def vial(w):
    """The glass inside, in two halves pulled apart, broken along a line with teeth in it."""
    for s in (-1, 1):
        n = 40
        for j in range(n):
            a = math.tau * j / n
            o = turn(a)
            tooth = 150 + 95 * abs(math.sin(4.5 * a + s)) + 46 * math.sin(11 * a)
            c = A * s * 20 + T * s * 36                                      # no longer in line
            for i, h in enumerate(np.arange(tooth, 900, 62.0)):
                p = c + A * s * h + o * 560
                if not 470 < np.linalg.norm(p) < 1060:
                    continue
                w.part = "tooth" if i == 0 else "vial"
                w.plate(p, o, A, (78 if i else 52, 9, 57 if i else 74), W.BLUE)
    rng = np.random.default_rng(SEED)
    for k in range(26):                                                      # splinters
        d = W.unit(rng.normal(size=3))
        p = d * rng.uniform(520, 760)
        u = W.tangent_pair(d)[0]
        w.part = "splinter"
        w.plate(p, d, u, (24 + 20 * rng.random(), 8, 80 + 40 * rng.random()), W.BLUE)


def curl(w, c, n, R, turns, spin, hand):
    """Two waters winding into each other: a dull arm and a bright edge along it, tightening to the middle."""
    u, v = W.tangent_pair(n)
    m = int(turns * 24)
    for arm in range(2):
        for i in range(m):
            f = i / m
            r = R * (1 - 0.86 * f)
            a = spin + hand * (math.tau * turns * f ** 0.8) + math.pi * arm
            o = u * math.cos(a) + v * math.sin(a)
            t = W.unit(np.cross(n, o) * hand - o * 0.25)
            lift = n * 70 * f
            p = c + o * r + lift
            if not 450 < np.linalg.norm(p) < 1090:
                continue
            L = max(20, math.tau * r * turns / m * 1.02)
            w.part = "dark" if arm else "bright"
            w.plate(p, n, t, (R * 0.20 * (1 - 0.6 * f), 20, L), DARK if arm else BRIGHT)
            if arm == 0:
                w.part = "edge"
                w.plate(p + o * R * 0.17 * (1 - 0.6 * f), n, t, (13, 30, L), BRIGHT if i % 3 else W.BLUE)


def build(w):
    vial(w)
    rng = np.random.default_rng(SEED + 1)
    put = []
    for d in W.fibonacci(150):
        for r in (700, 640):
            p = d * r + A * float(d @ A) * 260
            h, q = float(p @ A), np.linalg.norm(p - A * float(p @ A))
            R = rng.uniform(150, 250)
            if q > 800 - R * 0.3 or abs(h) > 820 or any(np.linalg.norm(p - x) < 0.86 * (R + y) for x, y in put):
                continue
            put.append((p, R))
            break
    for k, (p, R) in enumerate(put):
        n = W.unit(W.unit(p) + np.array([0, 0, 0.8]) + rng.normal(size=3) * 0.25)
        curl(w, p, n, R, 1.7 + 0.5 * (k % 2), k * 1.3, 1 if k % 2 else -1)
    tube(w)
    e = setting.Empty(w, np.array([0.0, 0.0, 1.0]), 280)
    for k, p in enumerate(e.places(40, 28, 80, low=480)):
        w.part = "fizz"
        w.ring(p, W.unit(p), 22 + 8 * (k % 3), 8, 9, 8, BRIGHT if k % 2 else W.BLUE)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tooth", "bright", "dark", "edge", "vial", "splinter", "tube")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(A * 940 + np.array([0, 60, 260]), [0, 0, 0], 104),
    "end": eye([60, 120, 1150], [0, 0, 0], 114),
    "curl": eye([-420, 240, 860], [-300, -160, 200], 100),
    "back": eye(-A * 700 + np.array([0, 60, 820]), [0, 0, 0], 108),
}
PARTS = {"nucleus": "Satonawall", "membrane": "Ripples", "cytoplasm": ("Spoon", "streams"), "sky": "Murk"}
FLORA = [
    {"species": "Lantern", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "JugVine", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Firefly", "Charge", 6), ("Squid", "Time", 3), ("Angelfish", "Space", 3), ("Raccoon", "Mass", 1))]
HIVES = []
