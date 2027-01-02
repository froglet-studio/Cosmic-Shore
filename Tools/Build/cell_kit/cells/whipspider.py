"""A whip spider with its arms round the core and its two long whips out, feeling the walls.

It has no poison and no sting, and does not spin. It has manners.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "whipspider"
SEED = 1125
NAME = "It Does Not Bite and It Does Not Sting"
DESCRIPTION = "It looks like the worst thing anybody has ever found behind a door, and it is not going to do anything to you at all. The two long thin legs in front are not for walking. They are for finding out, and when two of them meet they stroke each other with them for an hour. The core is what it has just been introduced to. Fly up between the arms, mind the thorns, and follow one of the whips to the end."
PARTS = {"nucleus": "Stingtail", "membrane": "Krakenattack", "cytoplasm": ("Cobweb", "even"), "sky": "Itwasthisbig"}
ORIGIN = {
    "maker": "a living whip spider on the roof of a warm cave",
    "today": "a creature that looks dreadful is dreadful",
    "needs": "a creature that finds everything out by touch, a long way off, and is gentle about it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SPIDER, STONE, ARM = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b




def legs_of(w, part, P, size, dom, n=60, gap=42, thick=0.8, taper=None, band=6):
    R = W.resample(np.array([hold(p, 500, 1112) for p in B.bezier(P, n)]), gap)
    w.part = part
    w.rod(R, size, size * thick, gap - 2, lambda i, *_: W.BLUE if i % band == band - 1 else dom, normal=Z, taper=taper or (lambda t: 1.25 - 0.7 * t))
    return R


C = at(0, -700, 170)


def trunk(w):
    F = W.unit(at(0, 0.62, 0.78)); U = np.cross(X, F); U = U if U @ Z > 0 else -U
    N = W.unit(at(0, -0.62, 0.78))                                         # the back of it is turned to you
    L = W.unit(np.cross(X, N)); L = L if L @ Y > 0 else -L
    w.part = "shield"
    ball(w, C, (X, L, N), (340, 200, 110), 170, (52, 24, 52), lambda q, d: W.BLUE if abs(d[0]) < 0.05 or q % 11 == 0 else SPIDER)
    for i in range(9):                                                     # and it goes on behind in hoops
        t = (i + 0.5) / 9
        c = C - L * (200 + 260 * t) - Z * 40 * t
        r = 170 * math.sin(math.pi * (0.25 + 0.68 * t))
        for q in range(9):
            f = (q - 4) / 4.4
            w.part = "belly"
            w.plate(hold(c + X * r * math.sin(f * 1.5) + N * 70 * math.cos(f * 1.5), 480, 1134), W.unit(N * math.cos(f * 1.5) + X * math.sin(f * 1.5)), X, (r * 0.32, 20, 25), W.BLUE if i % 3 == 2 else SPIDER)
    for m in (-1, 1):
        for x, y in ((46, 130), (225, 80), (268, 30)):
            w.part = "eye"
            ball(w, C + X * m * x + L * y + N * 112, (X, L, N), (36, 36, 36), 16, (24, 18, 24), ARM)


def arms(w):
    for m in (-1, 1):
        P = [C + X * m * 200 + Y * 110 + Z * 60, at(m * 640, -560, 220), at(m * 860, -150, 180), at(m * 760, 160, 160)]
        A1 = legs_of(w, "arm", P, 104, ARM, taper=lambda t: 0.9 + 0.35 * math.sin(math.pi * t))
        P2 = [at(m * 770, 200, 160), at(m * 720, 520, 160), at(m * 460, 760, 150), at(m * 170, 830, 140)]
        A2 = legs_of(w, "arm", P2, 92, ARM, taper=lambda t: 1.2 - 0.5 * t)
        w.part = "elbow"
        ball(w, at(m * 768, 180, 160), (X, Y, Z), (78, 78, 78), 48, (32, 22, 32), W.BLUE)
        for R, off in ((A1, 0), (A2, 1)):                                  # thorns, all on the inside
            for i in range(2, len(R) - 1, 2):
                g = W.unit(R[min(len(R) - 1, i + 1)] - R[i - 1])
                o = -W.unit(R[i] - Z * (R[i] @ Z)); o = W.unit(o - g * (o @ g))
                for z_ in (-0.55, 0.55):
                    d = W.unit(o + Z * z_)
                    K = 190 if i % 4 == 0 else 110
                    w.part = "thorn"
                    w.rod([hold(R[i] + d * (50 + K * s), 478, 1130) for s in np.linspace(0, 1, 4)], 30, 26, K / 3 - 2, ARM, normal=g, taper=lambda t: 1.4 - 1.0 * t)
        e = A2[-1]
        for s_ in (-1, 1):
            w.part = "thorn"
            w.rod([hold(e + W.unit(-X * m + Y * s_ * 0.5) * (30 + 36 * j) - Y * 6 * j * j, 480, 1130) for j in range(4)], 34, 28, 34, ARM, normal=Z, taper=lambda t: 1.3 - 0.9 * t)


def whips(w):
    """The first pair of legs, which have given up walking."""
    for m, P in ((1, [C + X * 250 + Y * 60, at(900, -760, 260), at(1160, 0, 240), at(1000, 760, 60), at(420, 1080, -120), at(-160, 1060, -260)]),
                 (-1, [C - X * 250 + Y * 60, at(-860, -800, 320), at(-1120, -300, 420), at(-1060, 420, 380), at(-980, 860, 140), at(-900, 700, -420)])):
        R = W.resample(np.array([hold(p, 900, 1125) for p in B.bezier(P, 120)]), 40)
        w.part = "whip"
        w.rod(R, 34, 32, 39, lambda i, *_: W.BLUE if i % 3 == 2 else SPIDER, normal=Z, taper=lambda t: 1.6 - 1.0 * t)


def walkers(w):
    for m in (-1, 1):
        for j, (kx, ky, kz, fx, fy, fz) in enumerate(((700, -420, 60, 1050, -330, -40), (640, -560, -60, 940, -560, -160), (480, -700, -200, 700, -820, -220))):
            r = C + X * m * (250 - 30 * j) - Y * 50 * j
            legs_of(w, "leg", [r, at(m * kx, ky + 190, kz), at(m * (kx + 160), ky + 200, kz), at(m * fx, fy, fz)], 60, SPIDER)


def roof(w):
    """The rock it is standing on, which has been there longer than spiders have."""
    for i in range(40):
        a = math.radians(196 + 148 * (i + 0.5) / 40)
        for q in range(8):
            z = -900 + 82 * q + 30 * math.sin(i * 0.8)
            if (i * 7 + q * 4) % 13 == 0:
                continue
            r = math.sqrt(1120 ** 2 - z * z) - 26 * abs(math.sin(i * 0.9 + q * 1.4))
            o = at(math.cos(a), math.sin(a)); g = at(-math.sin(a), math.cos(a))
            if z > 0 and abs(math.cos(a)) < 0.35:
                continue
            w.part = "rock"
            w.plate(o * r + Z * z, W.unit(o * r + Z * z), g, (72, 22, 66), W.BLUE if (i + 2 * q) % 9 == 0 else STONE)


def build(w):
    trunk(w)
    arms(w)
    whips(w)
    walkers(w)
    roof(w)
    B.first(w, "eye", "elbow", "shield", "arm", "thorn", "whip", "belly", "leg", "rock")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(60, -420, 1060).tolist(), "target": at(0, -640, 100).tolist(), "fov": 100},
    "arm": {"pos": at(900, 560, 620).tolist(), "target": at(300, 100, 100).tolist(), "fov": 112},
    "whip": {"pos": at(-900, 760, -420).tolist(), "target": at(0, 200, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "RootCurtain", "element": "Mass", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
    {"species": "CaveFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Liverwort", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GlowThreads", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("WhipSpider", "Mass"), ("Scutiger", "Charge"), ("Flittermouse", "Time"), ("Cockroach", "Space"))]
HIVES = []
