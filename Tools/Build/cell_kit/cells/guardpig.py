"""A pig stood over the core behind a gate with a sign on it, and somebody's up on the wall.

The sign's about the dog. There's never been a dog.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "guardpig"
SEED = 1833
NAME = "It Does Say on the Gate"
DESCRIPTION = "There was a farm and they'd had things took. It was a drill, and then it was a trailer. So he's put a sign up. It says beware of the dog. And they hadn't got a dog. They'd got a pig. And she'd grown up next door to an Alsatian, and she'd picked it up. She barks. It's a very good bark, it's only a bit damp. And a feller's come over the wall at two in the morning and he's heard her. And he's thought, that's a big dog. And he's stopped still. And she's come round the corner of the barn, she's forty stone. And he's shone his torch on her. And he didn't know what to do, he'd brought a sausage. And he's gone back up the wall, and that's where they've found him. He asked for a policeman. And she'd had the sausage. She'd not looked into it."
SUBJECT = "guard pig that barks behind a beware of the dog sign, a pig keeping a burglar out of a farmyard"
PARTS = {"nucleus": "Heisgoodatthis", "membrane": "Roots", "cytoplasm": ("Spore", "even"), "sky": "Moonrise"}
ORIGIN = {
    "maker": "a living pig who grew up next to an Alsatian",
    "today": "a feller with a torch and a sausage",
    "needs": "a farmyard, at two in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
YARD, SIGN, PIG = W.TEAMS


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



def pig(w):
    P = curve([at(-600, 420, 20), at(-440, 600, 20), at(-100, 690, 20), at(260, 680, 40), at(500, 580, 70)], 560, 980, 17); tube_(w, P, [(0, 150), (0.25, 226), (0.6, 240), (0.85, 216), (1, 150)], "body", 42, 7, lambda t, a, i, q: W.BLUE if (3 * i + 7 * q) % 23 == 0 else PIG, Z)
    c = at(610, 560, 260); f = W.unit(at(0.62, -0.20, 0.76)); s, u = hd(w, c, f, (170, 166, 150), 270, (36, 24, 36), lambda i, d: PIG)
    for m in (-1, 1):
        eye_(w, c + s * m * 96 + u * 52 + f * 104, W.unit(f + s * m * 0.6), u, 48, YARD); w.part = "ear"
        for r in range(4):
            for j in range(4 - r):
                w.plate(c + s * m * (104 + 10 * r) + s * (j - (3 - r) / 2) * 34 + u * (146 + 27 * r - 4 * r * r) + f * (4 + 26 * r), W.unit(f * 0.7 + u * 0.7), u, (32, 34, 40), W.BLUE if r == 0 else PIG)
    for g in range(4):
        R = 82 - 4 * g + (14 if g == 3 else 0)
        for i in range(13):
            a = i / 13 * math.tau; o = s * math.cos(a) * 1.1 + u * math.sin(a) * 0.86; w.part = "snout"; w.plate(c + f * (140 + 29 * g) - u * 26 + o * R, W.unit(o), f, (math.tau * R / 13 * 0.88, 24, 27), W.BLUE if g == 1 else PIG)
    d0 = c + f * 262 - u * 26; w.part = "disc"
    for i in range(-2, 3):
        for j in range(-2, 3):
            if i * i + j * j < 7:
                w.plate(d0 + s * 33 * i + u * 27 * j, f, u, (31, 34, 25), YARD if abs(i) == 1 and j == 0 else PIG)
    for k in range(2):                                                     # she barks
        r = 96 + 84 * k; w.part = "bark"; rd(w, [d0 + f * (70 + 44 * k) + s * r * math.cos(a) + u * r * math.sin(a) for a in np.linspace(-0.9, 0.9, 4 + 2 * k)], 34, 50, 42, SIGN, normal=f)
    for x, z, b in ((430, 190, 40), (370, -150, -40), (-420, 190, -30), (-500, -150, 40)):
        L = curve([at(x, 420, z), at(x + b * 0.5, 120, z), at(x + b, -200, z), at(x + b, -540, z)], 480, 1000, 20); tube_(w, L, [(0, 126), (0.5, 80), (1, 58)], "leg", 34, 8, lambda t, a, i, q: YARD if t > 0.92 else PIG, Z)
    T = [at(-700 - 34 * k * 0.9, 520 + 44 * math.sin(k * 1.05), 30 + 44 * math.cos(k * 1.05)) for k in range(9)]; w.part = "tail"; rd(w, W.resample(np.array(T), 26), 34, 40, 25, lambda k, *_: W.BLUE if k % 5 == 0 else PIG)


FONT = {"D": "110101101101110", "O": "111101101101111", "G": "111100101101111"}


def gate(w):
    for j in range(5):
        w.part = "gate"; rd(w, [at(-560 + 58 * k, -620 + 82 * j, 520 - 0.00016 * (-560 + 58 * k) ** 2) for k in range(20)], 44, 26, 54, lambda k, *_: W.BLUE if k in (0, 19) else YARD, normal=Z)
    for x in (-660, 640):
        w.part = "gate"; rd(w, [at(x, -700 + 48 * k, 440) for k in range(13)], 84, 60, 45, lambda k, *_: W.BLUE if k == 12 else YARD, normal=Z)
    b = at(0, -440, 590)                                                   # it's about the dog
    for i in range(15):
        for j in range(8):
            w.part = "sign"; w.plate(b + X * 41 * (i - 7) + Y * 41 * (j - 3.5), Z, Y, (39, 44, 39), W.BLUE if i in (0, 14) or j in (0, 7) else SIGN)
    for q, ch in enumerate("DOG"):
        for k, on in enumerate(FONT[ch]):
            if on == "1":
                w.part = "word"; w.plate(b + X * -((k % 3 - 1) * 48 + (q - 1) * 184) + Y * (2 - k // 3) * 46 + Z * 44, Z, Y, (45, 40, 43), PIG)


def yard(w):
    for j in range(6):
        r = 520 + 98 * j; n = int(math.tau * r / 96)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r - Y * 730; w.part = "yard"
            if np.linalg.norm(p) < 1110:
                w.plate(p, Y, o, (math.tau * r / n * 0.88, 13, 88), W.BLUE if (i + 2 * j) % 8 == 0 else YARD)
    for j in range(7):                                                     # and somebody's up on the wall
        for i in range(8):
            p = at(-560 - 74 * i + 36 * (j % 2), -660 + 74 * j, -420 + 30 * i); w.part = "wall"
            if 560 < np.linalg.norm(p) < 1100:
                w.plate(p, W.unit(at(0.38, 0, 0.92)), Y, (72, 30, 68), W.BLUE if (i * 2 + j) % 7 == 0 else YARD)
    h, s = man_(w, at(-880, -120, -260), 300, W.unit(at(0.75, 0.3, 0.6)), SIGN, SIGN, "burglar"); w.part = "torch"; rd(w, [at(-790 + 27 * k, 70 + 8 * k, -120 + 20 * k) for k in range(5)], 40, 46, 26, lambda k, *_: W.BLUE if k == 4 else SIGN)


def build(w):
    pig(w)
    gate(w)
    yard(w)
    B.first(w, "word", "eye", "disc", "snout", "ear", "head", "bark", "tail", "leg", "body", "sign", "torch", "burglarface", "burglar", "gate", "wall", "yard")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(620, 620, 1260).tolist(), "target": at(400, 460, 160).tolist(), "fov": 78},
    "sign": {"pos": at(-160, -380, 1170).tolist(), "target": at(-20, -420, 200).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Mouse", "Time"), ("Moth", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
