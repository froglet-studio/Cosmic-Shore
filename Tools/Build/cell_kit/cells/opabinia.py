"""Opabinia with all five of its eyes on the core, and its nose going round underneath to pick it up.

When it was first shown to a room full of professors they laughed.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "opabinia"
SEED = 1096
NAME = "The Professors Laughed"
DESCRIPTION = "It has five eyes on stalks, and a nose like the hose of a vacuum cleaner with a hand on the end. It has a row of flaps down each side and a tail like a shuttlecock. It is a real animal. The first time a picture of it was put up in front of a room of professors, the room fell about. The core is what it has found. Fly along the hose from the face to the hand."
PARTS = {"nucleus": "Lobstercatch", "membrane": "Dinoswamp", "cytoplasm": ("Eelgrass", "clumps"), "sky": "Aquarium"}
ORIGIN = {
    "maker": "a living opabinia and the weed it is looking through",
    "today": "a creature has two eyes, or none",
    "needs": "a creature with a long arm for a nose, that reaches into places and passes things back",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BODY, HOSE, FLAPS = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def line():
    P = [at(880, 260, -330), at(620, 900, -260), at(60, 1010, -60), at(-400, 900, 120), at(-640, 590, 230)]
    return np.array([hold(p, 690, 960) for p in B.bezier(P, 90)])


LINE = line()


def body(w):
    b = B.Body(B.path(LINE), [(0, 60), (0.15, 96), (0.5, 132), (0.8, 130), (0.93, 112), (1, 70)], [(0, 46), (0.15, 72), (0.5, 96), (0.8, 98), (0.93, 90), (1, 60)], back=Y)
    skin(w, b, 45, 44, 17, lambda s, f, i, q: ("body", W.BLUE if i % 3 == 0 else BODY))
    for k in range(13):                                                    # a flap a side for every joint
        s = 0.12 + 0.062 * k
        c, z, o, s_ = b.frame(s)
        d = W.unit(c - z * (c @ z))
        sd = np.cross(z, d)
        beat = math.sin(1.0 * k)
        for m in (-1, 1):
            v = W.unit(sd * m - d * (0.35 + 0.35 * beat) - z * 0.25)
            n = W.unit(np.cross(v, z))
            L = 270 * math.sin(math.pi * (0.22 + 0.62 * k / 12)) + 30
            rows = int(L / 42)
            for q in range(rows):
                t = (q + 0.5) / rows
                w.part = "flap"
                w.plate(hold(c + v * (100 + L * t), 460, 1138), n, v, (62 * (1 - 0.45 * t * t), 15, 39), W.BLUE if q == rows - 1 else FLAPS)
    c, z, o, s_ = b.frame(0.02)
    d = W.unit(c - z * (c @ z))
    sd = np.cross(z, d)
    for k in range(3):                                                     # the shuttlecock
        for m in (-1, 1):
            v = W.unit(-z * (0.9 - 0.12 * k) + d * (0.75 - 0.35 * k) + sd * m * (0.35 + 0.42 * k))
            for q in range(5):
                w.part = "tail"
                w.plate(hold(c + v * (70 + 46 * q), 480, 1138), W.unit(np.cross(v, sd * m)), v, (36 + 9 * q, 14, 42), W.BLUE if q == 4 else FLAPS)
    return b


def eyes(w, b):
    c, z, o, s_ = b.frame(0.97)
    d = W.unit(c - z * (c @ z))
    sd = np.cross(z, d)
    w.part = "face"
    ball(w, c + z * 20, (sd, d, z), (124, 104, 110), 100, (36, 18, 36), BODY)
    for x, y, q_, L in ((-1.0, -0.05, 0.55, 250), (-0.85, 0.75, 0.5, 260), (0.05, 1.0, 0.75, 300), (0.85, 0.30, 1.0, 270), (-0.15, 0.30, 1.2, 330)):
        v = W.unit(at(x, y, q_))
        root = c + v * 96
        P = [hold(root + v * L * t, 480, 1010) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        w.part = "stalk"
        for f in range(4):
            u = W.unit(np.cross(v, X)); vv = np.cross(v, u)
            o_ = u * math.cos(f * math.pi / 2) + vv * math.sin(f * math.pi / 2)
            w.rod([p + o_ * 20 for p in P], 26, 14, L / 4 * 0.9, BODY, normal=o_)
        e = P[-1] + v * 60
        w.part = "eye"
        look = W.unit(-e * 0.4 + Z * 700)
        ball(w, e, (X, Y, Z), (84, 84, 84), 66, (34, 20, 34), lambda q, dd: W.BLUE if dd @ look > 0.72 else FLAPS)


def hose(w, b):
    c, z, o, s_ = b.frame(1.0)
    P = [c + z * 80, at(-860, 330, 330), at(-960, -160, 360), at(-760, -640, 380), at(-200, -880, 330), at(330, -790, 330), at(520, -560, 330)]
    C = np.array([hold(p, 560, 1040) for p in B.bezier(P, 120)])
    bb = B.Body(B.path(C), [(0, 74), (0.5, 60), (1, 50)], None)
    n = int(np.linalg.norm(np.diff(C, axis=0), axis=1).sum() / 40)
    skin(w, bb, n, 34, 17, lambda s, f, i, q: ("hose", W.BLUE if i % 3 == 0 else HOSE))
    tip, zz = C[-1], W.unit(C[-1] - C[-3])
    side = W.unit(np.cross(zz, Z))
    for m in (-1, 1):                                                      # a hand of two halves, with teeth
        K = [tip + zz * 20 + side * m * 40, tip + zz * 120 + side * m * 190, tip + zz * 290 + side * m * 180, tip + zz * 380 + side * m * 40]
        R = W.resample(np.array([hold(p, 452, 1120) for p in B.bezier(K, 30)]), 36)
        w.part = "hand"
        for q in (-1, 1):
            w.rod([p + Z * 20 * q for p in R], 50, 38, 35, HOSE if q > 0 else W.BLUE, normal=side * m, taper=lambda t: 1.15 - 0.6 * t)
        for i in range(2, len(R) - 2, 2):
            w.part = "tooth"
            w.plate(hold(R[i] - side * m * 48, 446, 1120), Z, W.unit(-side * m + zz * 0.3), (18, 18, 52), FLAPS)


def weed(w):
    for x, z, L, k in ((-520, -420, 620, 0), (-240, 620, 420, 1), (240, -720, 640, 2), (700, 300, 700, 3), (840, -240, 560, 4), (520, 660, 420, 5)):
        root = W.unit(at(x, -760, z)) * 1095
        P = [hold(root + Y * L * t + at(90 * math.sin(3 * t + k), 0, 80 * math.cos(2.4 * t + k)), 520, 1120) for t in np.linspace(0, 1, 30)]
        R = W.resample(np.array(P), 44)
        for i in range(1, len(R) - 1):
            z_ = W.unit(R[i + 1] - R[i - 1])
            s = W.unit(np.cross(z_, Z))
            w.part = "weed"
            w.plate(R[i], np.cross(z_, s), z_, (34, 14, 42), W.BLUE if i % 3 == 0 else BODY)
            for m in (-1, 1):
                w.plate(hold(R[i] + s * m * 48 + z_ * 14, 500, 1130), np.cross(z_, s), W.unit(s * m + z_ * 0.8), (24, 12, 50), BODY if k % 2 else FLAPS)


def build(w):
    b = body(w)
    eyes(w, b)
    hose(w, b)
    weed(w)
    B.first(w, "eye", "stalk", "face", "tooth", "hand", "hose", "flap", "tail", "body", "weed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-420, 620, 960).tolist(), "target": at(-560, 640, 200).tolist(), "fov": 100},
    "hand": {"pos": at(420, -330, 1060).tolist(), "target": at(260, -480, 200).tolist(), "fov": 100},
    "side": {"pos": at(-1020, 260, -420).tolist(), "target": at(0, 100, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dinomischus", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Opabinia", "Time"), ("Marrella", "Mass"), ("Hallucigenia", "Space"), ("Anomalocaris", "Charge"))]
HIVES = []
