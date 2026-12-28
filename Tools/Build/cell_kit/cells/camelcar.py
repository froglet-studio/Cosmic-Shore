"""The side of a very small car with the core for the door, and a camel in it, and the front end of the camel's out of the roof.

It's got its belt on.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "camelcar"
SEED = 1807
NAME = "They Had Only Gone Out for a Lamp"
DESCRIPTION = "There's a man been stopped on a road in Saudi, and he's got a camel in the back of a hatchback. It's sat down, it's got its legs folded under. And it's looking out of the window. It's quite happy. And the policeman's said, what's that? And he's said it's a camel. And he's said I can see it's a camel. And how he'd got it in, nobody knows. It took five of them to get it out. He'd been to a market, he'd gone for a lamp. And he's seen it, and he liked its face. And they said do you want it delivering, and it was forty pounds, and he said, I'll manage. And he's put the seats down. And it's had its head on his shoulder the whole way. He said it was company. And he'd only got the one speeding ticket, and the camel's in the photograph, looking straight at it."
SUBJECT = "a camel in the back of a hatchback car with its head out"
PARTS = {"nucleus": "Parksanywhere", "membrane": "Couldyouturnitdown", "cytoplasm": ("Grain", "even"), "sky": "Hehasntgotalicence"}
ORIGIN = {
    "maker": "a living camel with a face somebody liked",
    "today": "a man who had only gone out for a lamp",
    "needs": "a road in Saudi Arabia, with a policeman on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SAND, CAR, CAMEL = W.TEAMS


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


def wheel_(w, c, n, R, tag, C, D):
    """a wheel seen along n"""
    g = W.unit(np.cross(n, Y + X * 0.01)); h = np.cross(g, n)
    for r, k, t, C1 in ((R, 22, 52, C), (R * 0.55, 12, 40, D), (R * 0.2, 5, 40, W.BLUE)):
        for i in range(k):
            a = i / k * math.tau; o = g * math.cos(a) + h * math.sin(a); p = c + o * r; w.part = tag; w.plate(p, n, o, (math.tau * r / k * 0.88, t, R * 0.34), C1) if 520 < np.linalg.norm(p) < 1108 else None


def camel(w):
    P = curve([at(-600, 480, 0), at(-460, 640, 10), at(-260, 800, 20), at(-60, 640, 30), at(180, 640, 60)], 600, 1000, 20); tube_(w, P, [(0, 116), (0.5, 120), (1, 150)], "body", 38, 40, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else CAMEL, Z)
    N = curve([at(200, 620, 80), at(420, 540, 220), at(600, 560, 320), at(660, 720, 350)], 560, 1060, 18); tube_(w, N, [(0, 150), (0.4, 108), (1, 82)], "neck", 34, 40, lambda t, f, i, q: W.BLUE if i % 6 == 0 and math.sin(f) < 0 else CAMEL, Z)
    c = at(610, 730, 400); f = W.unit(at(0.30, -0.22, 0.93)); s, u = hd(w, c, f, (106, 100, 112), 180, (30, 26, 30), lambda i, d: CAMEL)
    for g in range(5):
        R = 72 - 4 * abs(g - 3)
        for i in range(10):
            a = i / 10 * math.tau; o = s * math.cos(a) * 0.95 + u * math.sin(a) * 0.8; w.part = "muzzle"; w.plate(c + f * (102 + 27 * g) - u * (30 + 4 * g) + o * R, W.unit(o), f, (math.tau * R / 10 * 0.86, 28, 26), W.BLUE if g > 1 else CAMEL)
    for m in (-1, 1):
        w.part = "nostril"; w.plate(c + f * 236 + s * m * 26 - u * 14, f, W.unit(u + s * m * 0.7), (20, 30, 44), CAR)
        eye_(w, c + s * m * 82 + u * 30 + f * 52, W.unit(s * m + f * 0.8), u, 52, CAR)
        for g in range(4):                                                 # he liked its face
            w.part = "lash"; rd(w, [c + s * m * (100 + 14 * k) + u * (62 + 7 * k) + f * (40 + 18 * g + 6 * k) for k in range(3)], 11, 12, 16, W.BLUE)
        w.part = "ear"; rd(w, [c + s * m * (70 + 20 * k) + u * (92 + 16 * k) - f * 40 for k in range(4)], 42, 30, 24, lambda k, *_: W.BLUE if k == 3 else CAMEL, taper=lambda t: 1.1 - 0.5 * t)
    w.part = "lip"; rd(w, [c + f * 232 - u * 62 + s * 22 * (k - 3) for k in range(7)], 20, 24, 21, CAR)
    for x in (-700, -640):
        w.part = "tail"; rd(w, [at(x - 12 * k, 470 - 34 * k, 60) for k in range(9)], 30, 30, 33, lambda k, *_: W.BLUE if k > 6 else CAMEL) if x == -700 else None


def car(w):                                                                # he'd put the seats down
    for r, C, th in ((450, W.BLUE, 60), (510, CAR, 30), (568, CAR, 20)):
        n = int(math.tau * r / 60)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "door"; w.plate(o * r + Z * 230, Z, o, (math.tau * r / n * 0.9, th, 52), C)
    F = lambda x: 40 if x > 640 else 330 if abs(x) <= 640 else 300          # a bonnet on it, and no boot to speak of
    for i in range(27):
        x = -960 + 73.8 * i
        for j in range(12):
            y = -470 + 70 * j; p = at(x, y, 230)
            if x * x + y * y > 632 ** 2 and y < F(x) and np.linalg.norm(p) < 1120:
                w.part = "panel"; w.plate(p, Z, Y, (69, 18, 65), W.BLUE if j == 2 or (i, j) in ((25, 5), (0, 5)) else CAR)
    for m in (-1, 1):
        for z in (250, -420):
            wheel_(w, at(640 * m, -560, z + 40), Z, 196, "wheel", CAR, SAND)
    for a, b in ((at(700, 60, 200), at(520, 480, 170)), (at(-760, 320, 200), at(-690, 500, 150))):
        n = max(5, int(np.linalg.norm(b - a) / 44)); w.part = "post"; rd(w, [a + (b - a) * k / (n - 1) for k in range(n)], 40, 40, 42, lambda k, *_: W.BLUE if k == 2 else CAR)
    slab(w, "panel", at(0, -480, -100), X * 1300, Z * 560, 18, 8, ANY, lambda i, j: CAR, 14)
    w.part = "aerial"; rd(w, [at(-860 - 9 * k, 330 + 30 * k, 180) for k in range(13)], 15, 18, 30, W.BLUE)


def road(w):
    for j in range(12):
        for i in range(17):
            x, z = -800 + 100 * i, -560 + 106 * j; p = at(x, -830 + 26 * math.sin(x * 0.006 + 0.7 * j) * (abs(z - 200) > 330), z); w.part = "sand"
            if np.linalg.norm(p) < 1105:
                w.plate(p, W.unit(Y - X * 0.15 * math.cos(x * 0.006 + 0.7 * j)), X, (93, 15, 99), W.BLUE if j == 7 and i % 2 else SAND)
    h, s = man_(w, at(890, -660, 420), 330, W.unit(at(-0.8, 0.3, 0.3)), SAND, SAND, "police"); w.part = "cap"; rd(w, [h + Y * 56 + W.unit(at(-0.8, 0, 0.3)) * (22 * k - 40) for k in range(6)], 84, 34, 22, W.BLUE, normal=Y)
    for q, (x, z) in enumerate(((-930, -330), (900, -420))):               # and a palm, for something to look at
        n = 15; T = [at(x + 6 * k * math.sin(q + k * 0.2), -700 + 52 * k, z) for k in range(n)]; w.part = "palm"; rd(w, T, 52, 48, 50, lambda k, *_: W.BLUE if k % 3 == 0 else SAND)
        for i in range(8):
            a = i / 8 * math.tau; d = X * math.cos(a) + Z * math.sin(a); w.part = "palm"; rd(w, [T[-1] + Y * 44 + d * (34 + 38 * k) + Y * (14 * k - 5 * k * k) for k in range(6)], 50, 24, 38, lambda k, *_: W.BLUE if k == 5 else SAND, taper=lambda t: 1.1 - 0.5 * t, normal=Y)


def build(w):
    camel(w)
    car(w)
    road(w)
    B.first(w, "eye", "lash", "nostril", "lip", "muzzle", "ear", "head", "neck", "tail", "body", "door", "wheel", "post", "aerial", "panel", "cap", "policeface", "police", "palm", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(700, 700, 1260).tolist(), "target": at(420, 520, 300).tolist(), "fov": 78},
    "back": {"pos": at(-660, 420, 1120).tolist(), "target": at(-260, 360, 100).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "FanAloe", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BarrelCactus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Beetle", "Time"), ("Butterfly", "Charge"), ("Swallow", "Space"))]
HIVES = []
