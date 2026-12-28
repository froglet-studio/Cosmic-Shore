"""A polar bear stood up on its back legs with both its paws on the side of a bus, looking in at the window.

They've come all this way to see one. They've all gone very quiet.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "polarbus"
SEED = 1889
NAME = "It Has Come to Have a Look at Them"
DESCRIPTION = "There's a town in Canada and you can go on a bus to see the polar bears. It's a big one, it's on wheels as high as you are, so they can't reach. And they've been out since seven, and they've not seen one. They've seen a fox. They've had their soup. And somebody's said, there. And it's a rock. And there's a feller got his flask out, and he's looked up and there's a face. It's at the window. It's right there, it's breathing on it. It's stood up. And it's got its paws either side, as if it's looking in a shop. And nobody's got their camera. And it's looked at the first one, and it's looked at the next one, all along. And there's a little lad with a sandwich. And it's stopped at him. And he's held it up, so it can see. It's egg. And it's thought about it. And it's got down."
SUBJECT = "polar bear standing up to look in the window of a tundra tourist bus"
PARTS = {"nucleus": "Roomforonemore", "membrane": "Sitattheback", "cytoplasm": ("Snowflake", "even"), "sky": "Everyothersunday"}
ORIGIN = {
    "maker": "a living polar bear who only wanted to see",
    "today": "a lad with an egg sandwich",
    "needs": "a bus with very big wheels, a long way north",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SNOW, BUS, BEAR = W.TEAMS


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



def snout_(w, c, s, u, f, R0, dR, n, a0, step, drop, look, tag="muzzle", k=12):
    for g in range(n):
        R = R0 - dR * g
        for i in range(k):
            a = i / k * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = tag; w.plate(c + f * (a0 + step * g) - u * (drop + 3 * g) + o * R, o, f, (math.tau * R / k * 0.88, 27, step * 0.92), look(g, i))


def floor_(w, y, C, tag="floor", rmax=1000, th=14, stripe=5):
    r = 330
    while r < rmax:
        n = int(math.tau * r / 116)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r + Y * y; w.part = tag
            if 520 < np.linalg.norm(p) < 1085:
                w.plate(p, Y, o, (math.tau * r / n * 0.88, th, 110), W.BLUE if (i * 3 + int(r / 118)) % (2 * stripe + 1) == 0 else C)
        r += 118

def hoop_(w, c, a, b, R, tag, wide, th, look, lo=484, hi=1090, face=None):
    """a hoop round c, in the plane of a and b"""
    n = max(8, int(math.tau * R / 62)); x = np.cross(a, b)
    for i in range(n):
        t = i / n * math.tau; o = a * math.cos(t) + b * math.sin(t); p = c + o * R; w.part = tag
        if lo < np.linalg.norm(p) < hi:
            w.plate(p, o if face is None else face, x if face is None else o, (math.tau * R / n * 0.9, th, wide), look(i))


def beast_(w, y, x0, x1, V, C, tag="body", z=0, every=17, pane=46, th=13):
    """a body standing over the core, along X"""
    P = [at(x, y + 26 * math.cos(x * 0.006), z) for x in range(x0, x1 + 1, 20)]; tube_(w, W.resample(np.array(P), 18), V, tag, pane, th, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % every == 0 else C, Z)


def post_(w, x, z, y0, y1, r0, r1, C, foot, tag="leg"):
    n = int((y0 - y1) / 30); tube_(w, W.resample(np.array([at(x, y0 - 30 * k, z) for k in range(n)]), 18), [(0, r0), (0.4, r1), (1, r1 * 1.1)], tag, 32, 15, lambda t, a, i, q: foot if t > 0.88 else W.BLUE if i % 9 == 8 else C, Z)

def bear(w):
    P = curve([at(0, 40, -720), at(0, 430, -640), at(0, 640, -400), at(0, 720, -140)], 620, 1000, 18); tube_(w, P, [(0, 290), (0.5, 286), (1, 190)], "body", 46, 15, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 13 == 0 else BEAR, Z)
    c = at(0, 740, 120); f = W.unit(at(0.08, -0.46, 0.88)); s, u = hd(w, c, f, (176, 156, 190), 350, (34, 25, 34), lambda i, d: BEAR)
    snout_(w, c, s, u, f, 88, 5, 6, 172, 30, 26, lambda g, i: W.BLUE if g % 3 == 2 else BEAR)
    lump(w, c + f * 354 - u * 30, s, u, f, (54, 40, 30), 18, 28, lambda i, d: BUS, "nose", 34)
    for m in (-1, 1):
        eye_(w, c + s * m * 78 + u * 44 + f * 158, W.unit(f + s * m * 0.4 + u * 0.2), u, 48, BUS); o = c + s * m * 138 + u * 120 - f * 30
        for i in range(12):
            a = i / 12 * math.tau; v = s * math.cos(a) + u * math.sin(a); w.part = "ear"; w.plate(o + v * 44, f, v, (23, 44, 36), BEAR)
        w.part = "ear"; w.plate(o, f, u, (44, 38, 44), W.BLUE)
        A = curve([at(230 * m, 660, -160), at(560 * m, 560, 20), at(720 * m, 240, 220), at(690 * m, -60, 400)], 620, 1000, 18); tube_(w, A, [(0, 150), (0.6, 112), (1, 116)], "arm", 38, 16, lambda t, a, i, q: W.BLUE if i % 8 == 7 else BEAR, Z)
        h = A[-1] + Z * 90 - Y * 40                                          # it's got its paws either side
        lump(w, h, X, Y, Z, (112, 104, 62), 46, 32, lambda i, d: BEAR, "paw", 28)
        for g in range(5):
            w.part = "claw"; rd(w, [h + X * 44 * (g - 2) - Y * (112 + 28 * k - 8 * abs(g - 2)) + Z * (30 + 4 * k) for k in range(3)], 25, 42, 27, BUS, taper=lambda t: 1.2 - 0.6 * t)


def bus(w):
    for i in range(-9, 10):                                                # it's a big one
        for j in range(5):
            p = at(100 * i, -480 - 84 * j, 330); w.part = "panel"
            if 540 < np.linalg.norm(p) < 1085 and not (j > 1 and 380 < abs(p @ X) < 800):
                w.plate(p, Z, Y, (94, 17, 79), W.BLUE if j == 1 else BUS)
    for x in (-500, 500):                                                  # looking in at the window
        w.part = "frame"; rd(w, [at(x, -430 + 54 * k, 330) for k in range(16)], 66, 34, 50, W.BLUE, normal=Z)
    w.part = "frame"; rd(w, [at(52 * k, -430, 350) for k in range(-9, 10)], 74, 36, 48, W.BLUE, normal=Z)
    for m in (-1, 1):
        c = at(590 * m, -720, 400)
        for R, k in ((210, 21), (150, 15), (88, 9)):
            for i in range(k):
                a = i / k * math.tau; o = X * math.cos(a) + Y * math.sin(a); p = c + o * R; w.part = "wheel"
                if np.linalg.norm(p) < 1110:
                    w.plate(p, Z, o, (math.tau * R / k * 0.88, 46 if R == 210 else 30, 58), W.BLUE if R == 88 or (R == 210 and i % 3 == 0) else BUS)
        for i in range(3):                                                 # and the next window
            for j in range(8):
                p = at((610 + 92 * i) * m, -400 + 92 * j, 300 - 130 * i); w.part = "side"
                if 560 < np.linalg.norm(p) < 1060 and (j in (0, 7) or i == 2):
                    w.plate(p, W.unit(Z + X * m * 0.9), Y, (90, 22, 86), BUS)


def people(w):
    for q, x in enumerate((-460, -230, 0, 230, 460)):                      # they've all gone very quiet
        k = (0.95, 1.0, 0.72, 1.05, 0.92)[q]; c = at(x, -400 - 60 * (q == 2) - 40 * (abs(q - 2) == 2), 720 - 0.0004 * x * x); lump(w, c, X, Y, Z, (92 * k, 104 * k, 92 * k), int(66 * k), 32, lambda i, d: SNOW if d[1] > 0.15 else W.BLUE, "hat", 30)
        lump(w, c + Y * 124 * k, X, Y, Z, (34, 34, 34), 9, 28, lambda i, d: W.BLUE, "bobble", 30)
        for g in range(3):
            hoop_(w, c - Y * (128 + 44 * g) * k, X, Z, (86 + 26 * g) * k, "coat", 42, 32, lambda i, g=g: W.BLUE if g == 0 and i % 2 else SNOW, 540, 1085)
    w.part = "sandwich"                                                    # it's egg
    for j in range(3):
        w.plate(at(90, -330 + 26 * j, 760), Y, X, (92, 20, 74), W.BLUE if j == 1 else SNOW)


def snow(w):
    for q in range(120):
        a = q * W.GOLDEN; r = 560 + 420 * ((q * 0.7549) % 1); p = at(r * math.cos(a), -760 + 60 * math.sin(3 * a), -abs(r * math.sin(a)) + 160); w.part = "drift"
        if 640 < np.linalg.norm(p) < 1075:
            w.plate(p, W.unit(at(0.25 * math.cos(3 * a), 1, 0.2)), W.unit(at(math.cos(a), 0, math.sin(a))), (120, 36, 96), W.BLUE if q % 5 == 0 else SNOW)
    for q in range(9):
        a = math.radians(200 + 17.5 * q); p = at(900 * math.cos(a), -420, 900 * math.sin(a)); w.part = "ice"
        for k in range(4 + q % 3):
            v = p + Y * 78 * k
            if np.linalg.norm(v) < 1060:
                w.plate(v, W.unit(-p + Y * (p @ Y)), Y, (150 - 22 * k, 36, 74), W.BLUE if k % 3 == 2 else SNOW)


def build(w):
    bear(w)
    bus(w)
    people(w)
    snow(w)
    B.first(w, "nose", "eye", "claw", "muzzle", "ear", "head", "paw", "arm", "body", "sandwich", "bobble", "hat", "coat", "frame", "wheel", "panel", "side", "ice", "drift")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(180, 800, 1340).tolist(), "target": at(0, 600, 220).tolist(), "fov": 72},
    "people": {"pos": at(-420, -120, 1320).tolist(), "target": at(60, -380, 560).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Tern", "Time"), ("Gull", "Charge"), ("Hare", "Space"))]
HIVES = []
