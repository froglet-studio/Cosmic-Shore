"""A shrike on a thorn bush, where it keeps its shopping.

It has a hawk's bill and a sparrow's feet, and has had to think of something.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "shrike"
SEED = 1140
NAME = "It Has Not Got a Fridge"
DESCRIPTION = "It is a songbird, and sings quite well. It has the bill for the other sort of work and not the feet, so it cannot hold a thing down to carve it. It takes it to a thorn bush. There are beetles up already, and a grasshopper from Tuesday, all hung in rows. It has found somewhere to put the core and is looking about for who might have seen. Fly round inside the thorns, past the beetles, and up behind its mask."
PARTS = {"nucleus": "Grindstone", "membrane": "Cactushotel", "cytoplasm": ("Barb", "even"), "sky": "Frost"}
ORIGIN = {
    "maker": "a living shrike in a blackthorn hedge",
    "today": "a creature eats what it catches, where it catches it",
    "needs": "a creature that hangs its food on the thorns of the cell, and comes back for it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BIRD, LARDER, THORN = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


R0 = 640.0


def ring(a, r=R0, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


def thorn(w, r, d, n, k=1.0, to=None):
    w.part = "thorn"
    w.rod([r + d * (20 + 34 * j) * k for j in range(n)], 30 * k, 24 * k, 33 * k, lambda i, *_: W.BLUE if i == n - 1 else THORN, normal=np.cross(d, Z) if abs(d @ Z) < 0.9 else X, taper=lambda t: 1.35 - 1.05 * t)


def bush(w):
    """Two stems, wound round each other, all the way about."""
    out = []
    for k, (a0, a1, ph) in enumerate(((-2.0, 3.1, 0.0), (3.75, -1.25, 2.4))):
        P = [ring(a0 + (a1 - a0) * t, 645 + 95 * math.sin(7 * t + ph) + 40 * t, 150 * math.sin(9 * t + ph * 1.7)) for t in np.linspace(0, 1, 90)]
        R = W.resample(np.array([hold(p, 540, 1000) for p in P]), 42)
        w.part = "stem"
        w.rod(R, 50, 38, 41, lambda i, *_: W.BLUE if i % 6 == 5 else THORN, normal=Z, taper=lambda t: 1.3 - 0.7 * t)
        out.append(R)
        for i in range(3, len(R) - 2, 3):
            g = W.unit(R[i + 1] - R[i - 1]); o = W.unit(R[i])
            m = (i // 3) % 4
            d = W.unit([o + g * 0.4, Z * 1.0 + o * 0.35 + g * 0.3, o * 0.9 - g * 0.5, -Z + o * 0.4][m])
            thorn(w, R[i], d, 6 if m in (0, 2) else 5)
        for i in range(5, len(R) - 2, 9):                                  # and these have got hold of the core
            r = R[i]; o = W.unit(r); n = int((np.linalg.norm(r) - 470) / 34)
            if n > 1:
                thorn(w, r, -o, n)
    return out


def beetle(w, c, d, k, seed):
    """Hung up by the middle, legs out."""
    up = W.unit(Z - d * (Z @ d)) if abs(d @ Z) < 0.95 else X
    s = np.cross(d, up)
    w.part = "beetle"
    for i in range(6):
        t = i / 5
        h = 74 * k * math.sin(math.pi * (0.16 + 0.70 * t)) ** 0.7
        for q in range(4):
            f = (q - 1.5) * 0.62
            o = up * math.cos(f) + s * math.sin(f)
            w.plate(c + d * (t - 0.5) * 215 * k + o * h * 0.9, o, d, (h * 0.56, 36, 40 * k), W.BLUE if i == 1 else LARDER)
    ball(w, c - d * 142 * k + up * 14, (s, up, d), (46 * k, 40 * k, 40 * k), 20, (26, 24, 26), lambda q, e: LARDER)
    for m in (-1, 1):
        for j in range(3):
            b = c + d * (-60 + 58 * j) * k + s * m * 62 * k
            e = W.unit(s * m + d * (j - 1) * 0.5 - up * 0.25)
            w.part = "beetle leg"
            w.rod([b + e * (12 + 30 * q) * k - up * 5 * q * q for q in range(4)], 15 * k, 13 * k, 27 * k, LARDER, normal=up)
        w.part = "beetle horn"
        e = W.unit(-d + s * m * 0.55 + up * 0.5)
        w.rod([c - d * 168 * k + s * m * 18 + e * (14 + 28 * q) * k for q in range(5)], 13 * k, 11 * k, 25 * k, W.BLUE, normal=up)


def larder(w, stems):
    for n, (a, r, z, k) in enumerate(((-0.55, 910, 160, 1.15), (-1.15, 940, 190, 1.0), (-1.75, 930, 170, 1.2), (-2.35, 930, 170, 1.0), (-2.95, 930, 140, 1.12), (0.05, 930, 120, 0.95))):
        c = ring(a, r, z); o = W.unit(at(math.cos(a), math.sin(a), 0))
        g = at(-math.sin(a), math.cos(a), 0)
        beetle(w, c, W.unit(o * 0.55 + g * (0.8 if n % 2 else -0.8)), k, n)
        S = ring(a, 700, 40)
        L = int(np.linalg.norm(c - S) / 34)
        w.part = "pin"                                                     # the thorn it is on, in at the back
        d = W.unit(c - S)
        w.rod([S + d * (16 + 34 * j) for j in range(L - 1)], 26, 22, 33, THORN, normal=Z, taper=lambda t: 1.3 - 0.7 * t)


def bird(w):
    P = [at(-520, 700, 60), at(-300, 850, 130), at(60, 930, 180), at(330, 880, 210)]
    b = B.Body(B.path([hold(p, 640, 990) for p in B.bezier(P, 60)]), [(0, 52), (0.25, 140), (0.6, 190), (0.85, 160), (1, 116)], [(0, 44), (0.25, 124), (0.6, 164), (0.85, 146), (1, 108)], back=Y)
    skin(w, b, 20, 42, 26, lambda s, f, i, q: ("body", W.BLUE if i % 4 == 3 else BIRD))
    h = at(430, 830, 280)
    F = W.unit(at(0.86, -0.12, 0.50)); V = W.unit(Y - F * (Y @ F)); S_ = np.cross(V, F)
    w.part = "head"
    ball(w, h, (S_, V, F), (158, 152, 168), 170, (44, 26, 44), lambda q, d: W.BLUE if q % 9 == 0 else BIRD)
    for m in (-1, 1):                                                      # behind its mask
        w.part = "mask"
        for j in range(6):
            a = 0.30 + 0.27 * j
            for v in (-1, 0, 1):
                d = W.unit(F * math.cos(a) + S_ * m * math.sin(a) + V * (0.10 + 0.24 * v * (1 - 0.09 * j)))
                if j in (2, 3) and v == 0:
                    continue
                w.plate(hold(h + d * 182, 480, 1138), d, V, (43, 30, 36), THORN)
        w.part = "eye"
        c = h + S_ * m * 116 + F * 88 + V * 18
        o = W.unit(S_ * m + F * 0.45)
        w.plate(hold(c + o * 20, 480, 1138), o, V, (80, 26, 80), LARDER)
        w.plate(hold(c + o * 42, 480, 1138), o, V, (40, 22, 40), W.BLUE)
    for j in range(5):                                                     # a hawk's bill
        w.part = "bill"
        w.plate(hold(h + F * (158 + 28 * j) - V * (4 + 3.4 * j * j), 480, 1138), W.unit(V + F * 0.22 * j), F, (92 - 13 * j, 50 - 4 * j, 32), W.BLUE if j == 4 else THORN)
        if j < 3:
            w.plate(hold(h + F * (158 + 28 * j) - V * 62, 480, 1138), V, F, (74 - 12 * j, 28, 32), THORN)
    for m in (-1, 1):
        for row, (n, L) in enumerate(((9, 5), (7, 3))):
            for k in range(n):
                s = 0.80 - 0.066 * k - 0.03 * row
                o = b.out(s, m * (1.25 - 0.25 * row)); c = b.at(s, m * (1.25 - 0.25 * row), 20 + 16 * row)
                g = W.unit(b.path(max(0, s - 0.04)) - b.path(s)); d = W.unit(g + o * 0.10 - Y * 0.12)
                w.part = "wing"
                w.rod([hold(c + d * (16 + 50 * q), 480, 1136) for q in range(L)], 36, 14, 46, THORN if row == 0 and k > 3 else W.BLUE if (k + row) % 4 == 2 else BIRD, normal=o)
    e = b.path(0.0); g = W.unit(b.path(0.0) - b.path(0.08))
    for k in range(1, 6):
        d = W.unit(g + np.cross(g, Y) * (k - 3) * 0.24 - Y * 0.05)
        w.part = "tail"
        w.rod([hold(e + d * (10 + 50 * q) + Y * 18 * (k % 2), 500, 1136) for q in range(8 - abs(k - 3) // 2)], 40, 14, 46, W.BLUE if k in (1, 5) else THORN if k % 2 else BIRD, normal=Y)
    for m in (-1, 1):
        r = b.at(0.55, math.pi - m * 0.5, 0)
        f = W.unit(r) * 690 + Z * m * 20
        w.part = "leg"
        w.rod(W.resample(np.array([r, f]), 34), 30, 28, 32, THORN, normal=Z)
        for j in range(4):
            d = W.unit(X * (1 if j < 3 else -1) + Z * (j - 1) * 0.6 * (j < 3))
            w.rod([hold(f + d * (24 + 32 * q), 480, 1136) for q in range(3)], 24, 22, 30, THORN, normal=Y)


def build(w):
    s = bush(w)
    bird(w)
    larder(w, s)
    B.first(w, "eye", "bill", "mask", "head", "body", "wing", "beetle", "beetle horn", "beetle leg", "tail", "leg", "stem", "pin", "thorn")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(760, 940, 980).tolist(), "target": at(300, 900, 140).tolist(), "fov": 96},
    "larder": {"pos": at(-420, -780, 860).tolist(), "target": at(-300, -700, 100).tolist(), "fov": 108},
    "back": {"pos": at(-760, 520, -860).tolist(), "target": at(0, 200, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Acacia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsClaw", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Foxglove", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Grasshopper", "Charge"), ("Ladybird", "Time"), ("Siskin", "Space"))]
HIVES = []
