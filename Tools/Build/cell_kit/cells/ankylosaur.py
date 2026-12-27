"""An ankylosaur with its tail swung right over the core, and the club about to come down.

Nothing has bitten it twice.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ankylosaur"
SEED = 1139
NAME = "Nothing Has Tried It Twice"
DESCRIPTION = "It is low and wide and slow, and has armour on its eyelids. It eats ferns. When something large leans over it, it does not run, because it cannot, and it does not turn round, because it does not have to. It sits down, and there is a noise like a door, and the something large goes away on three legs. The tail is up. The core has leaned over it. Fly along its back between the spikes, up the tail, and out past the club before it lands."
PARTS = {"nucleus": "Dinohall", "membrane": "Dinoswamp", "cytoplasm": ("Ash", "layers"), "sky": "Sunburst"}
ORIGIN = {
    "maker": "a living ankylosaur in a fern prairie",
    "today": "a creature in danger flees, or bites",
    "needs": "a creature that lets itself be bitten, and answers with its tail",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HIDE, FERN, SPIKE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b




def body(w):
    P = [at(-690, -560, -40), at(-420, -760, -20), at(0, -800, 0), at(400, -740, 20), at(690, -600, 60)]
    b = B.Body(B.path([hold(p, 700, 860) for p in B.bezier(P, 60)]), [(0, 90), (0.2, 250), (0.5, 340), (0.78, 260), (0.92, 130), (1, 104)], [(0, 84), (0.2, 130), (0.5, 150), (0.78, 132), (0.92, 92), (1, 80)], back=Y)
    skin(w, b, 30, 48, 17, lambda s, f, i, q: ("hide", W.BLUE if i % 5 == 4 else HIDE))
    for i in range(10):                                                    # studs, in rows across
        s = 0.12 + 0.082 * i
        for q in range(-3, 4):
            f = q * 0.40
            o = b.out(s, f); c = b.at(s, f, 26); g = W.unit(b.path(min(1, s + 0.03)) - b.path(s - 0.03))
            big = 1.0 if abs(q) < 3 else 1.3
            w.part = "stud"
            w.plate(hold(c, 440, 1130), o, g, (66 * big, 34, 62), SPIKE if (i + q) % 2 == 0 else W.BLUE)
            if (i + q) % 2 == 0:
                w.plate(hold(c + o * 34 - g * 10, 440, 1130), o, g, (34 * big, 32, 30), SPIKE)
        for m in (-1, 1):                                                  # and a fence down each side
            f = m * 1.50; r = b.at(s, f, 14); d = W.unit(b.out(s, f) - W.unit(b.path(min(1, s + 0.03)) - b.path(s - 0.03)) * 0.45 + Y * 0.12)
            L = 5 if 2 < i < 8 else 4
            w.part = "spike"
            w.rod([hold(r + d * (16 + 36 * j), 480, 1134) for j in range(L)], 74, 40, 34, SPIKE, normal=Y, taper=lambda t: 1.35 - 1.0 * t)
    return b


def head(w, b):
    F = W.unit(at(0.90, 0.10, 0.42)); V = W.unit(Y - F * (Y @ F)); S_ = np.cross(V, F)
    h = at(800, -470, 130)
    for i in range(7):                                                     # a head like an anvil
        t = i / 6
        hw = 186 - 76 * t; hh = 100 - 38 * t
        n = 7 - i // 3
        for q in range(n):
            v = ((q + 0.5) / n * 2 - 1)
            for u in (1, -1):
                w.part = "head"
                w.plate(hold(h + F * (-80 + 42 * i) + S_ * v * hw + V * u * hh * (1 - 0.35 * v * v), 480, 1134), W.unit(V * u + S_ * v * 0.45), F, (2 * hw / n * 0.9, 24, 38), W.BLUE if i == 6 or (u < 0 and i % 3 == 2) else HIDE)
    for m in (-1, 1):
        for up, L, back in ((0.55, 5, 1.0), (-0.45, 4, 0.7)):
            d = W.unit(S_ * m - F * back + V * up)
            w.part = "horn"
            w.rod([hold(h - F * 70 + S_ * m * 166 + V * 44 * up + d * (16 + 36 * j), 480, 1136) for j in range(L)], 72, 48, 34, SPIKE, normal=V, taper=lambda t: 1.4 - 1.0 * t)
        c = h + F * 40 + S_ * m * 104 + V * 104
        w.part = "eye"
        w.plate(hold(c + S_ * m * 34, 480, 1136), W.unit(S_ * m + V * 0.9), F, (84, 44, 90), SPIKE)
        w.plate(hold(c + S_ * m * 62 + V * 26, 480, 1136), W.unit(S_ * m + V * 0.9), F, (46, 22, 50), W.BLUE)
        w.part = "eyelid"                                                  # yes, it has
        w.plate(hold(c + V * 62 - F * 46 + S_ * m * 6, 480, 1136), W.unit(V - F * 0.8), S_, (30, 24, 96), HIDE)
    for j in range(3):
        w.part = "beak"
        w.plate(hold(h + F * (196 + 24 * j) - V * (8 + 16 * j), 480, 1138), W.unit(V + F * 0.5), S_, (26, 30, 104 - 20 * j), SPIKE)


def rear(w, b):
    P = [b.path(0.06), at(-900, -380, -60), at(-1000, 60, -60), at(-860, 520, -30), at(-520, 830, 10), at(-140, 900, 60), at(150, 850, 110)]
    R = W.resample(np.array([hold(p, 640, 990) for p in B.bezier(P, 120)]), 44)
    t_ = B.Body(B.path(R), [(0, 118), (0.4, 82), (0.75, 60), (1, 62)], [(0, 96), (0.4, 72), (0.75, 56), (1, 58)], back=Z)
    skin(w, t_, int(len(R)), 42, 17, lambda s, f, i, q: ("tail", W.BLUE if i % 5 == 4 else HIDE))
    for i in range(3, len(R) - 6, 3):
        s = i / (len(R) - 1); g = W.unit(R[i + 1] - R[i - 1])
        for m in (-1, 1):
            f = m * math.pi / 2
            r = t_.at(s, f, 10); d = W.unit(t_.out(s, f) + g * 0.4)
            w.part = "spike"
            w.rod([hold(r + d * (14 + 32 * j), 480, 1134) for j in range(3)], 58, 34, 30, SPIKE, normal=Z, taper=lambda t: 1.3 - 0.9 * t)
    e = R[-1]; g = W.unit(R[-1] - R[-5]); u = W.unit(e - g * (e @ g)); s = np.cross(g, u)
    c = e + g * 120
    w.part = "club"
    for m in (-1, 1):
        ball(w, hold(c + s * m * 112, 640, 980), (s, u, g), (134, 112, 172), 100, (46, 30, 46), lambda q, d: W.BLUE if q % 6 == 0 else SPIKE)
    ball(w, hold(c + g * 120, 640, 980), (s, u, g), (110, 96, 108), 60, (42, 28, 42), lambda q, d: W.BLUE if q % 6 == 0 else SPIKE)


def legs(w, b):
    for s, m, fwd in ((0.82, 1, 70), (0.82, -1, -30), (0.24, 1, 40), (0.24, -1, -60)):
        r = b.at(s, m * 2.0, 0)
        f = r + at(fwd, -170, m * 60)
        f = f if np.linalg.norm(f) < 1050 else W.unit(f) * 1050
        w.part = "leg"
        w.rod(W.resample(np.array([r, (r + f) / 2 + Z * m * 30, f]), 40), 120, 104, 38, lambda i, *_: W.BLUE if i % 3 == 2 else HIDE, normal=Z)
        for j in range(4):
            w.part = "toe"
            w.plate(hold(f + at(50, -26, (j - 1.5) * 34), 500, 1134), W.unit(Y + X * 0.4), X, (28, 40, 52), SPIKE)


def ferns(w):
    for k in range(15):
        a = k * W.GOLDEN; r = 520 + 330 * ((k * 0.7549) % 1)
        x, z = r * math.cos(a), r * math.sin(a)
        if abs(z) < 400 and x < 950:
            z = math.copysign(430 + 0.3 * abs(z), z)
        y = -math.sqrt(max(0, 1040 ** 2 - x * x - z * z))
        if y > -500:
            continue
        c = at(x, y, z)
        for j in range(6):
            b_ = j / 6 * math.tau + k
            d = at(math.cos(b_), 0, math.sin(b_))
            L = 6
            pts = [c + d * (24 + 40 * i) + Y * (52 * i - 7.5 * i * i) for i in range(L)]
            for i in range(1, L):
                g = W.unit(pts[i] - pts[i - 1]); s = W.unit(np.cross(g, Y))
                w.part = "fern"
                w.plate(hold(pts[i], 480, 1134), W.unit(np.cross(s, g)), g, (74 - 10 * i, 14, 38), W.BLUE if i == 3 else FERN)
    for i in range(300):
        a = i * W.GOLDEN; t = 0.60 * ((i + 0.5) / 300)
        d = at(math.sqrt(1 - (1 - t) ** 2) * math.cos(a), -(1 - t), math.sqrt(1 - (1 - t) ** 2) * math.sin(a))
        w.part = "ground"
        w.plate(d * 1090, d, W.unit(np.cross(d, X)), (92, 14, 92), W.BLUE if i % 7 == 0 else FERN)


def build(w):
    b = body(w)
    head(w, b)
    rear(w, b)
    legs(w, b)
    ferns(w)
    B.first(w, "eye", "eyelid", "horn", "beak", "head", "club", "spike", "stud", "hide", "tail", "leg", "toe", "fern", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(1020, -120, 780).tolist(), "target": at(640, -520, 60).tolist(), "fov": 104},
    "back": {"pos": at(420, 560, 960).tolist(), "target": at(0, -420, 0).tolist(), "fov": 112},
    "club": {"pos": at(560, 820, 860).tolist(), "target": at(-60, 700, 40).tolist(), "fov": 108},
}
FLORA = [
    {"species": "TreeFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cycad", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Horsetail", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clubmoss", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ankylosaur", "Mass"), ("Dragonfly", "Charge"), ("Beetle", "Time"), ("Microraptor", "Space"))]
HIVES = []
