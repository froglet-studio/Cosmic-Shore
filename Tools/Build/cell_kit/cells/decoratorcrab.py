"""A decorator crab in front of nobody in particular, putting one more thing on its hat, with the core under its shell.

It started with one small sponge. It is always the same with hats.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "decoratorcrab"
SEED = 1088
NAME = "Does It Need One More Thing"
DESCRIPTION = "This crab is wearing most of a reef. It has sponges, an anemone, two kinds of weed and somebody's old shell, and it stuck on every one of them itself, with its own hands, so as not to be noticed. In its left claw is something new. The core is under the shell, where the crab is. Fly in under the legs, look at the crab, then go up and round the garden."
PARTS = {"nucleus": "Hermitcrab", "membrane": "Bighat", "cytoplasm": ("Eelgrass", "even"), "sky": "Notontheboilnow"}
ORIGIN = {
    "maker": "a living decorator crab and the reef on its back",
    "today": "plants grow on the ground or the wall of a cell",
    "needs": "plants that a creature picks and wears, that go where it goes and hide it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CRAB, GARDEN, WEED = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


AX = (600, 500, 560)


def axes(d):
    n = W.unit(np.array([d[0] / AX[0], d[1] / AX[1], d[2] / AX[2]]))
    return X * d[0] * AX[0] + Y * d[1] * AX[1] + Z * d[2] * AX[2], X * n[0] + Y * n[1] + Z * n[2]


def shell(w):
    for i in range(20):
        v = -0.42 + 1.42 * (i + 0.5) / 20                                  # from under the edge to the top
        e = math.sqrt(max(0.02, 1 - v * v))
        m = max(6, int(math.tau * e * 575 / 57))
        for j in range(m):
            f = (j + 0.5 * (i % 2)) / m * math.tau
            d = np.array([e * math.sin(f), v, e * math.cos(f)])
            if d[2] > 0.30 and v < 0.60:                                   # open in front, where he looks out
                continue
            p, n = axes(d)
            t = X * math.cos(f) - Z * math.sin(f)
            w.part = "shell"
            w.plate(p, n, t - n * (t @ n), (52, 14, 60), W.BLUE if (i * 5 + j * 7) % 19 == 0 else CRAB)
    L = []
    for f in np.linspace(-1.32, 1.32, 60):                                 # the brim
        d = np.array([math.sin(f) * 0.80, 0.60 - 0.30 * abs(f / 1.32) ** 3 * 2.4, math.cos(f) * 0.80])
        L.append(axes(W.unit(d))[0] * 1.03)
    w.part = "brim"
    w.rod(W.resample(np.array(L), 50), 44, 34, 48, W.BLUE)


def limb(w, P, r0, r1, part, k=5):
    R = W.resample(np.array([hold(p, 470, 1125) for p in B.bezier(P, 50)]), 42)
    b = B.Body(B.path(R), [(0, r0), (0.28, r0 * 1.05), (0.33, r0 * 0.72), (0.38, r0), (0.66, (r0 + r1) / 2), (0.70, r1 * 0.95), (0.75, (r0 + r1) / 2), (1, r1)], None)
    skin(w, b, max(6, len(R)), 34, 16, lambda s, f, i, q: (part, W.BLUE if i % k == 0 else CRAB))
    return R


def legs(w):
    for m in (-1, 1):
        for j in range(4):
            a = 0.35 - 0.52 * j                                            # forward to back
            o = X * m * math.cos(a) + Z * math.sin(a)
            root = o * 560 - Y * 200
            P = [root, o * 880 + Y * (330 - 60 * j), o * 1085 - Y * 60, o * (930 - 30 * j) - Y * 560]
            R = limb(w, P, 50, 18, "leg")
            w.part = "tuft"                                                # weed on the knees as well
            for q in range(4, len(R) - 4, 4):
                d = W.unit(R[q])
                for h in range(3):
                    e = W.unit(d + Y * 0.4 + o * 0.2 * math.sin(q + h))
                    w.plate(hold(R[q] + d * (66 + 40 * h), 470, 1138), W.unit(np.cross(e, Y)), e, (22 - 5 * h, 13, 36), WEED)


def claw(w, m, hand, F):
    root = at(m * 430, -260, 400)
    elbow = at(m * 640, -430, 660)
    R = limb(w, [root, elbow, at(m * 800, -40, 600), hand], 50, 44, "arm")
    U = W.unit(Z - F * (Z @ F))
    S_ = np.cross(U, F)
    w.part = "claw"
    ball(w, hand + F * 70, (S_, U, F), (74, 56, 104), 64, (32, 18, 34), lambda q, d: W.BLUE if q % 9 == 0 else CRAB)
    tips = []
    for s in (-1, 1):
        P = [hand + F * 150 + S_ * s * 38, hand + F * 220 + S_ * s * 84, hand + F * 300 + S_ * s * 26]
        r = W.resample(np.array([hold(p, 470, 1135) for p in B.bezier(P, 20)]), 30)
        w.rod(r, 44, 36, 30, CRAB, normal=S_ * s, taper=lambda t: 1.2 - 0.6 * t)
        tips.append(r[-1])
    return (tips[0] + tips[1]) / 2


def face(w):
    for m in (-1, 1):
        P = [at(m * 150, 330, 500), at(m * 190, 370, 640), at(m * 230, 460, 730)]
        w.part = "stalk"
        w.rod(W.resample(np.array(B.bezier(P, 20)), 32), 40, 40, 31, CRAB, normal=X)
        c = P[-1] + at(m * 16, 40, 30)
        w.part = "eye"
        ball(w, c, (X, Y, Z), (64, 64, 64), 50, (34, 20, 34), lambda q, d: W.BLUE if (d @ W.unit(at(0, 0.1, 1))) > 0.72 else GARDEN)
        P = [at(m * 90, 300, 520), at(m * 120, 300, 700), at(m * 260, 250, 860)]
        w.part = "whisker"
        w.rod(W.resample(np.array([hold(p, 480, 1125) for p in B.bezier(P, 20)]), 38), 16, 14, 34, W.BLUE, normal=Y)
        for k in range(3):                                                 # mouth, chewing the back of the next thing to make it stick
            P = [at(m * (60 + 60 * k), -330, 420), at(m * (70 + 70 * k), -400, 520), at(m * (24 + 60 * k), -480, 540)]
            w.part = "mouth"
            w.rod(W.resample(np.array(B.bezier(P, 20)), 34), 40, 26, 32, CRAB if k % 2 else W.BLUE, normal=Z)


def tubes(w, c, n, k, dom, tall):
    """A sponge with a few chimneys."""
    u = W.unit(np.cross(n, X + Z * 0.3)); v = np.cross(n, u)
    for j in range(k):
        a = j / k * math.tau
        r = 0 if j == 0 else 118
        e = W.unit(n + (u * math.cos(a) + v * math.sin(a)) * (0.0 if j == 0 else 0.34))
        p = c + (u * math.cos(a) + v * math.sin(a)) * r
        H = tall * (1.0 if j == 0 else 0.55 + 0.12 * (j % 3))
        rows = int(H / 38)
        for q in range(rows):
            w.part = "sponge"
            w.ring(hold(p + e * (24 + 38 * q), 470, 1110), e, 52 + 22 * q / rows, 50, 26, 35, W.BLUE if q == rows - 1 else dom)


def anemone(w, c, n, g, dom):
    u = W.unit(np.cross(n, X + Z * 0.2)); v = np.cross(n, u)
    for q in range(3):
        w.part = "anemone foot"
        w.ring(c + n * (20 + 38 * q), n, (72 - 8 * q) * g, 38, 30, 35, W.BLUE if q == 1 else dom)
    for row, (r, k, lean, L) in enumerate(((66, 13, 0.9, 170), (36, 8, 0.4, 190))):
        for j in range(k):
            a = (j + 0.5 * row) / k * math.tau
            o = u * math.cos(a) + v * math.sin(a)
            b_ = c + n * 128 + o * r * g
            P = [b_, b_ + (n + o * lean) * L * 0.6 * g, b_ + (n * 0.75 + o * lean * 1.5) * L * g]
            w.part = "tentacle"
            w.rod([hold(p, 470, 1138) for p in W.resample(np.array(B.bezier(P, 16)), 38)], 26, 20, 35, dom, normal=o, taper=lambda t: 1.2 - 0.5 * t)


def weed(w, c, n, k, L):
    u = W.unit(np.cross(n, Z + X * 0.3)); v = np.cross(n, u)
    for j in range(k):
        a = j / k * math.tau
        o = u * math.cos(a) + v * math.sin(a)
        for q in range(int(L / 44)):
            t = q * 44 / L
            p = c + n * (26 + 44 * q) + o * (30 + 90 * t * t + 26 * math.sin(5 * t + j))
            w.part = "weed"
            w.plate(hold(p, 470, 1138), W.unit(o + v * 0.5 * math.sin(3 * t + j)), W.unit(n + o * 0.5 * t), (70 * math.sin(math.pi * min(1, 0.3 + 0.68 * t)), 34, 42), W.BLUE if q == 0 else WEED)


def snail(w, c, n):
    """Somebody has moved out of this one."""
    u = W.unit(np.cross(n, Z)); v = np.cross(n, u)
    for q in range(34):
        a = 0.40 * q
        r = 104 * math.exp(-0.055 * q)
        p = c + n * (34 + 5.2 * q) + (u * math.cos(a) + v * math.sin(a)) * r
        w.part = "old shell"
        w.plate(p, W.unit(u * math.cos(a) + v * math.sin(a) + n * 0.5), W.unit(-u * math.sin(a) + v * math.cos(a)), (r * 0.6 + 10, 18, r * 0.36 + 6), W.BLUE if q % 5 == 0 else GARDEN)


def garden(w):
    S = [((0.02, 0.97, 0.10), "tubes", 300), ((0.52, 0.82, 0.22), "anemone", 1.0), ((-0.50, 0.84, 0.20), "weed", 400), ((0.10, 0.78, -0.62), "weed", 330),
         ((-0.86, 0.46, -0.12), "tubes", 210), ((0.90, 0.38, -0.05), "weed", 260), ((-0.40, 0.66, -0.62), "anemone", 0.9), ((0.62, 0.45, -0.62), "tubes", 220),
         ((0.0, 0.30, -0.95), "anemone", 0.8), ((-0.72, 0.05, -0.68), "weed", 240)]
    for i, (d, kind, L) in enumerate(S):
        p, n = axes(W.unit(np.array(d)))
        n = W.unit(n + Y * 0.25)
        if kind == "tubes":
            tubes(w, p, n, 5, WEED if i == 4 else GARDEN, L * 1.25)
        elif kind == "anemone":
            anemone(w, p, n, L, WEED if i == 6 else GARDEN)
        else:
            weed(w, p, n, 9, L)
    p, n = axes(W.unit(np.array((-0.16, 0.72, 0.62))))
    snail(w, p, n)


def build(w):
    face(w)
    tip = claw(w, 1, at(700, 330, 560), W.unit(at(-0.35, 0.95, -0.05)))
    tubes(w, hold(tip + Y * 26, 500, 1000), W.unit(at(-0.2, 1, 0)), 4, WEED, 130)
    claw(w, -1, at(-640, 200, 640), W.unit(at(0.55, 0.80, -0.10)))
    legs(w)
    garden(w)
    shell(w)
    B.first(w, "eye", "stalk", "mouth", "whisker", "claw", "arm", "brim", "leg", "old shell", "tentacle", "anemone foot", "sponge", "weed", "tuft", "shell")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-260, 120, 1130).tolist(), "target": at(40, 260, 300).tolist(), "fov": 100},
    "garden": {"pos": at(-120, 1010, 620).tolist(), "target": at(0, 420, 0).tolist(), "fov": 112},
    "under": {"pos": at(420, -860, 660).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "TubeWorm", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("SpiderCrab", "Mass"), ("Seahorse", "Time"), ("Octopus", "Charge"), ("Minnow", "Space"))]
HIVES = []
