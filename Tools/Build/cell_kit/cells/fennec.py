"""A fennec sitting up in the dark with its ears turned toward you and the core between its front feet.

It can hear a beetle walking about under the sand. It is being very polite about how loud you are.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import Bigger, ball, skin
import room
import world as W

KEY = "fennec"
SEED = 743
NAME = "It Heard You Take Off"
DESCRIPTION = "A fennec is sitting on top of a dune at night with the core between its paws, and has known you were coming for some time. Its ears are bigger than its head. Fly into one of them, all the way to the bottom, and out again; then down over the nose and round the brush of its tail. Whisper."
PARTS = {"nucleus": "Conjuror", "membrane": "Watchers", "cytoplasm": ("Tracks", "even"), "sky": "Notwhereitwasput"}
ORIGIN = {
    "maker": "a living fennec and a desert with nothing else in it to listen to",
    "today": "every creature finds things by bumping into them or by sight",
    "needs": "ears: a creature that knows what is moving on the far side of the cell, and under the ground, and turns to face it before it arrives",
}
Y = W.unit(np.array([0.0, 0.99, 0.12]))
Z = W.unit(np.array([-0.12, 0.0, -0.99]) - Y * (np.array([-0.12, 0.0, -0.99]) @ Y))
X = np.cross(Y, Z)
PALE, NIGHT, FUR = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def fluff(w, part, body, rows, pane, dom, sd, thick=16, long=1.5):
    w.part = part
    B.tufts(w, body, rows, pane, dom, along=1, out=0.12, long=long, thick=thick, seed=sd)


def ears(w, c, x, up, look):
    for m in (-1, 1):
        root = c + x * m * 158 + up * 80 - look * 10
        g = W.unit(up * 0.80 + x * m * 0.72)
        n = W.unit(look * 0.95 + x * m * 0.22 - g * ((look * 0.95 + x * m * 0.22) @ g))
        s_ = np.cross(g, n)
        L, rows = 540.0, 14
        for i in range(rows):
            t = (i + 0.5) / rows
            wd = 232 * math.sin(math.pi * min(1, 0.20 + 0.80 * t)) ** 0.85 * (1 - 0.12 * t)
            k = max(3, int(2 * wd / 38))
            for q in range(k):
                u = (q + 0.5) / k * 2 - 1
                p = root + g * L * t + s_ * u * wd + n * (92 * u * u - 40) * (1 - 0.55 * t)
                o = W.unit(n - s_ * u * 1.05 * (1 - 0.5 * t))
                if np.linalg.norm(p) > 1120:
                    continue
                w.part = "ear"
                w.plate(p - o * 20, o, g, (2 * wd / k * 0.90, 14, L / rows * 0.9), FUR)
                w.part = "inner"
                if abs(u) < 0.80:
                    w.plate(p + o * 4, o, g, (2 * wd / k * 0.84, 12, L / rows * 0.86), W.BLUE if abs(u) < 0.22 else PALE)
            for u in (-1, 1):                                              # long white hairs across the opening
                p = root + g * L * t + s_ * u * (wd + 10) + n * 58 * (1 - 0.55 * t)
                d = W.unit(-s_ * u * 0.75 + n * 0.45 + g * 0.35)
                if i % 2 == 0 and t < 0.8 and np.linalg.norm(p + d * 90) < 1120:
                    w.part = "hair"
                    w.rod([p + d * e for e in (8, 52, 96)], 14, 10, 42, PALE, normal=n)


def head(w):
    c = at(0, 610, 200)
    look = W.unit(Z * 0.80 - Y * 0.60)
    up = W.unit(Y - look * (Y @ look))
    ax = (X, up, look)
    ears(w, c, X, W.unit(up * 0.8 + Y * 0.4), W.unit(look + Y * 0.45))
    big = Bigger(w, c, 1.18)
    w = big
    for m in (-1, 1):
        o = W.unit(X * m * 0.55 + look * 0.80 + up * 0.30)
        e = c + X * m * 104 + up * 40 + look * 146
        w.part = "eye"
        w.plate(e + o * 34, o, up, (30, 14, 32), W.BLUE)
        w.ring(e + o * 22, o, 46, 34, 20, 11, NIGHT, face="axis")
        w.part = "whisker"
        for j in range(4):
            g = W.unit(X * m + up * 0.22 * (j - 1.5) + look * 0.12)
            w.rod([hold(c + look * 246 - up * 74 + X * m * 50 + g * e_, 480, 1130) for e_ in (10, 60, 110, 160)], 10, 9, 46, W.BLUE, normal=look)
    w.part = "nose"
    ball(w, c + look * 326 - up * 82, ax, (34, 28, 28), 24, (22, 12, 21), NIGHT)
    muzzle = B.Body(B.path([c + (look * 110 - up * 50) * 1.18, c + (look * 210 - up * 72) * 1.18, c + (look * 304 - up * 82) * 1.18], 20), [(0, 134), (0.5, 76), (1, 42)], [(0, 108), (0.5, 62), (1, 36)], back=up)
    skin(big.w, muzzle, 8, 32, 16, lambda s, f, i, q: ("bridge", FUR) if abs(f) < 0.75 else ("muzzle", PALE))
    w.part = "head"
    for q, d in enumerate(W.fibonacci(330)):
        if d[2] < -0.85 or d[2] > 0.72:
            continue
        out = W.unit(X * d[0] / 214 + up * d[1] / 176 + look * d[2] / 180)
        cheek = d[1] < -0.10 and abs(d[0]) > 0.3
        w.part = "cheek" if cheek else "head"
        w.plate(c + X * d[0] * 214 + up * d[1] * 176 + look * d[2] * 180, out, W.unit(up - out * (up @ out) + X * 1e-3), (34, 17, 36), PALE if cheek else FUR)


def body(w):
    coat = lambda s, f, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else FUR
    chest = B.Body(B.path(B.bezier([at(0, 500, -60), at(0, 330, -560), at(0, -240, -680), at(0, -620, -480)], 30), 24), [(0, 160), (0.4, 260), (0.85, 370), (1, 300)], [(0, 130), (0.5, 170), (1, 170)], back=-Z)
    fluff(w, "body", chest, 24, 54, coat, 5, 12)
    for m in (-1, 1):
        arm = B.Body(B.path([hold(p, 540, 1060) for p in B.bezier([at(m * 250, 300, -420), at(m * 640, 40, -40), at(m * 560, -480, 260), at(m * 260, -590, 480)], 40)], 30), [(0, 128), (0.5, 78), (1, 60)], [(0, 128), (0.5, 78), (1, 54)], back=Z)
        fluff(w, "arm", arm, 25, 40, coat, 7 + m, 12)
        c, g = at(m * 236, -600, 540), W.unit(Z * 0.9 - X * m * 0.35)
        w.part = "paw"
        ball(w, c, (np.cross(Y, g), Y, g), (74, 44, 84), 50, (34, 16, 34), PALE)
        for j in (-1, 0, 1):
            d = W.unit(g + np.cross(Y, g) * j * 0.42)
            w.part = "claw"
            w.rod([hold(c + d * e - Y * 12, 480, 1130) for e in (104, 136)], 20, 18, 32, NIGHT, normal=Y)
        haunch = B.Body(B.path([hold(p, 640, 1040) for p in B.bezier([at(m * 260, -440, -560), at(m * 760, -520, -420), at(m * 820, -760, 0), at(m * 560, -760, 280)], 40)], 30), [(0, 190), (0.5, 170), (0.8, 90), (1, 66)], [(0, 170), (0.5, 160), (0.8, 80), (1, 56)], back=Z)
        fluff(w, "haunch", haunch, 20, 50, coat, 11 + m, 12)
    P = [at(-200, -640, -560), at(-900, -620, -420), at(-1010, -480, 260), at(-560, -790, 620), at(130, -830, 640)]
    brush = B.Body(B.path([hold(p, 700, 1040) for p in B.bezier(P, 60)], 50), [(0, 60), (0.45, 118), (0.8, 118), (1, 34)], [(0, 60), (0.45, 112), (0.8, 112), (1, 30)], back=Y)
    fluff(w, "tail", brush, 38, 46, lambda s, f, i, q: NIGHT if s > 0.80 else coat(s, f, i, q), 17, 18, 1.8)


def dune(w):
    st = 60.0
    for i in range(-18, 19):
        for j in range(-18, 19):
            x, z = (i + 0.5 * (j % 2)) * st, j * st
            r2 = x * x + z * z
            a = 0.024 * (z + 0.35 * x) + 1.1 * math.sin(0.006 * x)
            p = at(x, -930 - 0.00006 * r2 + 0.00034 * max(0, -z) * abs(z) + 20 * math.sin(a), z)
            if 880 < np.linalg.norm(p) < 1138:
                w.part = "sand"
                w.plate(p, Y - Z * 0.46 * math.cos(a), X, (52, 28, 50), PALE if math.sin(a) > 0.55 else NIGHT if (3 * i + j) % 8 else W.BLUE)


def build(w):
    head(w)
    body(w)
    dune(w)
    B.first(w, "eye", "nose", "inner", "ear", "bridge", "muzzle", "whisker", "hair", "cheek", "head", "claw", "paw", "arm", "tail", "haunch", "body", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 80, 1155).tolist(), "target": at(0, 40, 0).tolist(), "fov": 112},
    "face": {"pos": at(120, 640, 1000).tolist(), "target": at(0, 700, 180).tolist(), "fov": 96},
    "ear": {"pos": at(760, 780, 640).tolist(), "target": at(300, 860, 160).tolist(), "fov": 84},
    "tail": {"pos": at(-560, -380, 1010).tolist(), "target": at(-300, -640, 200).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cholla", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fennec", "Mass"), ("Jerboa", "Time"), ("Scarab", "Charge"), ("Gazelle", "Space"))]
HIVES = []
