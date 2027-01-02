"""Two strips of hook and loop tape coming apart, with the core in the gap: a roof of small stiff hooks, a floor of soft loops, and all of them letting go.

A man came back from a walk with burrs on his dog, and looked at one through a microscope, and there it was.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "lookedround"
SEED = 1901
NAME = "Everybody in the Library Looked Round"
DESCRIPTION = "You only wanted your pencil case. You thought that if you did it very slowly it would be quieter. It is not quieter. It is only longer. The core is in the gap, where the two halves are coming apart. Over your head there are hooks, hundreds of them, all the same, and under you there are loops, soft ones, all different, and every loop has got hold of a hook and does not want to let go, and every one that does lets out a tiny shout. Go in where it is open and fly down to where it is still holding. There is a lady at a desk. She has not looked up. That is worse."
ORIGIN = {
    "maker": "a man with a dog that had been in a hedge",
    "today": "it is the quiet study area",
    "needs": "a road between a roof that grabs and a floor that is easily caught",
}
HOOK, LOOP, FLUFF = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
X = np.array([1.0, 0.0, 0.0])
Z = np.array([0.0, 0.0, 1.0])
TURN = 0.30


def spin(p):
    """The whole of it turned a little, so that the first view looks into the mouth of it from one side."""
    c, s = math.cos(TURN), math.sin(TURN)
    p = np.asarray(p, float)
    return np.array([c * p[0] + s * p[1], -s * p[0] + c * p[1], p[2]])


def ok(p, lo=448, hi=1128):
    return lo < np.linalg.norm(p) < hi


def roof(x):
    """The top strip: still holding at the left and bending up and away to the right."""
    return -330 + 0.00118 * max(0.0, x + 1000) ** 1.86


def floor_y(x, z):
    return -560 + 30 * math.sin(x / 150 + z / 210)


def strips(w):
    """The two backings, woven, and the stitching along the sides of the top one."""
    last = None
    for i in range(44):
        x = -960 + 52.0 * i
        y = roof(x)
        sl = (roof(x + 5) - roof(x - 5)) / 10
        if last is not None and x - last < 58 / math.sqrt(1 + sl * sl):
            continue
        last = x
        g = W.unit(X + UP * sl)
        n = np.cross(Z, g)
        for j in range(-8, 9):
            p = np.array([x, y + 116 * n[1], j * 62.0]) + X * n[0] * 116
            if ok(spin(p)):
                w.part = "back"
                w.plate(spin(p), spin(n), spin(g), (58, 11, 54), W.BLUE if abs(j) in (7,) or (last // 52) % 7 == 0 else HOOK)
    for i in range(-15, 16):
        for j in range(-10, 11):
            p = np.array([i * 66.0, floor_y(i * 66.0, j * 66.0), j * 66.0])
            if ok(spin(p)):
                w.part = "floor"
                w.plate(spin(p), spin(W.unit([-0.2 * math.cos(p[0] / 150 + p[2] / 210), 1, 0])), spin(Z), (60, 9, 60), W.BLUE if (i + j) % 3 else LOOP)


def hooks(w):
    """The hooks: a thick stem bent round at the end like a walking stick, in straight rows, every other row the other way."""
    x, row = -930.0, 0
    while x < 1000:
        sl = (roof(x + 5) - roof(x - 5)) / 10
        g = W.unit(X + UP * sl)
        n = np.cross(Z, g)
        for j in range(-6, 7):
            z = j * 80.0 + (40 if row % 2 else 0)
            foot = np.array([x, roof(x), z]) + n * 100
            side = g if row % 2 else -g
            last = None
            for k in range(9):
                t = k / 8
                if t < 0.45:
                    q = foot - n * 300 * t
                else:
                    f = (t - 0.45) / 0.55 * 3.7
                    q = foot - n * (135 + 44 * math.sin(f)) + side * 44 * (1 - math.cos(f))
                if last is not None:
                    p, d = spin((q + last) / 2), spin(q - last)
                    if ok(p):
                        gg = W.unit(d)
                        w.part = "hook"
                        w.plate(p, W.unit(np.cross(gg, spin(Z))), gg, (25, 22, np.linalg.norm(d) * 0.95), HOOK if k < 7 else W.BLUE)
                last = q
        x += 104 / math.sqrt(1 + sl * sl)
        row += 1


def loops(w):
    """The loops: soft arches at every angle; the ones near the hinge are pulled up tall by a hook, and some have snapped."""
    rng = np.random.default_rng(SEED)
    for k in range(470):
        x, z = rng.uniform(-960, 960), rng.uniform(-690, 690)
        y = floor_y(x, z)
        gap = roof(x) - 60 - y
        pulled = 60 < gap < 420 and rng.random() < 0.7
        tall = min(gap, 330) if pulled else rng.uniform(55, 130)
        wide = 30 if pulled else rng.uniform(34, 62)
        a = rng.uniform(0, math.tau)
        o = np.array([math.cos(a), 0, math.sin(a)])
        lean = np.array([rng.normal() * 0.25, 0, rng.normal() * 0.25]) * (0 if pulled else 1)
        snapped = pulled and rng.random() < 0.3
        m = 14 if pulled else 9
        last = None
        for i in range(m + 1):
            t = i / m
            f = math.pi * t
            q = np.array([x, y, z]) + o * wide * -math.cos(f) + (UP + lean) * tall * math.sin(f) ** (0.6 if pulled else 0.9)
            if last is not None and not (snapped and 0.36 < t < 0.64):
                p, d = spin((q + last) / 2), spin(q - last)
                if ok(p):
                    g = W.unit(d)
                    s = np.cross(o, UP)
                    w.part = "loop"
                    w.plate(p, W.unit(np.cross(g, spin(s))), g, (15, 9, np.linalg.norm(d) * 0.93), FLUFF if pulled else (LOOP if k % 4 else W.BLUE))
            last = q
    for k in range(230):                                                     # fluff and hair that it has picked up since it was new
        x = rng.uniform(-900, 1000)
        q = np.array([x, roof(x) - rng.uniform(20, 120), rng.uniform(-540, 540)])
        d = W.unit(rng.normal(size=3))
        bend = np.cross(d, W.unit(rng.normal(size=3))) * 0.35
        for i in range(4):
            p = spin(q)
            if ok(p, 460):
                w.part = "fluff"
                w.plate(p, W.tangent_pair(d)[0], d, (13, 8, 36), FLUFF)
            q = q + d * 38
            d = W.unit(d + bend)


def build(w):
    hooks(w)
    loops(w)
    strips(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hook", "loop", "floor", "back", "fluff")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([420, -60, 1060], [-60, -60, 0], 116),
    "mouth": eye([1090, 0, 260], [-300, -120, 0], 108),
    "holding": eye([-420, -160, 960], [-640, 40, 100], 104),
    "roof": eye([360, -380, 640], [100, 420, -80], 106),
}
PARTS = {"nucleus": "Allthewayround", "membrane": "Thebottomline", "cytoplasm": ("Burr", "disc"), "sky": "Mostofithere"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "PricklyPear", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Gecko", "Charge", 3), ("Hedgehog", "Mass", 2), ("Moth", "Space", 4), ("Hare", "Time", 1))]
HIVES = []
