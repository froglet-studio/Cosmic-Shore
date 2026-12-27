"""A bonobo sitting by the core with a stick held out to it, and the core is a fire he's lit himself.

It's true. He put it out afterwards, too.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "kanzifire"
SEED = 1529
NAME = "He Likes His Done on Both Sides"
DESCRIPTION = "He's got some matches out of somebody's bag. You'd say something, but he's already gone off for the sticks. He breaks them, he does it over his knee, he puts the little ones at the bottom, and then he strikes the match away from himself, like you're told to, and holds it there till it's caught. And he sits down. He's a bonobo. He's got a frying pan, but tonight it's marshmallows, so he puts one on the end of a stick, and he holds it out, and he doesn't put it in the fire. That's what everybody else does. He holds it next to it, and turns it. It takes a while. He'd seen a film when he was small about some people looking after a fire, and he watched it hundreds of times. His name was Kanzi. When he's finished he gets a bottle of water, and pours it on, and has a look to see if it's gone out."
SUBJECT = "Kanzi the bonobo lighting a fire and toasting marshmallows."
PARTS = {"nucleus": "Hydrant", "membrane": "Firestation", "cytoplasm": ("Fetch", "even"), "sky": "Firebreathers"}
ORIGIN = {
    "maker": "living bonobos, and somewhere they're allowed a fire",
    "today": "somebody who'd seen the film",
    "needs": "a clearing in the woods at teatime",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FIRE, WOOD, BONOBO = W.TEAMS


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


def bonobo(w):
    P = curve([at(640, -520, -60), at(810, -260, -40), at(800, 90, 0), at(700, 360, 40), at(640, 460, 60)], 720, 900, 21); tube_(w, P, [(0, 196), (0.35, 206), (0.75, 176), (1, 104)], "bonobo", 35, 14, lambda t, f, i, q: W.BLUE if i % 7 == 6 else BONOBO, Z)
    c = at(590, 600, 130); f = W.unit(at(-0.66, -0.26, 0.71)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (136, 142, 138), 230, (31, 15, 31), lambda i, d: W.BLUE if i % 14 == 0 else FIRE if d[2] > 0.62 and d[1] < 0.5 else BONOBO)
    w.part = "muzzle"; ball(w, c + f * 118 - u * 58, (s, u, f), (82, 58, 66), 76, (26, 15, 26), lambda i, d: FIRE); w.part = "mouth"; w.rod([c + f * 190 + s * 22 * i - u * (70 - 3 * i * i) for i in range(-2, 3)], 17, 22, 22, W.BLUE, normal=f)
    for m in (-1, 1):
        o = W.unit(s * m * 0.36 + u * 0.16 + f * 0.92); w.part = "eye"; w.plate(c + o * 154, o, u, (38, 24, 28), BONOBO); w.plate(c + o * 176, o, u, (18, 17, 18), W.BLUE); w.part = "brow"; w.rod([c + o * 160 + u * 42 + s * m * 21 * (i - 1.5) for i in range(5)], 24, 34, 21, BONOBO, normal=o); w.part = "ear"
        for i in range(8):
            a = i / 8 * math.tau; w.plate(c + s * m * 164 + (u * math.cos(a) + f * math.sin(a)) * 34, s * m, u * math.cos(a) + f * math.sin(a), (25, 17, 30), W.BLUE if i == 0 else FIRE)
        w.part = "hair"                                                    # with a parting
        for i in range(5):
            V = [c + u * (118 + 6 * j) + s * m * (24 + 30 * j) - f * (30 * i - 40) for j in range(5)]; w.rod([v - u * 2.6 * j * j for j, v in enumerate(V)], 26, 15, 30, lambda j, *_: W.BLUE if j == 4 else BONOBO, normal=u)
    for K, hand in (([(700, 330, 190), (690, 60, 380), (560, -120, 500), (430, -60, 560)], 1), ([(720, 300, -150), (640, 60, 90), (600, -240, 330), (560, -400, 400)], 0)):
        A = curve([at(*p) for p in K], 520, 900, 21); tube_(w, A, [(0, 108), (0.5, 78), (1, 56)], "arm", 28, 14, lambda t, f1, i, q: FIRE if t > 0.88 else W.BLUE if i % 6 == 5 else BONOBO, Z)
        if hand:                                                           # he holds it next to it, and turns it
            e = A[-1]; tip = at(-330, 330, 560); d = W.unit(tip - e); L = np.linalg.norm(tip - e); w.part = "stick"; w.rod([hold(e + d * 27 * i, 484, 1100) for i in range(-3, int(L / 27) + 1)], 22, 22, 27, lambda i, *_: W.BLUE if i % 7 == 6 else WOOD); w.part = "mallow"; ball(w, hold(tip + d * 40, 560, 1100), (X, Y, Z), (62, 54, 58), 70, (25, 18, 25), lambda i, d_: W.BLUE if d_[1] < -0.2 else FIRE)
    for K in ([(700, -560, 150), (520, -400, 420), (420, -700, 480), (330, -740, 560)], [(640, -600, -170), (420, -640, -60), (240, -700, 330)]):
        L = curve([at(*p) for p in K], 560, 960, 21); tube_(w, L, [(0, 130), (0.5, 88), (1, 58)], "leg", 30, 14, lambda t, f1, i, q: FIRE if t > 0.88 else W.BLUE if i % 6 == 5 else BONOBO, Z)


def fire(w):
    for q in range(12):                                                    # the little ones at the bottom
        a = q / 12 * math.tau + 0.15; o = at(math.cos(a), 0, math.sin(a)); V = [o * (690 - 24 * i) + Y * (-700 + 31 * i) for i in range(17)]; V = [v for v in V if 490 < np.linalg.norm(v) < 1050]; w.part = "log"
        w.rod(V, 62, 58, 38, lambda i, *_: W.BLUE if i in (0, len(V) - 1) else WOOD)
    for q in range(26):                                                    # till it's caught
        a = q * W.GOLDEN; o = at(math.cos(a), 0, math.sin(a)); H = 13 + int(10 * ((q * 0.7549) % 1)); V = [o * (520 + 60 * math.sin(math.pi * i / H) - 7.0 * i + 24 * math.sin(0.8 * i + q)) + at(-math.sin(a), 0, math.cos(a)) * 30 * math.sin(0.5 * i + 2 * q) + Y * (-330 + 48 * i) for i in range(H)]; V = [v for v in V if 484 < np.linalg.norm(v) < 1090]; w.part = "flame"
        if len(V) > 3 and not (o @ Z > 0.05 or o @ X > 0.8):
            w.rod(V, 78, 17, 48, lambda i, *_: W.BLUE if i == len(V) - 1 or i % 6 == 5 else FIRE, normal=o, taper=lambda t: 0.5 + 1.0 * math.sin(math.pi * min(1, 0.2 + 0.85 * t)) - 0.3 * t)


def clearing(w):
    for i in range(420):
        a = i * W.GOLDEN; r = 48 * math.sqrt(i + 1); p = at(r * math.cos(a), -800 - 0.00012 * r * r, r * math.sin(a)); w.part = "ground"
        if np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(Y + at(math.sin(3 * i), 0, math.cos(2 * i)) * 0.12), at(math.cos(3 * i), 0, math.sin(3 * i)), (68, 10, 58), W.BLUE if i % 10 == 0 else WOOD)
    for i in range(8):                                                     # a bottle of water
        for k in range(8):
            a = k / 8 * math.tau; r = 52 if i < 6 else 26; w.part = "bottle"; p = at(-590 + r * math.cos(a), -760 + 28 * i, 420 + r * math.sin(a))
            if np.linalg.norm(p) < 1096:
                w.plate(p, at(math.cos(a), 0, math.sin(a)), Y, (math.tau * r / 8 * 0.85, 15, 25), W.BLUE if i < 4 else FIRE)


def build(w):
    bonobo(w)
    fire(w)
    clearing(w)
    B.first(w, "eye", "mouth", "muzzle", "brow", "ear", "hair", "mallow", "stick", "head", "arm", "leg", "bonobo", "bottle", "log", "flame", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(180, 700, 1080).tolist(), "target": at(560, 560, 160).tolist(), "fov": 74},
    "mallow": {"pos": at(-560, 560, 1040).tolist(), "target": at(-260, 260, 460).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Mouse", "Time"), ("Beetle", "Charge"), ("TreeFrog", "Space"))]
HIVES = []
