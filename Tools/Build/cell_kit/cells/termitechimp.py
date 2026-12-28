"""A chimpanzee sitting beside the core, which is a termite hill, with one long arm over the top and a bit of grass in its fingers.

It had taken the leaves off first.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "termitechimp"
SEED = 1376
NAME = "He Took the Leaves Off First"
DESCRIPTION = "He was the one with a white beard, and he was the first who didn't run away. She was lying in wet grass with a pair of binoculars. He'd got his back to her. He picked a stem, and looked at it, and threw it away, and picked another one, and he pulled the leaves off down one side and then the other. He poked it down the hole, a long way, and waited, and drew it out very gently with his mouth ready, covered in termites, holding on. He did it for an hour. He licked it. When it got bent he turned it round. She sent a telegram. Up to then it had said in all the books that we were the only ones who made things, that was what we were. They'd have to change the word for tool, somebody wrote back, or the word for man, or let him in."
SUBJECT = "David Greybeard, the chimpanzee Jane Goodall saw fishing for termites with a grass stem at Gombe."
PARTS = {"nucleus": "Barrelorgan", "membrane": "Monkeys", "cytoplasm": ("Foragers", "even"), "sky": "Sayinggrace"}
ORIGIN = {
    "maker": "living chimpanzees, and termites that hold on",
    "today": "a creature that makes a thing before it needs it",
    "needs": "a hill with somebody else's dinner in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, HILL, CHIMP = W.TEAMS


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


def chimp(w):
    """Sitting at your left, side on, all knees, with its arm going over."""
    P = curve([at(800, -640, 0), at(910, -380, 0), at(920, -80, 10), at(830, 190, 30), at(740, 330, 50)], 690, 1020, 27); n = len(P); W_ = [(0, 168), (0.3, 186), (0.75, 164), (1, 100)]
    b = B.Body(B.path(P), W_, W_, back=X); skin(w, b, n, 42, 7, lambda t, f, i, q: ("body", W.BLUE if (i * 5 + q * 3) % 14 == 0 or i % 9 == 8 else CHIMP))
    f = W.unit(at(-0.62, -0.10, 0.78)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); c = at(700, 500, 160); w.part = "head"
    ball(w, c, (s, u, f), (148, 160, 150), 185, (35, 19, 35), lambda i, d: W.BLUE if i % 12 == 0 else CHIMP)
    for i in range(4):                                                     # a long top lip
        r = 96 - 14 * i; k = int(math.tau * r / 31)
        for q in range(k):
            t = q / k * math.tau; o = s * math.cos(t) * 1.15 + u * math.sin(t) * 0.85; w.part = "muzzle"; w.plate(hold(c + f * (138 + 23 * i) - u * 52 + o * r, 474, 1140), W.unit(o * 0.6 + f), np.cross(f, W.unit(o)), (26, 18, math.tau * r / k * 0.88), W.BLUE if i == 3 and abs(math.sin(t)) < 0.4 else HILL)
    for i in range(13):                                                    # the beard
        a = math.pi * (1.08 + 0.84 * i / 12); o = s * math.cos(a) * 1.1 + u * math.sin(a); w.part = "beard"; w.rod([hold(c + f * 120 - u * 60 + o * (112 + 23 * j) - Y * 5 * j * j, 474, 1140) for j in range(4)], 24, 16, 22, lambda j, *_: W.BLUE if j == 3 else GRASS)
    for m in (-1, 1):
        e = c + s * m * 54 + u * 44 + f * 138; w.part = "eye"
        for r, z, C in ((0, 26, W.BLUE), (26, 18, GRASS)):
            k = max(1, int(math.tau * r / 26))
            for q in range(k):
                t = q / k * math.tau; w.plate(hold(e + (s * math.cos(t) + u * math.sin(t)) * r + f * z, 474, 1140), f, s, (24, 22, 24), C)
        for i in range(5):
            w.part = "brow"; w.plate(hold(e + s * m * (24 * i - 48) + u * (54 - 4 * i) + f * (28 - 4 * i), 474, 1140), W.unit(f + u * 0.5), s, (23, 32, 30), HILL)
        for r in (0, 30, 60, 86):
            k = max(1, int(math.tau * r / 31))
            for q in range(k):
                t = q / k * math.tau; w.part = "ear"; w.plate(hold(c + s * m * 196 + u * 30 + (s * math.cos(t) * 0.8 + u * math.sin(t)) * r, 474, 1140), W.unit(f + s * m * 0.3), s, (28, 20, 28), W.BLUE if r == 60 and q % 2 else HILL)
    A = curve([at(800, 250, 170), at(610, 640, 290), at(270, 860, 270), at(-120, 830, 230), at(-330, 700, 210)], 600, 1090, 26); V = [(0, 104), (0.4, 78), (0.8, 60), (1, 50)]
    a = B.Body(B.path(A), V, V, back=Y); skin(w, a, len(A), 30, 13, lambda t, g, i, q: ("arm", W.BLUE if i % 7 == 6 else CHIMP)); h = A[-1]
    for j in range(5):                                                     # fingers, being careful
        K = [h + at(-24, -10, 26 * (j - 2)), h + at(-120, -40, 24 * (j - 2)), h + at(-150, -120, 12 * (j - 2)), h + at(-110, -185, 4 * (j - 2))]; w.part = "finger"; w.rod([hold(v, 474, 1130) for v in W.resample(np.array(K), 23)], 24, 24, 22, lambda i, *_: W.BLUE if i % 4 == 3 else HILL)
    S = [hold(h + at(-118, -130, 60) + at(1.4 * i, -25 * i, 0), 478, 1130) for i in range(-15, 11)]; w.part = "stem"; w.rod(S, 34, 30, 24, lambda i, *_: W.BLUE if i % 5 == 4 else GRASS)
    for i in range(7):                                                     # and they're holding on
        w.part = "termite"; q0 = S[17 + i] + at(24 if i % 2 else -24, 0, 0); w.plate(hold(q0, 474, 1130), Z, X, (28, 26, 19), W.BLUE if i % 3 == 0 else HILL)
    for K in ([at(840, -560, 150), at(560, -330, 420), at(560, -640, 420), at(440, -770, 420)], [at(880, -600, -120), at(620, -420, -330), at(640, -720, -260), at(480, -800, -220)], [at(860, 210, -80), at(760, -60, -260), at(660, -330, -330)]):
        Q = curve(K, 580, 1090, 26); U = [(0, 108), (0.5, 80), (1, 54)]; a = B.Body(B.path(Q), U, U, back=Z); skin(w, a, len(Q), 32, 8, lambda t, g, i, q: ("leg", W.BLUE if i % 7 == 6 else CHIMP if t < 0.86 else HILL))


def hill(w):
    for ring_ in range(17):                                                # the hill, open on this side
        y = -900 + 62 * ring_; R = 640 - 13 * ring_ + 26 * math.sin(1.1 * ring_); k = 44
        for q in range(k):
            a = (q + 0.5 * (ring_ % 2)) / k * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = o * R * (1 + 0.07 * math.sin(5 * a + 0.5 * ring_)) + Y * y; w.part = "hill"
            if 505 < np.linalg.norm(p) < 1115 and (math.sin(a) < 0.35 or y < -560 + 40 * math.sin(3 * a)) and math.cos(a) < 0.80:
                w.plate(p, W.unit(o + Y * 0.25), Y, (math.tau * R / k * 0.88, 18, 54), W.BLUE if (q * 3 + ring_ * 5) % 9 == 0 else GRASS if ring_ < 4 else HILL)
    for q in range(60):                                                    # and the grass it was choosing from
        a = q * W.GOLDEN; r = 640 + 330 * ((q * 0.7549) % 1); x, z = r * math.cos(a), r * math.sin(a); L = 5 + (q * 3) % 6; w.part = "grass"
        Q = [at(x + 3 * i * math.sin(q) * i * 0.4, -880 + 25 * i, z + 4 * i * math.cos(2 * q)) for i in range(L)]; Q = [v for v in Q if 520 < np.linalg.norm(v) < 1115]
        if len(Q) > 2:
            w.rod(Q, 32, 26, 24, lambda i, *_, L=len(Q): W.BLUE if i == L - 1 else GRASS)


def build(w):
    chimp(w)
    hill(w)
    B.first(w, "eye", "brow", "muzzle", "beard", "ear", "stem", "termite", "finger", "head", "arm", "leg", "body", "hill", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(200, 620, 1090).tolist(), "target": at(660, 480, 220).tolist(), "fov": 74},
    "stem": {"pos": at(-560, 640, 960).tolist(), "target": at(-420, 520, 240).tolist(), "fov": 76},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Butterfly", "Time"), ("Odontomachus", "Charge"), ("Macaw", "Space"))]
HIVES = []
