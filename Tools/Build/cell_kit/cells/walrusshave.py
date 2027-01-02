"""A walrus in the barber's chair with foam up to its eyes, and the core's the bowl.

He's done round the teeth. He's gone to get a bigger razor.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "walrusshave"
SEED = 2168
NAME = "He Has Asked It Not to Laugh Till He Has Done the Top"
DESCRIPTION = "A walrus laid back in the barber's chair with a towel round it and foam all over its chin, and the core's the bowl with the brush in. It's having it all off. It's had them since it was a pup. There's four hundred of them and each one's as thick as a straw. It's said to him, my wife's never seen my mouth. And he's done one side. And he's held up the mirror, and it's had a look, and it's gone very quiet. It's got its mother's lip. And he's stood there with the razor, and he's not said anything, they don't, they wait. And it's had a cry, and it's paid, and it's gone home like that, with the half. She's never laughed so much. She's asked if she can keep it. It goes in on the last Friday, and he only does the one side."
SUBJECT = "a walrus having a shave in a barber's chair with foam on its face"
PARTS = {"nucleus": "Suds", "membrane": "Fronds", "cytoplasm": ("Bubbles", "even"), "sky": "Harbour"}
ORIGIN = {
    "maker": "a living walrus that's never shown anybody its mouth",
    "today": "a barber who knows when to wait",
    "needs": "a barber's by a harbour",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHOP, TOWEL, WALRUS = W.TEAMS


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


def ring_(a, r, z=0):
    return X * r * math.cos(a) + Y * r * math.sin(a) + Z * z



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

def patch_(w, c, a, b, n, na, nb, ph, tag, look, th=24, lo=500, hi=1088):
    """a flat of plates: c its middle, a and b along it, n out of it"""
    for i in range(na):
        for j in range(nb):
            p = c + a * (i - (na - 1) / 2) * ph + b * (j - (nb - 1) / 2) * ph; w.part = tag
            if lo < np.linalg.norm(p) < hi:
                w.plate(p, n, b, (ph * 0.92, th, ph * 0.92), look(i, j))


def fur(k, m=13):
    return lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % m == 0 else k


def big_(w, c, k, *tags):
    """these parts, drawn k times as big about c"""
    P = [(w.c[i], w.R[i], w.s[i], w.dom[i], w.kind[i], w.tag[i]) for i in range(len(w.c))]; back = w.part
    for col in (w.c, w.R, w.s, w.dom, w.kind, w.tag):
        del col[:]
    for p, R, s, d, kd, t in P:
        w.part = t; g = k if t in tags else 1; w.add(c + (p - c) * g, R, s * g, d, kd)
    w.part = back


def ro_(w, tag, c, o, u, r, n, wide, th, C):
    """a flat ring of n plates that looks along o"""
    g = W.unit(np.cross(u, o)); h = np.cross(o, g); w.part = tag
    for i in range(n):
        a = i / n * math.tau; v = g * math.cos(a) + h * math.sin(a); w.plate(c + v * r, o, v, (math.tau * r / n * 0.9, th, wide), C(i) if callable(C) else C)


def sea_(w, y, C, tag, th=26, amp=30):
    for i in range(-9, 10):
        for j in range(-9, 10):
            p = at(110 * i, y + amp * math.sin(i * 0.8 + j * 0.7), 110 * j); w.part = tag
            if 560 < np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(Y + X * 0.008 * amp * math.cos(i * 0.8 + j * 0.7)), X, (106, th, 106), W.BLUE if (2 * i + j) % 7 == 0 else C)

def ear_(w, c, s, u, f, x, y, L, wide, lean, C, tag="ear", n=5, inside=None):
    """two ears that stand up: x and y where on the head, L how long, lean how far out"""
    for m in (-1, 1):
        d = W.unit(u + s * m * lean); w.part = tag; rd(w, [c + s * m * x + u * y + d * L * k / (n - 1) for k in range(n)], wide, 26, L / n * 1.1, lambda k, *_: W.BLUE if k in (1, 2) else C, taper=lambda t: 1.15 - 0.75 * t, normal=f)



def sit_(w, C, m0=1.0, foot=None, wide=600, low=-480, sh=470, th=11):
    """somebody sat up behind the core with an arm down each side of it"""
    P = curve([at(0, -380, -560), at(0, 60, -700), at(0, 420, -520), at(0, 590, -250)], 620, 900, 18); tube_(w, P, [(0, 250 * m0), (0.5, 250 * m0), (1, 170 * m0)], "body", 54, 9, fur(C, 17), Z)
    for m in (-1, 1):
        L = curve([at(180 * m, sh + 30, -300), at((wide - 90) * m, sh - 110, -20), at(wide * m, 0, 200), at((wide - 50) * m, low, 330)], 540, 980, 18)
        tube_(w, L, [(0, 136 * m0), (0.4, 92 * m0), (0.8, 74 * m0), (1, 84 * m0)], "leg", 40, th, lambda t, a, i, q: (W.BLUE if foot is None else foot) if t > 0.88 else W.BLUE if i % 8 == 0 else C, Z)
        w.part = "paw"; w.plate(L[-1] + W.unit(L[-1] - L[-2]) * 26, W.unit(L[-1] - L[-2]), Z, (110 * m0, 26, 110 * m0), W.BLUE)



def walrus(w):
    """it's got its mother's lip"""
    sit_(w, WALRUS, 1.34, None, 650, -260, 440, 10)
    c = at(0, 670, 190); f = W.unit(at(-0.10, -0.30, 0.95)); s, u = hd(w, c, f, (176, 160, 156), 250, (37, 28, 37), lambda i, d: WALRUS)
    for m in (-1, 1):
        eye_(w, c + s * m * 104 + u * 60 + f * 104, W.unit(s * m * 0.5 + f), u, 58, SHOP)
        lump(w, c + s * m * 62 - u * 34 + f * 146, s, u, f, (88, 74, 58), 56, 29, lambda i, d: WALRUS, "pad", 27)
        w.part = "tusk"; rd(w, [c + s * m * (48 + 5 * k) - u * (112 + 42 * k) + f * (206 + 8 * k) for k in range(8)], 58, 50, 41, lambda k, *_: W.BLUE if k < 7 else SHOP, taper=lambda t: 1.15 - 0.6 * t)
        lump(w, c + s * m * 32 + u * 22 + f * 196, s, u, f, (15, 20, 12), 4, 22, lambda i, d: SHOP, "nostril", 28)
        for k in range(5):                                                 # flippers on the arms of the chair
            for g in range(-2, 3):
                w.part = "flipper"; w.plate(at((640 + 26 * g) * m, -270 - 6 * k, 380 + 48 * k) + X * m * 9 * k * g, W.unit(Y + Z * 0.2), Z, (40, 40, 44), W.BLUE if k == 4 else WALRUS)
    for i in range(17):                                                    # foam
        a = math.radians(-188 + 196 * i / 16); p = c + s * 196 * math.cos(a) + u * (184 * math.sin(a) + 6 * (i % 2)) + f * 74; r = 36 + 6 * (i % 3); w.part = "foam"
        if np.linalg.norm(p) > 500 and np.linalg.norm(p) < 1090:
            lump(w, p, s, u, f, (r, r, r), 15 + 2 * (i % 3), 27, lambda j, d: W.BLUE, "foam", 26)
    for r in range(2):                                                     # that's the side he's not done
        for k in range(7):
            d = W.unit(s * (0.25 + 0.13 * k) - u * (0.55 + 0.24 * r - 0.06 * k) + f * 0.35); w.part = "whisker"; rd(w, [c + s * (60 + 9 * k) - u * (20 + 22 * r) + f * 196 + d * (22 + 30 * j) for j in range(4)], 13, 18, 30, SHOP)
    for r in range(3):                                                     # tucked in all round
        n = 30 + 4 * r
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = at(0, 470 - 44 * r, 40) + at(o @ X * (260 + 70 * r), 0, o @ Z * (230 + 50 * r)); w.part = "towel"
            if np.linalg.norm(p) > 500:
                w.plate(p, W.unit(o + Y), W.unit(Y - o), (math.tau * (250 + 60 * r) / n * 0.9, 30, 66), W.BLUE if i % 4 == 0 else TOWEL)


def shop(w):
    floor_(w, -640, SHOP, "tiles", 880, 12)
    for m in (-1, 1):                                                      # the chair
        for k in range(9):
            w.part = "chair"; w.plate(at(670 * m, -350, 120 + 56 * k), Y, Z, (110, 46, 50), W.BLUE if k % 4 == 0 else TOWEL)
        for r in range(5):
            w.part = "chair"; w.plate(at(690 * m, -410 - 50 * r, 260), Z, Y, (66, 66, 46), W.BLUE if r == 2 else TOWEL)
    for q in range(2):                                                     # and the pole
        x = -930 if q else 930
        for r in range(17):
            for i in range(8):
                a = i / 8 * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = at(x, -420 + 52 * r, -60) + o * 56; w.part = "pole"
                if np.linalg.norm(p) < 1112:
                    w.plate(p, o, Y, (40, 26, 48), (W.BLUE, TOWEL, SHOP, W.BLUE)[(i + r) % 4])
    h, s = man_(w, at(-760, -620, 470), 560, W.unit(at(0.8, 0.3, -0.3)), TOWEL, W.BLUE, "barber"); w.part = "razor"; rd(w, [at(-600 + 34 * k, -150 + 44 * k, 520) for k in range(5)], 32, 30, 52, lambda k, *_: W.BLUE if k > 2 else SHOP)


def build(w):
    walrus(w)
    big_(w, at(0, 670, 190), 1.1, "head", "eye", "pad", "tusk", "nostril", "foam", "whisker")
    shop(w)
    B.first(w, "eye", "nostril", "tusk", "whisker", "pad", "foam", "head", "flipper", "paw", "towel", "leg", "body", "barberface", "razor", "barber", "chair", "pole", "tiles")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-60, 220, 1470).tolist(), "target": at(0, 80, 0).tolist(), "fov": 84},
    "side": {"pos": at(960, 300, 1000).tolist(), "target": at(40, 40, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Coral", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Crab", "Time"), ("Minnow", "Charge"), ("Krill", "Space"))]
HIVES = []
