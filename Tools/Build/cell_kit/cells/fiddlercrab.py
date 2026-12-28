"""A fiddler crab with the core in its good claw. The other one is for eating with.

One claw is as big as the rest of it. It waves it at everybody, all day, until the tide comes in.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "fiddlercrab"
SEED = 1061
NAME = "One of Them Got Out of Hand"
DESCRIPTION = "He has two claws. One is the right size and he eats with it. The other one kept going, and now it weighs as much as he does, and he waves it at everybody who passes. Today there is something in it. Fly in between the fingers and round the core, then down the arm to see who is on the other end."
PARTS = {"nucleus": "Nowopen", "membrane": "Sandcastles", "cytoplasm": ("Seabed", "layers"), "sky": "Notontheboilnow"}
ORIGIN = {
    "maker": "a living fiddler crab and the mangrove mud that it sieves for a living",
    "today": "a creature is the same on both sides",
    "needs": "a creature that is lopsided on purpose: one part of it grows and grows because somebody might be looking, and it has to balance the rest of its life round that",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CLAW, SHELL, LEG = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def polar(keys, n=60):
    """A line round the core from (degrees, distance, depth) keys. 0 degrees is +X, 90 is up."""
    k = np.asarray(keys, float)
    t = np.linspace(0, 1, len(k))
    out = []
    for s in np.linspace(0, 1, n):
        a, r, z = (float(np.interp(s, t, k[:, j])) for j in range(3))
        a = math.radians(a)
        out.append(hold(at(r * math.cos(a), r * math.sin(a), z), 480, 1125))
    out = np.array(out)
    for _ in range(3):
        out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
    return B.path(out, 40)


def body(w, line, wide, tall, n, pane, look, thick=16):
    b = B.Body(line, wide, tall)
    skin(w, b, n, pane, thick, look)
    return b


def finger(w, keys, big, small, flip):
    """One side of the claw, with knobs along the inside of it."""
    line = polar(keys)
    b = body(w, line, [(0, big), (0.35, big * 0.80), (1, small)], [(0, big * 1.05), (0.35, big * 0.74), (1, small)], 26, 46, lambda s, f, i, q: ("finger", W.BLUE if (3 * i + q) % 11 == 0 else CLAW), thick=8)
    for i in range(13):
        s = 0.10 + 0.066 * i
        c, z, o, s_ = b.frame(s)
        w.part = "knob"
        p = hold(c - o * (b.tall(s) + 14), 482, 1130)
        w.plate(p, -o, z, (46 - 1.6 * i, 40, 40 - i), SHELL if i % 3 else W.BLUE)
    c, z, o, s_ = b.frame(1.0)
    w.part = "tip"
    ball(w, hold(c + z * 14, 500, 1110), (s_, o, z), (small, small, small * 1.7), 22, (26, 18, 26), LEG)


def beast(w):
    finger(w, [(-34, 800, 60), (-8, 760, 40), (24, 690, 20), (58, 650, 10), (92, 640, 10), (122, 640, 30), (142, 610, 60)], 150, 26, 1)
    finger(w, [(-62, 800, 40), (-84, 760, 0), (-106, 700, -40), (-128, 660, -70), (-150, 640, -80), (-172, 620, -60)], 128, 24, -1)
    palm = hold(at(600, -640, 120), 480, 860)
    e1 = W.unit(palm)
    e2 = W.unit(Z - e1 * (Z @ e1))
    w.part = "palm"
    ball(w, palm, (np.cross(e1, e2), e2, e1), (250, 190, 170), 200, (62, 12, 62), lambda q, d: SHELL if d[1] > 0.35 and q % 3 == 0 else W.BLUE if q % 11 == 0 else CLAW)
    # the arm, three joints of it, and the rest of the crab at the far end
    c = at(-690, -330, 480)
    tube(w, (palm - X * 150 + Z * 60, at(200, -960, 330), at(-120, -900, 440), at(-380, -640, 560)), [(0, 92), (0.5, 74), (1, 60)], [(0, 92), (0.5, 74), (1, 60)], 15, 42, lambda s, f, i, q: ("arm", W.BLUE if i % 5 == 4 else CLAW), back=-Y, lo=560, hi=1080, thick=9)
    up = W.unit(Y * 0.95 + X * 0.15)
    g = W.unit(at(0.45, 0.0, 0.70) - up * (at(0.45, 0.0, 0.70) @ up))
    s_ = np.cross(up, g)
    w.part = "shell"
    ball(w, c, (s_, up, g), (225, 125, 150), 190, (46, 34, 46), lambda q, d: SHELL if d[1] > -0.15 and q % 13 else W.BLUE if d[1] > -0.15 else LEG)
    for m in (-1, 1):                                                      # eyes on long stalks
        r = c + s_ * m * 70 + up * 118 + g * 90
        w.part = "stalk"
        w.rod([hold(r + up * L + s_ * m * 0.12 * L, 480, 1125) for L in range(10, 250, 40)], 26, 26, 37, LEG, normal=g)
        w.part = "eye"
        ball(w, hold(r + up * 290 + s_ * m * 34, 500, 1090), (s_, up, g), (38, 56, 38), 30, (25, 18, 25), lambda q, d: W.BLUE if d[2] > 0.5 else SHELL)
    # the sensible claw, bringing mud to its mouth
    side = -1 if s_ @ X > 0 else 1
    P = (c + s_ * side * 190 + g * 60, c + s_ * side * 250 + g * 200 - up * 60, c + s_ * side * 70 + g * 230 - up * 40)
    tube(w, P, [(0, 34), (1, 24)], [(0, 34), (1, 24)], 9, 28, lambda s, f, i, q: ("small arm", W.BLUE if i % 4 == 3 else LEG), back=up, lo=500, hi=1120, thick=14)
    for i in range(5):
        w.part = "mouth"
        w.plate(hold(c + g * 164 - up * (20 + 12 * i) + s_ * (-40 + 20 * i), 480, 1125), g, up, (15, 14, 52), LEG)
    for m in (-1, 1):                                                      # four legs a side
        for i in range(4):
            a = -0.75 + 0.5 * i
            d = W.unit(s_ * m * math.cos(a) + g * math.sin(a))
            r = c + d * 190 - up * 40
            K = (r, r + d * 170 + up * 90, r + d * 270 - up * 60, r + d * 300 - up * 290)
            w.part = "leg"
            w.rod(W.resample(np.array([hold(p, 490, 1128) for p in B.bezier(K, 34)]), 44), 44, 44, 40, LEG, normal=W.unit(np.cross(d, up)), taper=lambda t: 1.2 - 0.7 * t)


def mud(w):
    """Balls of mud that he has finished with, set out in rows."""
    n = 0
    for row in range(5):
        for i in range(13):
            a = math.radians(-128 + 7.5 * i + 3 * (row % 2))
            z = -480 + 210 * row
            r = math.sqrt(max(1.0, 1070 ** 2 - z * z))
            p = at(r * math.cos(a), r * math.sin(a), z)
            w.part = "pellet"
            ball(w, p, (X, Y, Z), (24, 24, 24), 8, (24, 20, 24), W.BLUE if n % 3 == 0 else SHELL)
            n += 1


def build(w):
    beast(w)
    mud(w)
    B.first(w, "eye", "knob", "tip", "mouth", "stalk", "small arm", "leg", "finger", "palm", "arm", "shell", "pellet")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-260, -160, 1120).tolist(), "target": at(-700, -300, 560).tolist(), "fov": 104},
    "claw": {"pos": at(900, 300, 660).tolist(), "target": at(200, -100, 0).tolist(), "fov": 112},
    "above": {"pos": at(-420, 860, 640).tolist(), "target": at(60, -100, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Heron", "Space"), ("Tern", "Time"), ("Copepod", "Charge"))]
HIVES = []
