"""A stickleback's nest with the core in it, and the stickleback outside, and somebody come to look.

He has glued it together himself. He would like that mentioned.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "stickleback"
SEED = 1138
NAME = "He Built It Himself"
DESCRIPTION = "He carried every piece in his mouth, and stuck it down with a glue he makes for the purpose, and then swam through the middle to make the hole. After that he put on his red front and danced a zigzag at anybody who went past. This one has stopped. She is looking at the workmanship. The core is where the eggs would go. Fly in at the front door and out at the back, and say something nice."
PARTS = {"nucleus": "Heisallours", "membrane": "Kelp", "cytoplasm": ("Burr", "even"), "sky": "Rushes"}
ORIGIN = {
    "maker": "a living stickleback at the bottom of a pond",
    "today": "a creature is found where it was put, and makes nothing",
    "needs": "a creature that builds a house out of the plants of the cell, and lives in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
NEST, HER, HIM = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


AX = W.unit(at(0.36, 0.10, 0.93))
U1 = W.unit(X - AX * (X @ AX)); U2 = np.cross(AX, U1)


def nest(w):
    """Weed, laid both ways round and stuck."""
    for lay, (n, turn, rr) in enumerate(((21, 0.55, 472), (21, -0.55, 512))):
        for k in range(n):
            a0 = k / n * math.tau + 0.12 * math.sin(k * 2.7)
            pts = []
            for t in np.linspace(-1, 1, 40):
                a = a0 + turn * t
                r = rr + 14 * math.sin(k * 1.9 + 3 * t) + 50 * abs(t) ** 6
                pts.append(U1 * r * math.cos(a) + U2 * r * math.sin(a) + AX * (450 + 34 * math.sin(k * 5.1)) * t)
            R = W.resample(np.array(pts), 43)
            w.part = "weed"
            for i in range(len(R)):
                w.plate(hold(R[i], 460, 1130), W.unit(R[i] - AX * (R[i] @ AX)), W.unit(R[min(i + 1, len(R) - 1)] - R[max(i - 1, 0)]), (34, 16, 40), W.BLUE if (i + k) % 7 == 3 else HER if lay == 0 else NEST)
    for m in (-1, 1):                                                      # a doorway, bound round
        for j in range(3):
            for i in range(42):
                a = i / 42 * math.tau
                d = U1 * math.cos(a) + U2 * math.sin(a)
                g = -U1 * math.sin(a) + U2 * math.cos(a)
                w.part = "door"
                w.plate(d * (548 + 26 * j) + AX * m * (452 - 46 * j) , W.unit(d + AX * m * 0.7), W.unit(g + AX * 0.5 * (-1) ** j), (34, 32, 64), W.BLUE if i % 6 == 0 else HIM if j < 2 else NEST)


def stickle(w, P, k, dom, name, belly, bright):
    """A small fish with three swords on its back."""
    b = B.Body(B.path([hold(p, 640, 1040) for p in B.bezier(P, 60)]), [(0, 18 * k), (0.12, 26 * k), (0.4, 74 * k), (0.68, 88 * k), (0.88, 72 * k), (1, 34 * k)], [(0, 22 * k), (0.12, 30 * k), (0.4, 104 * k), (0.62, (112 + belly) * k), (0.86, 92 * k), (1, 36 * k)], back=Y)
    skin(w, b, 30, 40, 30, lambda s, f, i, q: (name, W.BLUE if i % 4 == 3 else (bright if bright is not None and abs(f) > 2.1 and s > 0.35 else dom)))
    L = float(np.linalg.norm(b.path(1) - b.path(0)))
    for s, h in ((0.72, 150), (0.56, 165), (0.40, 100)):
        r = b.at(s, 0, 4); g = W.unit(b.path(s) - b.path(s + 0.05)); d = W.unit(Y + g * 0.35)
        w.part = name + " spine"
        w.rod([hold(r + d * (20 + 36 * j) * k, 480, 1138) for j in range(int(h / 34))], 38 * k, 20 * k, 34 * k, HIM if dom != HIM else HER, normal=np.cross(d, g), taper=lambda t: 1.4 - 1.0 * t)
    for up in (0, math.pi):
        for q in range(4):
            s = 0.33 - 0.048 * q
            r = b.at(s, up, 4); d = W.unit(b.out(s, up) + W.unit(b.path(s) - b.path(s + 0.05)) * 0.8)
            w.part = name + " fin"
            w.rod([hold(r + d * (18 + 34 * j) * k, 480, 1138) for j in range(4 - q // 3)], 38 * k, 12, 31 * k, W.BLUE if q % 2 else dom, normal=np.cross(d, X) if abs(d @ X) < 0.9 else Z)
    e = b.path(0.0); g = W.unit(b.path(0.0) - b.path(0.06))
    for q in range(5):
        f = (q - 2) / 2
        d = W.unit(g + Y * f * 0.95)
        w.part = name + " tail"
        w.rod([hold(e + d * (14 + 38 * j) * k, 480, 1138) for j in range(4)], 44 * k, 12, 34 * k, W.BLUE if q % 3 == 1 else dom, normal=W.unit(np.cross(g, Y)), taper=lambda t: 0.8 + 0.6 * t)
    for m in (-1, 1):
        F = W.unit(b.path(0.95) - b.path(0.90)); c = b.at(0.88, m * 1.35, 10); o = b.out(0.88, m * 1.35); V = W.unit(Y - o * (Y @ o))
        w.part = name + " eye"
        ball(w, c, (np.cross(V, o), V, o), (46 * k, 46 * k, 26), 20, (24, 18, 24), HER if dom == HIM else HIM, keep=lambda d: d[2] > -0.1)
        w.part = "pupil"
        w.plate(hold(c + o * 36, 480, 1138), o, V, (30, 18, 30), W.BLUE)
        c = b.at(0.70, m * 1.75, 8); o = b.out(0.70, m * 1.75)
        for q in range(6):                                                 # fanning
            d = W.unit(-F * 0.7 + o * 0.8 + Y * (q - 2.5) * 0.28)
            w.part = name + " hand"
            w.rod([hold(c + d * (16 + 34 * j) * k, 480, 1138) for j in range(4)], 25 * k, 12, 31 * k, W.BLUE if q % 2 else dom, normal=Y, taper=lambda t: 0.8 + 0.5 * t)
    return b


def glue(w, b):
    for k in range(5):
        a = b.at(0.30 + 0.05 * k, math.pi, 6); e = W.unit(a * 0.8 + at(-120 + 70 * k, 60, 60)) * 590
        n = max(2, int(np.linalg.norm(a - e) / 34))
        w.part = "glue"
        w.rod([a + (e - a) * (j + 0.5) / n + X * 14 * math.sin(j + k) for j in range(n)], 18, 16, 30, W.BLUE, normal=Z)


def bed(w):
    for i in range(170):                                                   # what was left over
        a = i * W.GOLDEN; r = 860 * math.sqrt((i * 0.7549) % 1)
        x, z = r * math.cos(a), r * math.sin(a)
        y = -930 + 0.00012 * r * r + 20 * math.sin(i)
        if math.sqrt(x * x + y * y + z * z) > 1125:
            continue
        w.part = "litter"
        w.plate(at(x, y, z), W.unit(Y + 0.2 * at(math.sin(i * 3), 0, math.cos(i * 5))), at(math.cos(i * 1.3), 0, math.sin(i * 1.3)), (34, 24, 92 + 30 * math.sin(i * 7)), W.BLUE if i % 6 == 0 else NEST)


def build(w):
    nest(w)
    b = stickle(w, [at(-720, 660, 150), at(-330, 830, 250), at(200, 880, 310), at(640, 700, 380)], 1.2, HIM, "him", 0, None)
    stickle(w, [at(760, -620, 60), at(380, -770, 230), at(-120, -830, 330), at(-600, -680, 460)], 1.15, HER, "her", 46, None)
    glue(w, b)
    bed(w)
    B.first(w, "pupil", "him eye", "her eye", "him spine", "her spine", "him", "her", "him hand", "her hand", "him fin", "her fin", "him tail", "her tail", "door", "weed", "glue", "litter")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "him": {"pos": at(200, 840, 1130).tolist(), "target": at(60, 760, 340).tolist(), "fov": 104},
    "her": {"pos": at(200, -420, 1080).tolist(), "target": at(-440, -600, 340).tolist(), "fov": 104},
    "through": {"pos": at(-420, 60, -1060).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WaterHyacinth", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cattail", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Backswimmer", "Mass"), ("Copepod", "Charge"), ("Mayfly", "Time"), ("Tadpole", "Space"))]
HIVES = []
