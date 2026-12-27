"""A bull elephant seal, face on, in the middle of a roar, with the core where the noise comes from.

His wives are lying about underneath and have heard it before.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "elephantseal"
SEED = 1071
NAME = "They Can Hear Him in the Next Bay"
DESCRIPTION = "He weighs as much as a lorry, and for three months of the year he does not eat, does not swim and does not stop shouting. His nose hangs down over his own mouth, and is there to make it louder. The core is the shout. Fly in under the nose, round behind the noise and out past a tooth. The ladies are trying to sleep."
PARTS = {"nucleus": "Unicycle", "membrane": "Whales", "cytoplasm": ("Feeding", "streams"), "sky": "Whatisleft"}
ORIGIN = {
    "maker": "living seals on a cold beach, and nobody else for miles",
    "today": "a creature keeps others off by touching them",
    "needs": "a creature that is felt before it is met: a sound that pushes, and that carries further the longer its nose is",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BULK, NOSE, THROAT = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


#          out from the middle, and forward: from the lip back over the head
SIDE = [(628, 250), (700, 210), (780, 110), (850, -40), (890, -220), (905, -400), (890, -580)]


def head(w):
    P = W.resample(np.array([at(0, r, z) for r, z, _ in B.bezier(np.array([(r, z, 0.0) for r, z in SIDE]), 60)]), 44)
    for i in range(len(P) - 1):
        r, z = P[i] @ Y, P[i] @ Z
        g2 = P[i + 1] - P[i]
        n = int(math.tau * r / 56)
        roll = 12 * math.sin(i * 1.6)
        for q in range(n):
            a = (q + 0.5 * (i % 2)) / n * math.tau
            out = X * math.cos(a) + Y * math.sin(a)
            jowl = 1 + 0.06 * max(0, -math.sin(a)) + 0.05 * abs(math.cos(a))
            p = out * (r * jowl + roll) + Z * z
            if not 560 < np.linalg.norm(p) < 1132:
                continue
            g = W.unit(out * (g2 @ Y) + Z * (g2 @ Z))
            w.part = "head"
            w.plate(p, W.unit(np.cross(g, np.cross(out, Z)) * np.sign(np.cross(g, np.cross(out, Z)) @ (out * 0.6 + Z))), g, (math.tau * r * jowl / n * 0.88, 9, 40), W.BLUE if (i * 5 + q * 3) % 17 == 0 else BULK)
    n = 58                                                                 # lips
    for q in range(n):
        a = (q + 0.5) / n * math.tau
        out = X * math.cos(a) + Y * math.sin(a)
        for k in range(3):
            f = -0.9 + 0.9 * k
            nn = W.unit(-out * math.cos(f) + Z * math.sin(f + 0.5))
            w.part = "lip"
            w.plate(out * 610 + Z * 262 + nn * 34 * (1 if k != 1 else 1.05) + Z * 0, nn, np.cross(out, Z), (34, 18, math.tau * 610 / n * 0.86), NOSE)
    for row in range(15):                                                  # and in: ridges, going back and back
        t = row / 14
        r = 590 * (1 - t) + 70 * t
        z = 190 - 760 * math.sin(math.pi / 2 * t)
        r = 590 * math.cos(math.pi / 2 * t * 0.95) + 20
        n = max(6, int(math.tau * r / 58))
        for q in range(n):
            a = (q + 0.5 * (row % 2)) / n * math.tau
            out = X * math.cos(a) + Y * math.sin(a)
            p = out * r + Z * z
            if np.linalg.norm(p) < 470:
                continue
            w.part = "throat"
            nn = W.unit(-out * math.cos(math.pi / 2 * t) + Z * math.sin(math.pi / 2 * t))
            w.plate(p, nn, np.cross(out, Z), (40, 30 if row % 2 else 12, math.tau * r / n * 0.86), W.BLUE if row % 4 == 3 else THROAT)
    for m in (-1, 1):                                                      # four teeth, two of them serious
        for y, z, L, big in ((-560, 330, 210, 1), (520, 330, -150, 0.8)):
            root = at(m * 215 if y < 0 else m * 250, y, z)
            w.part = "tooth"
            for k in range(5):
                t = k / 5
                p = root + Y * L * t + X * m * 20 * t * t - Z * 30 * t
                for s in range(4):
                    d = (X, Z, -X, -Z)[s]
                    e = 40 * big * (1 - 0.8 * t)
                    w.plate(p + d * e * 0.8, d, Y, (e * 1.5 + 8, 16, abs(L) / 5 * 0.88), W.BLUE)


def nose(w):
    """It starts between the eyes, goes over the top and hangs down in front."""
    line = [at(0, 850, -230), at(0, 940, 60), at(0, 960, 420), at(0, 760, 760), at(0, 400, 560)]

    def look(s, f, i, q):
        return "fold" if i % 3 == 0 else "nose", W.BLUE if i % 3 == 0 and q % 2 else NOSE
    b = B.Body(hold_line(line), [(0, 170), (0.35, 205), (0.7, 190), (1, 158)], [(0, 90), (0.35, 150), (0.7, 160), (1, 130)])
    skin(w, b, 26, 46, 18, look)
    e, d = line[-1], W.unit(line[-1] - line[-2])
    for m in (-1, 1):
        w.part = "nostril"
        w.ring(e + X * m * 66 + d * 34, d, 30, 14, 26, 24, W.BLUE, face="axis")
        for k in range(6):                                                 # whiskers
            a = -0.45 + 0.24 * k
            root = at(m * 205, 620 + 22 * k, 500 - 16 * k)
            dr = W.unit(at(m * math.cos(a), math.sin(a) - 0.25, 0.10))
            w.part = "whisker"
            w.rod([hold(root + dr * L - Y * 0.00045 * L * L, 520, 1130) for L in range(20, 330, 40)], 15, 15, 37, W.BLUE, normal=Z, taper=lambda t: 1.1 - 0.5 * t)
        w.part = "eye"
        c = at(m * 600, 700, 130)
        o = W.unit(at(m * 0.42, 0.55, 0.72))
        ball(w, c + o * 30, (X, Y, Z), (98, 98, 98), 84, (34, 22, 34), THROAT)
        w.ring(c + o * 40, o, 136, 46, 42, 28, NOSE, face="axis")


def hold_line(P):
    return B.path(np.array([hold(p, 560, 1010) for p in B.bezier(P, 60)]))


def ladies(w):
    """Asleep, or pretending."""
    for j, (a, z, turn) in enumerate(((-150, 420, 0.4), (-126, 560, -0.3), (-104, 640, 0.25), (-76, 650, -0.2), (-52, 560, 0.3), (-28, 420, -0.4))):
        d = W.unit(at(math.cos(math.radians(a)) * 0.9, math.sin(math.radians(a)), z / 700))
        c = d * 1010
        up = -d
        g = W.unit(np.cross(up, Z) * math.cos(turn) + np.cross(up, np.cross(up, Z)) * math.sin(turn)) * (1 if j % 2 else -1)
        s_ = np.cross(g, up)
        w.part = "lady"
        ball(w, c, (s_, up, g), (62, 56, 146), 74, (32, 24, 36), lambda q, d: W.BLUE if d[1] > 0.7 else NOSE)
        w.part = "lady's head"
        ball(w, c + g * 178 + up * 14, (s_, up, g), (42, 40, 48), 26, (28, 22, 28), NOSE)
        for m in (-1, 1):
            w.part = "flipper"
            w.plate(c + s_ * m * 84 + g * 60 - up * 22, up, W.unit(s_ * m - g * 0.6), (34, 14, 62), THROAT)
            w.plate(c - g * 172 + s_ * m * 24, up, W.unit(-g + s_ * m * 0.45), (28, 14, 60), THROAT)


def build(w):
    head(w)
    nose(w)
    ladies(w)
    B.first(w, "eye", "nostril", "tooth", "nose", "fold", "whisker", "lip", "lady's head", "lady", "flipper", "throat", "head")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(620, 560, 840).tolist(), "target": at(100, 420, 100).tolist(), "fov": 112},
    "ladies": {"pos": at(-300, -520, 1000).tolist(), "target": at(60, -700, 300).tolist(), "fov": 108},
    "above": {"pos": at(-420, 1040, 260).tolist(), "target": at(0, 500, 150).tolist(), "fov": 112},
}
FLORA = [
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.0},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "CottonGrass", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "RockTripe", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Seal", "Mass"), ("Gull", "Time"), ("Skua", "Charge"), ("Penguin", "Space"))]
HIVES = []
