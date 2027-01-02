"""A goat standing over the core, and her kid standing on top of her with all four feet together, looking at the view.

Her mother used to let her do it. She's not going to say anything.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goatkidback"
SEED = 1562
NAME = "You Can See the Shed From Up Here"
DESCRIPTION = "It's three days old and it's been up on the bucket, and it's been up on the trough. It's been on the dog. It gets on a thing, and it puts all four feet in the space of a saucer, and it looks round, and then it wants the next thing. And it's run out of things. And there's its mother, and she's just standing there. She's only having some hay. So it backs up, and it comes at her sideways, and there's a scrabble, and it's up. It's a bit warm and it moves about, but you can see everything. You can see the shed. You can see the other shed. She's stopped chewing. There's one foot on her shoulder and one in the small of her back, and they're like four little hammers, and it's started to jump. She's got two. The other one's been watching from the bucket. It's working out if there's room."
SUBJECT = "goat kid standing on its mother's back, playing, climbing, farmyard nanny goat with twins"
PARTS = {"nucleus": "Ithadoneowner", "membrane": "Heiscomingdown", "cytoplasm": ("Grain", "even"), "sky": "Dawn"}
ORIGIN = {
    "maker": "living goats, and nothing left to climb",
    "today": "somebody who's three days old",
    "needs": "a yard behind a farm in Cumbria, in the spring",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
YARD, KID, GOAT = W.TEAMS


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


def goat(w):
    P = curve([at(-580, 420, 0), at(-370, 530, 0), at(-20, 570, 0), at(330, 545, 20), at(500, 520, 70)], 545, 760, 20); tube_(w, P, [(0, 96), (0.25, 122), (0.6, 126), (0.88, 122), (1, 100)], "goat", 34, 5, lambda t, f, i, q: W.BLUE if i % 6 == 5 else GOAT, Y)
    c = at(700, 470, 290); N = curve([at(490, 520, 80), at(610, 500, 170), at(680, 480, 240)], 640, 960, 20); tube_(w, N, [(0, 106), (1, 80)], "neck", 28, 13, lambda t, f, i, q: W.BLUE if i % 5 == 4 else GOAT, Z)
    f = W.unit(at(0.42, -0.34, 0.84)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (100, 98, 124), 190, (28, 15, 28), lambda i, d: W.BLUE if abs(d[0]) < 0.2 and d[1] > 0.1 or i % 14 == 0 else GOAT)
    w.part = "muzzle"; w.rod([c + f * (112 + 20 * i) - u * (12 + 4 * i) for i in range(5)], 86, 76, 20, lambda i, *_: W.BLUE if i == 4 else GOAT, taper=lambda t: 1.15 - 0.4 * t)
    for m in (-1, 1):                                                      # she's stopped chewing
        o = W.unit(s * m * 0.80 + u * 0.30 + f * 0.48); w.part = "eye"; w.plate(c + o * 118, o, f, (44, 22, 50), KID); w.plate(c + o * 140, o, f, (14, 17, 34), W.BLUE); w.part = "horn"; w.rod([v for v in [c + u * (94 + 24 * i - 2.4 * i * i) + s * m * (30 + 6 * i) - f * (14 + 20 * i) for i in range(8)] if np.linalg.norm(v) < 1130], 34, 32, 28, lambda i, *_: W.BLUE if i % 3 == 2 else YARD, taper=lambda t: 1.3 - 0.8 * t)
        w.part = "ear"; w.rod([c + s * m * (94 + 23 * i) + u * (14 - 10 * i) - f * 26 for i in range(6)], 56, 18, 23, lambda i, *_: W.BLUE if i == 5 else GOAT, normal=f, taper=lambda t: 0.6 + 0.9 * math.sin(math.pi * t))
        for x0, x1 in ((380, 560), (-470, -620)):
            A = curve([at(x0, 440, 100 * m), at(x1, 180, 150 * m), at(x1 + 30, -140, 160 * m), at(x1, -430, 170 * m), at(x1, -640, 170 * m)], 510, 900, 21); tube_(w, A, [(0, 108), (0.3, 66), (0.5, 48), (0.55, 54), (0.92, 38), (1, 50)], "leg", 26, 4, lambda t, f1, i, q: YARD if t > 0.95 else W.BLUE if i % 6 == 5 else GOAT, X)
    w.part = "beard"; w.rod([c + f * 120 - u * (92 + 20 * i) for i in range(5)], 44, 26, 20, lambda i, *_: W.BLUE if i == 4 else GOAT, taper=lambda t: 1.2 - 0.8 * t); w.part = "tail"; w.rod([at(-610 - 14 * i, 460 + 24 * i, 0) for i in range(4)], 56, 34, 26, lambda i, *_: W.BLUE if i == 3 else GOAT)


def kid(w, o, f, k, tag):
    """all four feet in the space of a saucer"""
    s = np.cross(Y, f); c = o + Y * k * 1.22; P = curve([c - f * k * 0.52, c + Y * k * 0.05, c + f * k * 0.46 + Y * k * 0.02], 500, 1090, 16); tube_(w, P, [(0, k * 0.22), (0.4, k * 0.33), (1, k * 0.26)], tag, k * 0.17, 20, lambda t, g, i, q: W.BLUE if i % 5 == 4 else KID, Y)
    h = c + f * k * 0.80 + Y * k * 0.40; w.part = tag + "neck"; w.rod([c + f * k * (0.46 + 0.08 * i) + Y * k * (0.10 + 0.09 * i) for i in range(4)], k * 0.32, k * 0.32, k * 0.13, KID); w.part = tag + "head"; ball(w, h, (s, Y, f), (k * 0.24, k * 0.23, k * 0.30), 34, (k * 0.16, 14, k * 0.16), lambda i, d: W.BLUE if abs(d[0]) < 0.25 and d[1] > 0.1 else KID)
    w.rod([h + f * k * (0.30 + 0.10 * i) - Y * k * 0.04 for i in range(3)], k * 0.22, k * 0.19, k * 0.10, lambda i, *_: W.BLUE if i == 2 else KID)
    for m in (-1, 1):
        w.part = tag + "ear"; w.rod([hold(h + s * m * k * (0.24 + 0.11 * i) + Y * k * (0.06 - 0.02 * i) - f * k * 0.06, 484, 1130) for i in range(4)], k * 0.18, 14, k * 0.12, lambda i, *_: W.BLUE if i == 3 else KID, normal=f); w.part = tag + "eye"; w.plate(h + s * m * k * 0.25 + Y * k * 0.07 + f * k * 0.12, s * m, f, (k * 0.11, 18, k * 0.13), W.BLUE); w.part = tag + "horn"; w.rod([hold(h + Y * k * (0.25 + 0.09 * i) + s * m * k * 0.09, 484, 1130) for i in range(2)], k * 0.09, k * 0.09, k * 0.09, YARD)
        for e in (-1, 1):
            w.part = tag + "leg"; w.rod([c + f * k * e * (0.40 - 0.045 * i) + s * m * k * (0.17 - 0.008 * i) - Y * k * (0.30 + 0.145 * i) for i in range(6)], k * 0.13, k * 0.12, k * 0.14, lambda i, *_: YARD if i == 5 else W.BLUE if i == 2 else KID)
    w.part = tag + "tail"; w.rod([c - f * k * (0.56 + 0.05 * i) + Y * k * (0.18 + 0.11 * i) for i in range(3)], k * 0.13, k * 0.09, k * 0.12, KID)


def yard(w):
    kid(w, at(-20, 838, 40), W.unit(at(0.90, 0, 0.44)), 168, "kid") if False else kid(w, at(-60, 700, 20), W.unit(at(0.92, 0, 0.39)), 200, "kid")
    b = at(150, -650, 640)                                                 # the other one's been watching from the bucket
    for j in range(5):
        for i in range(18):
            a = i / 18 * math.tau; r = 84 + 9 * j; o = at(math.cos(a), 0, math.sin(a)); w.part = "bucket"; p = b + o * r + Y * (34 * j - 136)
            if np.linalg.norm(p) < 1100:
                w.plate(p, o, Y, (math.tau * r / 18 * 0.86, 14, 30), W.BLUE if j in (1, 4) else YARD)
    kid(w, b + Y * 20, W.unit(at(-0.75, 0, 0.66)), 165, "twin")
    for i in range(340):
        a = i * W.GOLDEN; r = 740 * math.sqrt((i + 0.5) / 340); p = at(r * math.cos(a), -800, r * math.sin(a)); g = 2.2 * a; w.part = "yard"
        if np.linalg.norm(p) < 1098:
            w.plate(p, W.unit(at(0.12 * math.cos(g), 1, 0.12 * math.sin(g))), at(math.cos(g), 0, math.sin(g)), (52, 9, 56), W.BLUE if i % 11 == 0 else YARD)


def build(w):
    goat(w)
    yard(w)
    B.first(w, "eye", "horn", "ear", "beard", "muzzle", "head", "neck", "leg", "tail", "goat", "kideye", "kidear", "kidhorn", "kidhead", "kidneck", "kidleg", "kid", "kidtail", "twineye", "twinear", "twinhorn", "twinhead", "twinneck", "twinleg", "twin", "twintail", "bucket", "yard")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "kid": {"pos": at(420, 1000, 900).tolist(), "target": at(60, 860, 60).tolist(), "fov": 76},
    "face": {"pos": at(900, 460, 1010).tolist(), "target": at(680, 440, 300).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Bee", "Time"), ("Mouse", "Charge"), ("Butterfly", "Space"))]
HIVES = []
