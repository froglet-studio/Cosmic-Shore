"""A capybara up to its middle in a warm river, with everybody sitting on it, and the core sitting on it too.

It hasn't said they can. It hasn't said they can't.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "capybara"
SEED = 1260
NAME = "Is Anybody Sitting Here"
DESCRIPTION = "It is a guinea pig the size of a sheep and it has never been in a hurry. The birds sit on it because it is warm, and the turtle because it is dry, and there is one bird on its head that has been there since the spring. It has been known to share a riverbank with a crocodile, and neither of them mentioned it. If it needs some time to itself it goes under for five minutes and everybody has to swim."
PARTS = {"nucleus": "Paddlefaster", "membrane": "Sittinggiant", "cytoplasm": ("Drop", "even"), "sky": "Wideopen"}
ORIGIN = {
    "maker": "a living capybara in a slow river",
    "today": "a creature that others like to be near",
    "needs": "a creature that others like to be near, and sit on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
RIVER, COMPANY, HOST = W.TEAMS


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


def host(w):
    P = curve([at(-660, -350, 60), at(-520, -520, 130), at(-60, -660, 170), at(300, -600, 240), at(480, -430, 330)], 600, 1000, 32); n = len(P)
    skin(w, B.Body(B.path(P), [(0, 130), (0.18, 220), (0.55, 238), (0.85, 200), (1, 150)], [(0, 110), (0.18, 150), (0.55, 160), (0.85, 170), (1, 150)], back=Y), n, 42, 19, lambda s, f, i, q: ("hide", W.BLUE if (2 * i + 3 * q) % 11 == 0 else HOST))
    c = at(610, -270, 400); f = W.unit(at(0.74, 0.12, 0.56)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f)
    H = [c - f * 170 + f * 30 * i for i in range(14)]
    skin(w, B.Body(B.path(np.array([hold(p, 480, 1090) for p in H])), [(0, 140), (0.3, 136), (0.75, 112), (1, 98)], [(0, 134), (0.3, 142), (0.75, 124), (1, 104)], back=u), 14, 36, 20, lambda s_, f_, i, q: ("head", W.BLUE if (i + 2 * q) % 9 == 0 else HOST))
    e = c + f * 226                                                        # a nose like a shoebox
    for a in range(-2, 3):
        for b in range(-2, 3):
            if abs(a) + abs(b) < 4:
                w.part = "nose"
                w.plate(hold(e + s * a * 40 + u * b * 40, 470, 1145), f, u, (37, 20, 37), W.BLUE if (abs(a) == 1 and b == 1) or b == -1 else HOST)
    for m in (-1, 1):
        o = s * m; p = c + o * 132 + u * 86 + f * 6; w.part = "lid"        # half asleep
        w.rod([hold(p + f * 27 * (j - 1.5) + u * (16 - 7 * (j - 1.5) ** 2) + o * 16, 470, 1140) for j in range(4)], 24, 22, 27, COMPANY, normal=o)
        w.part = "eye"
        w.plate(hold(p - u * 22 + o * 18, 470, 1140), o, f, (30, 34, 66), W.BLUE)
        for j in range(7):
            t = math.pi * j / 6; w.part = "ear"
            w.plate(hold(c - f * 124 + o * 96 + u * 128 + f * 40 * math.cos(t) + u * 44 * math.sin(t), 470, 1140), o, W.unit(f * math.cos(t) + u * math.sin(t)), (26, 18, 30), HOST)
        for j in range(5):
            w.part = "whisker"
            w.plate(c + f * (150 + 14 * (j % 2)) + o * 122 + u * (24 * (j - 2) - 14), o, f, (14, 22, 14), W.BLUE)


def bird(w, o, go, k, up=None):
    """Somebody small, with a long tail and an opinion."""
    up = W.unit(o if up is None else up); g = W.unit(go - up * (go @ up)); s = np.cross(up, g); b = o + up * 62 * k; w.part = "guest"
    for i in range(7):
        t = i / 6; p = b - g * (56 - 112 * t) * k + up * (-24 + 60 * t) * k; r = (24, 38, 46, 46, 38, 32, 28)[i] * k; m = 8
        for q in range(m):
            a = (q + 0.5 * (i % 2)) / m * math.tau; e = s * math.cos(a) + up * math.sin(a)
            w.plate(hold(p + e * r, 470, 1140), e, g, (r * 0.72, 11, 19 * k), W.BLUE if q in (5, 6) else COMPANY)
    h = b + g * 74 * k + up * 66 * k
    ball(w, h, (s, up, g), (30 * k, 28 * k, 32 * k), 24, (18 * k, 11, 18 * k), COMPANY)
    w.rod([hold(h + g * (40 + 17 * j) * k, 470, 1145) for j in range(3)], 15 * k, 13 * k, 17 * k, W.BLUE, taper=lambda t: 1.2 - 0.8 * t)
    for m in (-1, 1):
        w.plate(hold(h + s * m * 34 * k + g * 10 * k + up * 6 * k, 470, 1145), s * m, g, (13 * k, 13, 13 * k), W.BLUE)
        w.rod([hold(b + s * m * (46 - 4 * j) * k - g * (16 * j - 22) * k * 1.4 + up * (4 - 5 * j) * k, 470, 1140) for j in range(5)], 34 * k, 10, 21 * k, lambda j, *_: W.BLUE if j == 4 else COMPANY, normal=s * m)
        w.rod([hold(b + s * m * 15 * k - up * (44 + 12 * j) * k, 470, 1140) for j in range(2)], 8, 8, 12 * k, W.BLUE)
    w.rod([hold(b - g * (66 + 21 * j) * k - up * (24 + 9 * j) * k, 470, 1140) for j in range(6)], 24 * k, 9, 20 * k, lambda j, *_: W.BLUE if j % 3 == 2 else COMPANY, normal=up)


def guests(w):
    bird(w, at(560, -100, 350), at(1, 0, 0.1), 1.6, up=Y)
    bird(w, at(300, -380, 400), at(-1, 0, 0.1), 1.5, up=Y)
    bird(w, at(-520, -330, 300), at(-1, 0, 0.1), 1.5, up=Y)
    bird(w, at(-640, -200, 80), at(1, 0, 0.5), 1.0, up=Y)
    o = at(-210, -430, 400); u = W.unit(at(-0.1, 1, 0.42)); f = W.unit(X * -0.9 + Z * 0.3); f = W.unit(f - u * (f @ u)); s = np.cross(u, f); w.part = "turtle"
    for ring in range(5):
        k = (1, 6, 12, 17, 22)[ring]; r = 32 * ring
        for q in range(k):
            t = (q + 0.5 * (ring % 2)) / k * math.tau; e = s * math.cos(t) * 0.82 + f * math.sin(t); p = o + e * r + u * (92 - 4.6 * ring * ring)
            w.plate(hold(p, 470, 1140), W.unit(u + e * 0.24 * ring), W.unit(e + 1e-3 * f), (29, 18, 29), W.BLUE if ring in (2, 4) and q % 2 else COMPANY)
    ball(w, hold(o + f * 178 + u * 34), (s, u, f), (34, 30, 44), 26, (20, 13, 20), lambda q, d: W.BLUE if d[2] > 0.8 else COMPANY)
    for x, y in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
        w.rod([hold(o + s * x * (96 + 20 * j) + f * y * (84 + 12 * j) + u * (18 - 6 * j)) for j in range(4)], 34, 14, 22, COMPANY, normal=u)


def river(w):
    for r in range(17):                                                    # the top of the water, in rings, going round whoever is in the way
        R = 300 + 47 * r; k = int(math.tau * R / 60); y = -640 + 8 * math.sin(1.3 * r)
        for q in range(k):
            t = (q + 0.5 * (r % 2)) / k * math.tau; p = at(math.sin(t) * R * 1.0, y + 11 * math.sin(3 * t + r), math.cos(t) * R); rr = np.linalg.norm(p)
            if not 640 < rr < 1125 or (abs(p @ X + 50) < 700 and abs(p @ Z - 180) < 260):
                continue
            w.part = "water"
            w.plate(p, Y, W.unit(np.cross(Y, p)), (30, 16, 56), W.BLUE if (q + 2 * r) % 7 == 0 else RIVER)
    for q in range(38):                                                    # weed and reeds along the edge
        a = q * W.GOLDEN; p = at(math.sin(a) * 830, -640, math.cos(a) * 830); L = 8 + int(9 * ((q * 0.5698) % 1)); b = at(math.sin(q), 0, math.cos(2 * q)); w.part = "reed"
        if p @ Z > 500 and abs(p @ X) < 520:
            continue
        w.rod([hold(p + Y * 31 * j + b * 0.5 * j * j, 640, 1130) for j in range(L)], 24, 16, 33, lambda j, *_, L=L: W.BLUE if j > L - 3 else RIVER, normal=W.unit(p - Y * (p @ Y)), taper=lambda t: 1.1 - 0.6 * t)
    for q, d in enumerate(W.fibonacci(2700)):
        if d @ Y > -0.74:
            continue
        w.part = "bed"
        w.plate(d * 1146, -d, W.unit(np.cross(d, Z)), (56, 24, 56), W.BLUE if q % 8 == 0 else COMPANY)


def build(w):
    host(w)
    guests(w)
    river(w)
    B.first(w, "eye", "lid", "nose", "ear", "whisker", "guest", "turtle", "head", "hide", "water", "reed", "bed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(960, -60, 900).tolist(), "target": at(690, -240, 400).tolist(), "fov": 90},
    "guests": {"pos": at(-300, -120, 1080).tolist(), "target": at(-60, -400, 360).tolist(), "fov": 96},
    "behind": {"pos": at(-560, 300, -900).tolist(), "target": at(0, -160, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "GiantPad", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WaterHyacinth", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Heliconia", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crocodile", "Mass"), ("Jacana", "Charge"), ("Dragonfly", "Time"), ("Egret", "Space"))]
HIVES = []
