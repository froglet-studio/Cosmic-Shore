"""The face of a tall clock with the core where the hands go on, and a mouse on the minute hand at five to one.

It went up. It hasn't thought about one o'clock.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mouseclock"
SEED = 1482
NAME = "Then It Struck One"
DESCRIPTION = "It's dark in the hall. There's a mouse on the clock. It's come up inside, up the string that the weights are on, there's a hole by the seven where somebody's finger goes, and now it's out on the front, on the big hand, holding on. It wanted to see. You can see all the way along the hall from here, there's a coat, there's a crumb under the table by the leg. The hand goes round so slowly that you'd say it didn't. It was going up when it got on. It's nearly at the top. The mouse has got its tail round the six, or it had, and behind its feet there's something winding itself up, it goes whirr, very quietly, like somebody breathing in. There's a cathedral with a door cut for the cat, for this. It got through eighteen of them."
SUBJECT = "A mouse that ran up the clock, hickory dickory dock, on the minute hand of a grandfather clock face."
PARTS = {"nucleus": "Andpointthetoe", "membrane": "Talltale", "cytoplasm": ("Horology", "hourglass"), "sky": "Clockface"}
ORIGIN = {
    "maker": "living mice, and a clock that still goes",
    "today": "somebody who's got a good view and one minute",
    "needs": "a clock that you can fly round the hours of",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HAND, CLOCK, MOUSE = W.TEAMS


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


def clock(w):
    for k in range(8):                                                     # the dial
        r = 482 + 58 * k; n = int(math.tau * r / 62); w.part = "dial"
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau
            w.plate(ring(a, r, -120), Z, ring(a, 1), (math.tau * r / n * 0.90, 8, 52), W.BLUE if k in (0, 7) else CLOCK)
    for i in range(110):                                                   # the brass bit
        a = i / 110 * math.tau; w.part = "rim"; w.plate(ring(a, 975, -80), W.unit(ring(a, 1) + Z * 0.7), ring(a + math.pi / 2, 1), (72, 34, 49), W.BLUE if i % 10 == 0 else HAND)
    for h in range(60):
        a = math.pi / 2 - h / 60 * math.tau; w.part = "tick"; o = ring(a, 1); t = ring(a - math.pi / 2, 1)
        w.rod([ring(a, 905 + 20 * i, -84) for i in range(2)], 15 if h % 5 else 34, 24, 20, W.BLUE if h % 5 else HAND, normal=Z)
    N = {1: "I", 2: "II", 3: "III", 4: "IIII", 5: "V", 6: "VI", 7: "VII", 8: "VIII", 9: "IX", 10: "X", 11: "XI", 12: "XII"}
    for h, s in N.items():                                                 # four's wrong. it always is
        a = math.pi / 2 - h / 12 * math.tau; o = ring(a, 1); t = ring(a - math.pi / 2, 1); wide = {"I": 30, "V": 74, "X": 74}; L = sum(wide[c] for c in s); x = -L / 2; w.part = "hour"
        for c in s:
            x0 = x + wide[c] / 2; x += wide[c]
            S = [((0, -1), (0, 1))] if c == "I" else [((-0.42, 1), (0, -1)), ((0.42, 1), (0, -1))] if c == "V" else [((-0.42, 1), (0.42, -1)), ((0.42, 1), (-0.42, -1))]
            for q, (u0, u1) in enumerate(S):
                pts = [o * (795 + 66 * (u0[1] * (1 - f) + u1[1] * f)) + t * (x0 + 74 * (u0[0] * (1 - f) + u1[0] * f)) + Z * (-78 + 22 * q) for f in np.linspace(0, 1, 7)]; w.rod(pts, 21, 20, 23, HAND, normal=Z)


def hands(w):
    for a, L, wd, z in ((math.pi / 2 + math.tau / 12, 850, 58, 40), (math.pi / 2 - math.tau / 12 * 0.92, 650, 84, -14)):
        o = ring(a, 1); t = ring(a + math.pi / 2, 1); V = [ring(a, 480 + 24 * i, z) for i in range(int((L - 480) / 24))]; w.part = "hand"; w.rod(V, wd, 26, 24, lambda i, *_: W.BLUE if i % 6 == 5 else HAND, normal=Z, taper=lambda s: 0.7 + 0.8 * math.sin(math.pi * min(1, 0.2 + s)))
        for i in range(5):
            w.part = "hand"; w.plate(ring(a, L + 16 * i, z), Z, t, (118 - 26 * i, 26, 15) if False else (15, 26, 118 - 26 * i), HAND)


def mouse(w):
    a = math.pi / 2 + math.tau / 12; o = ring(a, 1); t = ring(a + math.pi / 2, 1); up = W.unit(t * 0.35 + Z)
    P = [ring(a, r, 0) + up * h for r, h in ((490, 150), (560, 215), (660, 250), (760, 225), (830, 190))]; P = curve(P, 500, 920, 19); tube_(w, P, [(0, 78), (0.3, 146), (0.65, 132), (1, 80)], "mouse", 28, 14, lambda s, f, i, q: W.BLUE if i % 6 == 5 else MOUSE, Z)
    c = ring(a, 885, 0) + up * 205; f = W.unit(o * 0.72 + Z * 0.35 - t * 0.55); s = W.unit(np.cross(Z, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (100, 94, 130), 200, (27, 15, 27), lambda i, d: W.BLUE if i % 13 == 0 else MOUSE)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.70 + u * 0.50 + f * 0.52) * 114; w.part = "eye"; w.plate(hold(e, 484, 1140), W.unit(e - c), u, (34, 24, 34), W.BLUE)
        h = c + s * m * 104 + u * 78 - f * 60; n0 = W.unit(f * 0.4 + u * 0.4 + Z * 0.8); x = W.unit(np.cross(n0, u)); y = np.cross(n0, x)
        for r in (22, 60):
            n = 5 if r < 30 else 13
            for i in range(n):
                b = i / n * math.tau; w.part = "ear"; w.plate(hold(h + (x * math.cos(b) + y * math.sin(b)) * r, 484, 1140), n0, x * math.cos(b) + y * math.sin(b), (math.tau * r / n * 0.9, 17, 36), HAND if r < 30 else MOUSE)
        for j in range(3):
            w.part = "whisker"; w.rod([hold(c + f * (118 - 4 * i) + s * m * (28 + 19 * i) + u * (j - 1) * (6 + 4 * i), 484, 1140) for i in range(7)], 8, 8, 19, HAND)
        for r0, h0 in ((790, 130), (560, 110)):
            w.part = "paw"; w.rod([hold(ring(a, r0, 0) + up * (h0 - 20 * i) + s * m * (72 - 4 * i), 484, 1120) for i in range(4)], 34, 32, 20, lambda i, *_: W.BLUE if i == 3 else MOUSE)
    w.part = "nose"; w.plate(hold(c + f * 142, 484, 1140), f, u, (26, 20, 22), HAND)
    T = curve([P[0], ring(a + 0.25, 520, 180), ring(a + 0.75, 640, 150), ring(a + 1.25, 690, 110), ring(a + 1.75, 640, 100), ring(a + 2.1, 560, 120)], 500, 760, 20); w.part = "tail"; w.rod(list(T), 32, 32, 20, lambda i, *_: W.BLUE if i % 6 == 5 else MOUSE, taper=lambda t: 1.3 - 0.8 * t)


def case(w):
    for m in (-1, 1):                                                      # and down to the hall
        w.part = "case"; w.rod([v for v in [at(330 * m, -300 - 46 * i, -520 - 6 * i) for i in range(16)] if 520 < np.linalg.norm(v) < 1108], 64, 36, 46, lambda i, *_: W.BLUE if i % 5 == 4 else CLOCK, normal=Z)
    for k in range(9):
        r = 90 + 56 * k; n = int(math.tau * r / 62)
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; w.part = "back"; w.plate(ring(a, r, -640 - 0 * k), Z, ring(a, 1), (math.tau * r / n * 0.88, 8, 50), W.BLUE if k % 4 == 3 else CLOCK)
    w.part = "weight"; w.rod([at(0, 60 - 40 * i, -760) for i in range(-6, 12)], 26, 26, 40, lambda i, *_: W.BLUE if i % 4 == 0 else HAND); ball(w, at(0, -480, -760), (X, Y, Z), (110, 110, 50), 110, (36, 20, 36), lambda i, d: HAND)


def build(w):
    mouse(w)
    hands(w)
    clock(w)
    case(w)
    B.first(w, "eye", "nose", "whisker", "ear", "paw", "head", "mouse", "tail", "hand", "hour", "tick", "rim", "dial", "weight", "case", "back")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "mouse": {"pos": at(-200, 820, 1080).tolist(), "target": at(-380, 640, 150).tolist(), "fov": 74},
    "hours": {"pos": at(620, -560, 900).tolist(), "target": at(420, -620, -60).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Butterfly", "Space"))]
HIVES = []
