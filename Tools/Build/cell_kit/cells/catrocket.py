"""A cat in a rocket, sat up in the front of it with a paw on each side of the core.

She's not frightened. She's cross.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "catrocket"
SEED = 1718
NAME = "She Was the Only One Who Didn't Put Weight On"
DESCRIPTION = "It's France, and it's 1963, and they've got a rocket. And they want somebody to go in it. And they've got fourteen cats. And they've had them all going round and round, and they've had them in the box with the noise on, and most of them have just eaten. They've got too fat for the seat. And there's a little black and white one. She was off the street in Paris. And she's sat there and she's looked at them. So it's her. And they've put her in the front and they've done her straps up, and it's gone off, and she's gone up a hundred miles. She's gone where there isn't any up. She'd five minutes of it. She was the first one. And there's a parachute, and it's come down, and they've run across the sand and they've got the door open. And she's looked at them. It was the same look."
SUBJECT = "Felicette, the first cat in space, strapped in the nose cone of a sounding rocket"
PARTS = {"nucleus": "Armillary", "membrane": "Firstclasspost", "cytoplasm": ("Spark", "streams"), "sky": "Inorderoftail"}
ORIGIN = {
    "maker": "a living cat, a small black and white one",
    "today": "fourteen people in white coats",
    "needs": "the Sahara, on the eighteenth of October 1963",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROCKET, FIRE, CAT = W.TEAMS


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


def rd(w, V, *a, **k):
    """a rod through the points that are inside the world"""
    V = [v for v in V if 484 < np.linalg.norm(v) < 1125]
    if len(V) > 1:
        w.rod(V, *a, **k)


def flier(w, c, f, n, k, col, tip, tag, flap=0.0):
    """a bird on the wing, seen flat: c its middle, f where it goes, n the side that faces you"""
    s = np.cross(n, f); P = curve([c - f * k * 0.50, c - f * k * 0.1, c + f * k * 0.35, c + f * k * 0.62], 500, 1100, max(13, k * 0.13)); tube_(w, P, [(0, k * 0.07), (0.4, k * 0.19), (0.75, k * 0.13), (1, k * 0.07)], tag, k * 0.13, 13, lambda t, g, i, q: W.BLUE if i % 4 == 3 else col, n)
    h = c + f * k * 0.74; w.part = tag + "head"; ball(w, h, (s, n, f), (k * 0.10, k * 0.10, k * 0.13), 22, (k * 0.09, 13, k * 0.09), lambda i, d: tip); w.part = tag + "bill"; rd(w, [h + f * k * (0.15 + 0.08 * i) for i in range(2)], k * 0.07, k * 0.06, k * 0.08, W.BLUE)
    for m in (-1, 1):
        for i in range(1, 8):
            t = i / 7; b = c + s * m * k * (0.12 + 0.95 * t) + f * k * (0.22 + 0.10 * math.sin(math.pi * t) - 0.26 * t * t) + n * flap * k * t; L = 3 if t < 0.8 else 2
            for j in range(L):
                p = b - f * k * 0.17 * j; w.part = tag + "wing"
                if 484 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(n - s * m * flap), f, (k * 0.125, 13, k * 0.15), W.BLUE if j == L - 1 and i % 2 else tip if t > 0.8 else col)
    for j in (-1, 0, 1):
        w.part = tag + "tail"; rd(w, [c - f * k * (0.55 + 0.11 * i) + s * j * k * (0.05 + 0.04 * i) for i in range(3)], k * 0.09, 13, k * 0.10, lambda i, *_: W.BLUE if i == 2 else col, normal=n)


def eye_(w, c, o, u, k, dark, tag="eye"):
    w.part = tag; w.plate(c, o, u, (k, 22, k), dark); w.plate(c + o * 22, o, u, (k * 0.5, 17, k * 0.5), W.BLUE)


def disc_(w, c, n, r, col, tag, m=10, th=14):
    """a flat round of two rows"""
    g = W.unit(np.cross(n, Y + X * 0.013)); h = np.cross(g, n); w.part = tag
    for rr, k in ((0.72, m), (0.28, max(4, m // 3))):
        for i in range(k):
            e = i / k * math.tau; o = g * math.cos(e) + h * math.sin(e); p = c + o * r * rr
            if 484 < np.linalg.norm(p) < 1135:
                w.plate(p, n, o, (math.tau * r * rr / k * 0.88, th, r * 0.42), col)


def man_(w, b, k, f, coat, skin, tag):
    """somebody standing: b the hem of the coat, k how tall the coat is, f where they look"""
    s = W.unit(np.cross(Y, f)); n = max(3, int(k / 34))
    for j in range(n):
        t = j / (n - 1); r = k * (0.33 - 0.13 * t)
        m = max(8, int(math.tau * r / 38))
        for i in range(m):
            a = i / m * math.tau; o = s * math.cos(a) + f * math.sin(a); p = b + Y * k * t + o * r; w.part = tag
            if 484 < np.linalg.norm(p) < 1130:
                w.plate(p, o, Y, (math.tau * r / m * 0.86, 20, k / (n - 1) * 0.84), W.BLUE if j == n - 2 and i % 3 == 0 else coat)
    h = b + Y * k * 1.26; w.part = tag + "face"; ball(w, h, (s, Y, f), (k * 0.15, k * 0.18, k * 0.16), 46, (k * 0.09, 17, k * 0.09), lambda i, d: coat if d[1] > 0.35 or d[2] < -0.3 else skin); return h, s


def hd(w, c, f, R, n, k, look, part="head"):
    """a round head that looks along f; gives back its side and its up"""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part; ball(w, c, (s, u, f), R, n, k, look); return s, u


def cat(w):
    c = at(0, 690, 150); f = W.unit(at(0.06, -0.10, 0.99)); s, u = hd(w, c, f, (176, 152, 140), 300, (33, 26, 33), lambda i, d: W.BLUE if abs(d[0]) < 0.10 and d[1] > 0.1 else CAT); w.part = "cheek"
    for m in (-1, 1):
        ball(w, c + f * 132 - u * 52 + s * m * 36, (s, u, f), (40, 34, 34), 26, (24, 24, 24), lambda i, d: W.BLUE); eye_(w, c + s * m * 74 + u * 22 + f * 122, W.unit(f + s * m * 0.25), u, 56, FIRE); w.part = "ear"
        for k in range(5):
            for g in range(5 - k):
                w.plate(c + s * m * (108 + 6 * k) + s * (g - (4 - k) / 2) * 33 + u * (122 + 32 * k), W.unit(f + s * m * 0.1), u, (30, 40, 29), ROCKET if k in (1, 2) and g == (4 - k) // 2 else CAT)
        for g in range(3):
            w.part = "whisker"; rd(w, [c + f * 150 - u * (44 + 6 * g) + s * m * (92 + 25 * k) + u * (g - 1) * 0.8 * 9 * k for k in range(7)], 16, 22, 24, W.BLUE)
        A = curve([at(190 * m, 500, 20), at(420 * m, 330, 160), at(480 * m, 60, 270), at(420 * m, -190, 330)], 530, 800, 21); tube_(w, A, [(0, 78), (1, 66)], "paw", 34, 24, lambda t, f1, i, q: W.BLUE if t > 0.8 else CAT, Z)
        for g in range(3):
            w.part = "toe"; ball(w, at((390 + 38 * g) * m, -260, 380), (X, Y, Z), (22, 26, 24), 10, (24, 26, 24), lambda i, d: W.BLUE)
    w.part = "catnose"; rd(w, [c + f * 168 - u * (12 + 18 * k) for k in range(2)], 34, 26, 18, FIRE); P = curve([at(0, 520, -120), at(0, 330, -400), at(0, -40, -540), at(0, -300, -470)], 520, 800, 21); tube_(w, P, [(0, 140), (1, 220)], "cat", 42, 22, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else CAT, X)
    w.part = "strap"; rd(w, list(curve([at(-300, 400, 260), at(0, 440, 340), at(300, 400, 260)], 510, 800, 22)), 48, 28, 22, lambda k, *_: W.BLUE if k % 5 == 2 else FIRE, normal=Z)


def rocket(w):                                                             # she's gone where there isn't any up
    R = lambda y: 620 * math.sqrt(max(0.0, 1 - ((y + 120) / 1190) ** 2)) if y > -120 else 620
    for j in range(25):
        y = -560 + 66 * j; r = R(y); n = max(5, int(math.tau * r / 62)); w.part = "hull"
        for i in range(n):
            a = i / n * math.tau; p = at(r * math.cos(a), y, r * math.sin(a))
            if p @ Z > 0.36 * r and y < 2000:                       # they've got the door open
                continue
            if 505 < np.linalg.norm(p) < 1104:
                w.plate(p, W.unit(at(math.cos(a), 0.45 * max(0, y + 120) / 900, math.sin(a))), Y, (math.tau * r / n * 0.9, 10, 61), W.BLUE if j % 6 == 3 else ROCKET)
    for m in (-1, 1):
        for i in range(6):
            for j in range(6):
                x = 660 + 46 * i; y = -330 - 46 * j - 44 * i; p = at(x * m, y, 0); w.part = "fin"
                if np.linalg.norm(p) < 1104 and j < 6 - 0.5 * i:
                    w.plate(p, Z, Y, (42, 50, 42), W.BLUE if j == 0 or i == 5 else FIRE)
    for q in range(30):
        a = q * W.GOLDEN; r = 420 * math.sqrt((q + 0.5) / 30); b = at(r * math.cos(a), -660, r * math.sin(a)); w.part = "fire"; rd(w, [b + (Y * -1 + W.unit(at(math.cos(a), 0, math.sin(a))) * 0.25) * 32 * k for k in range(8 + q % 5)], 62, 48, 31, lambda k, *_: W.BLUE if k == 0 else FIRE, taper=lambda t: 1.25 - 0.9 * t)


def build(w):
    cat(w)
    rocket(w)
    B.first(w, "eye", "catnose", "cheek", "ear", "head", "whisker", "toe", "strap", "paw", "cat", "hull", "fin", "fire")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(280, 720, 1180).tolist(), "target": at(0, 560, 140).tolist(), "fov": 80},
    "below": {"pos": at(-420, -560, 1000).tolist(), "target": at(0, -200, 60).tolist(), "fov": 94},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BarrelCactus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Mouse", "Time"), ("Swallow", "Charge"), ("Butterfly", "Space"))]
HIVES = []
