"""A dog sitting at a piano with both paws on the keys and its nose in the air, and the keyboard goes round under the core.

It only knows the one song.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dogpiano"
SEED = 1503
NAME = "This One Is About a Biscuit"
DESCRIPTION = "Nobody taught it. She used to practise in the evenings and it lay underneath, and then one day she was in the kitchen and somebody was playing the piano. It wasn't good. It was all down one end. And then it went up a bit, and there was somebody singing. She looked round the door. It was up on the stool. It had got both paws on the keys and its eyes shut and its nose right up, and it was giving it everything, plonk, plonk, oooooo, and then it'd stop, and have a think, and look at the music. There wasn't any music. It does it every night now, at about seven, and there's a sad bit in the middle that it always gets to. The man next door's knocked on the wall, but he does it in time. When it's finished it waits. You've got to clap."
SUBJECT = "A dog playing the piano and howling along."
PARTS = {"nucleus": "Onceroundtheblock", "membrane": "Symphony", "cytoplasm": ("Walkies", "even"), "sky": "Hehasseenyou"}
ORIGIN = {
    "maker": "living dogs with something to say",
    "today": "somebody who's had a very hard day",
    "needs": "a front room with a concert in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
IVORY, PIANO, DOG = W.TEAMS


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


def dog(w):
    P = curve([at(700, -640, -120), at(800, -380, -60), at(800, -60, 0), at(740, 260, 40), at(690, 460, 60)], 700, 1000, 21); tube_(w, P, [(0, 190), (0.3, 196), (0.7, 146), (1, 104)], "dog", 34, 15, lambda t, f, i, q: W.BLUE if i % 7 == 6 else DOG, Z)
    c = at(660, 580, 80); f = W.unit(at(-0.42, 0.88, 0.22)); s = Z; s = W.unit(s - f * (s @ f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (138, 140, 146), 270, (29, 15, 29), lambda i, d: DOG)
    for q in (1, -1):                                                      # giving it everything
        M = [hold(c + f * (96 + 21 * i) + u * q * ((26 + 3 * i) if q < 0 else (30 + 9 * i)), 484, 1145) for i in range(11 if q < 0 else 6)]; w.part = "jaw"; w.rod(M, 84 if q < 0 else 62, 56 if q < 0 else 34, 21, lambda i, *_, q=q: W.BLUE if i > 8 else DOG if q < 0 else IVORY, normal=u, taper=lambda t: 1.2 - 0.4 * t)
    for m in (-1, 1):
        w.part = "eye"; w.rod([hold(c + s * m * 100 + f * (50 + 13 * i) - u * 62, 484, 1145) for i in (-1, 0, 1)], 20, 22, 13, W.BLUE, normal=s * m)      # shut
        for i in range(10):
            for j in (-2, -1, 0, 1, 2):
                v = c + s * m * (130 + 4 * i) - f * (10 + 24 * i) + u * 30 * j * (1 - 0.05 * i) + u * 10; w.part = "ear"
                if np.linalg.norm(v) < 1140:
                    w.plate(v, s * m, f, (27, 18, 22), W.BLUE if i == 8 else IVORY)
    for m, K in ((1, [(690, 130, 190), (560, -100, 330), (430, -330, 380), (330, -455, 360)]), (-1, [(690, 120, -90), (640, -160, 60), (560, -330, 170), (500, -430, 200)])):   # plonk
        A = curve([at(*p) for p in K], 500, 900, 20); tube_(w, A, [(0, 82), (0.7, 48), (1, 50)], "arm", 25, 14, lambda t, a, i, q: W.BLUE if i % 6 == 5 else DOG, Z); w.part = "paw"; ball(w, hold(A[-1] + at(-26, -10, 14), 500, 1100), (X, Y, Z), (66, 40, 54), 44, (27, 16, 27), lambda i, d: IVORY)
    T = curve([at(760, -680, -260), at(620, -760, -430), at(380, -700, -560)], 760, 1080, 20); w.part = "tail"; w.rod(list(T), 56, 56, 20, lambda i, *_: W.BLUE if i % 5 == 4 else DOG, taper=lambda t: 1.2 - 0.7 * t)


def piano(w):
    n = 52
    for i in range(n):                                                     # all of them, right round to the far end
        a = math.radians(-28 - 150 * (i + 0.5) / n); o = ring(a, 1); g = ring(a + math.pi / 2, 1)
        for j in range(6):
            v = ring(a, 565 + 0 * j, 380 - 60 * j); w.part = "white"; w.plate(v, o, Z, (24.5, 22, 56), IVORY if i % 7 else W.BLUE)
        if i % 7 not in (2, 6):
            b = a - math.radians(75 / n)
            for j in range(4):
                w.part = "black"; w.plate(ring(b, 536, 200 - 56 * j), ring(b, 1), Z, (14, 26, 52), PIANO)
    for k in range(3):                                                     # the box
        for i in range(46):
            a = math.radians(-24 - 158 * (i + 0.5) / 46); r = 640 + 78 * k
            for j in range(7):
                p = ring(a, r, 400 - 110 * j - 10 * k); w.part = "case"
                if np.linalg.norm(p) < 1090 and not (k < 2 and 0 < j < 6):
                    w.plate(p, ring(a, 1) if j not in (0, 6) else Z, Z if j not in (0, 6) else ring(a, 1), (math.tau * r * 158 / 360 / 46 * 0.88, 17, 98) if j not in (0, 6) else (math.tau * r * 158 / 360 / 46 * 0.88, 17, 70), W.BLUE if i % 9 == 0 or k == 0 else PIANO)
    for i in range(-7, 8):                                                 # the lid, up
        for j in range(9):
            p = at(-420 - 58 * j * 0.62, 80 * 0 + 330 + 58 * j * 0.80 - 0.0 * i, -60 + 62 * i * 0.8); w.part = "lid"
            if 520 < np.linalg.norm(p) < 1096:
                w.plate(p, W.unit(at(0.80, 0.62, 0)), Z, (55, 16, 46), W.BLUE if j in (0, 8) or abs(i) == 7 else PIANO)
    for q in range(16):                                                    # oooooo
        t = q / 16; p = at(480 - 780 * t, 960 + 70 * math.sin(6 * t) - 260 * t * t, 160 + 120 * math.sin(5 * t)); w.part = "note"
        if 520 < np.linalg.norm(p) < 1075:
            for i in range(9):
                a = i / 9 * math.tau; w.plate(p + ring(a, 21), Z, ring(a, 1), (15, 20, 17), W.BLUE if q % 3 == 0 else IVORY)
            w.rod([v for v in [p + at(23, 24 + 19 * i, 0) for i in range(3)] if np.linalg.norm(v) < 1140] or [p, p], 11, 13, 19, IVORY)


def floor(w):
    for i in range(-12, 13):
        for j in range(-8, 9):
            p = at(82 * i + 41 * (j % 2), -960, 80 * j); w.part = "floor"
            if np.linalg.norm(p) < 1104:
                w.plate(p, Y, X, (76, 14, 74), W.BLUE if (i + 2 * j) % 7 == 0 else PIANO)


def build(w):
    dog(w)
    piano(w)
    floor(w)
    B.first(w, "eye", "ear", "jaw", "head", "paw", "arm", "dog", "tail", "white", "black", "note", "case", "lid", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(300, 860, 1020).tolist(), "target": at(620, 700, 80).tolist(), "fov": 74},
    "keys": {"pos": at(-240, -160, 1160).tolist(), "target": at(-60, -520, 250).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Butterfly", "Space"))]
HIVES = []
