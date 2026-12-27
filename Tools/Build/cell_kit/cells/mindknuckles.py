"""The inside of a cheese grater, looking up: four walls of raised lips leaning over the core, and long curls coming through them.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "mindknuckles"
SEED = 2011
NAME = "Mind Your Knuckles"
DESCRIPTION = "It has got four sides, and people use one. This is the side for cheese. That one is for nutmeg, and it bites. That one is for slices. Nobody has ever been able to tell you what the fourth one is for, and it has been in the family for sixty years. The core is up the middle, in the dry, with the snow coming down. It goes scrape, and all along one wall a row of little mouths each say one thing, and it is cheese. The curls let go and drop, and they have not finished uncurling. Fly up between them. There is only a small bit of the block left now. That is always when it happens. Somebody always says it, too, and it is always a second late."
ORIGIN = {
    "maker": "whoever is on cheese",
    "today": "enough has been done for four people, and he is still going",
    "needs": "a tower with a mouth at every step of the wall, and soft things falling down the middle",
}
STEEL, CHEESE, GRIP = W.TEAMS
A = W.unit([0.22, 0.93, -0.30])
B = W.unit(np.cross(A, [0.45, 0.0, 0.89]))
C = np.cross(B, A)
UP = np.array([0.0, 1.0, 0.0])


def frame(k):
    """The outward way and the sideways way of wall k."""
    f = math.tau * k / 4 + 0.35
    o = B * math.cos(f) + C * math.sin(f)
    return o, np.cross(A, o)


def ok(p, lo=446, hi=1140):
    return lo < np.linalg.norm(p) < hi


def out(h):
    return 640 - 0.20 * h


def walls(w):
    """Four leaning walls: one of big lips, one of slots, one of small teeth, and the front one cut away to a few strips."""
    for k in range(4):
        o, s = frame(k)
        lean = W.unit(o + A * 0.20)
        for i in range(-7, 9):
            h = i * 88.0
            half = out(h) * 0.94
            for j in range(-4, 5):
                x = j * half / 4.5
                if k == 0 and abs(j) < 4 and i > -6:                        # the near wall is open
                    continue
                p = o * out(h) + s * x + A * h
                if not ok(p):
                    continue
                hole = abs(j) < 4 and -6 < i < 7 and ((i + j) % 2 == 0 if k != 2 else i % 3 == 0)
                if hole:
                    if k == 2:
                        continue
                    q = p + lean * 34 + A * 18                               # a lip, pushed out and open on its upper side
                    for m in (-1, 0, 1):
                        w.part = "lip"
                        w.plate(q + s * m * 40 - A * 9 * abs(m), W.unit(lean + A * 0.75 + s * 0.55 * m), s, (42, 14, 54), W.BLUE if m == 0 else STEEL)
                    continue
                w.part = "wall"
                w.plate(p, lean, A, (half / 4.5 * 0.94, 11, 83), W.BLUE if abs(j) == 4 else STEEL)
    for k in range(4):                                                       # a rolled hem at the foot, and the frame at the top
        o, s = frame(k)
        for h, t in ((-690, 26), (770, 30)):
            for j in range(-8, 9):
                p = o * (out(h) + 8) + s * j * out(h) / 8.3 + A * h
                if ok(p):
                    w.part = "hem"
                    w.plate(p, o, s, (t * 2, t, out(h) / 8.3 * 0.9), GRIP)


def handle(w):
    """The hoop on the top."""
    o, s = frame(1)
    for i in range(26):
        f = math.pi * (i + 0.5) / 26
        p = A * (800 + 270 * math.sin(f)) + s * 420 * math.cos(f)
        g = W.unit(A * 270 * math.cos(f) - s * 420 * math.sin(f))
        for e in range(4):
            u = math.tau * e / 4
            d = o * math.cos(u) + np.cross(g, o) * math.sin(u)
            q = p + d * 34
            if ok(q):
                w.part = "grip"
                w.plate(q, d, g, (52, 16, 50), GRIP)


def curls(w):
    """Curls: flat ribbons rolling up as they fall, fresh ones still held by a lip."""
    rng = np.random.default_rng(SEED)
    placed = []
    for t in range(900):
        if len(placed) > 38:
            break
        c = B * rng.uniform(-560, 560) + C * rng.uniform(-560, 560) + A * rng.uniform(-640, 560)
        if not 560 < np.linalg.norm(c) < 960 or any(np.linalg.norm(c - q) < 190 for q in placed):
            continue
        r = np.linalg.norm(c - A * float(c @ A))
        if r > 520 and rng.random() < 0.6:
            continue
        o, s = frame(0)
        if min(np.linalg.norm(c - q) for q in (o * 420 - A * 640 + s * 200, o * 470 + s * 420 + A * 330)) < 330:
            continue                                                         # leave the two best places to look from clear
        placed.append(c)
        ax = W.unit(rng.normal(size=3) + C * 0.8)
        u, v = W.tangent_pair(ax)
        R, a, h = rng.uniform(62, 92), rng.uniform(0, 6), -40.0
        for i in range(int(rng.integers(13, 22))):
            q = c + (u * math.cos(a) + v * math.sin(a)) * R + ax * h
            n = u * math.cos(a) + v * math.sin(a)
            if ok(q):
                w.part = "curl"
                w.plate(q, n, np.cross(ax, n), (62, 11, 36), W.BLUE if i == 0 else CHEESE)
            a += 40 / R
            R *= 0.975
            h += 9.0
    for i in range(110):                                                    # the snow at the bottom
        x, y = rng.normal(size=2) * 250
        z = -620 + 160 * math.exp(-(x * x + y * y) / 90000) + rng.normal() * 22
        p = B * x + C * y + A * z
        if ok(p, 460):
            w.part = "heap"
            w.plate(p, W.unit(rng.normal(size=3) + A), rng.normal(size=3), (30, 14, 74), CHEESE if i % 6 else W.BLUE)


def build(w):
    walls(w)
    handle(w)
    curls(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "curl", "lip", "grip", "hem", "wall", "heap")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


_O, _S = frame(0)
SHOTS = {
    "whole": eye(_O * 1000 + _S * 250 + A * 120, [0, 0, 0], 112, A),
    "up": eye(_O * 420 - A * 640 + _S * 200, -_O * 180 + A * 340, 106, A),
    "wall": eye(_O * 470 + _S * 420 + A * 330, -_O * 500 - _S * 400, 104, A),
    "outside": eye(-_O * 960 + _S * 560 + A * 100, [0, 0, 0], 104, A),
}
PARTS = {"nucleus": "Weddingcake", "membrane": "Puzzle", "cytoplasm": ("Crumbs", "even"), "sky": "Cowherd"}
FLORA = [
    {"species": "Banksia", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Charge", 3), ("Moth", "Space", 4), ("Raccoon", "Mass", 2), ("Ladybird", "Time", 4))]
HIVES = []
