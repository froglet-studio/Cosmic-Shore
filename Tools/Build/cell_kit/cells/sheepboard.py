"""A sheep on a skateboard going down a hill, over the core, and a lad at the bottom with no skateboard.

It only got on to eat it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sheepboard"
SEED = 1875
NAME = "It Has Never Had a Lesson"
DESCRIPTION = "There's a lad in Wales and he lives up a hill, and he's got a skateboard. And he's left it at the top, he's gone in for his tea. And there's a sheep. And it's had a sniff of it. And it's put its front feet on, to see. And it's gone. And its back feet have had to come and all. So it's got four feet on, and it's going down the hill. And it's not said anything. It's just looking ahead. And there's a bend at the chapel, and it's leaned. It's gone round. And there's two old ladies at the bus stop and it's gone past. And one of them said, was that a sheep. And it's gone by the school, and it's gone by the pub. And it's come to a stop, outside the butcher's. And it's got off. And it's gone in a field. And he's come out and there's no skateboard. And there's a sheep stood at the bottom of the hill, looking at the top of it."
SUBJECT = "sheep riding a skateboard down a hill in Wales past a bus stop"
PARTS = {"nucleus": "Inthirtyminutes", "membrane": "Straightfromthesheep", "cytoplasm": ("Clover", "even"), "sky": "Betteruphere"}
ORIGIN = {
    "maker": "a living sheep who leaned",
    "today": "a lad who has gone in for his tea",
    "needs": "a hill in Wales with a bend at the chapel",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HILL, BOARD, SHEEP = W.TEAMS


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

def tilt(x, y, z):
    """everything that's on the board is going downhill"""
    a = math.radians(-9); return at(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)


def sheep(w):
    U = W.unit(tilt(0, 1, 0)); D = W.unit(tilt(1, 0, 0))
    P = [tilt(x, 610 + 20 * math.cos(x * 0.01), 0) for x in range(-520, 471, 20)]; tube_(w, W.resample(np.array(P), 18), [(0, 130), (0.2, 196), (0.8, 200), (1, 140)], "fleece", 50, 22, lambda t, a, i, q: W.BLUE if (2 * i + 3 * q) % 7 == 0 else SHEEP, Z)
    for q in range(38):
        a = q * W.GOLDEN; x = -490 + 920 * ((q * 0.7549) % 1); v = U * math.cos(a) + Z * math.sin(a)
        if v @ Y > -0.35:
            lump(w, tilt(x, 610, 0) + v * 214, D, U, Z, (46, 46, 46), 14, 30, lambda i, d, q=q: W.BLUE if q % 4 == 0 else SHEEP, "curl", 30)
    c = tilt(640, 690, 220); f = W.unit(at(0.60, -0.30, 0.74)); s, u = hd(w, c, f, (102, 104, 124), 170, (30, 26, 30), lambda i, d: HILL)
    snout_(w, c, s, u, f, 80, 6, 3, 112, 27, 16, lambda g, i: HILL if g < 2 else W.BLUE, k=10)
    for m in (-1, 1):
        eye_(w, c + s * m * 80 + u * 18 + f * 60, W.unit(s * m + f * 0.7), u, 52, SHEEP)
        w.part = "ear"; rd(w, [c + s * m * (100 + 32 * k) + u * (46 - 13 * k) for k in range(5)], 50, 36, 31, lambda k, *_: W.BLUE if k in (1, 2) else HILL, normal=f, taper=lambda t: 1.2 - 0.6 * t)
        w.part = "nostril"; w.plate(c + f * 186 + s * m * 28 - u * 22, f, u, (20, 36, 24), SHEEP)
        for x in (-490, 480):
            tube_(w, W.resample(np.array([tilt(x + 14 * math.sin(k * 0.5), 440 - 52 * k, 100 * m) for k in range(18)]), 18), [(0, 74), (0.3, 46), (0.88, 42), (1, 60)], "leg", 28, 16, lambda t, a, i, q: W.BLUE if t > 0.9 else HILL, Z)
    tube_(w, W.resample(np.array([tilt(420, 640, 40), tilt(520, 690, 110), tilt(610, 700, 180)]), 18), [(0, 150), (1, 96)], "neck", 36, 24, lambda t, a, i, q: W.BLUE if i % 4 == 0 else SHEEP, Z)
    lump(w, c + u * 118 - f * 24, s, u, f, (84, 48, 66), 34, 30, lambda i, d: W.BLUE if i % 3 == 0 else SHEEP, "topknot", 32); lump(w, tilt(-670, 640, 0), D, U, Z, (70, 62, 56), 26, 30, lambda i, d: SHEEP, "tail", 32)


