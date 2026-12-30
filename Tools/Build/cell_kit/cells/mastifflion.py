"""A big shaggy dog stood over the core in the lion's cage, with a sign up that says LION.

It was going all right until somebody clapped.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mastifflion"
SEED = 1852
NAME = "It Was All Right Until It Barked"
DESCRIPTION = "There was a zoo in China and they'd had to send the lion away, he was going to have some babies. And they'd got a cage with lion on it and nobody in. And one of the keepers had a dog. And it's a big thing, it's a Tibetan one, it's got a mane on it out here. So they've put him in. They said it was only for the weekend. And there's a lady come with her little lad, he's six, he'd been doing the noises. He'd done a lion on the bus. And they've got to the cage and she said, there he is. And it's stood up. It's shook itself. And the little lad's gone, roar. And it's gone, woof. And nobody said anything. And they went along a bit and there was a leopard, and that was a fox. And there was two snakes, and they've looked at them for quite a while. She got her fifteen yuan back. He's never been so happy. He's had a word with a lion."
SUBJECT = "zoo in China that passed off a Tibetan mastiff dog as a lion, in a cage with a sign, until it barked"
PARTS = {"nucleus": "Bigwednesday", "membrane": "Onemorechapter", "cytoplasm": ("Bone", "even"), "sky": "Heknowstheway"}
ORIGIN = {
    "maker": "a living dog who was only doing the weekend",
    "today": "a little lad who does the noises",
    "needs": "a zoo in China, on a Saturday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CAGE, SIGN, DOG = W.TEAMS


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



def dog(w):
    P = curve([at(-560, 430, 0), at(-420, 560, 0), at(-80, 620, 0), at(240, 610, 20), at(420, 580, 60)], 550, 920, 17); tube_(w, P, [(0, 118)] + [(0.1 + 0.1 * k, 168 - 16 * (k % 2)) for k in range(9)] + [(1, 150)], "body", 38, 7, lambda t, a, i, q: W.BLUE if i % 6 == 0 and q % 2 == 0 else DOG, Z)
    c = at(560, 640, 220); f = W.unit(at(0.52, -0.22, 0.82)); s, u = hd(w, c, f, (124, 122, 122), 190, (31, 22, 31), lambda i, d: DOG)
    for g in range(4):
        R = 66 - 5 * g
        for i in range(11):
            a = i / 11 * math.tau; o = s * math.cos(a) * 1.1 + u * math.sin(a) * 0.9; w.part = "muzzle"; w.plate(c + f * (114 + 25 * g) - u * 26 + o * R, W.unit(o), f, (math.tau * R / 11 * 0.88, 24, 24), W.BLUE)
    lump(w, c + f * 222 - u * 4, s, u, f, (36, 26, 20), 10, 22, lambda i, d: CAGE, "nose", 30)
    for i in range(-2, 3):
        w.part = "tongue"; w.plate(c + f * 196 - u * 108 + s * 17 * i, f, u, (16, 40, 60), SIGN)
    for m in (-1, 1):
        eye_(w, c + s * m * 54 + u * 36 + f * 112, W.unit(f + s * m * 0.3), u, 46, CAGE)
    for g, (r, n, L) in enumerate(((142, 17, 74), (208, 23, 82), (276, 29, 84))):   # it's got a mane on it out here
        for i in range(n):
            a = (i + 0.5 * (g % 2)) / n * math.tau; o = s * math.cos(a) + u * math.sin(a); p = c - f * (6 + 46 * g) + o * (r + 12); w.part = "mane"
            if 470 < np.linalg.norm(p) < 1115:
                w.plate(p, W.unit(f + o * 0.3), o, (math.tau * r / n * 0.84, 30, L * 0.92), W.BLUE if g == 1 and i % 2 or g == 2 and i % 3 == 0 else DOG)
    for x, z, b in ((400, 150, 50), (330, -140, -30), (-430, 140, -40), (-500, -140, 40)):
        L = curve([at(x, 440, z), at(x + b * 0.5, 120, z), at(x + b, -220, z), at(x + b, -560, z)], 470, 960, 19); tube_(w, L, [(0, 118), (0.4, 82), (1, 60)], "leg", 33, 7, lambda t, a, i, q: W.BLUE if i % 7 == 3 and q % 2 else DOG, Z); lump(w, L[-1] + at(24, -24, 10), X, Y, Z, (88, 36, 70), 24, 30, lambda i, d: DOG, "paw", 24)
    T = curve([at(-600, 480, 0), at(-760, 620, 0), at(-740, 780, 0), at(-560, 800, 0)], 640, 1040, 20); tube_(w, T, [(0, 56), (0.5, 96), (1, 40)], "tail", 34, 13, lambda t, a, i, q: W.BLUE if t > 0.8 else DOG, Z)


FONT = {"L": "100100100100111", "I": "111010010010111", "O": "111101101101111", "N": "10011101101110011001"}


def cage(w):
    for q in range(26):
        a = q / 26 * math.tau; x, z = 900 * math.cos(a), 900 * math.sin(a)
        if not (z > 300 and abs(x) < 620):
            w.part = "bar"; rd(w, [p for p in (at(x, -560 + 62 * k, z) for k in range(20)) if np.linalg.norm(p) < 1108], 26, 26, 58, CAGE)
    for y in (-590, 40):
        for i in range(54):
            a = i / 54 * math.tau; p = at(900 * math.cos(a), y, 900 * math.sin(a))
            if y < 0 or not (p[2] > 300 and abs(p[0]) < 620):
                w.part = "rail"; w.plate(p, Y, at(math.cos(a), 0, math.sin(a)), (math.tau * 900 / 54 * 0.9, 34, 50), W.BLUE if i % 3 == 0 else CAGE)
    for j in range(5):
        r = 480 + 96 * j; n = int(math.tau * r / 100)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r - Y * 650; w.part = "floor"; w.plate(p, Y, o, (math.tau * r / n * 0.88, 13, 90), W.BLUE if (i + 2 * j) % 9 == 0 else CAGE)
    b = at(0, -400, 800)
    for i in range(19):
        for j in range(6):
            w.part = "sign"; w.plate(b + X * 40 * (i - 9) + Y * 40 * (j - 2.5), Z, Y, (38, 70, 38), W.BLUE if i in (0, 18) or j in (0, 5) else SIGN)
    for q, ch in enumerate("LION"):
        for k, on in enumerate(FONT[ch]):
            if on == "1":
                w.part = "word"; w.plate(b + X * -((k % (4 if ch == "N" else 3) - (1.5 if ch == "N" else 1)) * 40 + (q - 1.5) * 155) + Y * (2 - k // (4 if ch == "N" else 3)) * 33 + Z * 58, Z, Y, (38, 40, 31), CAGE)
    man_(w, at(780, -560, 460), 420, W.unit(at(-0.5, 0.6, 0.3)), SIGN, SIGN, "mum"); man_(w, at(600, -640, 640), 270, W.unit(at(-0.1, 0.7, -0.5)), SIGN, SIGN, "lad")


def build(w):
    dog(w)
    cage(w)
    B.first(w, "nose", "eye", "tongue", "muzzle", "head", "mane", "paw", "leg", "tail", "body", "word", "sign", "ladface", "lad", "mumface", "mum", "bar", "rail", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(520, 760, 1240).tolist(), "target": at(420, 520, 180).tolist(), "fov": 76},
    "sign": {"pos": at(-60, -280, 1300).tolist(), "target": at(0, -400, 200).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Mouse", "Time"), ("Swallow", "Charge"), ("Butterfly", "Space"))]
HIVES = []
