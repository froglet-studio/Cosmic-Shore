"""The middle of a very small aeroplane with a big turtle strapped into it, going over the core.

She's got the seat by the door. She's got a blanket.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "turtleflight"
SEED = 1682
NAME = "She Has Been Told Not to Touch Anything"
DESCRIPTION = "She's a loggerhead. She's meant to be in Mexico. And there's a current goes up past there, and she'd got on it, and it's very nice, it's warm, and it goes to Wales. And then it isn't warm. So there's somebody walking a dog on a beach in January, and there's a turtle, she's stopped. They go all slow, they just switch off. And you mustn't put them on the radiator. You do a degree a day. So she's had six months in a paddling pool at an aquarium, she's had squid, they've done her a birthday. And now she's right. And there's some people who've got little planes, they do it at the weekend, they do turtles. She's in a box with a towel on her. There's cream on her shell. And it's nine hours. She's been a month going one way and it's nine hours. And they put her down on the sand and she has a look, and it's the right one, it smells right. And off she goes. She didn't look round. They never do."
SUBJECT = "A cold-stunned loggerhead sea turtle, Caretta caretta, flown home to warm water by volunteer pilots in a small light aircraft after months at an aquarium."
PARTS = {"nucleus": "Homedelivery", "membrane": "Geese", "cytoplasm": ("Drop", "even"), "sky": "Ithoughtitwasfifty"}
ORIGIN = {
    "maker": "a living loggerhead turtle, and somebody with a small aeroplane",
    "today": "somebody walking a dog",
    "needs": "nine thousand feet over the sea, going south",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, PLANE, TURTLE = W.TEAMS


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


def turtle(w):
    c = at(40, 640, 170); A = np.array([430, 170, 300])                    # there's cream on her shell
    for i, d in enumerate(W.fibonacci(620)):
        g = np.array([d @ X, d @ Y, d @ Z])
        p = c + at(*(g * A)); n = W.unit(at(*(g / A)))
        if np.linalg.norm(p) < 494 or g[1] < -0.35:
            continue
        hx = min(abs(((p - c) @ X / 150) % 1 - 0.5), abs(((p - c) @ Z / 130 + 0.25) % 1 - 0.5)); w.part = "shell"; w.plate(p + n * (14 if hx > 0.09 else 0), n, W.unit(X + Z * 0.01), (42, 29, 42), W.BLUE if hx < 0.09 else TURTLE)
    for i in range(38):
        a = i / 38 * math.tau; p = c + at(452 * math.cos(a), -26, 322 * math.sin(a)); w.part = "rim"
        if 494 < np.linalg.norm(p) < 1110:
            w.plate(p, W.unit(at(math.cos(a), 0.6, math.sin(a))), Y, (60, 26, 58), W.BLUE if i % 3 == 0 else PLANE)
    N = curve([at(-380, 620, 260), at(-500, 610, 330), at(-580, 600, 380)], 600, 1000, 20); tube_(w, N, [(0, 96), (1, 86)], "neck", 32, 16, lambda t, f, i, q: W.BLUE if i % 3 == 2 else TURTLE, Z)
    h = at(-660, 590, 440); f = W.unit(at(-0.72, -0.12, 0.68)); s, u = hd(w, h, f, (110, 104, 134), 200, (33, 30, 33), lambda i, d: W.BLUE if (i // 2) % 6 == 0 else TURTLE); w.part = "bill"; rd(w, [h + f * (126 + 21 * k) - u * (14 + 12 * k) for k in range(3)], 84, 66, 21, PLANE, normal=u, taper=lambda t: 1.1 - 0.5 * t)
    for m in (-1, 1):
        eye_(w, h + s * m * 92 + u * 34 + f * 58, W.unit(s * m + f * 0.6), u, 48, SEA)
    for x0, z0, V, wd in ((-230, 420, (-130, -230, 60), 150), (-260, -40, (-160, -160, -130), 150), (400, 330, (190, -110, 50), 100), (400, 10, (190, -110, -60), 100)):
        d = W.unit(at(*V)); w.part = "flipper"; n = 14 if wd > 120 else 8; rd(w, [at(x0, 590, z0) + d * 29 * k - Y * 0.7 * k * k for k in range(n)], wd, 52, 29, lambda k, *_: W.BLUE if k % 4 == 3 else TURTLE, normal=W.unit(np.cross(d, X) + Y * 0.2) if abs(d @ X) < 0.8 else Z, taper=lambda t: 1.1 - 0.6 * t * t)
    for x in (-140, 200):                                                  # she's strapped in
        w.part = "belt"; rd(w, [at(x, 640 + 204 * math.sin(a), 170 + 336 * math.cos(a)) for a in np.linspace(0.05, 3.0, 26)], 44, 26, 38, lambda k, *_: W.BLUE if k % 6 == 0 else SEA)


def plane(w):
    for q, x in enumerate((-820, -560, -280, 0, 280, 560, 820)):           # they've got little planes
        r = 900 - 0.00030 * x * x
        for i in range(40):
            a = math.radians(152 + 236 * i / 39); o = at(0, math.sin(a), math.cos(a)); p = at(x, 40, -20) + o * r; w.part = "rib"
            if 520 < np.linalg.norm(p) < 1106 and not (p @ Z > 360 and p @ Y > -420):
                w.plate(p, o, X, (62, 12, 80), W.BLUE if i % 7 == 0 else PLANE)
    for i in range(-11, 12):
        for j in range(-5, 7):
            p = at(74 * i, -520, 74 * j)
            if np.linalg.norm(p) < 1090:
                w.part = "floor"; w.plate(p, Y, X, (69, 9, 69), W.BLUE if i % 4 == 0 else PLANE)
    c = at(-930, 60, 130)                                                  # and it's nine hours
    for g in range(3):
        a = math.radians(20 + 120 * g); w.part = "blade"; d = at(0.10, math.sin(a), math.cos(a)); rd(w, [c + d * (70 + 44 * k) for k in range(8)], 84, 24, 42, lambda k, *_: W.BLUE if k == 7 else PLANE, normal=W.unit(X + Y * 0.3), taper=lambda t: 0.8 + 0.4 * math.sin(3 * t))
    w.part = "hub"; ball(w, c - X * 10, (X, Y, Z), (70, 58, 58), 44, (28, 20, 28), lambda i, d: W.BLUE if i % 4 == 0 else SEA)
    man_(w, at(740, -480, 380), 330, W.unit(at(-0.7, 0.2, 0.7)), SEA, TURTLE, "man")
    for i in range(620):
        a = i * W.GOLDEN; r = 860 * math.sqrt((i + 0.5) / 620); p = at(r * math.cos(a), -800 + 18 * math.sin(r / 50 + 2 * a), r * math.sin(a)); w.part = "sea"
        if np.linalg.norm(p) < 1104:
            w.plate(p, Y, X, (56, 13, 56), W.BLUE if math.sin(r / 50 + 2 * a) > 0.8 else SEA)


def build(w):
    turtle(w)
    plane(w)
    B.first(w, "eye", "bill", "belt", "head", "neck", "rim", "flipper", "shell", "hub", "blade", "manface", "man", "floor", "rib", "sea")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-900, 620, 1080).tolist(), "target": at(-420, 600, 240).tolist(), "fov": 80},
    "top": {"pos": at(420, 1000, 800).tolist(), "target": at(20, 620, 170).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Tern", "Time"), ("Crab", "Charge"), ("Minnow", "Space"))]
HIVES = []
