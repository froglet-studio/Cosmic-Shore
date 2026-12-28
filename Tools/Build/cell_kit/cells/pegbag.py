"""A clothes peg with the core in the coil of its spring: two long wooden halves, wire arms holding them shut, a line across and the corner of a sheet.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "pegbag"
SEED = 2131
NAME = "It Is Coming On to Rain"
DESCRIPTION = "It was lovely when it went out. The core sits in the coil of the spring, which is the only part of a clothes peg that does any work, and it has held on through a whole summer of Mondays without being thanked. There are two bits of wood. They want to come apart. There is one gold wire, wound three times round the middle, that says no. Fly through the coil, and along between the halves, where it is dim and smells of soap, and out at the jaws, where the line goes through. There is half a sheet up here. The other half has already gone over next door. You can see it from the ridge, coming across the fields, quite grey, not hurrying. Somebody is running out with a basket on one hip. It is coming on to rain."
ORIGIN = {
    "maker": "a man from Vermont, after a great many people had made do with a split stick",
    "today": "Monday, and a good drying day until about ten minutes ago",
    "needs": "two long walls that want to part, and one coil in the middle that will not let them",
}
SHEET, WOOD, WIRE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
A = W.unit([0.42, 0.88, 0.20])                                               # along the peg, towards the jaws
Z = W.unit(np.array([-0.30, 0.05, 0.95]) - A * float(np.array([-0.30, 0.05, 0.95]) @ A))    # through the coil
X = np.cross(A, Z)


def at(x, a, z):
    return X * x + A * a + Z * z


def ok(p, lo=446, hi=1160):
    return lo < np.linalg.norm(p) < hi


def halves(w):
    """The two halves: flat inside, round-backed, with the grain running along, a groove for the coil, and the notches at the jaws."""
    for s in (-1, 1):
        for i in range(-15, 15):
            a = i * 74.0 + 37
            lean = 0.0 if a > 0 else -0.16 * a                                # apart at the finger end
            groove = 0.0
            if abs(a) < 520:
                groove = max(0.0, math.sqrt(max(0.0, 520 ** 2 - a * a)) - 150)
            near = 70 + lean + groove
            if 700 < a < 850:
                near += 62 * math.sin(math.pi * (a - 700) / 150)              # where the line goes
            back = 330 + 0.7 * lean + groove * 0.62 - (130 * (a - 640) / 460 if a > 640 else 0)
            for j in range(-3, 4):
                z = j * 74.0
                for part, x, n in (("face", near, -1), ("back", back + 26 * (1 - (j / 3) ** 2), 1)):
                    p = at(s * x, a, z)
                    if ok(p):
                        w.part = part
                        w.plate(p, X * s * n + Z * (0.10 * j if n > 0 else 0), A, (69, 9, 70), W.BLUE if (j + 7 * s) % 5 == 0 and part == "back" else WOOD)
            for t in np.arange(near + 45, back - 20, 74):
                for zs in (-1, 1):
                    p = at(s * t, a, zs * 258)
                    if ok(p):
                        w.part = "side"
                        w.plate(p, Z * zs, A, (68, 9, 70), WOOD)


def spring(w):
    """One wire: an arm down the back of one half, three turns round the core, and an arm down the back of the other."""
    pts = []
    r = 498
    for k in range(151):
        f = math.tau * 3 * k / 150 + math.pi / 2
        pts.append(at(r * math.cos(f), r * math.sin(f), -210 + 420 * k / 150))
    w.part = "coil"
    w.rod(pts, 62, 56, 70, WIRE)
    for s, z in ((-1, -330), (1, 330)):
        q = [at(s * 520, 60, z), at(s * 540, 260, z), at(s * 500, 460, z), at(s * 470, 640, z * 0.98), at(s * 420, 700, z * 0.6), at(s * 408, 710, 0), at(s * 420, 700, -z * 0.5)]
        w.part = "arm"
        w.rod([p for p in q if ok(p, 470, 1130)], 56, 52, 66, WIRE)


def line(w):
    """The line, two strands twisted, and the sheet that hangs from it, blowing."""
    y = W.unit(UP - Z * float(UP @ Z))
    x = np.cross(y, Z)
    c = at(0, 775, 0)
    for e in (-1, 1):
        for sign in (0, math.pi):
            pts = []
            for i in range(60):
                t = 40 + 17.0 * i
                g = Z * e * t + UP * (0.00012 * t * t) + (X * math.cos(t / 42 + sign) + A * math.sin(t / 42 + sign)) * 25
                if ok(c + g, 470, 1140):
                    pts.append(c + g)
            if len(pts) > 2:
                w.part = "line"
                w.rod(pts, 30, 26, 52, W.BLUE if sign else WIRE)
    for e in (-1,):                                                          # the sheet, away behind the peg
        for i in range(12):
            for j in range(23):
                z = e * (330 + 62 * i)
                drop = 62.0 * j
                sway = 105 * math.sin(z / 175 + drop / 330) * min(1, drop / 260) + 0.34 * drop
                p = c + Z * z - UP * (30 + drop) - X * e * sway * 0.9
                if not ok(p, 470, 1140):
                    continue
                du = Z - X * e * 0.9 * 105 / 175 * math.cos(z / 175 + drop / 330) * min(1, drop / 260)
                dv = -UP - X * e * 0.9 * (0.34 + 105 / 330 * math.cos(z / 175 + drop / 330))
                w.part = "sheet"
                w.plate(p, np.cross(du, dv), dv, (59, 13, 62), W.BLUE if i % 4 == 1 or j % 7 == 3 else SHEET)


def rain(w):
    """The first few big drops."""
    rng = np.random.default_rng(SEED)
    g = W.unit(-UP + X * 0.22)
    for i in range(46):
        d = W.unit(rng.normal(size=3) + UP * 0.35)
        p = d * rng.uniform(640, 1090)
        if ok(p):
            w.part = "rain"
            w.plate(p, W.tangent_pair(g)[0], g, (22, 20, 96), SHEET)


def build(w):
    spring(w)
    line(w)
    halves(w)
    rain(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "coil", "arm", "line", "face", "back", "side", "sheet", "rain")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(-560, -160, -960), at(0, 60, 0), 110),
    "coilside": eye(at(-300, -160, 1080), at(0, 60, -80), 114),
    "jaws": eye(at(560, 860, 560), at(0, 560, -80), 104),
    "coil": eye(at(640, -260, 620), at(-60, 60, -60), 108),
}
PARTS = {"nucleus": "Washingline", "membrane": "Lidwasloose", "cytoplasm": ("Linen", "streams"), "sky": "Patchwork"}
FLORA = [
    {"species": "Hibiscus", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Starling", "Space", 4), ("Hare", "Time", 3), ("Hedgehog", "Mass", 2), ("Firefly", "Charge", 4))]
HIVES = []
