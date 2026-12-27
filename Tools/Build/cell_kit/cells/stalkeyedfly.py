"""A stalk-eyed fly, whose head is the core and whose eyes are a long way off to either side of it.

They settle it by standing nose to nose and measuring.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "stalkeyedfly"
SEED = 1099
NAME = "Mine Are Further Apart"
DESCRIPTION = "His eyes are not on his head. They are out on the ends of two long stalks, further apart than he is long, and that is what he is proud of. When two of them want the same blade of grass they do not fight. They stand face to face and see whose eyes are wider. The core is his head. Fly out along a stalk to the eye, and see what he sees from there."
PARTS = {"nucleus": "Wrestlers", "membrane": "Skyislands", "cytoplasm": ("Procession", "layers"), "sky": "Masthead"}
ORIGIN = {
    "maker": "a living stalk-eyed fly, and one that has come to measure",
    "today": "creatures that want the same thing fight for it",
    "needs": "creatures that settle it by looking, so that the loser goes home whole",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FLY, EYES, GRASS = W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def tube(w, P, r0, r1, part, dom, k=4, size=34, thick=17, lo=470, hi=1125):
    R = W.resample(np.array([hold(p, lo, hi) for p in B.bezier(P, 60)]), 42)
    b = B.Body(B.path(R), [(0, r0), (1, r1)], None)
    skin(w, b, max(5, len(R)), size, thick, lambda s, f, i, q: (part, W.BLUE if i % k == 0 else dom))
    return R


def head(w):
    """What there is of it round the core: a cap, a brow and a mouth."""
    for i, d in enumerate(W.fibonacci(420)):
        if d @ Z > 0.42 or d @ Y < -0.72 or d @ Z < -0.90:
            continue
        w.part = "cap"
        w.plate(d * 484, d, W.unit(np.cross(d, X + Z * 0.1)), (62, 9, 62), W.BLUE if i % 12 == 0 else FLY)
    for r, z in ((470, 210),):
        w.part = "brow"
        L = [W.unit(at(math.cos(a), math.sin(a), 0.46)) * 520 for a in np.linspace(-0.6, math.pi + 0.6, 50)]
        w.rod(W.resample(np.array(L), 46), 46, 34, 44, W.BLUE)
    for m in (-1, 1):
        P = [at(m * 90, -470, 190), at(m * 130, -600, 330), at(m * 60, -690, 360)]
        w.part = "mouth"
        w.rod(W.resample(np.array(B.bezier(P, 20)), 34), 58, 40, 32, EYES, normal=Z)
        for k in range(2):                                                 # feelers, out on the stalks as well
            r = at(m * (640 + 40 * k), 210, 90)
            w.part = "feeler"
            w.rod([hold(r + at(m * 26 * q, 52 * q, 40 * q), 480, 1130) for q in range(4)], 20, 18, 60, EYES, normal=Z)


def stalks(w):
    for m in (-1, 1):
        P = [at(m * 460, 120, 60), at(m * 640, 170, 60), at(m * 820, 250, 70), at(m * 930, 290, 80)]
        tube(w, P, 58, 46, "stalk", FLY, 3)
        c = at(m * 960, 300, 90)
        w.part = "eye"
        ball(w, c, (X, Y, Z), (146, 156, 146), 190, (33, 34, 33), lambda q, d: W.BLUE if (d @ W.unit(at(m * 0.1, 0.1, 1))) > 0.80 else EYES)


def body(w):
    P = [at(0, 60, -500), at(0, 190, -680), at(0, 60, -860), at(0, -240, -960)]
    R = W.resample(np.array([hold(p, 520, 1000) for p in B.bezier(P, 60)]), 44)
    b = B.Body(B.path(R), [(0, 90), (0.3, 190), (0.5, 170), (0.6, 80), (0.85, 118), (1, 40)], None, back=Y)
    skin(w, b, len(R), 46, 18, lambda s, f, i, q: ("body", W.BLUE if i % 3 == 0 else FLY))
    for m in (-1, 1):                                                      # wings, half open so that they are seen
        root = at(m * 170, 400, -560)
        d = W.unit(at(m * 0.80, 0.60, 0.16))
        g = W.unit(at(m * -0.50, 0.80, 0.30) - d * (at(m * -0.50, 0.80, 0.30) @ d))
        n = np.cross(d, g)
        for q in range(14):
            t = (q + 0.5) / 14
            wd = 380 * math.sin(math.pi * min(1, 0.16 + 0.80 * t)) ** 0.7
            k = max(2, round(wd / 50))
            for j in range(k):
                u = (j + 0.5) / k - 0.35
                vein = j % 2 == 0
                w.part = "wing"
                w.plate(hold(root + d * 640 * t + g * wd * u, 480, 1138), n, d, (wd / k * 0.88, 10, 42), W.BLUE if vein or q == 13 else FLY)
        for k, (hip, knee, foot) in enumerate(((at(m * 130, -40, -480), at(m * 520, 60, -420), at(m * 360, -560, 250)), (at(m * 170, -30, -560), at(m * 760, 80, -480), at(m * 640, -690, -80)), (at(m * 140, 0, -660), at(m * 620, 240, -780), at(m * 560, -640, -520)))):
            R = tube(w, [hip, knee, (knee + foot) / 2 + at(m * 80, 60, 0), foot], 40, 18, "leg", FLY, 5, 30, 9)
            for q in range(3, len(R) - 2, 2):
                o = W.unit(R[q])
                w.part = "bristle"
                w.plate(hold(R[q] + o * 52, 480, 1138), W.unit(np.cross(o, X)), o, (10, 10, 50), GRASS)


def grass(w):
    def blade(P, wide):
        R = W.resample(np.array([hold(p, 560, 1130) for p in B.bezier(P, 60)]), 46)
        for i in range(1, len(R) - 1):
            z = W.unit(R[i + 1] - R[i - 1])
            t = i / len(R)
            n = W.unit(Y - z * (Y @ z))
            s = np.cross(z, n)
            ww = wide * math.sin(math.pi * (0.08 + 0.90 * t)) ** 0.6
            for j in (-1.5, -0.5, 0.5, 1.5):
                w.part = "blade"
                w.plate(hold(R[i] + s * j * ww / 4 + n * 9 * abs(j), 500, 1138), W.unit(n - s * j * 0.18), z, (ww / 4 * 0.92, 14, 44), W.BLUE if i % 6 == 0 and abs(j) < 1 else GRASS)
    blade([at(-960, -480, 260), at(-420, -900, 180), at(420, -900, -60), at(930, -560, -300)], 300)
    blade([at(-420, -1010, -300), at(-800, -560, -560), at(-760, 200, -720), at(-330, 760, -760)], 150)
    blade([at(300, -1020, 330), at(720, -820, 420), at(1010, -330, 330), at(960, 60, 420)], 120)


def other(w):
    """His are not bad."""
    c = at(-330, 640, 640)
    F = W.unit(at(0.25, -0.30, -0.9)); U = W.unit(Y - F * (Y @ F)); S_ = np.cross(U, F)
    w.part = "other"
    ball(w, c, (S_, U, F), (60, 56, 60), 36, (32, 18, 32), lambda q, d: W.BLUE if q % 7 == 0 else FLY)
    ball(w, c - F * 110, (S_, U, F), (62, 58, 84), 46, (32, 18, 34), FLY)
    for m in (-1, 1):
        w.rod([c + S_ * m * q + U * 0.16 * q for q in (76, 114, 152, 190)], 28, 28, 36, FLY, normal=U)
        w.part = "other's eye"
        ball(w, c + S_ * m * 236 + U * 38, (S_, U, F), (48, 50, 48), 34, (26, 18, 26), EYES)
        w.part = "other's wing"
        for q in range(5):
            for j in (-1, 1):
                d = W.unit(S_ * m * 0.7 - F + U * 0.25)
                w.plate(hold(c - F * 90 + U * 50 + d * (40 + 40 * q) + np.cross(d, U) * j * 18, 480, 1138), U, d, (32, 10, 37), GRASS)
        for k in range(3):
            r = c - F * (50 + 50 * k) + S_ * m * 50 - U * 30
            w.part = "other's leg"
            w.rod([r, r + S_ * m * 60 + U * 10, r + S_ * m * 90 - U * 60], 18, 16, 50, FLY, normal=F)
        w.part = "other"


def build(w):
    stalks(w)
    head(w)
    other(w)
    body(w)
    grass(w)
    B.first(w, "eye", "feeler", "mouth", "stalk", "brow", "cap", "other's eye", "other", "other's leg", "other's wing", "leg", "bristle", "body", "wing", "blade")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "eye": {"pos": at(-900, 420, 720).tolist(), "target": at(-420, 160, -60).tolist(), "fov": 108},
    "side": {"pos": at(1030, -60, -330).tolist(), "target": at(0, 0, -260).tolist(), "fov": 112},
    "over": {"pos": at(420, 900, 620).tolist(), "target": at(0, 0, -160).tolist(), "fov": 112},
}
FLORA = [
    {"species": "MorningGlory", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "OakSprig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Midge", "Time"), ("StalkEyedFly", "Mass"), ("Mantid", "Charge"), ("Dragonfly", "Space"))]
HIVES = []
