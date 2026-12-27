"""A jacana on the lily pads, standing over the core, with his chicks under his wings and only their legs out.

He does all of it: the nest, the eggs, the chicks. When there is trouble he picks them all up at once and walks away.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "jacana"
SEED = 853
NAME = "That Makes Ten Legs"
DESCRIPTION = "A jacana walks on lily pads, with toes so long that nothing sinks. Something has frightened him, and he has picked up all of his children and put them under his wings, and stood over the core as well to be safe. Only their legs are showing. Fly under him, between his legs, round the core and out past the little feet."
PARTS = {"nucleus": "Waterlilies", "membrane": "Lilypads", "cytoplasm": ("Reedbed", "even"), "sky": "Twentytofive"}
ORIGIN = {
    "maker": "a living jacana, who is their father, and a pond",
    "today": "young creatures are left where they are born",
    "needs": "a keeper: a parent that gathers up its young when it is frightened, carries them off, and puts them down again somewhere quieter",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PAD, BIRD, BILL = W.TEAMS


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
    b = tube(w, (at(-620, 430, 0), at(-420, 700, 0), at(100, 760, 0), at(560, 600, 0), at(830, 420, 0)), [(0, 96), (0.2, 180), (0.5, 236), (0.8, 140), (1, 40)], [(0, 92), (0.2, 140), (0.5, 160), (0.8, 96), (1, 26)], 34, 48,
             lambda s, f, i, q: ("belly", W.BLUE) if abs(f) > 2.0 else ("neck", BILL) if s < 0.16 else ("back", W.BLUE if (i + 2 * q) % 9 == 0 else BIRD), lo=600, hi=1090, thick=20)
    g = W.unit(-X * 0.72 - Y * 0.42 + Z * 0.55)
    up = W.unit(Y - g * (Y @ g))
    s_ = np.cross(up, g)
    n_ = tube(w, (at(-600, 470, 0), at(-800, 560, 60), at(-880, 380, 150)), [(0, 96), (1, 74)], [(0, 96), (1, 74)], 8, 40, lambda s, f, i, q: ("neck", W.BLUE if i % 4 == 3 else BILL), lo=600)
    c = hold(at(-890, 300, 190), 600, 1000)
    w.part = "head"
    ball(w, c, (s_, up, g), (104, 108, 122), 120, (34, 17, 34), lambda q, d: W.BLUE if q % 8 == 0 else BIRD, lambda d: d[2] < 0.92)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, c + s_ * m * 84 + up * 26 + g * 48, (s_, up, g), (32, 34, 34), 20, (23, 12, 23), PAD)
    w.part = "shield"                                                      # the bright plate on its forehead
    for i in range(4):
        a = 0.55 + 0.30 * i
        d = up * math.sin(a) + g * math.cos(a)
        w.plate(c + d * 138, d, W.unit(up * math.cos(a) - g * math.sin(a)), (62 - 8 * abs(i - 1), 16, 38), BILL)
    w.part = "bill"
    for t in (-1, 1):
        w.rod([hold(c + g * r + up * (t * 13 - 20 - 0.0010 * (r - 120) ** 2), 480, 1130) for r in (128, 160, 192, 224)], 42, 24, 31, BILL, normal=up, taper=lambda u: 1.15 - 0.75 * u)
    # wings, let down like a tent
    for m in (-1, 1):
        for row, (y0, L, k) in enumerate(((640, 190, 9), (540, 300, 10))):
            for i in range(k):
                u = i / (k - 1)
                r = at(-420 + 900 * u, y0 - 60 * abs(u - 0.4), m * (270 + 40 * row))
                d = W.unit(-Y * 0.80 + Z * m * 0.42 + X * (0.75 * u - 0.10))
                o = W.unit(Z * m * 0.85 + Y * 0.40)
                R = [hold(r + d * t + o * 26 * math.sin(math.pi * t / L), 540, 1110) for t in np.linspace(0, L * (0.85 + 0.35 * math.sin(math.pi * u)), 7)]
                w.part = "covert" if row == 0 else "wing"
                w.rod(W.resample(np.array(R), 50), 74, 15, 50, BIRD if row == 0 else BILL if i % 3 == 1 else W.BLUE if i % 3 == 2 else BIRD, normal=o, taper=lambda t: 1.05 - 0.4 * t)
        # and what is hanging out from under them: four each side
        for j in range(4 if m > 0 else 4):
            x = -330 + 200 * j
            r = at(x, 330 - 20 * (j % 2), m * (470 + 16 * (j % 2)))
            f = r + at(20 * math.sin(j * 2.0), -230, m * 40)
            w.part = "small leg"
            w.rod(W.resample(np.array([hold(p, 500, 1110) for p in B.bezier([r, (r + f) / 2 + X * 50, f], 10)]), 34), 36, 32, 33, PAD, normal=Z)
            for t in (-0.9, -0.2, 0.5, 2.8):
                d = W.unit(X * math.sin(t) - Y * 0.75 * math.cos(t) + Z * m * 0.4)
                w.part = "small toe"
                w.rod([hold(f + d * e, 482, 1120) for e in (22, 52, 82, 112)], 24, 20, 29, PAD, normal=Z)
        hip, knee, foot = at(200, 560, m * 330), at(690, 40, m * 500), at(230 - 60 * m, -640, m * 420)
        tube(w, (hip, at(480, 330, m * 560), knee), [(0, 66), (1, 32)], [(0, 66), (1, 32)], 14, 34, lambda s, h, i, q: ("leg", BIRD if s < 0.35 else PAD), lo=540, thick=16)
        tube(w, (knee, at(560, -400, m * 560), foot), [(0, 36), (1, 28)], [(0, 36), (1, 28)], 16, 32, lambda s, h, i, q: ("leg", W.BLUE if i % 5 == 4 else PAD), lo=540, thick=16)
        for k, (t, L) in enumerate(((-0.55, 380), (0.0, 420), (0.55, 380), (3.14, 330))):  # toes, as long as he is
            d = W.unit(-X * math.cos(t) + Z * math.sin(t))
            R = [hold(foot - Y * (18 + 0.00006 * e * e) + d * e, 520, 1105) for e in np.linspace(30, L, 11)]
            w.part = "toe"
            w.rod(W.resample(np.array(R), 38), 27, 24, 37, PAD, normal=Y, taper=lambda u: 1.15 - 0.4 * u)
            w.part = "claw"
            w.rod([hold(R[-1] + d * e - Y * 6, 480, 1125) for e in (30, 66, 102)], 14, 13, 35, BILL, normal=Y, taper=lambda u: 1.2 - 0.6 * u)


def pond(w):
    """Pads, with the rim turned up, and a flower."""
    for k, (x, z, r) in enumerate(((-250, 330, 300), (330, -260, 320), (-560, -290, 210), (640, 330, 220), (60, -760, 190), (100, 800, 170))):
        q = math.hypot(x, z)
        y = -math.sqrt(max(0, 1000 ** 2 - q * q)) * 0.80 + (90 if q > 600 else 0)
        c = at(x, y, z)
        for ring in range(1, int(r / 52) + 1):
            rr = 52 * ring
            n = max(6, int(math.tau * rr / 60))
            edge = ring == int(r / 52)
            for j in range(n):
                f = math.tau * (j + 0.5 * (ring % 2)) / n
                if abs((f - k * 1.3 + math.pi) % math.tau - math.pi) < 0.16:
                    continue                                               # the notch
                d = X * math.cos(f) + Z * math.sin(f)
                p = c + d * rr + Y * (24 if edge else 0)
                if not 500 < np.linalg.norm(p) < 1125:
                    continue
                w.part = "rim" if edge else "pad"
                w.plate(p, W.unit(Y - d * (0.9 if edge else 0)), d, (math.tau * rr / n * 0.86, 17, 45), BILL if edge else W.BLUE if j % 4 == 0 else PAD)
    c = at(-690, -520, 470)
    c = hold(c, 600, 960)
    for ring, (n, e, L) in enumerate(((9, 1.05, 170), (8, 0.66, 170), (5, 0.30, 150))):
        for j in range(n):
            f = math.tau * (j + 0.5 * ring) / n
            d = W.unit(Y * math.cos(e) + (X * math.cos(f) + Z * math.sin(f)) * math.sin(e))
            o = W.unit(Y - d * (Y @ d))
            w.part = "petal"
            w.rod([c + d * t + o * 0.0014 * t * t for t in np.arange(34, L, 40)], 56, 14, 40, BILL if ring < 2 else W.BLUE, normal=o, taper=lambda u: 1.1 - 0.6 * abs(u - 0.4))


def build(w):
    bird(w)
    pond(w)
    B.first(w, "eye", "bill", "shield", "head", "small toe", "small leg", "claw", "toe", "leg", "neck", "covert", "wing", "back", "belly", "petal", "rim", "pad")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-260, 60, 1140).tolist(), "target": at(-20, 0, 0).tolist(), "fov": 114},
    "head": {"pos": at(-980, 330, 660).tolist(), "target": at(-740, 380, 80).tolist(), "fov": 92},
    "legs": {"pos": at(-200, 60, 1130).tolist(), "target": at(40, 160, 420).tolist(), "fov": 92},
    "feet": {"pos": at(-700, -330, 830).tolist(), "target": at(0, -560, 100).tolist(), "fov": 102},
}
FLORA = [
    {"species": "Lotus", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tadpole", "Mass"), ("Dragonfly", "Time"), ("Heron", "Space"), ("WaterStrider", "Charge"))]
HIVES = []
