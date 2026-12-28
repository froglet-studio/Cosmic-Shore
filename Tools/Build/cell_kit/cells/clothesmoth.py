"""A jumper with a hole in it round the core, and the caterpillar that did it, wearing some.

It had been put away for the summer, in a drawer, with the good intentions.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "clothesmoth"
SEED = 1317
NAME = "It Only Eats the Good Ones"
DESCRIPTION = "There are nine jumpers in that drawer, and it has gone past eight of them to get to this one. It can tell. It doesn't want the ones that are half plastic. It wants the one from your aunt, that you were saving. The moth doesn't eat at all, she has no mouth to speak of, it's the children. They make themselves a sleeping bag out of the bit that they have just eaten, so they are always exactly the same colour as whatever they're wearing it out of. You can put a square of newspaper in there. It makes you feel better."
SUBJECT = "The larva of a case-bearing clothes moth eating a hole in a knitted woollen jumper, Tinea pellionella."
PARTS = {"nucleus": "Anddonotbreathein", "membrane": "Thelastcleanone", "cytoplasm": ("Nibbling", "even"), "sky": "Madamorderedthefish"}
ORIGIN = {
    "maker": "living clothes moths and something nice",
    "today": "a creature that dresses in whatever it eats",
    "needs": "a cloth that a creature can make a hole in, and the hole stays",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MOTH, BAND, WOOL = W.TEAMS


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


def cloth(x, y):
    """Where the front of the jumper is, which is creased from the drawer."""
    return 26 * math.sin(0.0052 * x + 0.8) + 22 * math.sin(0.0071 * y) - 0.00020 * (x * x + y * y) + 40


def ragged(a):
    """The edge of the hole."""
    return 462 + 26 * math.sin(5 * a + 0.6) + 18 * math.sin(9 * a) + 12 * math.sin(17 * a)


def part_of(x, y):
    """Which bit of a jumper this is, if any: the front, a sleeve, or the ribbed ends of it."""
    if math.hypot(x, y) < ragged(math.atan2(y, x)):
        return None
    ax = abs(x); neck = 690 - 150 * math.sqrt(max(0.0, 1 - (ax / 250) ** 2)) if ax < 250 else 690 - 0.24 * (ax - 250)
    if ax < 640 and -860 < y < neck:
        return "rib" if y < -745 or (ax < 300 and y > neck - 90 - 0.2 * ax) else "front"
    u, v = (ax - 560) * 0.80 - (y - 440) * 0.60, (ax - 560) * 0.60 + (y - 440) * 0.80     # along a sleeve, and across it
    if 0 < u < 650 and abs(v) < 158 - 0.06 * u:
        return "rib" if u > 520 else "front"
    return None


def band(y):
    """A pattern in rows, the sort that takes all winter."""
    r = int((y + 1200) // 52); return r


def jumper(w):
    dx, dy = 62, 50
    for j in range(-19, 16):
        for i in range(-18, 19):
            x, y = dx * i, dy * j; kind = part_of(x, y); z = cloth(x, y) + 70
            if kind is None or math.hypot(math.hypot(x, y), z) > 1110:
                continue
            rr = band(y) % 14; motif = (rr in (2, 3, 4, 5, 6) and (abs((i % 6) - 3) == abs(rr - 4) or (i % 6 == 3 and rr == 4))) or rr in (0, 8) or (rr in (10, 12) and (i + rr // 2) % 2 == 0)
            for m in (-1, 1):
                if kind == "rib":                                          # plain and purl, plain and purl
                    w.part = "rib"
                    w.plate(at(x + m * 15, y, z + (14 if m > 0 else 0)), Z, Y, (28, 22, 47), W.BLUE if m < 0 else WOOL)
                    continue
                w.part = "stitch"                                          # every stitch is a V
                w.plate(at(x + m * 15, y, z + (10 if m > 0 else 0)), Z, W.unit(at(m * 0.45, 1, 0)), (25, 18, 46), MOTH if rr in (0, 8) else BAND if motif else WOOL)
    for q in range(34):                                                    # loose ends all round the hole, and one that somebody has pulled
        a = q / 34 * math.tau + 0.05; r = ragged(a); L = 2 + (q * 7) % 4; o = at(math.cos(a), math.sin(a), 0); Q = [o * (r - 6 * h) + Z * (120 + 27 * h) + at(-math.sin(a), math.cos(a), 0) * 14 * math.sin(h * 1.4 + q) for h in range(L)]; w.part = "end"
        w.rod([hold(p, 446, 1130) for p in Q], 17, 17, 27, lambda h, *_, L=L: W.BLUE if h == L - 1 else WOOL)
    Q = [at(330 + 90 * math.sin(i * 0.33) + 3 * i, -420 - 12.5 * i, 330 + 80 * math.cos(i * 0.33) + 60) for i in range(44)]; Q = [p for p in Q if np.linalg.norm(p) < 1120]; w.part = "thread"
    w.rod(Q, 17, 17, 27, lambda i, *_: W.BLUE if i % 6 == 5 else WOOL)


def grub(w, K, k, q):
    """In a sleeping bag made of what it has had."""
    P = curve([at(*p) for p in K], 500, 1120, 29); n = len(P); b = B.Body(B.path(P), [(0, 56 * k), (0.4, 96 * k), (0.8, 88 * k), (1, 62 * k)], [(0, 54 * k), (0.4, 88 * k), (0.8, 82 * k), (1, 60 * k)], back=Z)
    skin(w, b, n, 32, 16, lambda s, f, i, q_: ("bag", W.BLUE if i in (0, n - 1) else BAND if (i // 2 + (q_ % 4 == i % 4)) % 4 == 0 else WOOL))
    g = W.unit(P[-1] - P[-3]); u = W.unit(Z - g * (Z @ g)); s = np.cross(u, g)
    for i in range(5):                                                     # and the front end of it, out for a mouthful
        c = P[-1] + g * (34 + 34 * i) * k + u * 7 * i * i * 0.5; r = [48, 50, 48, 46, 30][i] * k; m = 10; w.part = "grub" if i < 3 else "face"
        for j in range(m):
            t = j / m * math.tau; e = s * math.cos(t) + u * math.sin(t)
            w.plate(hold(c + e * r, 474, 1145), W.unit(e + g * (0.9 if i == 4 else 0)), g, (r * 0.58, 21, 31 * k), MOTH if i < 3 else W.BLUE)
        for m_ in (-1, 1):
            if i < 3:
                w.part = "foot"
                w.plate(hold(c - u * (r + 20) + s * m_ * r * 0.6, 474, 1145), s * m_, u, (17, 17, 30), W.BLUE)
    c = P[-1] + g * 172 * k + u * 40
    for m_ in (-1, 1):
        w.part = "eye"
        w.plate(hold(c + s * m_ * 44 * k + u * 22 - g * 8, 474, 1150), W.unit(s * m_ + u * 0.6), g, (22, 22, 22), MOTH)
        w.part = "jaw"
        w.rod([hold(c + g * (28 + 21 * h) + s * m_ * (24 - 9 * h) - u * 14, 474, 1150) for h in range(2)], 20, 20, 22, MOTH)


def moth(w, o, f, u, k):
    f = W.unit(f); u = W.unit(u - f * (u @ f)); s = np.cross(u, f); P = lambda x, y, z: o + (s * x + u * y + f * z) * k; w.part = "moth"
    ball(w, P(0, 0, -60), (s, u, f), (44 * k, 42 * k, 118 * k), int(66 * k * k), (27, 20, 27), lambda i, d: W.BLUE if i % 4 == 0 else MOTH)
    w.part = "tuft"
    ball(w, P(0, 8, 92), (s, u, f), (44 * k, 44 * k, 40 * k), int(34 * k), (25, 22, 25), lambda i, d: MOTH if i % 3 else W.BLUE)
    for m in (-1, 1):
        w.part = "moth eye"
        w.plate(hold(P(m * 46, 10, 112), 474, 1150), s * m, f, (24, 20, 24), BAND)
        w.part = "feeler"
        w.rod([hold(P(m * (22 + 18 * i), 30 + 6 * i, 138 + 24 * i - 1.6 * i * i), 474, 1150) for i in range(7)], 14, 15, 27 * k, lambda i, *_: W.BLUE if i % 2 else MOTH)
        for j in range(7):                                                 # narrow wings with a fringe on them
            a = math.radians(12 + 15 * j); d = s * m * math.cos(a) - f * math.sin(a); L = [11, 12, 12, 11, 9, 8, 6][j]; w.part = "wing"
            w.rod([hold(P(m * 44, 26, 40 - 22 * j) + d * (12 + 29 * i) * k + u * 3.0 * i, 474, 1145) for i in range(L)], 27 * k, 15, 29 * k, lambda i, *_, L=L: W.BLUE if i >= L - 2 else MOTH, normal=u)


def build(w):
    grub(w, ((560, -760, 240), (560, -610, 260), (500, -440, 290), (430, -270, 350)), 1.35, 0)
    grub(w, ((-560, -640, 230), (-520, -540, 260), (-430, -450, 290), (-330, -370, 340)), 0.85, 2)
    moth(w, at(-690, 700, 260), at(0.62, -0.70, 0.05), at(0, 0, 1), 1.0)
    moth(w, at(860, -480, 200), at(-0.80, 0.40, 0.05), at(0, 0, 1), 0.8)
    jumper(w)
    B.first(w, "eye", "jaw", "face", "grub", "foot", "moth eye", "feeler", "tuft", "moth", "wing", "bag", "thread", "end", "rib", "stitch")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "grub": {"pos": at(330, 120, 1120).tolist(), "target": at(540, -300, 280).tolist(), "fov": 80},
    "moth": {"pos": at(-420, 700, 1000).tolist(), "target": at(-620, 560, 240).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Time"), ("Silverfish", "Mass"), ("Caddis", "Charge"), ("Ladybird", "Space"))]
HIVES = []
