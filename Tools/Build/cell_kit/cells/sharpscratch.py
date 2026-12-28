"""A mosquito at work on an arm: she stands on the skin over the core, and six needles go down through it looking for a vessel.

What you see bent double above the skin is only the case. Two of the needles saw, two hold the cut open, one spits, and one drinks.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball, bend, limb

KEY = "sharpscratch"
SEED = 1481
NAME = "Just a Sharp Scratch"
DESCRIPTION = "It is four in the morning, and you nearly had it. She is standing on your arm. It takes her six needles, and you will not feel one of them. Two are saws. Two hold the hole open. One puts something in to stop it hurting, which is good of her, and it is also why it itches till Friday. The last one drinks. She is not even hungry. It is for the children. Come down through the skin with the needles, find the one that has turned the corner into the vessel, and follow the red round the core."
ORIGIN = {
    "maker": "a mosquito, and an arm outside the blanket",
    "today": "she stands, and the needles stay where they are",
    "needs": "a visitor that lands on a wall, finds what runs behind it and leaves fatter",
}
BLOOD, SKIN, HER = W.TEAMS
UP = W.unit([0.0, 1.0, 0.06])
Z = np.array([0.16, 0.0, 1.0])
Z = W.unit(Z - UP * float(Z @ UP))
X = np.cross(UP, Z)
HOLE = X * 60 + Z * 40


def ground(x, z):
    """How high the skin stands: an arm, rounded, with creases in it, and a dimple where she is pushing."""
    r = math.hypot(x - 60, z - 40)
    return 505 - 0.00026 * (x * x * 0.5 + z * z) + 9 * math.sin(x / 74 + math.sin(z / 160)) - 46 * math.exp(-(r / 130) ** 2)


def at(x, y, z):
    return X * x + UP * y + Z * z


def skin(w):
    for layer, (drop, dom, thick, step) in enumerate(((0, SKIN, 10, 76), (62, W.BLUE, 16, 88), (134, SKIN, 15, 104))):
        for i in range(-13, 14):
            for j in range(-13, 14):
                x, z = (i + 0.5 * (j % 2)) * step, j * step * 0.88
                if math.hypot(x - 60, z - 40) < (52, 60, 74)[layer]:
                    continue
                p = at(x, ground(x, z) - drop, z)
                edge = 250 - 120 * layer + 40 * math.sin(x / 120)            # cut back in steps, so that every layer shows from the front
                if z > edge or not 440 < np.linalg.norm(p) < 1080:
                    continue
                n = W.unit(UP + X * 0.00026 * x + Z * 0.00052 * z)
                w.part = "skin"
                w.plate(p + UP * 7 * math.sin(i * 1.3 + j * 2.1) * (layer == 1), n, Z, (step * 0.88, thick, step * 0.80), W.BLUE if layer == 0 and z > edge - 66 else dom)
    for k, (x, z) in enumerate(((-420, -160), (-190, 60), (430, -60), (300, -420), (-560, -430), (640, -330), (-120, -560))):   # hairs, all lying one way
        g = ground(x, z)
        L = bend([at(x, g - 130, z), at(x, g + 20, z), at(x + 60, g + 190, z - 30), at(x + 190, g + 330 - 20 * k, z - 60)])
        L = [p for p in L if np.linalg.norm(p) < 1130]
        limb(w, L, (17, 12, 6), 5, 40, 10, "hair", SKIN, band=0)


def vessel(w):
    """The red she is after, looped round the core, with a branch up to the layer she has reached."""
    for m, (lean, r0, R) in enumerate(((0.35, 610, 78), (-0.75, 700, 58), (1.45, 800, 46))):
        a = W.unit(UP * math.cos(lean) + X * math.sin(lean) + Z * 0.2)
        u, v = W.tangent_pair(a)
        P = []
        for t in np.linspace(0, math.tau, 90):
            p = (u * math.cos(t) + v * math.sin(t)) * (r0 + 40 * math.sin(3 * t + m))
            if float(p @ UP) > 280:                                          # it keeps below the skin
                p = p - UP * (float(p @ UP) - 280)
            if np.linalg.norm(p) < 420 + R + 16:
                p = W.unit(p) * (420 + R + 16)
            P.append(p)
        limb(w, P, (R, R * 0.9, R), 10 if m == 0 else 8, 44, 12, "vessel", BLOOD, band=6)


def her(w):
    head = at(60, 880, 60)
    ball(w, head, ((UP, 1.0), (X, 0.9), (Z, 1.0)), 104, 46, "her", HER, lambda q: False, 14)
    for s in (-1, 1):
        ball(w, head + X * s * 100 + Z * 36, ((X, 0.6), (UP, 1.1), (Z, 1.0)), 84, 40, "eye", W.BLUE, lambda q: True, 12)
        L = bend([head + Z * 60 + X * s * 30, head + Z * 170 + X * s * 110 - UP * 60, head + Z * 250 + X * s * 250 - UP * 200])
        limb(w, L, (15, 10, 5), 5, 34, 10, "her", HER, band=0)
        for p in W.resample(np.array(L), 44)[1:]:
            for a in np.arange(5) * math.tau / 5:
                w.part = "plume"
                w.rod([p, p + (UP * math.cos(a) + X * math.sin(a)) * 62 + Z * 24], 5, 5, 34, HER)
    limb(w, bend([head - Z * 70, head - Z * 190 + UP * 60, head - Z * 330 + UP * 40]), (56, 140, 126, 66), 10, 40, 14, "her", HER, band=0)
    B = bend([head - Z * 330 + UP * 40, at(60, 860, -480), at(50, 720, -720), at(40, 560, -860)])
    limb(w, B, (62, 104, 92, 40), 10, 42, 14, "her", HER, band=3)
    for s in (-1, 1):                                                        # six legs, thin as anything, knees above her head
        for k in range(3):
            hip = head - Z * (150 + 60 * k) + X * s * 90
            foot_x, foot_z = 60 + s * (560 + 60 * (k == 1)), (190, -160, -560)[k]
            foot = at(foot_x, ground(foot_x, foot_z) + 14, foot_z)
            knee = (hip + foot) / 2 + UP * (190 - 30 * k) + X * s * 60
            if np.linalg.norm(knee) > 1120:
                knee = W.unit(knee) * 1120
            limb(w, bend([hip, knee, knee * 0.4 + foot * 0.6 + X * s * 40, foot]), (26, 19, 15, 11), 5, 40, 11, "leg", HER, band=4)
    for s in (-1, 1):                                                        # wings, folded along her back
        for i in range(9):
            for j in range(4):
                p = head - Z * (180 + 78 * i) + X * s * (60 + 76 * j * math.sin(math.pi * (i + 1) / 10.5)) + UP * (190 - 18 * j - 26 * i)
                if np.linalg.norm(p) < 1130:
                    w.part = "wing"
                    w.plate(p, W.unit(UP + X * s * 0.3), Z, (50, 7, 72), W.BLUE)


def needles(w):
    """The case, bent out of the way like an elbow, and the six that were in it."""
    top, hole = at(60, 800, 90), HOLE + UP * (ground(60, 40) + 4)
    for q in (-1, 1):
        limb(w, bend([top + X * q * 16, at(60 + q * 16, 740, 200), at(60 + q * 16, 640, 170), hole + X * q * 34 + UP * 30]), (17, 15, 13), 5, 34, 10, "case", HER, band=4)
    ends = ((-150, 300, 210), (250, 330, 170), (-60, 250, 330), (200, 250, 300), (330, 380, -120), (-20, 400, 390))
    for k, e in enumerate(ends):
        a = math.tau * k / 6
        o = (X * math.cos(a) + Z * math.sin(a)) * 21
        P = bend([top + o, hole + o, HOLE + UP * 420 + o * 1.6 + (at(*e) - HOLE - UP * 420) * 0.25, at(*e)], 8)
        P = [p if np.linalg.norm(p) > 440 else W.unit(p) * 440 for p in P]
        w.part = "needle"
        w.rod(P, 13, 13, 40, W.BLUE if k else BLOOD, normal=Z)
        if k in (1, 2):                                                      # saws
            for p in W.resample(np.array(P[-9:]), 26):
                w.part = "needle"
                w.plate(p + X * 13, X, W.unit(UP + X), (8, 16, 20), W.BLUE)


def build(w):
    vessel(w)
    skin(w)
    needles(w)
    her(w)
    rng = np.random.default_rng(SEED)
    e = setting.Empty(w, W.unit(Z + UP * 0.7), 330)
    for k, p in enumerate(e.places(56, 34, 100, low=440)):                   # what is in the red
        w.part = "cell"
        n = W.unit(rng.normal(size=3))
        w.plate(p, n, W.tangent_pair(n)[0], (36, 13, 36), BLOOD)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 900), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "needle", "case", "her", "eye", "leg", "vessel", "hair", "skin")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 900 + UP * 690 + X * 180, UP * 480 - Z * 60 + X * 30, 106),
    "her": eye(at(560, 860, 480), at(40, 760, -40), 100),
    "needles": eye(at(-300, 330, 760), at(80, 420, 40), 96),
    "back": eye(-Z * 760 + UP * 850 - X * 620, UP * 640 - Z * 100, 104),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Throughtheeye", "cytoplasm": ("Barb", "even"), "sky": "Phonographs"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Marram", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Midge", "Charge", 6), ("Flittermouse", "Space", 3), ("Phage", "Time", 4), ("Gecko", "Mass", 3))]
HIVES = []
