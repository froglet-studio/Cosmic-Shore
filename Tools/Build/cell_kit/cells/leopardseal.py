"""A leopard seal coming right round the core to somebody with a camera, with a penguin for them.

This happened, to a photographer in the Antarctic in 2006.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "leopardseal"
SEED = 1263
NAME = "You Look as If You Have Not Eaten"
DESCRIPTION = "She has a head like a dinosaur and she could swallow yours. She looked at the diver for a while, and saw how slow they were, and went and fetched them a penguin. When they let that one go she brought a tired one, and then a dead one, and then she ate one in front of them to show how it is done. It went on for four days. She has never been so worried about anybody."
PARTS = {"nucleus": "Hecandoverbs", "membrane": "Fishofthedayagain", "cytoplasm": ("Icefloe", "streams"), "sky": "Everybodysball"}
ORIGIN = {
    "maker": "a living leopard seal under the pack ice",
    "today": "a creature that hunts under the ice",
    "needs": "a creature that feeds somebody it has decided is helpless",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ICE, PENGUIN, SEAL = W.TEAMS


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


def seal(w):
    P = curve([at(120, 830, -300), at(-330, 770, -200), at(-720, 420, -60), at(-800, -70, 60), at(-560, -560, 160), at(-60, -780, 240), at(430, -640, 330), at(740, -330, 410), at(775, -230, 420)], 660, 1010, 32); n = len(P)
    b = B.Body(B.path(P), [(0, 46), (0.2, 120), (0.5, 214), (0.72, 226), (0.9, 150), (1, 128)], [(0, 40), (0.2, 100), (0.5, 180), (0.72, 196), (0.9, 142), (1, 122)], back=Z)
    skin(w, b, n, 46, 9, lambda s, f, i, q: ("hide", W.BLUE if (7 * i + 5 * q) % 13 < 1 + 2 * (0.3 < s < 0.9) or i % 9 == 8 else SEAL))
    for m in (-1, 1):
        for j in range(5):                                                 # the front flippers, long as oars
            p = b.at(0.76, m * 1.5, 0); o = b.out(0.76, m * 1.5); g = W.unit(b.path(0.70) - b.path(0.78)); w.part = "flipper"
            w.rod([hold(p + o * (20 + 32 * i) + g * (30 * j - 44 + (7 + 5 * j) * i), 480, 1140) for i in range(9 - j // 2)], 31, 20, 30, lambda i, *_, j=j: W.BLUE if i % 4 == 3 else SEAL, normal=np.cross(o, g))
            o = W.unit(X * 0.9 + Y * 0.2 + Z * m * 0.7); w.part = "fluke"
            w.rod([hold(P[0] + o * (18 + 30 * i) + Y * (26 * (j - 2) * (0.4 + 0.12 * i)), 480, 1140) for i in range(7 - abs(j - 2) // 2)], 27, 18, 28, lambda i, *_: W.BLUE if i > 4 else SEAL, normal=W.unit(np.cross(o, Y)))
    c = at(760, 0, 430); f = W.unit(at(-0.34, 0.90, 0.26)); u = W.unit(X + Z * 0.35 - f * ((X + Z * 0.35) @ f)); s = np.cross(u, f)
    H = [c - f * 330 + f * 31 * i for i in range(19)]
    skin(w, B.Body(B.path(np.array([hold(p, 480, 1110) for p in H])), [(0, 136), (0.5, 146), (0.7, 100), (1, 58)], [(0, 122), (0.45, 118), (0.7, 74), (1, 40)], back=u), 19, 36, 14, lambda s_, f_, i, q: ("head", W.BLUE if (5 * i + 7 * q) % 13 == 0 or i == 18 else SEAL))
    J = [c - f * 40 - u * 80, c + f * 70 - u * 150, c + f * 190 - u * 206]
    J = W.resample(np.array([hold(p, 480, 1110) for p in J]), 30)          # the other jaw, down
    skin(w, B.Body(B.path(J), [(0, 104), (0.6, 78), (1, 44)], [(0, 46), (1, 28)], back=u), len(J), 32, 18, lambda s_, f_, i, q: ("jaw", W.BLUE if abs(f_) < 0.6 else SEAL))
    for m in (-1, 1):
        w.part = "eye"
        ball(w, hold(c + f * 30 + s * m * 116 + u * 66, 480, 1120), (s, u, f), (30, 30, 30), 14, (24, 18, 24), W.BLUE)
        for j in range(6):
            w.part = "tooth"
            w.rod([hold(c + f * (96 + 22 * j) + s * m * (76 - 8 * j) - u * (66 - 4 * j + 15 * i), 474, 1140) for i in range(3 if j % 5 else 4)], 13, 13, 16, W.BLUE, taper=lambda t: 1.2 - 0.8 * t)


def penguin(w, c, up, front, k, flap=0.6, how=0):
    """Somebody small in a dinner jacket. `how` is how well it is taking it."""
    u = W.unit(up); f = W.unit(front - u * (front @ u)); s = np.cross(u, f); w.part = "guest"
    for i in range(9):
        t = i / 8; r = (34, 56, 68, 72, 70, 62, 50, 42, 40)[i] * k; p = c + u * (-150 + 34 * i) * k; m_ = 12
        for q in range(m_):
            a = (q + 0.5 * (i % 2)) / m_ * math.tau; e = s * math.sin(a) + f * math.cos(a)
            w.plate(hold(p + e * r, 474, 1140), W.unit(e + u * 0.3 * (t - 0.4)), u, (r * 0.47, 44 * k, 32 * k), W.BLUE if math.cos(a) > 0.45 and i < 7 else PENGUIN)
    h = c + u * 178 * k; g = W.unit(f + u * (0.1 - 0.5 * how))
    ball(w, h, (s, u, f), (46 * k, 44 * k, 50 * k), 34, (25 * k, 16 * k, 25 * k), lambda q, d: W.BLUE if d[1] < -0.45 else PENGUIN)
    w.rod([hold(h + g * (52 + 17 * j) * k, 474, 1145) for j in range(4)], 18 * k, 15 * k, 17 * k, SEAL, taper=lambda t: 1.2 - 0.8 * t)
    for m in (-1, 1):
        w.plate(hold(h + s * m * 44 * k + f * 22 * k + u * 10 * k, 474, 1145), W.unit(s * m + f * 0.4), u, (17 * k, 18, 17 * k), W.BLUE)
        w.rod([hold(c + u * 74 * k + s * m * (74 + 25 * j * math.sin(flap)) * k - u * 25 * j * math.cos(flap) * k, 474, 1145) for j in range(7)], 34 * k, 13 * k, 23 * k, lambda j, *_: W.BLUE if j == 6 else PENGUIN, normal=f)
        for a in (-0.5, 0, 0.5):
            w.rod([hold(c - u * 164 * k + s * m * 32 * k + W.unit(f + s * a) * (8 + 17 * j) * k, 474, 1145) for j in range(3)], 14 * k, 13 * k, 16 * k, SEAL, normal=u)


def catering(w):
    penguin(w, at(420, 330, 560), W.unit(at(-0.50, 0.70, -0.1)), at(-0.2, 0.1, 1), 1.35, flap=1.9)          # the one on offer
    penguin(w, at(-560, -330, 830), W.unit(at(-0.75, 0.55, 0.1)), at(0.1, 0.2, 1), 0.8, flap=0.5)              # one that got away
    penguin(w, at(-560, -870, 330), W.unit(at(0.9, 0.12, 0.3)), at(0, 0.5, 1), 0.95, flap=1.2, how=1)          # and some that were left
    penguin(w, at(90, -1010, 380), W.unit(at(-0.95, 0.05, 0.2)), at(0, 0.6, 1), 0.85, flap=1.4, how=1)


def ice(w):
    for q, d in enumerate(W.fibonacci(150)):                               # the pack ice from below, in floes, with the light between
        if d @ Y < 0.52:
            continue
        a_ = W.unit(np.cross(d, Z)); b_ = np.cross(d, a_); k = 5 + q % 2; R = 92 + 18 * ((q * 0.7549) % 1); dp = 70 * ((q * 0.5698) % 1); t0 = q * 1.3
        for i in range(-3, 4):
            for j in range(-3, 4):
                x, y = 42 * (i + 0.5 * (j % 2)), 42 * j; ang = math.atan2(y, x) - t0; lim = R * math.cos(math.pi / k) / math.cos((ang % (math.tau / k)) - math.pi / k)
                if math.hypot(x, y) > lim:
                    continue
                w.part = "floe"
                w.plate(d * (1090 - dp) + a_ * x + b_ * y, -d, a_, (38, 13, 38), W.BLUE if math.hypot(x, y) > lim - 34 else ICE)
        for j in range(3):
            e = a_ * math.cos(2.1 * j + q) + b_ * math.sin(2.1 * j + q); w.part = "icicle"
            w.rod([hold(d * (1064 - dp - 30 * i) + e * 44, 640, 1130) for i in range(3 + (q + j) % 4)], 22, 20, 28, lambda i, *_: W.BLUE if i % 3 == 2 else ICE, taper=lambda t: 1.1 - 0.7 * t)
    for q, d in enumerate(W.fibonacci(2500)):                              # the sea bed, a long way down
        if d @ Y > -0.72 + 0.05 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "bed"
        w.plate(d * 1148, -d, W.unit(np.cross(d, Z)), (58, 14, 58), W.BLUE if q % 8 == 0 else ICE)


def build(w):
    seal(w)
    catering(w)
    ice(w)
    B.first(w, "eye", "tooth", "guest", "jaw", "head", "flipper", "fluke", "hide", "icicle", "floe", "bed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(560, 140, 1130).tolist(), "target": at(600, 180, 480).tolist(), "fov": 100},
    "leftovers": {"pos": at(-260, -560, 1060).tolist(), "target": at(-240, -820, 320).tolist(), "fov": 96},
    "behind": {"pos": at(-560, -60, -960).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "GiantKelp", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GlowThreads", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Penguin", "Mass"), ("Seal", "Charge"), ("Krill", "Time"), ("Skua", "Space"))]
HIVES = []
