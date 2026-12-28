"""A camel going through a car wash, with the core sat between its humps, and the big brushes coming round.

It was filthy. He's paid for the wax.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "camelwash"
SEED = 1890
NAME = "He Has Paid for the Wax"
DESCRIPTION = "There's a feller in the desert and he's got a camel, and it's dusty. You can't tell what colour it is. And they've opened a car wash, on the main road, with the brushes. And he's thought, well. And he's gone up to the lad in the hut and he's said, how much for that. And the lad's looked. And he's said, is it a saloon. So it's gone in. And it's stood there. And the thing's come over the top with the water, and it's shut its nose, they can do that. And it's shut its eyes, it's got two lots of eyelashes. And the brushes have started, and they've come up one side of it and they've gone round. And it's gone, oh. It's leaned on it. And it's come out the other end, and it's a different colour. It's about four foot wide. It's gone all fluffy. And he's took hold of the rope, and it's turned round and it's gone back in."
SUBJECT = "camel going through an automatic car wash with rotating brushes"
PARTS = {"nucleus": "Bigwednesday", "membrane": "Hewashesyoudry", "cytoplasm": ("Bubbles", "even"), "sky": "Justbehindtheears"}
ORIGIN = {
    "maker": "a living camel who has turned round and gone back in",
    "today": "a lad in a hut who has asked if it's a saloon",
    "needs": "a car wash on the main road, in a desert",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WASH, BRUSH, CAMEL = W.TEAMS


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

def camel(w):
    P = curve([at(-700, 60, -40), at(-720, -200, -20), at(-560, -480, 0), at(-280, -640, 0), at(0, -680, 0), at(280, -640, 0), at(560, -480, 10), at(720, -200, 30), at(760, 60, 60)], 640, 1000, 18)
    V = [(0, 70), (0.10, 150), (0.24, 196), (0.5, 210), (0.76, 196), (0.90, 140), (1, 116)]                  # the core sat between its humps
    tube_(w, P, V, "body", 46, 11, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else CAMEL, Z)
    N = curve([at(760, 60, 60), at(800, 280, 120), at(740, 480, 170), at(630, 610, 210)], 640, 1000, 18); tube_(w, N, [(0, 120), (0.4, 92), (1, 86)], "neck", 36, 14, lambda t, a, i, q: W.BLUE if i % 6 == 5 else CAMEL, Z)
    c = at(600, 700, 240); f = W.unit(at(0.10, -0.24, 0.96)); s, u = hd(w, c, f, (116, 112, 142), 200, (31, 27, 31), lambda i, d: CAMEL)
    snout_(w, c, s, u, f, 80, 2, 5, 112, 28, 26, lambda g, i: W.BLUE if g == 2 else CAMEL); lump(w, c + f * 256 - u * 44, s, u, f, (84, 66, 34), 24, 30, lambda i, d: CAMEL, "lip", 28)
    for m in (-1, 1):
        w.part = "nostril"; w.plate(c + f * 296 - u * 28 + s * m * 34, f, W.unit(u + s * m * 0.7), (16, 30, 44), WASH)
        for k in range(5):                                                 # it's got two lots of eyelashes
            t = (k - 2) / 2; e = c + s * m * (88 + 14 * t) + u * (42 - 14 * (1 - t * t)) + f * (92 - 34 * t); w.part = "lash"; w.plate(e, W.unit(f * 0.6 + s * m), u, (22, 44, 40), WASH)
        w.part = "ear"; rd(w, [c + s * m * (90 + 18 * k) + u * (92 + 26 * k) - f * 40 for k in range(3)], 46, 38, 30, W.BLUE, normal=f)
    for x, z in ((-420, 230), (-400, -230), (420, 240), (400, -230)):
        post_(w, x, z, -640, -900, 84, 60, CAMEL, W.BLUE)
    lump(w, at(-640, 130, -30), X, Y, Z, (120, 130, 130), 70, 32, lambda i, d: W.BLUE if d[1] > 0.7 else CAMEL, "hump", 26)
    w.part = "tail"; rd(w, [at(-860 - 8 * k, -180 - 40 * k, 0) for k in range(6)], 34, 38, 38, lambda k, *_: W.BLUE if k > 3 else CAMEL)
    lump(w, c + u * 118 - f * 40, s, u, f, (74, 50, 60), 24, 32, lambda i, d: W.BLUE, "topknot", 32)


def brush_(w, c, a, L, R, m, tag="bristle"):
    """a big brush: c its middle, a along it"""
    e = W.unit(np.cross(a, X + Z * 0.3)); g = np.cross(a, e); n = int(L / 74)
    for k in range(n):
        for i in range(m):
            t = (i + 0.5 * (k % 2)) / m * math.tau; o = e * math.cos(t) + g * math.sin(t); b = c + a * (k - (n - 1) / 2) * 74; w.part = tag
            for j in range(3):
                p = b + o * (R * (0.42 + 0.27 * j)) + np.cross(a, o) * 10 * j * j
                if 540 < np.linalg.norm(p) < 1085:
                    w.plate(p, a, o, (30 + 14 * j, 34, R * 0.25), W.BLUE if j == 2 and k % 2 else BRUSH)


def wash(w):
    for m in (-1, 1):                                                      # they've come up one side of it
        brush_(w, at(620 * m, 100, -620), Y, 1100, 200, 9)
    brush_(w, at(0, 760, -260), X, 860, 210, 9)                             # the thing's come over the top
    for z in (-700, 420):
        for m in (-1, 1):
            w.part = "post"; rd(w, [at(940 * m - 40 * m * (k > 13), -540 + 62 * k, z * 0.7) for k in range(20)], 62, 48, 56, lambda k, *_: W.BLUE if k % 4 == 0 else WASH)
    w.part = "beam"; rd(w, [at(58 * k, 1010 - 0.00036 * (58 * k) ** 2, -180) for k in range(-10, 11)], 90, 46, 54, lambda k, *_: W.BLUE if k % 3 == 0 else WASH, normal=Y)
    for q in range(34):                                                    # it's gone all fluffy
        a = q * W.GOLDEN; x = 780 * math.cos(a); z = 560 * math.sin(a); R = 40 + 34 * ((q * 0.5698) % 1); p = at(x, -760 + 70 * ((q * 0.7549) % 1), z)
        if 620 < np.linalg.norm(p) < 1060:
            lump(w, p, X, Y, Z, (R, R, R), int(R * 0.32), 32, lambda i, d, q=q: W.BLUE if i % 3 == 0 else WASH, "suds", 30)
    man_(w, at(-860, -560, 480), 380, W.unit(at(0.5, 0.65, 0.5)), WASH, CAMEL, "lad")
    floor_(w, -930, WASH, "floor", rmax=640, th=24)


def build(w):
    camel(w)
    wash(w)
    B.first(w, "nostril", "lash", "lip", "muzzle", "ear", "topknot", "head", "neck", "hump", "tail", "leg", "body", "bristle", "beam", "post", "suds", "ladface", "lad", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(820, 820, 1200).tolist(), "target": at(560, 620, 260).tolist(), "fov": 74},
    "brush": {"pos": at(-900, 300, 1040).tolist(), "target": at(-420, 240, -300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "BarrelCactus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Gecko", "Time"), ("Swallow", "Charge"), ("Beetle", "Space"))]
HIVES = []
