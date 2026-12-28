"""A wallaby going over the core on Sydney Harbour Bridge, in the fast lane, with the police behind it.

It's five in the morning. It's got it all to itself.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "wallabybridge"
SEED = 1858
NAME = "It Did Not Have the Right Money"
DESCRIPTION = "It was five in the morning on the Sydney Harbour Bridge, and there's a wallaby. It's come from the golf club, they think. And it's got on the bridge and it's going over it, and there's eight lanes, and it's in lane eight. And it's keeping to it. And there's a police car's come up behind with the lights on. And it's looked round, and it's put a bit on. And there's two policemen in it and one of them's on the radio. He's said, we are following a wallaby. And they've said, say again. And it's gone right over the water with all the lights on, and the sun's just coming up, and there's the opera house. And it's come off at the other end and it's gone down by the music school. And they caught up with it and it was fine. And they've got the photograph from the camera. It's doing twenty in a forty. It's looking straight at you."
SUBJECT = "wallaby hopping over Sydney Harbour Bridge with a police car behind it, steel arch and opera house"
PARTS = {"nucleus": "Anythingtodeclare", "membrane": "Dontclapyet", "cytoplasm": ("Spark", "even"), "sky": "Laidthismorning"}
ORIGIN = {
    "maker": "a living wallaby who kept to its lane",
    "today": "two policemen, one of them on the radio",
    "needs": "Sydney Harbour Bridge, at five in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BRIDGE, POLICE, WALLABY = W.TEAMS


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



def wallaby(w):
    P = curve([at(-330, 470, 60), at(-240, 560, 70), at(-20, 650, 80), at(200, 690, 100), at(340, 720, 130)], 500, 900, 17); tube_(w, P, [(0, 132), (0.3, 156), (0.7, 108), (1, 78)], "body", 36, 10, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else WALLABY, Z)
    c = at(430, 750, 210); f = W.unit(at(0.66, -0.20, 0.72)); s, u = hd(w, c, f, (100, 96, 112), 160, (29, 22, 29), lambda i, d: WALLABY)
    for g in range(5):
        R = 58 - 6 * g
        for i in range(9):
            a = i / 9 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(c + f * (104 + 25 * g) - u * (18 + 2 * g) + o * R, o, f, (math.tau * R / 9 * 0.88, 24, 24), W.BLUE if g == 1 else WALLABY)
    lump(w, c + f * 232 - u * 20, s, u, f, (26, 22, 20), 8, 22, lambda i, d: BRIDGE, "nose", 28)
    for m in (-1, 1):
        eye_(w, c + s * m * 76 + u * 24 + f * 50, W.unit(s * m + f * 0.7), u, 48, BRIDGE)
        E = [c + s * m * (50 + 10 * k) + u * (92 + 30 * k) - f * 10 for k in range(6)]; w.part = "ear"; rd(w, [p for p in E if np.linalg.norm(p) < 1115], 58, 34, 30, lambda k, *_: W.BLUE if k in (1, 2, 3) else WALLABY, normal=f, taper=lambda t: 0.8 + 0.7 * math.sin(math.pi * t) - 0.3 * t)
        A = curve([at(290, 640, 120 + 70 * m), at(380, 540, 150 + 90 * m), at(500, 500, 170 + 80 * m)], 480, 900, 22); w.part = "arm"; rd(w, A, 46, 44, 21, lambda k, *_, n=len(A): BRIDGE if k > n - 3 else WALLABY)
        L = curve([at(-230, 560, 60 + 90 * m), at(-400, 440, 70 + 110 * m), at(-610, 400, 70 + 120 * m), at(-800, 270, 70 + 120 * m)], 480, 900, 20); tube_(w, L, [(0, 108), (0.35, 78), (1, 36)], "leg", 30, 16, lambda t, a, i, q: W.BLUE if i % 9 == 8 else WALLABY, Z)
        w.part = "foot"; rd(w, [at(-810 - 22 * k, 240 - 36 * k, 70 + 120 * m) for k in range(6)], 56, 44, 40, lambda k, *_: W.BLUE if k == 5 else BRIDGE)
    T = curve([at(-330, 640, 40), at(-560, 740, 0), at(-780, 720, -20), at(-900, 540, -20)], 560, 1080, 20); tube_(w, T, [(0, 92), (0.4, 54), (1, 24)], "tail", 30, 13, lambda t, a, i, q: W.BLUE if t > 0.9 else WALLABY, Z)


def bridge(w):
    top = lambda x: 560 - 0.00100 * x * x
    low = lambda x: 440 - 0.00105 * x * x
    for z in (300, -330):
        for fn, wd in ((top, 54), (low, 46)):
            Q = [at(x, fn(x), z) for x in range(-980, 981, 58)]; w.part = "arch"; rd(w, [p for p in Q if 480 < np.linalg.norm(p) < 1105 and p[1] > -450], wd, 50, 60, lambda k, *_: W.BLUE if k % 5 == 0 else BRIDGE, normal=Z)
        for i, x in enumerate(range(-900, 901, 120)):
            a = at(x, low(x), z); b = at(x + (60 if i % 2 else -60), top(x), z); Q = [a + (b - a) * t for t in (0.3, 0.7)]; w.part = "brace"; rd(w, [p for p in Q if 480 < np.linalg.norm(p) < 1105], 24, 36, 38, BRIDGE, normal=Z)
        for x in range(-715, 716, 130):                                    # it's hung off it
            w.part = "hanger"; Q = [at(x, y, z) for y in range(-440, int(low(x)) - 40, 58)]; rd(w, [p for p in Q if 540 < np.linalg.norm(p) < 1085], 20, 16, 54, BRIDGE, normal=Z)
    for j in range(8):                                                     # there's eight lanes
        z = -560 + 164 * j
        for i in range(17):
            p = at(-960 + 120 * i, -500, z); w.part = "road"
            if 520 < np.linalg.norm(p) < 1105:
                w.plate(p, Y, X, (152, 8, 114), W.BLUE if j in (2, 5) and i % 2 else BRIDGE)


def police(w):
    c = at(-560, -330, 640); d = X                                         # with the lights on
    for i in range(12):
        x = -230 + 42 * i; roof = 3 < i < 10
        for m in (-1, 1):
            for j in range(4 if roof else 2):
                w.part = "car"; w.plate(c + at(x, -70 + 46 * j, m * (112 - 10 * (j > 1))), Z * m, Y, (40, 60, 44), W.BLUE if j == 2 or (i // 2) % 2 and j == 1 else POLICE)
        for q in range(5):
            w.part = "car"; w.plate(c + at(x, 128 if roof else 32, 44 * (q - 2)), Y, X, (42, 60, 40), POLICE)
    for m in (-1, 1):
        lump(w, c + at(130, 178, 50 * m), X, Y, Z, (40, 34, 40), 12, 30, lambda i, e, m=m: W.BLUE if m > 0 else WALLABY, "light", 34)
        for x in (-150, 160):
            for i in range(11):
                a = i / 11 * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "tyre"; w.plate(c + at(x, -96, 128 * m) + o * 50, o, Z, (28, 36, 40), W.BLUE if i % 4 == 0 else BRIDGE)
    for q in range(4):
        for i in range(9):
            a = math.radians(-50 + 100 * i / 8); w.part = "beam"; w.plate(c + at(300 + 74 * q, -20 + (50 + 18 * q) * math.sin(a), (64 + 22 * q) * math.cos(a) * (1 if i % 2 else -1)), X, Y, (26, 38, 26), W.BLUE if q % 2 else POLICE)
    for x, y in ((760, -760), (-60, -860), (420, -850)):                   # and there's the opera house
        for g in range(5):
            w.part = "sail"; rd(w, [p for p in (at(x + 40 * g, y + (150 - 26 * g) * math.sin(t), 380 + (150 - 26 * g) * math.cos(t)) for t in np.linspace(0.2, 2.6, 8)) if 480 < np.linalg.norm(p) < 1105], 36, 40, 46, W.BLUE if g % 2 else POLICE)


def build(w):
    wallaby(w)
    bridge(w)
    police(w)
    B.first(w, "nose", "eye", "muzzle", "ear", "head", "arm", "foot", "leg", "body", "tail", "light", "beam", "tyre", "car", "sail", "arch", "brace", "hanger", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(520, 860, 1240).tolist(), "target": at(300, 600, 140).tolist(), "fov": 76},
    "police": {"pos": at(-560, -60, 1240).tolist(), "target": at(-420, -240, 240).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Protea", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Swallow", "Time"), ("Moth", "Charge"), ("Beetle", "Space"))]
HIVES = []
