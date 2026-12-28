"""A stork stood over the core pressing the buttons on a telephone.

It's long distance.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "storkphone"
SEED = 1778
NAME = "It Was Him Who Got the Bill"
DESCRIPTION = "There's some people in Poland and they've put a little tracker on a stork, to see where he goes. He's called Kajtek. And it's got a sim card in it, so he can say. And he's gone. He's gone over Turkey, he's gone over all of that, he's got to the Sudan, and he's walked about for a bit, and it's stopped. So they thought, well, that's that, poor lad. And then there's a telephone bill come. It's for two thousand pounds. It was twenty hours. And they've looked at it, and it's every evening, it's a man ringing his cousin. Somebody had found it and had it out and put it in his own. But I like to think it was him. I like to think he got there and it was warm and he thought, I'll just let them know. And then he thought of some other people."
SUBJECT = "Kajtek the white stork whose tracker sim card ran up a phone bill in Sudan"
PARTS = {"nucleus": "Itcanwait", "membrane": "Onelegtogo", "cytoplasm": ("Feather", "even"), "sky": "Afterglow"}
ORIGIN = {
    "maker": "a living stork with a sim card",
    "today": "some people in Poland with a bill",
    "needs": "a river bank in the Sudan, in the evening",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PHONE, RIVER, STORK = W.TEAMS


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


def slab(w, tag, c, a, b, na, nb, ph, look, th=22):
    """a flat piece, na by nb plates, a and b its two edges"""
    A, C = W.unit(a), W.unit(b); la, lb = np.linalg.norm(a) / na, np.linalg.norm(b) / nb; n = np.cross(A, C)
    for i in range(na):
        for j in range(nb):
            p = c + A * la * (i + 0.5 - na / 2) + C * lb * (j + 0.5 - nb / 2); w.part = tag
            if ph(p) and 500 < np.linalg.norm(p) < 1104:
                w.plate(p, n, C, (la * 0.92, th, lb * 0.92), look(i, j))


ANY = lambda p: True

def lump(w, c, s, u, f, R, n, k, look, tag, th=24):
    w.part = tag; ball(w, c, (s, u, f), R, n, (k, th, k), look)


def stork(w):
    P = curve([at(-560, 480, 60), at(-380, 600, 70), at(0, 650, 90), at(340, 610, 110)], 590, 900, 20); tube_(w, P, [(0, 44), (0.35, 182), (0.75, 180), (1, 120)], "body", 40, 26, lambda t, f, i, q: W.BLUE if t < 0.32 or (3 * i + 5 * q) % 31 == 0 else STORK, Z)
    N = curve([at(370, 640, 130), at(500, 780, 170), at(640, 790, 210), at(720, 690, 240)], 600, 1060, 18); tube_(w, N, [(0, 96), (0.4, 62), (1, 58)], "neck", 32, 25, lambda t, f, i, q: W.BLUE if i % 7 == 6 else STORK, Z)
    c = at(745, 640, 260); f = W.unit(at(0.22, -0.90, 0.30)); s, u = hd(w, c, f, (84, 88, 104), 120, (30, 25, 30), lambda i, d: STORK)
    for m in (-1, 1):
        eye_(w, c + s * m * 76 + f * 26 + Z * 20, W.unit(s * m + Z * 0.8), f, 46, PHONE)
    for m in (0, 1):                                                       # it's got to be careful, they're little buttons
        w.part = "bill"; rd(w, [c + f * (104 + 32 * k) + Z * (22 - 44 * m) for k in range(12 - m)], 62, 40, 30, lambda k, *_: W.BLUE if k % 4 == 3 else RIVER, taper=lambda t: 1.2 - 0.85 * t)
    for r in range(8):
        w.part = "wing"; rd(w, [at(240 - 62 * k - 12 * r, 740 - 6 * k - 34 * r - 0.8 * k * k, 285 - 3 * r) for k in range(12 - r)], 34, 26, 58, lambda k, *_, r=r: W.BLUE if r > 3 or k > 7 else STORK, normal=Z)
    for x, z in ((-150, 440), (190, -430)):
        w.part = "leg"; rd(w, [at(x - 340 if x < 0 else x + 330, 430 - 31 * k, z * 0.4) for k in range(38)], 46, 46, 30, lambda k, *_: W.BLUE if k in (17, 18, 19) else RIVER)
        b = at(x - 340 if x < 0 else x + 330, -745, z * 0.4)
        for g in range(4):
            a = (-0.6, 0.0, 0.6, math.pi)[g]; d = X * math.cos(a) + Z * math.sin(a); w.part = "toe"; rd(w, [b + d * (34 + 28 * k) for k in range(5 if g < 3 else 3)], 32, 32, 27, RIVER)


def phone(w):
    c = at(830, -60, 250); a = W.unit(X * 0.94 - Y * 0.1 + Z * -0.3); b = W.unit(Y - a * (Y @ a)); n = W.unit(np.cross(a, b))
    slab(w, "phone", c - n * 40, a * 300, b * 640, 6, 12, ANY, lambda i, j: PHONE, 46)
    slab(w, "screen", c + b * 170, a * 210, b * 170, 5, 4, ANY, lambda i, j: W.BLUE, 30)
    for j in range(4):
        for i in range(3):
            w.part = "key"; w.plate(c + a * 76 * (i - 1) - b * (6 + 66 * j), n, b, (58, 36, 44), W.BLUE if (i, j) != (1, 1) else STORK)
    w.part = "aerial"; rd(w, [c + a * 116 + b * (340 + 30 * k) - n * 40 for k in range(4)], 38, 38, 29, lambda k, *_: W.BLUE if k == 3 else PHONE)
    for r in range(4):                                                     # and off it goes, to Poland
        R = 170 + 80 * r
        for i in range(5 + 2 * r):
            t = math.radians(150 + (i - (4 + 2 * r) / 2) * 15); p = at(-560 + R * math.cos(t), -80 + R * math.sin(t), -120); w.part = "ring"
            if 500 < np.linalg.norm(p) < 1110:
                w.plate(p, Z, X * math.cos(t) + Y * math.sin(t), (R * 0.26 * 0.92, 40, 34), PHONE)


def river(w):
    slab(w, "bank", at(0, -800, 30), X * 1500, Z * 1000, 21, 14, ANY, lambda i, j: W.BLUE if (i + 2 * j) % 9 == 0 else RIVER, 12)
    for q in range(26):
        x = 1300 * ((q * 0.618) % 1) - 650; z = 760 * ((q * 0.7549) % 1) - 340; w.part = "reed"; rd(w, [at(x + 3 * k * k, -760 + 34 * k, z) for k in range(4 + q % 4)], 22, 26, 33, lambda k, *_: W.BLUE if k > 4 else PHONE)
    for x, h in ((-700, 5), (-400, 6)):                                    # there's some of those out there, they're smaller
        for j in range(h):
            for i in range(h - j):
                w.part = "pyramid"; w.plate(at(x + 56 * (i - (h - j - 1) / 2), -690 + 52 * j, -480), Z, Y, (52, 34, 48), W.BLUE if i == h - j - 1 else PHONE)


def build(w):
    stork(w)
    phone(w)
    river(w)
    B.first(w, "eye", "bill", "head", "key", "screen", "aerial", "phone", "neck", "wing", "toe", "leg", "body", "ring", "pyramid", "reed", "bank")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "phone": {"pos": at(900, 260, 1140).tolist(), "target": at(560, 160, 200).tolist(), "fov": 82},
    "wing": {"pos": at(-420, 760, 1080).tolist(), "target": at(-160, 560, 120).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Heron", "Mass"), ("Gecko", "Time"), ("Dragonfly", "Charge"), ("Beetle", "Space"))]
HIVES = []
