"""A donkey stood over the core with stripes painted on, and the paint's running.

It's meant to be a zebra. It's being very good about it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "donkeystripes"
SEED = 1865
NAME = "It Was All Right Till It Rained"
DESCRIPTION = "There was a zoo in Egypt and it hadn't got a zebra. And it said zebra on the board. So they've got a donkey. And there's a feller with some black paint, and he's done it one stripe at a time, and it's stood there. And he's done quite a good job. He's gone round the legs. And they've let people in. And there's a student come, and he's had his photo took with it. And he's looked at the photo when he's got home. And the ears are too big. And it's got a smudge on its face. And he's put it on the computer and he's asked a vet. And the vet's said a zebra's got a black nose. And the zoo said it was a zebra. They said, that's a zebra. And it had been warm, and it's started to run. It's all gone down its legs. And there's a little lad stood there and he's said, dad. And his dad's said, I know. And it's gone hee haw."
SUBJECT = "donkey painted with black and white stripes to pass as a zebra in a zoo in Cairo, paint running"
PARTS = {"nucleus": "Bigwednesday", "membrane": "Isthatyours", "cytoplasm": ("Drop", "ripples"), "sky": "Tophalfopen"}
ORIGIN = {
    "maker": "a living donkey who is being very good about it",
    "today": "a feller with some black paint",
    "needs": "a zoo in Egypt that hadn't got a zebra",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FENCE, PAINT, DONKEY = W.TEAMS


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



def donkey(w):
    P = curve([at(-450, 560, -10), at(-220, 600, 0), at(80, 580, 0), at(330, 590, 20), at(440, 630, 40)], 500, 900, 18); tube_(w, P, [(0, 140), (0.3, 172), (0.7, 170), (1, 140)], "body", 40, 11, lambda t, a, i, q: PAINT if i % 4 == 1 or (i % 4 == 2 and q % 5 == 0) else (W.BLUE if i % 4 == 3 and q % 4 == 0 else DONKEY), Z)
    N = curve([at(400, 640, 50), at(500, 700, 110), at(540, 720, 190)], 600, 1010, 18); tube_(w, N, [(0, 134), (1, 96)], "neck", 36, 11, lambda t, a, i, q: PAINT if i % 3 == 1 else DONKEY, Z)
    c = at(570, 610, 320); f = W.unit(at(0.46, -0.50, 0.73)); s, u = hd(w, c, f, (116, 114, 150), 210, (31, 24, 31), lambda i, d: DONKEY)
    for g in range(7):
        R = 80 - 4 * g
        for i in range(10):
            a = i / 10 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(c + f * (130 + 27 * g) - u * (10 + 3 * g) + o * R, o, f, (math.tau * R / 10 * 0.88, 26, 25), W.BLUE if g > 3 else (PAINT if g == 1 else DONKEY))
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 22 + f * 62, W.unit(s * m + f * 0.6), u, 52, FENCE)
        w.part = "nostril"; w.plate(c + f * 318 + s * m * 26 - u * 20, f, u, (24, 36, 32), FENCE)
        E = [c + s * m * (56 + 13 * k) + u * (104 + 31 * k) - f * (10 + 6 * k) for k in range(8)]; w.part = "ear"; rd(w, [p for p in E if np.linalg.norm(p) < 1105], 74, 36, 40, lambda k, *_: W.BLUE if 1 < k < 6 else DONKEY, normal=f, taper=lambda t: 0.75 + 0.8 * math.sin(math.pi * t) - 0.25 * t)
        for x, z in ((-410, 96), (390, 104)):
            L = [at(x + 10 * math.sin(k * 0.6), 440 - 54 * k, z * m) for k in range(20)]; tube_(w, W.resample(np.array(L), 18), [(0, 88), (0.4, 54), (0.85, 46), (1, 66)], "leg", 30, 14, lambda t, a, i, q: FENCE if t > 0.94 else (PAINT if i % 4 == 1 or (i % 4 == 2 and q % 3 == 0) else DONKEY), Z)
    w.part = "mane"; M = [p + Y * 160 - X * 60 for p in W.resample(np.array(N), 34)]; rd(w, [p for p in M if np.linalg.norm(p) < 1100], 60, 50, 32, lambda k, *_: PAINT if k % 2 else W.BLUE)
    T = curve([at(-580, 600, 0), at(-690, 500, 0), at(-720, 250, 20), at(-690, 80, 30)], 560, 1050, 30); w.part = "tail"; rd(w, T, 38, 38, 29, lambda k, *_, n=len(T): PAINT if k > n - 6 else DONKEY)


def paint(w):
    for x, z in ((-410, 96), (-410, -96), (390, 104), (390, -104)):        # it's all gone down its legs
        for j in range(3):
            R = 60 + 52 * j; n = int(math.tau * R / 46)
            for i in range(n):
                a = i / n * math.tau; w.part = "puddle"; p = at(x, -640, z) + X * R * math.cos(a) * 1.3 + Z * R * math.sin(a); w.plate(p, Y, X * math.cos(a) + Z * math.sin(a), (42, 24, 46), W.BLUE if j == 2 and i % 4 == 0 else PAINT)
    h, s = man_(w, at(-790, -640, 400), 480, W.unit(at(0.6, 0.55, 0.5)), FENCE, DONKEY, "man")   # with some black paint
    b = at(-560, -120, 560); d = W.unit(at(0.7, 0.55, -0.2)); w.part = "brush"; rd(w, [b + d * 32 * k for k in range(7)], 30, 40, 30, lambda k, *_: PAINT if k > 4 else W.BLUE, taper=lambda t: 0.8 + 0.9 * t)
    c = at(-440, -640, 640)
    for j in range(4):
        for i in range(12):
            a = i / 12 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "tin"; w.plate(c + o * 84 + Y * 46 * j, o, Y, (40, 34, 43), W.BLUE if j == 1 else PAINT)


def zoo(w):
    for i in range(33):
        a = math.radians(168 + 204 * i / 32); o = X * math.cos(a) + Z * math.sin(a); w.part = "fence"; rd(w, [p for p in (o * 900 + Y * (-600 + 62 * k) for k in range(9)) if np.linalg.norm(p) < 1090], 46, 34, 60, lambda k, *_: W.BLUE if k == 8 else FENCE, normal=o)
    for y in (-420, -240):
        w.part = "bar"; rd(w, [X * 850 * math.cos(a) + Z * 850 * math.sin(a) + Y * y for a in np.linspace(math.radians(168), math.radians(372), 48)], 40, 30, 60, FENCE)
    for j in range(5):
        r = 420 + 122 * j; n = int(math.tau * r / 112)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r - Y * 700; w.part = "ground"
            if np.linalg.norm(p) < 1090:
                w.plate(p, Y, o, (math.tau * r / n * 0.88, 14, 114), W.BLUE if (i * 7 + j * 3) % 13 == 0 else FENCE)
    c = at(700, -330, 520)                                                 # and it said zebra on the board
    for i in range(6):
        for j in range(4):
            w.part = "board"; w.plate(c + X * 44 * (i - 2.5) + Y * 44 * (j - 1.5), Z, Y, (42, 36, 42), PAINT if i % 2 else W.BLUE)
    w.part = "post"; rd(w, [c - Y * (110 + 44 * k) for k in range(5)], 40, 40, 42, FENCE)


def build(w):
    donkey(w)
    paint(w)
    zoo(w)
    B.first(w, "nostril", "eye", "muzzle", "ear", "head", "mane", "neck", "leg", "body", "tail", "brush", "tin", "puddle", "manface", "man", "board", "post", "bar", "fence", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(800, 780, 1260).tolist(), "target": at(480, 620, 180).tolist(), "fov": 74},
    "paint": {"pos": at(-620, -20, 1280).tolist(), "target": at(-420, -300, 300).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Bee", "Time"), ("Gecko", "Charge"), ("Equus", "Space"))]
HIVES = []
