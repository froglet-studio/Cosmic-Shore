"""Two plates in the dark are being pushed together by nothing at all.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "pushedbynothing"
SEED = 2694
NAME = "Two Plates Being Pushed Together by Nothing"
DESCRIPTION = "Take everything out of a box, the air and the light and the warmth, and what is left still shivers. There are waves in it of every length there is. Now hang up two plates, very close and very flat. Outside them any wave will fit. Between them only the ones that go in exactly, so there are fewer in there than out here, and the many lean on the few and the plates are pushed together. Nobody is pushing. Hendrik Casimir worked it out in 1948 and it was fifty years before anyone could hang two plates well enough to feel it."
SUBJECT = "The Casimir effect, two plates in a vacuum pushed together by quantum waves outside them."
ORIGIN = {
    "maker": "nothing, which cannot keep still",
    "today": "two plates, a hair apart, and getting closer",
    "needs": "a box with everything taken out of it",
}
CROWD, FEW, PLATE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
TURN = W.unit([1.0, 0.16, -0.22])                                           # the way across, from one plate to the other
UPISH = W.unit(UP - TURN * float(UP @ TURN))
SIDE = np.cross(TURN, UPISH)
GAP = 505.0


def at(x, y, z):
    return TURN * x + UPISH * y + SIDE * z


def plates(w):
    """The two plates, flat and very close, in little tiles, with a wire at each corner."""
    for s in (-1, 1):
        for i in range(-9, 10):
            for j in range(-9, 10):
                y, z = 62 * i, 62 * j
                if math.hypot(y, z) > 590:
                    continue
                w.part = "plate"
                w.plate(at(s * GAP, y, z), TURN, UPISH, (54, 13, 54), W.BLUE if math.hypot(y, z) > 540 or (i % 3 == 0 and j % 3 == 0) else PLATE)
        for a in range(4):
            f = math.pi / 4 + a * math.pi / 2
            p = at(s * GAP, 600 * math.sin(f), 600 * math.cos(f))
            pts = [p + (at(s * 780, 760 * math.sin(f), 760 * math.cos(f)) - p) * t for t in np.linspace(0.04, 1, 14)]
            w.part = "wires"
            w.rod([q for q in pts if fits(q)], 15, 15, 46, PLATE)


def outside(w):
    """Out here every length of wave there is will fit, and there are a great many of them."""
    rng = np.random.default_rng(21)
    for s in (-1, 1):
        for k in range(46):
            f = k * W.GOLDEN
            r = 545 * math.sqrt((k + 0.5) / 46)
            y0, z0 = r * math.sin(f), r * math.cos(f)
            long = 40 * (1.62 ** rng.uniform(0.6, 4.6))
            high = min(62, 14 + long * 0.22)
            g = rng.uniform(0, math.tau)
            pts = []
            for x in np.arange(556, 1120, 9.0):
                v = high * math.sin(math.tau * x / long + g)
                q = at(s * x, y0 + v * math.sin(g), z0 + v * math.cos(g))
                if fits(q):
                    pts.append(q)
            if len(pts) > 8:
                w.part = "any wave"
                w.rod(pts, 15, 11, 33, CROWD if k % 7 else W.BLUE)


def inside(w):
    """In here only the ones that go in exactly: one, or two halves, or three, or four."""
    for k in range(12):
        f = math.tau * (k + 0.5) / 12
        halves = 1 + k % 4
        for m, r in enumerate((478, 556)):
            if m and halves < 3:
                continue
            o = np.array([math.sin(f), math.cos(f)])
            c = np.array([math.cos(f), -math.sin(f)])
            for turn in (-1, 1):                                             # there and back at once, so that it stands still
                pts = []
                for x in np.linspace(-GAP + 16, GAP - 16, 110):
                    v = turn * (72 if halves < 3 else 48) * math.sin(math.pi * halves * (x + GAP) / (2 * GAP))
                    q = at(x, o[0] * r + c[0] * v, o[1] * r + c[1] * v)
                    if fits(q):
                        pts.append(q)
                w.part = "a wave that fits"
                w.rod(pts, 19, 15, 39, FEW)
            for h in range(halves + 1):                                      # where it does not move at all
                x = -GAP + 2 * GAP * h / halves
                if 0 < h < halves:
                    w.part = "still place"
                    w.plate(at(x, o[0] * r, o[1] * r), TURN, UPISH, (26, 26, 26), W.BLUE)


def push(w):
    """And so they are pushed."""
    for s in (-1, 1):
        for k in range(3):
            f = math.tau * k / 3 + 0.5
            for i in range(5):
                c = at(s * (1010 - 62 * i), 300 * math.sin(f), 300 * math.cos(f))
                if fits(c, far=1140):
                    w.part = "push"
                    for e in (-1, 1):
                        w.plate(c + UPISH * e * 30, SIDE, UPISH * e + TURN * s * 0.8, (17, 15, 62), PLATE)


def build(w):
    push(w)
    plates(w)
    inside(w)
    outside(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "push", "plate", "still place", "a wave that fits", "wires", "any wave")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-330, 520, -970], [0, 0, 0], 112),
    "between": eye([60, 240, -1140], [0, 0, 0], 110),
    "outside": eye([-1010, 260, -520], [0, 0, 0], 108),
    "above": eye([180, 1120, -120], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Magnet", "membrane": "Beads", "cytoplasm": ("Sherd", "streams"), "sky": "Homewiththeshopping"}
FLORA = [
    {"species": "Maidenhair", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Skunk", "Mass", 2), ("Backswimmer", "Time", 3), ("Glaucus", "Space", 3), ("Mayfly", "Charge", 5))]
HIVES = []
