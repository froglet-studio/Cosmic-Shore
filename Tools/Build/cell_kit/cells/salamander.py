"""A salamander asleep on the core in the middle of a good fire. It is not brave. It is comfortable.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "salamander"
SEED = 643
NAME = "Just Right"
DESCRIPTION = "Somebody has lit a fire round the core and a salamander has come in out of the cold and gone to sleep in it. Fly in between two flames, along its back from the tail to the nose, and out over the logs. It does not wake up."
PARTS = {"nucleus": "Clutch", "membrane": "Firemountain", "cytoplasm": ("Kindling", "even"), "sky": "Volcanoes"}
ORIGIN = {
    "maker": "five logs, a flame, and a living salamander that has read about itself",
    "today": "heat and cold are the same to everything that lives here",
    "needs": "a warm place: a fire that some creatures keep out of and one creature sleeps in, so that where it is safe depends on who you are",
}
Y = W.unit(np.array([-0.05, 0.99, 0.12]))
Z = W.unit(np.array([-0.34, 0.0, 0.94]) - Y * (np.array([-0.34, 0.0, 0.94]) @ Y))
X = np.cross(Y, Z)
SPOT, HIDE, FLAME = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def salamander(w):
    """Draped over the top, chin on one side, tail hanging down the other."""
    body = B.Body(B.path(B.bezier([at(960, -420, 250), at(900, 60, 420), at(640, 520, 240), at(260, 760, 120), at(-120, 720, 300), at(-400, 520, 470)], 90), 70),
                  [(0, 12), (0.22, 50), (0.40, 92), (0.60, 142), (0.80, 124), (0.88, 104), (1, 150)], [(0, 14), (0.22, 56), (0.40, 88), (0.60, 116), (0.80, 100), (0.88, 86), (1, 96)], back=W.unit(Y + Z * 0.8))
    def look(s, f, i, q):
        a = math.sin(i * 0.62 + 0.4) + math.sin(i * 0.27 + 2.0 * math.sin(f * 1.0 + 0.5))
        spot = abs(f) < 1.9 and a * math.cos((abs(f) - 0.75) * 1.4) > 0.34
        return ("spot", SPOT) if spot else ("hide", W.BLUE if abs(f) > 2.5 else HIDE)
    skin(w, body, 62, 42, 18, look)
    c, g, up, b = body.frame(1.0)
    x = np.cross(up, g)
    n = 9                                                                  # a wide flat head, smiling
    for i in range(n):
        t = (i + 0.5) / n
        wd = 158 * math.sqrt(max(0.02, 1 - t ** 2.6))
        for s_ in (1, -1):
            k = max(1, int(2 * wd / 42))
            for q in range(k):
                u = (q + 0.5) / k * 2 - 1
                w.part = "head"
                w.plate(c + g * 230 * t + x * u * wd + up * s_ * (90 - 46 * t) * math.sqrt(1 - 0.72 * u * u) - up * 8, W.unit(up * s_ + x * u * 0.6 + g * 0.35 * t), g, (2 * wd / k * 0.88, 16, 23), SPOT if s_ > 0 and abs(u) > 0.55 and 0.2 < t < 0.7 else HIDE)
    for m in (-1, 1):
        e = c + g * 104 + x * m * 98 + up * 72
        d = W.unit(up * 0.75 + x * m * 0.6 + g * 0.2)
        w.part = "eye"
        ball(w, e, (x, up, g), (46, 44, 50), 30, (30, 15, 30), HIDE, lambda v: v[1] > -0.2)
        w.rod([e + d * 58 + g * a - up * abs(a) * 0.25 for a in (-48, -16, 16, 48)], 18, 15, 30, W.BLUE, normal=d)      # shut
        w.part = "smile"
        w.rod([c + g * (30 + 206 * a) + x * m * 166 * math.sqrt(max(0.02, 1 - a ** 2.6)) - up * (6 + 26 * math.sin(math.pi * a) - 20) for a in (0.0, 0.25, 0.5, 0.72, 0.88, 0.97)], 18, 16, 44, W.BLUE, normal=up)
    for s, sw in ((0.47, 1.0), (0.80, 1.0)):                               # four legs, let go of
        for m in (-1, 1):
            c, g, up, b = body.frame(s)
            d = b * m
            near = d @ Z > 0
            P = [c + d * body.wide(s) * 0.8 - up * 20, c + d * (body.wide(s) + 120) - up * 20, c + d * (body.wide(s) + (150 if near else 130)) - up * 150 + g * 40 * sw]
            P = [hold(p, 520, 1090) for p in P]
            lb = B.Body(B.path(B.bezier(P, 20), 14), [(0, 46), (1, 30)], [(0, 46), (1, 28)], back=up)
            skin(w, lb, 7, 38, 16, lambda s_, f, i, q: ("leg", SPOT if i in (2, 3) else HIDE))
            for j in range(4):
                v = W.unit(P[2] - P[1])
                q_ = W.unit(v + np.cross(up, v) * (j - 1.5) * 0.6 + g * 0.1)
                w.part = "toe"
                w.rod([hold(P[2] + q_ * e, 480, 1130) for e in (66, 98, 130)], 19, 18, 30, HIDE, normal=up)


def flame(w, foot, h, wide, lean, seed, dom):
    """One tongue: a leaf stood on end, twisting as it goes up, with a smaller one inside it."""
    d = W.unit(foot * at(1, 0, 1))
    a = X                                                                  # broadside to the pilot, or it is a row of sticks
    d = Z
    in_ = W.unit(foot * at(1, 0, 1))
    for layer, (k, col) in enumerate(((1.0, dom), (0.55, SPOT))):
        n = max(5, int(h * k / 46))
        P = [foot + Y * h * k * i / n + a * lean * math.sin(4.2 * i / n + seed) * 0.9 - in_ * 0.20 * h * k * (i / n) ** 2 + d * 40 * layer for i in range(n + 1)]
        for i in range(n):
            t = (i + 0.5) / n
            hw = wide * k * (math.sin(math.pi * min(1, 0.22 + 0.78 * t)) ** 0.9)
            g = P[i + 1] - P[i]
            tw = 0.35 * math.sin(seed + 3 * t)
            x = W.unit(a * math.cos(tw) + d * math.sin(tw))
            m = max(1, int(2 * hw / 50))
            for q in range(m):
                u = (q + 0.5) / m * 2 - 1
                p = (P[i] + P[i + 1]) / 2 + x * u * hw + d * 46 * u * u
                if 480 < np.linalg.norm(p) < 1130:
                    w.part = "flame" if layer == 0 else "inner"
                    w.plate(p, np.cross(g, W.unit(x + d * u * 0.5)), g, (2 * hw / m * 0.86, 14, np.linalg.norm(g) * 0.88), col)


def fire(w):
    for ring, (n, r, h0, h1, wide) in enumerate(((11, 660, 880, 1250, 128), (13, 860, 1000, 1500, 150))):
        for j in range(n):
            f = 2 * math.pi * (j + 0.5 * ring) / n
            d = X * math.sin(f) + Z * math.cos(f)
            front = d @ Z
            if front > 0.80 and ring == 0:
                continue
            h = h0 + (h1 - h0) * (0.5 + 0.5 * math.sin(j * 2.4 + ring))
            h *= 0.26 if front > 0.55 else 0.52 if front > 0.1 else 1.0          # low in front, so that you can see in
            flame(w, d * r + Y * (-640 + 40 * ring), h, wide, 90, j * 1.7 + ring, FLAME)


def logs(w):
    for k in range(5):
        f = 2 * math.pi * k / 5 + 0.3
        d = X * math.sin(f) + Z * math.cos(f)
        a, b = d * 860 - Y * 690, d * -140 - Y * 800 + np.cross(Y, d) * 120
        body = B.Body(B.path([a, (a + b) / 2, b], 20), [(0, 82), (1, 70)], [(0, 82), (1, 70)], back=Y)
        skin(w, body, 17, 48, 20, lambda s, f_, i, q: ("log", W.BLUE if (i * 3 + q) % 8 == 0 else HIDE if s < 0.55 else FLAME if (i + q) % 3 == 0 else HIDE))
        g = W.unit(a - b)
        for r in (22, 50):
            w.part = "end"
            w.ring(hold(a + g * 6, 480, 1120), g, r, 24, 14, 6 if r < 30 else 10, SPOT, face="axis")
    for i in range(90):                                                    # sparks
        d = W.unit(at(math.cos(i * W.GOLDEN) * 0.75, 0.55 + 0.45 * ((i * 0.618) % 1), math.sin(i * W.GOLDEN) * 0.75 - 0.2))
        p = d * (820 + 260 * ((i * 0.377) % 1))
        w.part = "spark"
        w.plate(p, Z, Y + X * math.sin(i), (15, 13, 30), FLAME if i % 3 else SPOT)


def build(w):
    salamander(w)
    fire(w)
    logs(w)
    B.first(w, "eye", "smile", "head", "spot", "toe", "leg", "hide", "end", "log", "inner", "flame", "spark")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 80, 1160).tolist(), "target": at(0, 30, 0).tolist(), "fov": 110},
    "face": {"pos": at(-560, 560, 1000).tolist(), "target": at(-360, 520, 440).tolist(), "fov": 88},
    "back": {"pos": at(860, 640, 640).tolist(), "target": at(100, 640, 120).tolist(), "fov": 96},
    "fire": {"pos": at(200, -480, 1010).tolist(), "target": at(-100, -300, -200).tolist(), "fov": 104},
}
FLORA = [
    {"species": "DevilsFingers", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MapLichen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Earthstar", "element": "Space", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Salamander", "Mass"), ("Salamander", "Time"), ("Moth", "Space"), ("Cinder", "Charge"))]
HIVES = []
