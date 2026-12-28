"""A tiger lying on somebody's bed with the core for the bolster, in a house with the water up to the step.

She's very tired.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tigerbed"
SEED = 1768
NAME = "She Has Only Come In to Get Dry"
DESCRIPTION = "There's a big flood on in Assam, and all of the animals are trying to get up the hill. And there's a tiger, and she's swum, and she's walked, and she's got to the main road and there's lorries. So she's gone over a wall. And there's a house with the door open, at the back of a shop. And there's a bed in it. And she's got on it. The man's come round the corner with his tea. And he's looked at her, and she's looked at him, and he's gone back round the corner. She had the whole day. They stopped all of the traffic and they let off some crackers at teatime, and she got down and had a stretch and she went off up the hill. She'd not touched a thing. And he's kept the sheets. He's kept the pillow, he's not washed it. He said she was only having a lie down, she'd as much right as anybody."
SUBJECT = "a Bengal tigress resting on a bed in a house in Assam during the Kaziranga floods of 2019"
PARTS = {"nucleus": "Dontwakehim", "membrane": "Roots", "cytoplasm": ("Rain", "even"), "sky": "Backbackhesaid"}
ORIGIN = {
    "maker": "a living tiger, wet through",
    "today": "a man coming round the corner with his tea",
    "needs": "a house behind a shop in Assam, in the July floods",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WATER, BED, TIGER = W.TEAMS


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


def tiger(w):
    P = curve([at(-640, -330, 60), at(-700, -60, 60), at(-640, 260, 80), at(-440, 480, 110), at(-180, 600, 150)], 590, 900, 20); n = len(P)
    tube_(w, P, [(0, 150), (0.25, 170), (0.65, 160), (1, 138)], "body", 38, 26, lambda t, f, i, q: W.BLUE if (i % 5 == 3 and math.cos(1.5 * f + i) > -0.35) else TIGER, Z)
    c = at(60, 700, 280); f = W.unit(at(0.18, -0.44, 0.88)); s, u = hd(w, c, f, (176, 158, 152), 290, (33, 26, 33), lambda i, d: W.BLUE if (d[1] > 0.5 and int(abs(d[0]) * 8) % 3 == 1) or (abs(d[0]) > 0.8 and int(d[1] * 7 + 9) % 3 == 0) else TIGER)
    for m in (-1, 1):
        for r, k0, k, C in ((40, 9, 36, BED), (11, 3, 32, W.BLUE)):        # half shut
            for i in range(k0):
                a = i / k0 * math.tau; o = s * math.cos(a) * 1.25 + u * math.sin(a) * 0.62; w.part = "eye"; w.plate(c + s * m * 74 + u * 40 + f * 156 + o * r, W.unit(f + s * m * 0.3), W.unit(o), (math.tau * r / k0 * 0.86, 30, k), C)
        lump(w, c + s * m * 44 - u * 46 + f * 156, s, u, f, (56, 44, 42), 30, 28, lambda i, d: W.BLUE if i % 3 == 0 else TIGER, "cheek", 28); lump(w, c + s * m * 130 + u * 142 - f * 10, s, u, f, (52, 52, 26), 30, 28, lambda i, d: BED if d[2] > 0.3 and math.hypot(d[0], d[1]) < 0.6 else TIGER, "ear")
        for g in range(3):
            d = W.unit(s * m + u * (0.12 - 0.2 * g)); w.part = "whisker"; rd(w, [c + s * m * 96 - u * (42 + 12 * g) + f * 178 + d * (14 + 25 * k) for k in range(7)], 13, 13, 25, W.BLUE)
    w.part = "nose"; w.plate(c + f * 196 - u * 14, f, u, (52, 32, 34), BED)
    A = curve([at(150, 560, 180), at(400, 520, 270), at(600, 330, 330), at(640, 90, 370)], 560, 900, 20); tube_(w, A, [(0, 98), (1, 66)], "arm", 35, 25, lambda t, f1, i, q: W.BLUE if i % 6 == 4 else TIGER, Z)
    A = curve([at(-130, 540, 300), at(-190, 470, 420), at(-60, 400, 470), at(130, 390, 470)], 560, 900, 19); tube_(w, A, [(0, 84), (1, 62)], "arm", 34, 25, lambda t, f1, i, q: W.BLUE if i % 6 == 4 else TIGER, Z)
    for h, d in ((at(645, 40, 385), at(0, -1, 0)), (at(180, 388, 470), at(1, -0.1, 0))):
        d = W.unit(d); e = W.unit(np.cross(d, Z))
        for g in range(4):
            w.part = "paw"; rd(w, [h + e * 33 * (g - 1.5) + d * 22 * k for k in range(4)], 31, 48, 21, lambda k, *_: W.BLUE if k == 3 else TIGER)
    L = curve([at(-560, -330, 220), at(-380, -470, 330), at(-120, -560, 380), at(120, -570, 390)], 580, 900, 20); tube_(w, L, [(0, 120), (0.5, 92), (1, 58)], "leg", 36, 25, lambda t, f1, i, q: W.BLUE if i % 6 == 4 else TIGER, Z)
    T = curve([at(-660, -440, 40), at(-800, -560, 120), at(-830, -720, 260), at(-680, -790, 390)], 620, 1090, 20); tube_(w, T, [(0, 52), (1, 36)], "tail", 28, 24, lambda t, f1, i, q: W.BLUE if i % 4 >= 2 else TIGER, Z)


def bed(w):                                                                # he's not washed it
    slab(w, "mattress", at(-20, -680, 120), X * 1500, Z * 780, 22, 12, ANY, lambda i, j: W.BLUE if i % 4 == 0 else BED, 34)
    slab(w, "hem", at(-20, -745, 510), X * 1360, Y * 110, 20, 2, ANY, lambda i, j: W.BLUE if i % 4 == 0 else BED, 26)
    for m in (-1, 1):                                                      # brass, with knobs on
        for z in (-190, 430):
            w.part = "post"; rd(w, [at(770 * m, -860 + 44 * k, z) for k in range(16 if z < 0 else 9)], 40, 40, 42, lambda k, *_: W.BLUE if k % 6 == 5 else BED); lump(w, at(770 * m, -860 + 44 * (17 if z < 0 else 10), z), X, Y, Z, (46, 46, 46), 24, 27, lambda i, d: BED, "knob")
    lump(w, at(560, -520, 220), X, Y, Z, (190, 74, 130), 110, 40, lambda i, d: W.BLUE if abs(d[0]) > 0.8 else BED, "pillow", 30)


def flood(w):
    for q in range(11):
        z = -640 + 125 * q; w.part = "water"; rd(w, [at(-1020 + 62 * k, -905 + 16 * math.sin(k * 0.8 + 1.2 * q), z) for k in range(34)], 76, 20, 58, lambda k, *_, q=q: W.BLUE if (k + 3 * q) % 5 == 0 else WATER, normal=Y)
    for m in (-1, 1):                                                      # a window, and it's still coming down
        for j in range(20):
            for i in range(3):
                p = at((900 + 0 * i) * m, 640 - 66 * j, -420 + 66 * i); w.part = "wall"; w.plate(p, X, Y, (60, 14, 60), W.BLUE if (i + j) % 6 == 0 else WATER) if np.linalg.norm(p) < 1106 else None
    for q in range(46):
        x = 1000 * ((q * 0.618) % 1) - 500; y = 1000 * ((q * 0.7549) % 1) - 200; w.part = "rain"; rd(w, [at(x * 1.5 - 7 * k, y - 32 * k, -560) for k in range(3)], 16, 16, 30, WATER)
    man_(w, at(880, -300, -40), 330, W.unit(at(-0.7, 0, 0.7)), WATER, TIGER, "man")


def build(w):
    tiger(w)
    bed(w)
    flood(w)
    B.first(w, "eye", "nose", "cheek", "whisker", "ear", "head", "paw", "arm", "leg", "tail", "body", "knob", "post", "pillow", "hem", "mattress", "manface", "man", "water", "wall", "rain")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, 680, 1270).tolist(), "target": at(40, 640, 260).tolist(), "fov": 76},
    "bed": {"pos": at(520, -360, 1220).tolist(), "target": at(60, -440, 240).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Egret", "Mass"), ("Mouse", "Time"), ("Dragonfly", "Charge"), ("Moth", "Space"))]
HIVES = []