def board(w):
    U = W.unit(tilt(0, 1, 0)); D = W.unit(tilt(1, 0, 0))
    for i in range(27):
        x = -740 + 57 * i; t = (i - 13) / 13; kick = 110 * max(0, abs(t) - 0.72) / 0.28; wd = 3 if abs(t) < 0.88 else 2
        for j in range(-wd, wd + 1):
            p = tilt(x, -530 + kick, 62 * j); w.part = "deck"
            if np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(U - D * 0.6 * np.sign(t) * (kick > 0)), D, (58, 44, 54), W.BLUE if j == 0 or i in (4, 22) else BOARD)
    for x in (-470, 470):
        for m in (-1, 1):
            c = tilt(x, -640, 190 * m)
            for h in (-1, 0, 1):
                for i in range(14):
                    a = i / 14 * math.tau; o = D * math.cos(a) + U * math.sin(a); w.part = "wheel"; w.plate(c + o * 80 + Z * 36 * h, o, Z, (33, 40, 34), W.BLUE if i % 4 == 0 else BOARD)
        w.part = "axle"; rd(w, [tilt(x, -620, 40 * k) for k in range(-3, 4)], 44, 44, 38, BOARD)
    for q in range(16):                                                    # and it's gone
        y = -300 + 60 * (q % 8); z = 260 if q < 8 else -260; w.part = "whoosh"; L = 5 + q % 4; Q = [tilt(-640 - 44 * k, y, z) for k in range(L)]; rd(w, [p for p in Q if np.linalg.norm(p) < 1085], 18, 34, 42, W.BLUE)


def hill(w):
    for i in range(-9, 10):
        for j in range(-6, 8):
            p = tilt(112 * i, -770 + 0.00010 * (112 * j) ** 2, 118 * j); w.part = "road"
            if np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(tilt(0, 1, 0)), Z, (108, 12, 112), W.BLUE if j == 0 and i % 2 else HILL)
    man_(w, at(760, -640, 480), 360, W.unit(at(-0.4, 0.6, 0.65)), BOARD, SHEEP, "lad")   # there's no skateboard
    for q, (x, z) in enumerate(((-840, 330), (-760, 520))):                 # two old ladies at the bus stop
        man_(w, at(x, -480, z), 270, W.unit(at(0.5, 0.6, 0.6)), BOARD, SHEEP, "lady")
    w.part = "stop"; rd(w, [at(-960, -420 + 56 * k, 200) for k in range(11)], 34, 34, 54, BOARD)


def build(w):
    sheep(w)
    board(w)
    hill(w)
    B.first(w, "nostril", "eye", "muzzle", "ear", "topknot", "head", "neck", "curl", "tail", "fleece", "leg", "axle", "wheel", "deck", "ladface", "lad", "ladyface", "lady", "stop", "whoosh", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(780, 760, 1240).tolist(), "target": at(420, 580, 140).tolist(), "fov": 74},
    "lad": {"pos": at(720, -140, 1260).tolist(), "target": at(480, -360, 240).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Swallow", "Time"), ("Butterfly", "Charge"), ("Bee", "Space"))]
HIVES = []
