"""A dodo, with the core where its dinner is.

It is as tall as a table and as round as one, and there is not one thing in the world that it is worried about.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dodo"
SEED = 1055
NAME = "Nobody Had Ever Bothered It"
DESCRIPTION = "This is what happens to a pigeon that is left on an island with a great deal of fruit and nobody to run away from. It gave up its wings, and it kept the best part of its breakfast. The core is in its stomach. Fly in between the feathers and once round the inside, then out and along that remarkable bill."
PARTS = {"nucleus": "Sushibelt", "membrane": "Cutlery", "cytoplasm": ("Notgoneyet", "layers"), "sky": "Aboutthemenu"}
ORIGIN = {
    "maker": "a living dodo and the fruit that it is following along the beach",
    "today": "everything that moves is ready to run",
    "needs": "a creature with no fear in it at all: it walks up to a pilot to see what it is, and there is nothing in its life that would teach it not to",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FEATHER, FACE, BILL = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


GO = W.unit(X + Z * 0.22)
SIDE = np.cross(Y, GO)
DOOR = W.unit(Z + X * 0.10 - Y * 0.06)


def beast(w):
    # a coat of big shingled feathers, open on the side that you come from
    rx, ry, rz = 590, 560, 650
    for q, d in enumerate(W.fibonacci(560)):
        out = W.unit(SIDE * d[0] / rx + Y * d[1] / ry + GO * d[2] / rz)
        p = SIDE * d[0] * rx + Y * d[1] * ry + GO * d[2] * rz + Y * 20
        c = W.unit(p) @ DOOR
        if c > 0.80:
            continue
        g = W.unit(-GO - Y * 0.55 - out * ((-GO - Y * 0.55) @ out))
        w.part = "door" if c > 0.72 else "feather"
        w.plate(p + out * 8, W.unit(out - g * 0.16), g, (74, 26 if c > 0.72 else 7, 92), BILL if c > 0.72 else W.BLUE if q % 9 == 0 else FEATHER)
    # neck and head
    neck = [at(430, 480, 90), at(640, 640, 130), at(500, 820, 160), at(560, 900, 180)]
    tube(w, neck, [(0, 190), (0.4, 126), (1, 96)], [(0, 190), (0.4, 126), (1, 96)], 9, 48, lambda s, f, i, q: ("neck", W.BLUE if (i + q) % 7 == 0 else FEATHER), back=-GO, lo=560, hi=960, thick=12)
    h = hold(at(560, 760, 190), 480, 950)
    g = W.unit(GO - Y * 0.22 + Z * 0.20)
    o = W.unit(Y - g * (Y @ g))
    s_ = np.cross(o, g)
    w.part = "head"
    ball(w, h, (s_, o, g), (118, 122, 140), 130, (42, 20, 42), lambda q, d: FACE if d[2] > -0.25 else FEATHER)
    # the bill: deep, straight, and then a great hook
    for m in (1, -1):
        pts = [h + g * L + o * (m * 26 + (0 if m > 0 else 4) - (0.0042 * max(0, L - 230) ** 2 if m > 0 else 0)) for L in range(130, 380 if m > 0 else 320, 36)]
        w.part = "bill"
        for x in (-1, 0, 1):
            w.rod([hold(p + s_ * x * 34 * (1 - 0.0022 * j * 36) + o * m * (14 if x == 0 else 0), 480, 1135) for j, p in enumerate(pts)], 42, 40, 34, BILL, normal=s_ if x else o, taper=lambda t: 1.35 - 0.6 * t)
    for m in (-1, 1):
        w.part = "eye"
        e = h + s_ * m * 116 + o * 34 + g * 40
        n_ = W.unit(s_ * m + g * 0.2)
        w.ring(e, n_, 38, 22, 30, 12, BILL, face="axis")
        w.plate(e + n_ * 8, n_, g, (34, 26, 34), W.BLUE)
    # two wings that would not lift a sparrow, and a tail like a feather duster
    for m in (-1, 1):
        for i in range(4):
            r = SIDE * m * 610 * 0.93 + Y * (180 - 34 * i) + GO * (60 - 40 * i)
            d = W.unit(-GO * 0.9 - Y * (0.05 + 0.22 * i) + SIDE * m * 0.42)
            w.part = "wing"
            w.rod([hold(r + d * L, 520, 1120) for L in range(20, 300 - 34 * i, 44)], 58, 44, 41, FACE, normal=SIDE, taper=lambda t: 1.2 - 0.5 * t)
    for i in range(11):
        a = -1.25 + 0.25 * i
        r = -GO * 640 + Y * 210
        d0 = W.unit(-GO * 0.35 + Y * math.cos(a) + SIDE * math.sin(a))
        P = [r, r + d0 * 180, r + d0 * 300 - GO * 90, r + d0 * 290 - GO * 230 - Y * 40]
        w.part = "plume"
        w.rod(W.resample(np.array([hold(p, 520, 1130) for p in B.bezier(P, 26)]), 42), 42, 36, 38, FACE if i % 2 else W.BLUE, normal=GO, taper=lambda t: 0.8 + 0.6 * t)
    # stout yellow legs
    for m, fx in ((1, 150), (-1, -110)):
        knee, foot = SIDE * m * 210 + GO * fx * 0.6 - Y * 640, SIDE * m * 230 + GO * fx - Y * 940
        tube(w, (knee, (knee + foot) / 2 + GO * 30, foot), [(0, 96), (0.4, 66), (1, 60)], [(0, 96), (0.4, 66), (1, 60)], 8, 36, lambda s, f, i, q: ("leg", W.BLUE if i % 3 == 2 else BILL), back=GO, lo=560, hi=1020, thick=24)
        for a in (-0.55, 0.0, 0.55, math.pi):
            d = W.unit(GO * math.cos(a) + SIDE * math.sin(a) - Y * 0.12)
            w.part = "toe"
            w.rod([hold(foot - Y * 20 + d * L, 560, 1135) for L in range(50, 230 if a < 3 else 140, 40)], 44, 32, 37, BILL, normal=Y, taper=lambda t: 1.2 - 0.6 * t)


def beach(w):
    """Fallen fruit, and the sand it fell on."""
    rng = np.random.default_rng(5)
    for i in range(80):
        a = rng.uniform(0, math.tau)
        r = 760 * math.sqrt(rng.uniform(0.02, 1))
        p = at(r * math.cos(a), -math.sqrt(1085 ** 2 - r * r), r * math.sin(a))
        w.part = "sand"
        w.plate(p, W.unit(p), W.unit(np.cross(p, X + Z * rng.uniform(-1, 1))), (66, 14, 80), W.BLUE)
    for i, (x, z) in enumerate(((560, 330), (690, 120), (430, 560), (-420, 480), (-600, 160), (120, 640))):
        c = at(x, -math.sqrt(1010 ** 2 - x * x - z * z), z)
        w.part = "fruit"
        ball(w, c, (X, Y, Z), (56, 56, 56), 30, (34, 18, 34), lambda q, d: W.BLUE if d[1] > 0.8 else FACE)


def build(w):
    beast(w)
    beach(w)
    B.first(w, "eye", "bill", "head", "toe", "leg", "door", "neck", "wing", "plume", "feather", "fruit", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(760, 520, 860).tolist(), "target": at(600, 660, 160).tolist(), "fov": 100},
    "inside": {"pos": at(120, -80, 560).tolist(), "target": at(-80, 60, -300).tolist(), "fov": 118},
    "tail": {"pos": at(-900, 420, 700).tolist(), "target": at(-300, 120, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "FanPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaHolly", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Cycad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Tern", "Time"), ("Beetle", "Charge"), ("Turtle", "Space"))]
HIVES = []
