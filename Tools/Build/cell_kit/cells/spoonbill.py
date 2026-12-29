"""A spoonbill wading, that has shut its bill on the core.

It was sweeping from side to side with its eyes on something else, as it always does.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "spoonbill"
SEED = 1137
NAME = "Born With One in Its Mouth"
DESCRIPTION = "It walks up and down the shallows with its bill a little open, wagging its head, and it does not look. It does not need to. The spoon is full of nerves, and when something touches the inside it shuts. This time it has shut on the core. It has stopped with one foot in the air to think about that. Fly along the bill between the two halves of the spoon, down the neck, and out between its legs over the water."
PARTS = {"nucleus": "Isthistheone", "membrane": "Longspoon", "cytoplasm": ("Reedbed", "layers"), "sky": "Harbour"}
ORIGIN = {
    "maker": "a living spoonbill in a salt marsh",
    "today": "a creature sees its food and goes to it",
    "needs": "a creature that feels for its food with something shut and open, and never looks",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BIRD, WATER, BILL = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b




def bird(w):
    b = B.Body(B.path([hold(p, 640, 960) for p in B.bezier([at(-760, 560, -120), at(-480, 800, -90), at(-60, 930, -40), at(300, 890, 10)], 60)]), [(0, 40), (0.25, 120), (0.6, 190), (0.85, 150), (1, 84)], [(0, 36), (0.25, 110), (0.6, 170), (0.85, 140), (1, 80)], back=Y)
    skin(w, b, 25, 44, 17, lambda s, f, i, q: ("body", W.BLUE if i % 4 == 3 else BIRD))
    Q = [b.path(0.97), at(560, 960, 30), at(900, 800, 60), at(1000, 480, 90), at(985, 170, 110)]
    n_ = B.Body(B.path([hold(p, 600, 1060) for p in B.bezier(Q, 60)]), [(0, 86), (0.3, 62), (0.8, 54), (1, 62)], [(0, 80), (0.3, 60), (0.8, 54), (1, 62)], back=Z)
    skin(w, n_, 17, 40, 17, lambda s, f, i, q: ("neck", W.BLUE if i % 4 == 3 else BIRD))
    h = at(935, 60, 110)
    F = W.unit(at(-1, -0.06, -0.1)); V = W.unit(Y - F * (Y @ F)); S_ = np.cross(V, F)
    w.part = "head"
    ball(w, h, (S_, V, F), (88, 100, 112), 90, (36, 20, 36), lambda q, d: BIRD)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h + S_ * m * 78 + V * 30 + F * 10, (S_, V, F), (36, 40, 40), 18, (24, 20, 24), BILL)
    for k in range(9):                                                     # the crest it puts up for company
        d = W.unit(-F * (0.9 + 0.05 * k) + V * (0.95 - 0.22 * k) + S_ * 0.5 * (-1) ** k)
        w.part = "crest"
        w.rod([hold(h + d * (100 + 44 * j) - Y * 5 * j * j, 480, 1136) for j in range(5)], 26, 13, 41, W.BLUE if k % 3 == 1 else BIRD, normal=S_, taper=lambda t: 1.3 - 0.8 * t)
    return b, h


def bill(w, h):
    """Two halves, each as long as its neck, and each a spoon."""
    for u in (1, -1):
        for i in range(26):                                                # t runs round from the head to past the top
            t = i / 25
            a = math.radians(5 + 122 * t)                                  # angle from +X, upward
            r = 850 - 425 * min(1.0, t * 2.6) ** 0.62
            r = max(r, 458) + 8 * u
            c = at(math.cos(a), u * math.sin(a), 0)
            g = at(-math.sin(a), u * math.cos(a), 0)
            half = 60 + 230 * max(0.0, math.sin(math.pi * min(1.0, max(0.0, (t - 0.36) / 0.66)))) ** 0.7
            if t < 0.36:
                half = 74 - 30 * math.sin(math.pi * t / 0.36)
            n = max(2, int(round(2 * half / 48)))
            for q in range(n):
                v = ((q + 0.5) / n * 2 - 1) * half
                p = c * math.sqrt(max(1.0, r * r - 0.55 * v * v)) + Z * (v + 90 * (1 - min(1.0, t * 3)))
                edge = q in (0, n - 1)
                w.part = "bill"
                w.plate(hold(p, 432, 1130), W.unit(p), g, (2 * half / n * 0.9, 34 if edge else 20, 40), W.BLUE if (i % 5 == 4 and not edge) else BILL)


def legs(w, b):
    for m, foot, knee in ((-1, at(-520, -830, -210), at(-840, -120, -260)), (1, at(-900, -330, 330), at(-830, 160, 230))):
        r = b.at(0.32, math.pi - m * 0.6, 4)
        R = W.resample(np.array([hold(p, 520, 1080) for p in (r, r * 0.6 + knee * 0.4 + X * -40, knee, knee * 0.5 + foot * 0.5, foot)]), 41)
        w.part = "leg"
        w.rod(R, 42, 38, 40, lambda i, *_: W.BLUE if i % 5 == 4 else BILL, normal=Z)
        w.part = "knee"
        w.plate(hold(knee + X * -20, 500, 1130), Z, Y, (74, 62, 74), BILL)
        e = R[-1]
        for j in range(4):
            a = (j - 1) * 0.75 + (math.pi if j == 3 else 0)
            d = W.unit(at(math.cos(a), -0.12 if m < 0 else -0.8, math.sin(a)))
            w.part = "toe"
            w.rod([hold(e + d * (30 + 42 * q) - Y * 16, 480, 1134) for q in range(4 if j < 3 else 2)], 30, 24, 40, BILL, normal=Y, taper=lambda t: 1.2 - 0.6 * t)


def wings(w, b):
    """Folded, but only just. The near one shows its ribs."""
    for m in (-1, 1):
        for row, (n, L, s0, dy) in enumerate(((11, 330, 0.80, 0), (9, 210, 0.84, 34), (7, 130, 0.88, 60))):
            for k in range(n):
                s = s0 - 0.050 * k
                c = b.at(s, m * (1.35 - 0.02 * k), 30 + 20 * row)
                g = W.unit(b.path(s) - b.path(s + 0.03)); o = b.out(s, m * 1.35)
                d = W.unit(g * 1.0 - Y * (0.62 - 0.035 * k) + o * 0.25)
                for q in range(max(2, L // 66)):
                    w.part = "wing"
                    w.plate(hold(c + d * (30 + 62 * q) + Y * dy * 0.4, 480, 1134), W.unit(o - d * (o @ d)), d, (42, 14, 56), W.BLUE if q == max(2, L // 66) - 1 else BIRD)
    e = b.path(0.02)
    for k in range(5):
        d = W.unit(W.unit(b.path(0.0) - b.path(0.05)) + Z * (k - 2) * 0.34)
        w.part = "tail"
        w.rod([hold(e + d * (20 + 48 * q), 500, 1134) for q in range(4)], 52, 14, 44, W.BLUE if k % 2 else BIRD, normal=Y)


def water(w):
    """Flat calm, with rings going out from the one foot that is in it."""
    f = at(-520, -870, -210)
    for i in range(-18, 19):
        for q in range(-9, 10):
            x = i * 62 + 31 * (q % 2); z = q * 104
            y = -880 + 0.00006 * (x * x + z * z)
            r = math.sqrt(x * x + y * y + z * z)
            if r > 1120:
                continue
            d = math.hypot(x - f[0], z - f[2])
            ph = math.sin(d / 46)
            if d < 60 or (d > 520 and (i * 3 + q * 5) % 4):
                continue
            w.part = "water"
            w.plate(at(x, y + 14 * ph, z), W.unit(Y + 0.16 * math.cos(d / 46) * W.unit(at(f[0] - x, 0.001, f[2] - z))), X, (84, 24, 56), W.BLUE if ph > 0.75 else WATER)
    for k in range(13):                                                    # and rushes behind
        a = math.radians(-158 + 136 * k / 12)
        c = at(1000 * math.cos(a), 0, 1000 * math.sin(a)) * 0.66
        H = 420 + 190 * math.sin(k * 2.3)
        R = [at(c[0] * (1 + 0.2 * t), -850 + H * t, c[2] * (1 + 0.1 * t)) + X * 60 * t * t * math.sin(k) for t in np.linspace(0, 1, int(H / 46))]
        if min(np.linalg.norm(p) for p in R) < 470 or max(np.linalg.norm(p) for p in R) > 1110:
            continue
        w.part = "rush"
        w.rod(R, 30, 20, 44, lambda i, *_: W.BLUE if i % 4 == 3 else WATER, normal=Z, taper=lambda t: 1.3 - 0.8 * t)


def build(w):
    b, h = bird(w)
    bill(w, h)
    legs(w, b)
    wings(w, b)
    water(w)
    B.first(w, "eye", "bill", "head", "knee", "leg", "toe", "crest", "neck", "wing", "tail", "body", "rush", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(980, 560, 800).tolist(), "target": at(760, 130, 60).tolist(), "fov": 104},
    "spoon": {"pos": at(420, 960, 620).tolist(), "target": at(60, 300, 0).tolist(), "fov": 108},
    "under": {"pos": at(-300, -620, 980).tolist(), "target": at(-80, 0, 0).tolist(), "fov": 116},
}
FLORA = [
    {"species": "Cattail", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Marram", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Mangrove", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Salvinia", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spoonbill", "Mass"), ("Minnow", "Charge"), ("Mayfly", "Time"), ("Tadpole", "Space"))]
HIVES = []
