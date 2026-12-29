"""A beagle sat up behind the core with its chin on it, at baggage reclaim, and the cases going round.

It's a suitcase. There's a sausage in it. It's got all day.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "beltbeagle"
SEED = 1868
NAME = "Whose Is the Blue One With the Sausage In"
DESCRIPTION = "There's a beagle works at the airport. He's got a green coat on. And he goes up and down where the bags come out, and if you've got a sausage in, he sits down. That's all he does. He doesn't bark. He just sits down next to it and looks at you. And there's a woman come back from seeing her sister, and she's got a big blue case. And it's come round and he's sat down. And she's said, there's nothing in there. And he's looked at her. And the man's said, have you got any food. And she's said no. And he's put his chin on it. And it's going round, so he's going round with it. He's gone all the way round, past everybody, with his chin on it. And they've opened it up and there's a whole roast pig's head. It's true that, in Atlanta. She said she'd forgot. And he's got a biscuit. He'd rather have had the head."
SUBJECT = "sniffer beagle at airport baggage reclaim, luggage carousel, a sausage in a suitcase"
PARTS = {"nucleus": "Anythingtodeclare", "membrane": "Sitattheback", "cytoplasm": ("Bone", "even"), "sky": "Heknowstheway"}
ORIGIN = {
    "maker": "a living beagle with a green coat on",
    "today": "a woman who said there was nothing in there",
    "needs": "baggage reclaim, belt number four",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BELT, CASES, BEAGLE = W.TEAMS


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



def beagle(w):
    P = curve([at(0, -160, -640), at(0, 160, -600), at(0, 480, -380), at(0, 640, -170)], 540, 1000, 18); tube_(w, P, [(0, 250), (0.5, 230), (1, 150)], "body", 42, 12, lambda t, a, i, q: BELT if 0.25 < t < 0.75 else (W.BLUE if i % 6 == 0 else BEAGLE), Z)
    c = at(0, 700, 60); f = W.unit(at(0.10, -0.42, 0.90)); s, u = hd(w, c, f, (196, 178, 184), 350, (35, 24, 35), lambda i, e: W.BLUE if abs(e[0]) < 0.20 and e[1] > -0.2 else BEAGLE)
    for g in range(5):                                                     # he just sits down and looks at you
        R = 98 - 5 * g
        for i in range(12):
            a = i / 12 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(c + f * (170 + 29 * g) - u * (46 + 3 * g) + o * R, o, f, (math.tau * R / 12 * 0.88, 28, 27), W.BLUE)
    lump(w, c + f * 316 - u * 16, s, u, f, (56, 40, 34), 16, 28, lambda i, e: BELT, "nose", 32)
    for m in (-1, 1):
        eye_(w, c + s * m * 88 + u * 34 + f * 160, W.unit(f + s * m * 0.35), u, 58, BELT)
        for g in range(3):
            E = [c + s * m * (176 + 26 * math.sin(k * 0.45) + 10 * g) + u * (112 - 42 * k) - f * (50 - 52 * g) for k in range(10)]; w.part = "ear"; rd(w, E, 50, 34, 38, lambda k, *_, g=g: W.BLUE if k == 8 and g == 1 else BEAGLE, normal=W.unit(s * m + f * 0.5), taper=lambda t: 0.75 + 0.6 * math.sin(math.pi * min(1, t * 1.05)))
        A = curve([at(210 * m, 480, -300), at(440 * m, 420, -60), at(530 * m, 180, 200), at(500 * m, 40, 380)], 500, 900, 19); tube_(w, A, [(0, 104), (0.6, 78), (1, 84)], "leg", 34, 13, lambda t, a, i, q: W.BLUE if t > 0.6 else BEAGLE, Z)
        for g in (-1, 0, 1):
            lump(w, A[-1] + X * 44 * g + Z * 74 - Y * 20, X, Y, Z, (28, 32, 46), 10, 25, lambda i, e: W.BLUE, "toe", 28)
    T = curve([at(260, -200, -700), at(420, 120, -700), at(560, 420, -620)], 560, 1050, 26); w.part = "tail"; rd(w, T, 56, 50, 25, lambda k, *_, n=len(T): W.BLUE if k > n - 7 else BEAGLE)


def case(w, a, r, h, wd, C, q):
    o = X * math.cos(a) + Z * math.sin(a); t = W.unit(np.cross(Y, o)); b = o * r - Y * 330
    nx = max(3, int(wd / 46)); ny = max(3, int(h / 46))
    for i in range(nx):
        for j in range(ny):
            for m in (-1, 1):
                w.part = "case"; w.plate(b + t * 46 * (i - (nx - 1) / 2) + Y * (23 + 46 * j) + o * 52 * m, o * m, Y, (44, 34, 44), W.BLUE if (i in (1, nx - 2)) == (q % 2 == 0) and q % 3 else C)
    for j in range(ny):
        for m in (-1, 1):
            w.part = "case"; w.plate(b + t * m * (23 * nx + 6) + Y * (23 + 46 * j), t * m, Y, (70, 34, 44), C)
    for i in range(nx):
        w.part = "case"; w.plate(b + t * 46 * (i - (nx - 1) / 2) + Y * (46 * ny + 8), Y, t, (70, 34, 44), C)
    w.part = "handle"; rd(w, [b + Y * (46 * ny + 58) + t * 32 * k for k in (-1, 0, 1)], 26, 34, 30, W.BLUE)


def belt(w):
    n = 46                                                                 # and it's going round
    for i in range(n):
        a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a)
        for k in range(4):
            w.part = "belt"; w.plate(o * (610 + 88 * k) - Y * 372, W.unit(Y + o * 0.10), o, (math.tau * (610 + 88 * k) / n * 0.92, 15, 84), W.BLUE if i % 6 == 0 else BELT)
        for j in range(4):
            w.part = "skirt"; p = o * 920 - Y * (420 + 66 * j)
            if np.linalg.norm(p) < 1090:
                w.plate(p, o, Y, (math.tau * 920 / n * 0.92, 14, 60), W.BLUE if j == 0 else BELT)
    for q, (a, h, wd) in enumerate(((32, 210, 230), (62, 150, 300), (118, 190, 260), (148, 250, 190), (180, 170, 260), (212, 230, 200), (330, 200, 240), (0, 160, 280))):
        case(w, math.radians(a), 770, h, wd, CASES, q)
    b = at(0, -262, 770)                                                    # there's nothing in there
    for g in range(4):
        w.part = "sausage"; lump(w, b + X * (g - 1.5) * 96 + Y * 14 * math.cos(g * 3), X, Y, Z, (50, 34, 34), 22, 26, lambda i, e: BEAGLE, "sausage", 30)
    c = at(620, 560, -560)                                                 # belt number four
    for i in range(6):
        for j in range(6):
            w.part = "sign"; w.plate(c + X * 46 * (i - 2.5) + Y * 46 * (j - 2.5), Z, Y, (44, 34, 44), CASES)
    for k in range(15):
        if "101101111001001"[k] == "1":
            w.part = "four"; w.plate(c - X * (k % 3 - 1) * 46 + Y * (2 - k // 3) * 46 + Z * 48, Z, Y, (44, 38, 44), W.BLUE)


def build(w):
    beagle(w)
    belt(w)
    B.first(w, "nose", "eye", "muzzle", "ear", "head", "toe", "leg", "body", "tail", "sausage", "handle", "four", "case", "sign", "belt", "skirt")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(200, 760, 1320).tolist(), "target": at(20, 560, 80).tolist(), "fov": 74},
    "sausage": {"pos": at(-120, 60, 1330).tolist(), "target": at(0, -280, 560).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Swallow", "Time"), ("Bee", "Charge"), ("Moth", "Space"))]
HIVES = []
