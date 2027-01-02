"""A saiga standing over the core with its nose let down on one side of it, breathing in.

Yes, it knows. It has work to do and this is what it does it with.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "saiga"
SEED = 1224
NAME = "The Nose Is for the Weather"
DESCRIPTION = "In summer the steppe is mostly dust, and there are a hundred thousand of them running in it, and the nose takes the dust out. In winter it is forty below, and the nose is full of small warm corridors, and by the time the air has gone all the way round it is fit to breathe. So it is an antelope, with everything an antelope has, and on the front there is this. Come in with the dust, round the core, up one nostril as far as you like, out and over the bridge between the eyes, and up a horn, which has rings to count."
PARTS = {"nucleus": "Notanotherstep", "membrane": "Pawprints", "cytoplasm": ("Snowflake", "streams"), "sky": "Aurora"}
ORIGIN = {
    "maker": "living saiga on a cold steppe",
    "today": "a creature breathes whatever air it is given",
    "needs": "a creature that has a machine for weather on the front of its face",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, HORN, FUR = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


TURN = 1.0                                                              # it stands a little side on, so that you can see what it has to live with


def it(x, y, z):
    """A place on the animal, whose own forward is z."""
    return at(x * math.cos(TURN) + z * math.sin(TURN), y, z * math.cos(TURN) - x * math.sin(TURN))


A, G = it(1, 0, 0), it(0, 0, 1)
NOSE = [it(0, 800, -40), it(0, 835, 160), it(0, 815, 360), it(0, 690, 530), it(0, 520, 600), it(0, 440, 600)]


def face(w):
    c = it(0, 660, -90); rad = (285, 300, 330); w.part = "head"
    ball(w, c, (A, Y, G), rad, 560, (44, 12, 44), lambda q, d: W.BLUE if q % 8 == 0 else FUR, keep=lambda d: 470 < np.linalg.norm(c + A * d[0] * 285 + Y * d[1] * 300 + G * d[2] * 330) < 1120)
    P = curve(NOSE, 470, 1080, 34)
    wide = [(0, 160), (0.35, 190), (0.7, 226), (0.9, 224), (1, 200)]; tall = [(0, 150), (0.35, 165), (0.7, 178), (0.9, 160), (1, 126)]
    skin(w, B.Body(B.path(P), wide, tall, back=Y), len(P), 42, 15, lambda s, f, i, q: ("nose", W.BLUE if i % 4 == 3 else FUR))
    e = P[-1]; F = W.unit(P[-1] - P[-3]); V = W.unit(np.cross(F, A)); V = V if V @ G > 0 else -V
    j_ = it(0, 520, 330); w.part = "chin"                                   # and somewhere underneath, an ordinary mouth
    ball(w, j_, (A, Y, G), (120, 78, 150), 90, (36, 26, 36), lambda q, d: HORN if abs(d[1] - 0.15) < 0.22 else FUR, keep=lambda d: np.linalg.norm(j_ + A * d[0] * 120 + Y * d[1] * 78 + G * d[2] * 150) > 480)
    for m in (-1, 1):                                                      # two nostrils, side by side, looking down at the core and out at you
        for k in range(3):
            r = 84 - 12 * k; o = e + A * m * 98 + F * (34 - 34 * k)
            for q in range(14):
                a = q / 14 * math.tau; g = A * math.cos(a) + V * math.sin(a); w.part = "nostril"
                w.plate(hold(o + g * r, 455, 1130), g, F, (math.tau * r / 14 * 0.86, 28, 34), HORN if k != 1 else W.BLUE)
        n_ = W.unit(it(m * 0.80, 0.18, 0.56)); p = c + it(m * 0.80 * 285, 0.18 * 300, 0.56 * 330); u = W.unit(np.cross(Y, n_)); v = np.cross(n_, u)
        w.part = "eye"
        w.plate(hold(p + n_ * 46, 480, 1130), n_, v, (84, 34, 84), W.BLUE)
        for q in range(14):
            a = q / 14 * math.tau; g = u * math.cos(a) + v * math.sin(a)
            w.plate(hold(p + n_ * 34 + g * 88, 480, 1130), n_, g, (35, 46, 42), HORN)
        for j in range(5):                                                 # ears
            w.part = "ear"
            g = W.unit(it(m, 0.12, -0.15)); w.plate(hold(c + it(m * 270, 90, -70) + g * (30 + 44 * j), 480, 1130), W.unit(G + Y * 0.3), g, ((70, 110, 124, 96, 46)[j], 26, 40), W.BLUE if j == 0 else FUR)
        H = curve([it(m * 120, 900, -90), it(m * 190, 1000, -170), it(m * 310, 1030, -270), it(m * 400, 960, -360), it(m * 400, 930, -480), it(m * 330, 940, -560)], 700, 1095, 30)
        skin(w, B.Body(B.path(H), [(0, 78), (0.7, 54), (1, 20)], [(0, 78), (0.7, 54), (1, 20)], back=Y), len(H), 34, 34, lambda s, f, i, q: ("horn", W.BLUE if i % 3 == 2 else HORN))


def rest(w):
    """Its chest and legs, behind the core and either side of it."""
    P = curve([it(0, 520, -300), it(0, 300, -620), it(0, 180, -900)], 480, 1050, 40)
    skin(w, B.Body(B.path(P), [(0, 230), (0.5, 350), (1, 300)], [(0, 230), (0.5, 330), (1, 280)], back=Y), len(P), 56, 11, lambda s, f, i, q: ("body", W.BLUE if i % 5 == 4 else HORN if f and abs(f) > 2.3 else FUR))
    for m in (-1, 1):
        for x, z, r in ((330, -420, 78), (300, -800, 74)):
            Q = curve([it(m * x, 200, z), it(m * (x + 70), -160, z + 60), it(m * (x + 60), -480, z + 90), it(m * (x + 60), -760, z + 110)], 520, 1080, 36); w.part = "leg"
            skin(w, B.Body(B.path(Q), [(0, r), (0.5, r * 0.62), (1, r * 0.66)], [(0, r), (0.5, r * 0.62), (1, r * 0.66)], back=G), len(Q), 38, 12, lambda s, f, i, q: ("leg", HORN if s > 0.86 else W.BLUE if i % 5 == 4 else FUR))


def weather(w):
    """Dust, on its way up the nose."""
    for k in range(9):
        a = -1.0 + 0.25 * k; m = 1 if k % 2 else -1
        Q = curve([it(900 * math.sin(a), -560 - 60 * (k % 3), 300 + 480 * math.cos(a)), it(620 * math.sin(a), -330, 420 + 420 * math.cos(a)), it(260 * math.sin(a), 90, 760), it(m * 98, 330, 640)], 560, 1100, 40)
        for j in range(0, len(Q) - 1):
            if (j + k) % 3:
                w.part = "dust"
                w.plate(Q[j], W.unit(Q[j]), W.unit(Q[j + 1] - Q[j]), (16, 16, 30), HORN)


def steppe(w):
    for q, d in enumerate(W.fibonacci(2400)):
        if d @ Y > -0.70 + 0.05 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "ground"
        w.plate(d * (1106 + 9 * math.sin(9 * (d @ X))), -d, W.unit(np.cross(d, X)), (60, 18, 60), W.BLUE if q % 5 == 0 else GRASS)
    for q in range(70):
        a = q * W.GOLDEN; r = 0.64 * math.sqrt((q * 0.7549) % 1); d = at(math.cos(a) * r, -math.sqrt(1 - r * r), math.sin(a) * r)
        for e in (-1, 0, 1):
            w.part = "tuft"
            w.rod([hold(d * 1060 + W.unit(at(0.5 * e + 0.45, 1, 0.3 * math.sin(q))) * 34 * j, 600, 1130) for j in range(4)], 22, 20, 32, lambda j, *_: W.BLUE if j == 0 else GRASS)


def build(w):
    face(w)
    rest(w)
    weather(w)
    steppe(w)
    B.first(w, "eye", "nostril", "chin", "horn", "ear", "nose", "head", "leg", "body", "dust", "tuft", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(300, 560, 1080).tolist(), "target": at(330, 640, 200).tolist(), "fov": 92},
    "nostril": {"pos": at(700, -140, 860).tolist(), "target": at(470, 480, 300).tolist(), "fov": 92},
    "side": {"pos": at(980, 420, 520).tolist(), "target": at(0, 420, -60).tolist(), "fov": 112},
}
FLORA = [
    {"species": "CottonGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gazelle", "Mass"), ("Ladybird", "Charge"), ("Goose", "Time"), ("Fox", "Space"))]
HIVES = []
