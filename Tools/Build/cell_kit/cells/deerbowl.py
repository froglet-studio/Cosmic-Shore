"""A roe deer on lane six with its legs going four ways, over the core, which is the ball.

She's come in the side. She hasn't got the shoes.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "deerbowl"
SEED = 1697
NAME = "Nobody Told Her About the Shoes"
DESCRIPTION = "It's half past nine at the bowling, it's nearly empty. There's a birthday on two and there's a man on his own on nine. And the door goes, and nobody comes in. And then there's this noise. It's a deer. She's come in at the side because it was open and it was warm, and she's got on to lane six. Well, they polish it. They do it twice a day, there's a machine. And she's put one foot on, and that's gone. And she's put another one on to help, and that's gone and all. So she's stood there with one leg in Leeds and one leg in Hull, and she's not falling over and she's not standing up. And she's looking at the pins. And there's a ball coming back. It comes up out of the hole and it goes rumble rumble rumble, and she's looked at that. And she's gone, all four at once, like a table. She slid the whole way down. She got nine. The man on his own put his hand up. He said, she's got another go."
SUBJECT = "A roe deer, Capreolus capreolus, that has wandered into a ten-pin bowling alley, slipping with its legs splayed on the polished lane in front of the pins."
PARTS = {"nucleus": "Whoturnsthemoff", "membrane": "Topfloorfront", "cytoplasm": ("Star", "even"), "sky": "Lanterns"}
ORIGIN = {
    "maker": "a living roe deer, and a floor that gets polished twice a day",
    "today": "a man on his own on lane nine",
    "needs": "a bowling alley, at half past nine on a Thursday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POLISH, LANE, DEER = W.TEAMS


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


def deer(w):
    P = curve([at(-470, 520, 60), at(-240, 640, 80), at(120, 640, 100), at(360, 560, 150)], 560, 760, 21); tube_(w, P, [(0, 112), (0.3, 142), (0.75, 138), (1, 118)], "deer", 38, 20, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 23 == 0 else DEER, Z)
    N = curve([at(400, 610, 170), at(510, 740, 230), at(540, 830, 290)], 620, 1040, 21); tube_(w, N, [(0, 104), (1, 70)], "neck", 34, 22, lambda t, f, i, q: W.BLUE if i % 4 == 3 else DEER, Z)
    c = at(530, 850, 340) * 0.99; f = W.unit(at(0.26, -0.24, 0.93)); s, u = hd(w, c, f, (90, 90, 104), 170, (31, 26, 31), lambda i, d: W.BLUE if i % 13 == 0 else DEER); w.part = "nose"; w.rod([hold(c + f * (92 + 18 * k) - u * (18 + 9 * k), 500, 1118) for k in range(5)], 66, 60, 20, lambda k, *_: LANE if k == 4 else W.BLUE if k == 3 else DEER, taper=lambda t: 1.15 - 0.45 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 74 + u * 26 + f * 50, W.unit(s * m + f * 0.7), u, 46, LANE); w.part = "ear"; rd(w, [c + s * m * (76 + 24 * k) + u * (50 + 13 * k) for k in range(8)], 70, 28, 25, lambda k, *_: W.BLUE if k in (3, 4) else DEER, normal=f, taper=lambda t: 0.75 + 0.7 * math.sin(3.0 * t))
        for x0, x1, z0 in ((-420, -520, 60), (350, 430, 130)):             # one leg in Leeds and one leg in Hull
            L = curve([at(x0, 480, z0 + 64 * m), at(x1 - 24, 190, z0 + 90 * m), at(x1 * 1.28, -110, z0 + 110 * m), at(x1 * (1.62 + 0.12 * m), -540, z0 + 170 * m)], 490, 900, 22); w.part = "leg"; w.rod(list(L), 62, 58, 22, lambda k, *_: LANE if k > len(L) - 4 else W.BLUE if k % 9 == 8 else DEER, taper=lambda t: 1.45 - 0.75 * math.sqrt(t))
    w.part = "scut"; ball(w, at(-590, 560, 60), (X, Y, Z), (46, 60, 50), 34, (28, 28, 28), lambda i, d: W.BLUE)


def alley(w):
    for q in range(9):                                                     # he went for the door, and it wasn't the door
        x = (-820, -640, -500, 500, 640, 820, -730, 730, 0)[q]; z = -470 if q < 6 else -620; g = (0.9 if q % 3 == 1 else 0.12) * (1 if x < 0 else -1); d = at(math.sin(g), math.cos(g), 0); b = at(x, -420, z)
        for k in range(12):
            r = 34 + 40 * math.sin(0.55 + 0.33 * k) ** 2 * (1 if k < 7 else 0.55) + (20 if k > 9 else 0); n = max(7, int(math.tau * r / 34)); w.part = "pin"
            for a in range(n):
                t = a / n * math.tau; o = W.unit(np.cross(d, Z)) * math.cos(t) + Z * math.sin(t); p = b + d * 38 * k + o * r
                if 510 < np.linalg.norm(p) < 1104:
                    w.plate(p, o, d, (math.tau * r / n * 0.86, 28, 35), W.BLUE if k in (7, 8) else LANE)
    for i in range(-11, 12):
        for j in range(-13, 14):
            x = 78 * i; p = at(x, -640 - (46 if abs(i) in (4, 5) else 0), 80 * j); w.part = "gutter" if abs(i) in (4, 5) else "lane"
            if 500 < np.linalg.norm(p) < 1100:
                w.plate(p, Y, X, (73, 13, 75), W.BLUE if j == 6 or abs(i) == 3 and j % 2 else LANE if abs(i) in (4, 5) else POLISH)
    for i in range(-8, 9):                                                 # there's the screen, and it's still got her score on it
        for j in range(4):
            p = at(74 * i, 860 - 66 * j, -560); w.part = "screen"
            if 520 < np.linalg.norm(p) < 1104:
                w.plate(p, Z, Y, (69, 24, 61), W.BLUE if (i * i + 3 * j) % 7 == 0 else POLISH)
    for q, (x, z) in enumerate(((-740, 560), (-520, 760), (600, 700), (790, 470))):
        man_(w, at(x, -640, z), 330, W.unit(at(-x, 700, -z)), POLISH if q % 2 else LANE, DEER, "man")


def build(w):
    deer(w)
    alley(w)
    B.first(w, "eye", "nose", "ear", "head", "neck", "leg", "deer", "scut", "pin", "screen", "manface", "man", "gutter", "lane")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(760, 760, 1160).tolist(), "target": at(400, 640, 240).tolist(), "fov": 78},
    "pins": {"pos": at(-420, -260, 1120).tolist(), "target": at(-140, -120, -300).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Moth", "Time"), ("Mouse", "Charge"), ("Swallow", "Space"))]
HIVES = []
