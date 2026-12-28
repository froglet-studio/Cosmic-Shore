"""An oriole's nest hung in the fork of a branch with its side open, the core lying in it, and the oriole on the edge going over the knots.

It's knitted that. It hasn't got any hands.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "oriolenest"
SEED = 1539
NAME = "Somebody Has Unpicked a Hat"
DESCRIPTION = "It's hanging off the very end of the branch, where a cat'd think better of it. It's a bag. She's made it out of grass and a bit of wool and about a yard of somebody's fishing line, and there's a red bit in it that was a hat. She does it with her beak. She pokes it through and goes round to the other side and pulls it out, and does that ten thousand times, and there's no pattern, she's never seen anybody do one. She was in one. She'd have been a fortnight old and mostly asleep. He's not helped. He's bright yellow and he's been sat at the top the whole time, singing, about how it's his. And when the wind blows it swings right out over the river and back, and they all lean the other way."
SUBJECT = "An oriole weaving its hanging nest with chicks in it."
PARTS = {"nucleus": "Birdcage", "membrane": "Swamphouse", "cytoplasm": ("Firstouting", "even"), "sky": "Untildark"}
ORIGIN = {
    "maker": "living orioles, and somebody's hat",
    "today": "somebody who knits and never learnt",
    "needs": "the end of a poplar branch over a river",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WOOL, POPLAR, ORIOLE = W.TEAMS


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


def tube_(w, P, V, part, pane, thick, look, back=Y):
    b = B.Body(B.path(P), V, V, back=back); skin(w, b, len(P), pane, thick, lambda t, f, i, q: (part, look(t, f, i, q))); return b


def leg_(w, K, V, part, C, foot=None, pane=30, thick=15):
    Q = curve(K, 500, 1090, 25); tube_(w, Q, V, part, pane, thick, lambda t, f, i, q: foot if foot is not None and t > 0.86 else W.BLUE if i % 6 == 5 else C, Z); return Q


def face_(w, c, f, k, part, C, NOSE, long=5, wide=1.0):
    """A head: a ball, a muzzle, two eyes that can be found. Gives back its own three directions."""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part + " head"; ball(w, c, (s, u, f), (100 * k * wide, 98 * k, 112 * k), int(100 * k ** 1.3), (32 * k ** 0.4, 18, 32 * k ** 0.4), lambda i, d: W.BLUE if i % 9 == 0 else C)
    w.part = part + " nose"; w.rod([hold(c + f * (112 * k + 6 + 23 * i) - u * (10 + 4 * i) * k, 474, 1140) for i in range(long)], 66 * k * wide + 6, 56 * k + 6, 22, lambda i, *_: NOSE if i == long - 1 else W.BLUE if i % 3 == 2 else C, taper=lambda t: 1.15 - 0.45 * t)
    for m in (-1, 1):
        e = c + (W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * [106 * wide, 106, 116] if False else W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * 110) * k; o = W.unit(e - c); w.part = part + " eye"; w.plate(hold(e, 474, 1145), o, u, (38 * k + 6, 22, 38 * k + 6), NOSE); w.plate(hold(e + o * 22, 474, 1145), o, u, (17, 17, 17), W.BLUE)
    return s, u


def ring(a, r, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


def songbird(w, K, radii, hc, hf, k, col, bill, tag="bird"):
    """a bird in profile: K its back to its neck, hc the head, hf where it looks"""
    P = curve([at(*p) for p in K], 560, 1000, 20); tube_(w, P, radii, tag, 30, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 else col(t, f, i, q), Z)
    c = at(*hc); f = W.unit(at(*hf)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (k, k * 0.96, k * 1.08), 210, (k * 0.25, 15, k * 0.25), lambda i, d: W.BLUE if i % 14 == 0 else col(1, 0, 1, 1))
    for m in (-1, 1):
        e = c + W.unit(s * m + u * 0.30 + f * 0.40) * k * 1.04; w.part = "eye"; w.plate(hold(e, 484, 1150), W.unit(e - c), u, (38, 24, 38), bill); w.plate(hold(e + W.unit(e - c) * 20, 484, 1150), W.unit(e - c), u, (20, 17, 20), W.BLUE)
    return P, c, f, s, u


def bag(w):
    for q in range(62):                                                    # ten thousand times
        z0 = q / 62; a0 = q * W.GOLDEN; V = []
        for i in range(46):
            t = i / 45; y = 300 - 800 * (0.04 + 0.92 * abs(((t * 1.35 + z0) % 2) - 1)); r = 545 * math.sqrt(max(0.05, 1 - ((y + 60) / 560) ** 2)) if y < -60 else 545 - 0.10 * (y + 60); b = a0 + 2.4 * t + 0.25 * math.sin(6 * t + q); V.append(at(r * math.cos(b), y, r * math.sin(b)))
        run = []
        for v in V + [None]:
            open_ = v is not None and (v @ Z) > 330 and abs(v @ X) < 440 and (v @ Y) > -330   # you can see in
            if v is None or open_:
                if len(run) > 3:
                    L = W.resample(np.array([hold(p, 500, 700) + W.unit(p) * (q % 4) * 17 for p in run]), 46); w.part = "knit"; w.rod(list(L), 23, 18, 46, lambda i, *_: W.BLUE if (i + q) % 6 == 0 else WOOL if q % 7 else POPLAR)
                run = []
            else:
                run.append(v)
    for k in range(3):                                                     # the edge
        n = 54; V = [at((590 + 13 * k) * math.cos(i / n * math.tau), 318 + 24 * k + 9 * math.sin(9 * i / n * math.tau + 2 * k), (590 + 13 * k) * math.sin(i / n * math.tau)) for i in range(n + 1)]; w.part = "rim"; w.rod(V, 34, 28, math.tau * 590 / n, lambda i, *_: W.BLUE if (i + 2 * k) % 6 == 0 else WOOL)


def bough(w):
    for m in (-1, 1):                                                      # hung in the fork
        P = curve([at(120, 860, -560), at(330 * m + 60, 640, -430), at(660 * m, 420, -120), at(700 * m, 360, 260), at(560 * m, 330, 600)], 640, 1040, 24); w.part = "bough"; w.rod(list(P), 78, 74, 24, lambda i, *_: W.BLUE if i % 6 == 5 else POPLAR, taper=lambda t: 1.3 - 0.6 * t)
        for q in range(9):                                                 # wound round it
            v = P[int((0.35 + 0.06 * q) * (len(P) - 1))]
            for i in range(9):
                a = i / 9 * math.tau; w.part = "wrap"; w.plate(v + (X * math.cos(a) + Y * math.sin(a)) * 56, X * math.cos(a) + Y * math.sin(a), Z, (36, 15, 26), W.BLUE if i == 0 else WOOL)
        for q in range(17):
            t = q / 16; v = P[int(t * (len(P) - 1))]; d = W.unit(at(m * (0.7 + 0.3 * math.sin(3 * q)), 0.75 * math.cos(2.1 * q), 0.6 * math.sin(1.7 * q))); w.part = "leaf"
            for i in range(6):
                p = v + d * (74 + 34 * i)
                if 560 < np.linalg.norm(p) < 1105:
                    w.plate(p, W.unit(Z + X * 0.2 * m), d, (92 * (1 - abs(i - 1.8) / 4.6), 12, 35), W.BLUE if i == 5 else POPLAR)


def oriole(w):
    look = lambda t, f, i, q: ORIOLE
    P, c, f, s, u = songbird(w, [(560, 330, 150), (480, 520, 140), (330, 660, 130), (180, 720, 120)], [(0, 78), (0.35, 138), (0.75, 124), (1, 92)], (70, 740, 150), (-0.72, -0.42, 0.50), 104, look, WOOL, "oriole")
    w.part = "bill"; w.rod([c + f * (108 + 21 * i) - u * 5 * i for i in range(6)], 44, 42, 21, lambda i, *_: W.BLUE if i == 5 else WOOL, taper=lambda t: 1.15 - 0.75 * t); e = c + f * 230 - u * 30
    L = curve([e, e + at(-60, -60, 50), at(-240, 470, 330), at(-330, 350, 470)], 510, 900, 24); w.part = "yarn"; w.rod(list(L), 19, 19, 24, lambda i, *_: W.BLUE if i % 4 == 0 else ORIOLE)   # that was a hat
    for m in (-1, 1):
        for i in range(12):                                                # its wings
            for j in range(4):
                v = at(300 + 30 * i, 690 - 32 * i - 30 * j + 6 * i * 0, 140 + m * (128 - 3 * i)); w.part = "wing"
                if 500 < np.linalg.norm(v) < 1100:
                    w.plate(v, W.unit(Z * m + Y * 0.3), W.unit(at(1, -0.9, 0)), (29, 14, 44), W.BLUE if j == 1 and i % 2 else POPLAR)
        w.part = "leg"; w.rod([at(330 + 6 * i, 520 - 26 * i, 140 + 52 * m + 24 * i) for i in range(6)], 24, 24, 26, lambda i, *_: W.BLUE if i == 5 else WOOL)
    for j in range(-2, 3):
        w.part = "tail"; w.rod([at(600 + 30 * i + 5 * j, 290 - 34 * i + 14 * j, 140 + 22 * j) for i in range(9)], 34, 15, 44, lambda i, *_: W.BLUE if i == 8 else ORIOLE if abs(j) == 2 else POPLAR, normal=Z)


def river(w):
    for k in range(9):
        z = -640 + 160 * k; n = 26
        for i in range(n):
            p = at(-1000 + 80 * i, -850 + 20 * math.sin(0.7 * i + k), z); w.part = "river"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, X, (62 + 30 * math.sin(i + 2 * k), 11, 70), W.BLUE if (i + 2 * k) % 5 == 0 else POPLAR)
    for q, a in enumerate((-0.55, 0.05, 0.62)):                            # and they all lean the other way
        c = at(430 * math.sin(a), -250 + 30 * abs(q - 1), 470); w.part = "chick"; ball(w, c, (X, Y, Z), (74, 72, 66), 74, (25, 15, 25), lambda i, d: W.BLUE if i % 9 == 0 else ORIOLE)
        for m in (-1, 1):
            w.part = "gape"; w.rod([c + at(-12 * q + 12, 74 + 17 * i, 24 + m * (10 + 10 * i)) for i in range(4)], 60, 17, 17, lambda i, *_: W.BLUE if i == 3 else WOOL, normal=Z)


def build(w):
    oriole(w)
    bag(w)
    bough(w)
    river(w)
    B.first(w, "eye", "bill", "head", "yarn", "leg", "wing", "tail", "oriole", "gape", "chick", "rim", "wrap", "knit", "bough", "leaf", "river")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "bird": {"pos": at(300, 860, 980).tolist(), "target": at(260, 620, 120).tolist(), "fov": 80},
    "knots": {"pos": at(-700, -120, 860).tolist(), "target": at(-380, 0, 200).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Dragonfly", "Time"), ("Swallow", "Charge"), ("Moth", "Space"))]
HIVES = []
