"""An owl that's had a bath, done up in a towel round the core, with only its face and one foot out.

It was for its own good, and it's been told that.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "wetowl"
SEED = 1514
NAME = "It Is Not Speaking to Anybody"
DESCRIPTION = "It had been down a chimney. So there was nothing for it but the sink, and it took two people and one of them had to have a plaster. And now it's in the towel. It's the good towel. It's wound round and round with just the face sticking out at the top, and it turns out that there's hardly any owl. It was all feathers. There's a thing like a wet sock with two enormous eyes in it. It isn't blinking. It's looking at the one with the plaster, and then its head goes round, slowly, and it looks at the other one, and the rest of it hasn't moved. There's one foot out of the side, and it's holding on to a flannel. They've put it by the boiler. It'll be dry about ten. And it'll have a shake and be three times the size, and nobody is ever to bring it up."
SUBJECT = "An owl wrapped in a towel after a bath."
PARTS = {"nucleus": "Betterorworse", "membrane": "Swimmingbaths", "cytoplasm": ("Nightwatch", "even"), "sky": "Catwatch"}
ORIGIN = {
    "maker": "a living owl, and a towel that was clean",
    "today": "two people, and one of them has a plaster",
    "needs": "a warm kitchen, about eight o'clock",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
EYES, TOWEL, OWL = W.TEAMS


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


def owl(w):
    c = at(0, 700, 150); f = W.unit(at(-0.10, -0.30, 1)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s)
    w.part = "head"; ball(w, c, (s, u, f), (236, 206, 190), 420, (35, 15, 35), lambda i, d: W.BLUE if i % 15 == 0 else OWL)
    for m in (-1, 1):                                                      # two enormous eyes
        o = W.unit(s * m * 0.47 + u * 0.06 + f * 0.88); e = c + s * m * 98 + u * 14 + f * 186; a1 = W.unit(np.cross(u, o)); b1 = np.cross(o, a1)
        for k in range(1, 5):
            r = 24 * k; n = max(5, int(math.tau * r / 25))
            for i in range(n):
                a = i / n * math.tau; v = a1 * math.cos(a) + b1 * math.sin(a); w.part = "eye"; w.plate(hold(e + v * r + o * (26 - 5 * k), 484, 1160), o, v, (math.tau * r / n * 0.88, 18, 21), W.BLUE if k < 3 else EYES)
        w.part = "brow"; w.rod([hold(e + s * m * (-76 + 25 * i) + u * (92 + 17 * i) + o * 34, 484, 1160) for i in range(8)], 40, 24, 28, lambda i, *_: W.BLUE if i == 7 else OWL, normal=o)
    w.part = "bill"; w.rod([hold(c + f * (206 + 4 * i) - u * (18 + 19 * i), 484, 1160) for i in range(5)], 44, 40, 20, EYES, taper=lambda t: 1.25 - 0.8 * t)
    for q in range(34):                                                    # like a wet sock
        a = q * W.GOLDEN; o = W.unit(s * math.cos(a) * 0.9 + u * (0.35 + 0.5 * ((q * 0.7549) % 1)) + f * math.sin(a) * 0.7); b = c + o * 214; w.part = "spike"; V = [b + o * 17 * i for i in range(3 + q % 2)]
        if all(np.linalg.norm(v) < 1150 for v in V) and o @ f < 0.6:
            w.rod(V, 22, 18, 17, lambda i, *_: W.BLUE if i == 2 else OWL, taper=lambda t: 1.3 - 0.8 * t)


def towel(w):
    for k in range(27):                                                    # wound round and round
        t = k / 26; y = 540 - 1330 * t; R = 560 + 190 * math.sin(math.pi * min(1, 0.25 + 0.72 * t)) - 330 * max(0, t - 0.72) / 0.28; n = 46
        for i in range(n):
            a = i / n * math.tau; yy = y + 70 * (a / math.tau) + 0 * k; rr = R + 26 * math.sin(2 * a + 0.4 * k); p = at(rr * math.cos(a), yy, rr * math.sin(a) * 0.96); front = math.sin(a) > 0.30 and abs(math.cos(a)) < 0.86 - 0.35 * abs(yy + 60) / 560
            if front and abs(yy + 40) < 470 or yy > 230 and math.sin(a) > -0.15:
                continue
            w.part = "towel"
            if 500 < np.linalg.norm(p) < 1100:
                w.plate(p, W.unit(at(math.cos(a), 0.25, math.sin(a))), Y, (math.tau * rr / n * 0.9, 5, 45), W.BLUE if k % 6 == 0 else EYES if k % 6 == 3 else TOWEL)
    for i in range(44):                                                    # where it's folded over
        a = i / 44 * math.tau; v = at(560 * math.cos(a), -20 + 480 * math.sin(a), 0); z = math.sqrt(max(0, 700 ** 2 - v @ v)) if v @ v < 700 ** 2 else 80; v = v + Z * (z * 0.72 + 90); w.part = "hem"; o = W.unit(at(math.cos(a), math.sin(a), 0.4)); w.plate(hold(v, 500, 1080), o, at(-math.sin(a), math.cos(a), 0), (64, 32, 70), W.BLUE if i % 4 == 0 else EYES)
    for m in (-1, 1):
        P = curve([at(300 * m, 900, -40), at(380 * m, 700, 60), at(330 * m, 520, 220), at(90 * m, 470, 400)], 620, 1070, 21); tube_(w, P, [(0, 60), (0.5, 84), (1, 62)], "hood", 30, 9, lambda t, f, i, q: W.BLUE if i % 6 == 5 else TOWEL, Z)
    A = curve([at(420, -470, 420), at(560, -520, 560), at(640, -640, 600)], 640, 1080, 20); w.part = "leg"; w.rod(list(A), 52, 50, 20, lambda i, *_: W.BLUE if i % 5 == 4 else OWL); e = A[-1]   # one foot out of the side
    for a in (-0.7, 0, 0.7, math.pi):
        d = W.unit(at(math.cos(a) * 0.7, -0.5, math.sin(a) + 0.3)); w.part = "toe"; w.rod([v for v in [e + d * (18 + 21 * i) - Y * 1.6 * i * i for i in range(6)] if np.linalg.norm(v) < 1120], 32, 28, 21, lambda i, *_: W.BLUE if i > 3 else OWL)
    for i in range(5):
        for j in range(4):
            v = e + at(-70 + 38 * i, -100 - 40 * j, 40 + 18 * math.sin(i + j)); w.part = "flannel"
            if np.linalg.norm(v) < 1130:
                w.plate(v, W.unit(at(0.3 * math.sin(i), 0, 1)), Y, (34, 14, 36), W.BLUE if j == 3 else EYES)


def kitchen(w):
    for i in range(-12, 13):
        for j in range(-10, 11):
            p = at(82 * i, -900, 82 * j); w.part = "floor"
            if np.linalg.norm(p) < 1098:
                w.plate(p, Y, X, (75, 5, 75), W.BLUE if (i + j) % 2 and (i + j) % 6 else TOWEL)
    for q in range(26):
        a = q * W.GOLDEN; r = 720 + 220 * ((q * 0.7549) % 1); c = at(r * math.cos(a), -870 + 0 * q, 0.6 * r * math.sin(a)); w.part = "drip"
        if np.linalg.norm(c) < 1090:
            w.plate(c + Y * 12, Y, X, (40, 16, 40), W.BLUE)


def build(w):
    owl(w)
    towel(w)
    kitchen(w)
    B.first(w, "eye", "bill", "brow", "spike", "head", "toe", "leg", "flannel", "hem", "hood", "towel", "drip", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-60, 560, 1160).tolist(), "target": at(0, 660, 220).tolist(), "fov": 72},
    "foot": {"pos": at(640, -300, 1080).tolist(), "target": at(560, -600, 520).tolist(), "fov": 74},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
