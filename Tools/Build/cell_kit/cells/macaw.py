"""A macaw with its wings thrown up and the core held against it in both feet.

It has undone a great many things that were not supposed to come undone.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "macaw"
SEED = 1070
NAME = "I Will Have That Open in a Minute"
DESCRIPTION = "A macaw can open a nut that a person would need a hammer for. It turns the thing over, finds the place, and leans on it. It has now got hold of the core, and has its wings up so as not to fall over. Fly out along a wing over the three bands of colour, between the long feathers at the end, and back in past that beak."
PARTS = {"nucleus": "Itisawoodenone", "membrane": "Seacliff", "cytoplasm": ("Canopybar", "even"), "sky": "Dawn"}
ORIGIN = {
    "maker": "a living macaw and the palm that it had the last nut from",
    "today": "a creature takes a crystal by touching it",
    "needs": "a creature with a tool for a face, that can work a shell open and leave the inside whole",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SKY, GOLD, SCARLET = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def on(x, y, up=0.0):
    r2 = x * x + y * y
    n = W.unit(at(-0.00124 * x, -0.00124 * y, 1.0))
    return at(x, y, -600 + 0.00062 * r2) + n * up, n


SHOULDER = (250, 190)
#       degrees from the shoulder, and how far the longest feather goes there
REACH = [(118, 420), (104, 700), (90, 800), (74, 880), (58, 900), (42, 870), (26, 820), (10, 740), (-6, 640), (-22, 520), (-36, 400)]


def far(a):
    k = np.array(sorted(REACH), float)
    return float(np.interp(a, k[:, 0], k[:, 1]))


def wing(w, m):
    sx, sy = SHOULDER
    a0, a1 = -36, 118
    for row in range(17):                                                  # the scarlet and the gold: small feathers, close together
        r = 60 + 44 * row
        n = max(2, int(math.radians(a1 - a0) * r / 56))
        for i in range(n):
            a = a0 + (a1 - a0) * (i + 0.5 * (1 + row % 2 * 0.6)) / n
            t = r / far(a)
            if t > 0.56 or a > a1:
                continue
            x, y = m * (sx + r * math.cos(math.radians(a))), sy + r * math.sin(math.radians(a))
            p, nn = on(x, y, 46 - 40 * t)
            if not 520 < np.linalg.norm(p) < 1130:
                continue
            q, _ = on(x + m * 20 * math.cos(math.radians(a)), y + 20 * math.sin(math.radians(a)), 44 - 40 * t)
            gold = t > 0.36
            w.part = "gold" if gold else "scarlet"
            w.plate(p, W.unit(nn - W.unit(q - p) * 0.14), W.unit(q - p), (math.radians(a1 - a0) * r / n * 0.88, 14, 41), GOLD if gold else SCARLET)
    N = 15                                                                 # the long ones, each on its own
    for i in range(N):
        a = a0 + (a1 - a0) * (i + 0.5) / N
        L = far(a)
        for j in range(12):
            r = L * 0.585 + 40 * j
            if r > L:
                break
            t = (r - L * 0.58) / (L * 0.42)
            wide = min(math.radians(a1 - a0) / N * r * 0.86, 76) * (1 if t < 0.72 else 1 - 1.5 * (t - 0.72))
            x, y = m * (sx + r * math.cos(math.radians(a))), sy + r * math.sin(math.radians(a))
            p, nn = on(x, y, 10 + 12 * (i % 2))
            if not 520 < np.linalg.norm(p) < 1135:
                continue
            q, _ = on(x + m * 20 * math.cos(math.radians(a)), y + 20 * math.sin(math.radians(a)), 10 + 12 * (i % 2))
            g = W.unit(q - p)
            s_ = np.cross(nn, g)
            w.part = "long"
            for k in (-1, 1):
                w.plate(p + s_ * k * wide * 0.29, nn, g, (wide * 0.54, 13, 39), W.BLUE if t > 0.86 else SKY)


def bird(w):
    h = at(70, 760, 20)
    F = W.unit(at(-0.80, -0.20, 0.62))
    U = W.unit(Y - F * (Y @ F))
    S_ = np.cross(U, F)

    def look(q, d):
        cheek = d[2] > 0.10 and d[2] < 0.86 and abs(d[0]) > 0.34 and d[1] < 0.42
        return W.BLUE if cheek else SCARLET
    w.part = "head"
    ball(w, h, (S_, U, F), (228, 216, 244), 260, (45, 16, 43), look)
    for m in (-1, 1):
        w.part = "eye"
        e = h + S_ * m * 188 + U * 70 + F * 126
        n_ = W.unit(S_ * m * 0.72 + F * 0.66 + U * 0.16)
        w.ring(e + n_ * 26, n_, 52, 26, 30, 26, GOLD, face="axis")
        w.plate(e + n_ * 30, n_, U, (30, 24, 30), SKY)
        for k in range(3):                                                 # rows of tiny feathers on a bare cheek
            w.part = "cheek"
            w.rod([h + S_ * m * (222 - 14 * k) - U * (30 + 38 * k) + F * (40 + 46 * j) + S_ * m * (-24 * j * j / 2) for j in range(4)], 14, 14, 36, SCARLET, normal=S_)
    # the beak: a hook on top and a chisel underneath
    top = [h + F * 200 + U * 80, h + F * 420 + U * 90, h + F * 520 - U * 90, h + F * 400 - U * 290]
    tube(w, top, [(0, 122), (0.35, 98), (0.7, 58), (1, 16)], [(0, 126), (0.35, 100), (0.7, 54), (1, 16)], 13, 36, lambda s, f, i, q: ("beak", GOLD if s > 0.8 else W.BLUE), back=U, lo=470, hi=1130, thick=20)
    low = [h + F * 190 - U * 120, h + F * 270 - U * 190, h + F * 300 - U * 240]
    tube(w, low, [(0, 74), (1, 40)], [(0, 52), (1, 24)], 9, 32, lambda s, f, i, q: ("beak", GOLD), back=U, lo=470, hi=1130, thick=16)
    # shoulders either side of the core, and a waistcoat
    for q, d in enumerate(W.fibonacci(420)):
        p = at(0, 60, -470) + X * d[0] * 420 + Y * d[1] * 560 + Z * d[2] * 170
        if d[2] < -0.1 or not 445 < np.linalg.norm(p) < 1120 or math.hypot(p @ X, p @ Y) < 330:
            continue
        w.part = "breast"
        w.plate(p, W.unit(X * d[0] / 420 + Y * d[1] / 560 + Z * d[2] / 170), -Y, (50, 14, 46), SCARLET)


def tail(w):
    for i in range(7):
        k = i - 3
        P = B.bezier([at(k * 34, -470, -330 - 12 * abs(k)), at(k * 62, -760, -330), at(k * 104, -930 + 26 * abs(k), -60), at(k * 128, -930 + 60 * abs(k), 300 - 70 * abs(k))], 50)
        R = W.resample(np.array([hold(p, 520, 1125) for p in P]), 44)
        for j in range(1, len(R) - 1):
            t = j / len(R)
            g = W.unit(R[j + 1] - R[j - 1])
            o = W.unit(-R[j] - g * (-R[j] @ g))
            half = 44 * (1 if t < 0.75 else 1 - 2.2 * (t - 0.75))
            w.part = "train"
            for u in (-1, 1):
                w.plate(R[j] + np.cross(g, o) * u * half * 0.52 - o * (14 * (i % 2)), o, g, (half * 0.92, 16, 41), SKY if t > 0.72 else GOLD if i in (0, 6) else SCARLET)


def feet(w):
    for m in (-1, 1):
        leg = [at(m * 200, -560, -300), at(m * 300, -560, -120), at(m * 290, -470, 40)]
        tube(w, leg, [(0, 74), (1, 44)], [(0, 74), (1, 44)], 9, 38, lambda s, f, i, q: ("thigh", SCARLET), back=X, lo=470, hi=900, thick=16)
        for j, (a, b) in enumerate(((0.95, 0.10), (0.62, 0.62), (0.05, 0.95), (-0.35, 0.45))):   # two in front and two behind
            root = W.unit(at(m * 290, -430, 60))
            aim = W.unit(at(-m * 0.55 * b + m * 0.35 * (1 - b), a, b))
            line = []
            for t in np.linspace(0, 1, 9):
                d = W.unit(root + aim * t * 0.95)
                line.append(d * (446 + 26 * math.sin(math.pi * t) - 2 * t))
            w.part = "toe"
            w.rod(W.resample(np.array(line), 40), 44, 26, 37, GOLD, taper=lambda t: 1.1 - 0.35 * t)
            e = W.unit(root + aim * 1.06)
            w.part = "claw"
            w.plate(e * 456, e, W.unit(aim - e * (aim @ e)), (22, 34, 42), SKY)


def build(w):
    bird(w)
    wing(w, -1)
    wing(w, 1)
    tail(w)
    feet(w)
    B.first(w, "eye", "cheek", "claw", "toe", "beak", "head", "thigh", "train", "long", "gold", "scarlet", "breast")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(330, 700, 860).tolist(), "target": at(30, 560, 0).tolist(), "fov": 104},
    "wing": {"pos": at(-1010, 60, 520).tolist(), "target": at(-420, 420, -300).tolist(), "fov": 110},
    "feet": {"pos": at(260, -620, 860).tolist(), "target": at(0, -380, 0).tolist(), "fov": 106},
}
FLORA = [
    {"species": "FanPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Heliconia", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Cannonball", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PassionFlower", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Time"), ("Beetle", "Mass"), ("Harlequin", "Charge"), ("Toucan", "Space"))]
HIVES = []
