"""An octopus on the ice at a hockey match, sat on the core with its arms out in every direction, and two men with sticks.

Somebody's thrown it. They do that.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "octopusice"
SEED = 1885
NAME = "It Is Good Luck, Apart From for That One"
DESCRIPTION = "There's an ice hockey team, and you had to win eight matches to get the cup. And there's two brothers had a fish shop, and they've thought, eight, that's an octopus. So they've took one. Under a coat. And they've thrown it on the ice. And the team won all eight. So now everybody does it. And there's a man there and he does the ice, he drives the machine, and he has to go and get them. He gets it by the head and he swings it round, and everybody cheers. And there was one night there was thirty-six. And there's a feller at the fish counter, he won't sell you one till you've said it's for that. He gives you a talk. He says, boil it first, it's got no bounce if it's not been boiled. And this one's not been boiled. This one's sat up. And it's got hold of the puck. And they've blown the whistle, and nobody's going to go and get it."
SUBJECT = "octopus thrown on the ice at an ice hockey match for luck, eight arms for eight wins"
PARTS = {"nucleus": "Fromthetop", "membrane": "Cilia", "cytoplasm": ("Snowflake", "even"), "sky": "Rightthroughthemiddle"}
ORIGIN = {
    "maker": "a living octopus who has not been boiled",
    "today": "two brothers with a fish shop",
    "needs": "an ice rink in the third period, with the whistle gone",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MEN, ICE, OCTOPUS = W.TEAMS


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

def octopus(w):
    c = at(0, 760, 60); f = W.unit(at(0.10, -0.36, 0.93)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "mantle"
    ball(w, c, (s, u, f), (246, 268, 250), 430, (40, 12, 40), lambda i, d: W.BLUE if i % 11 == 0 else OCTOPUS)
    for m in (-1, 1):                                                      # this one's sat up
        o = c + s * m * 136 - u * 30 + f * 232; lump(w, o, s, u, f, (72, 66, 60), 26, 32, lambda i, d: OCTOPUS, "brow", 26); eye_(w, o + f * 58, W.unit(f + s * m * 0.3), u, 62, MEN); w.part = "pupil"; w.plate(o + f * 104, W.unit(f + s * m * 0.3), u, (50, 22, 14), MEN)
    for k in range(8):
        a = math.radians(130 + 40 * k); o = X * math.cos(a) + Z * math.sin(a); g = X * -math.sin(a) + Z * math.cos(a); sg = 1 if k % 2 else -1
        A = curve([o * 300 + Y * 520, o * 520 + Y * 300, o * 610 + Y * -60, o * 690 + Y * -390 + g * 60 * sg, o * 840 - Y * 520 + g * 200 * sg, o * 880 - Y * 480 + g * 370 * sg, o * 760 - Y * 440 + g * 420 * sg], 560, 1040, 20); tube_(w, A, [(0, 118), (0.4, 78), (0.8, 46), (1, 22)], "arm", 38, 9, lambda t, a, i, q: W.BLUE if i % 6 == 0 else OCTOPUS, g)
        w.part = "sucker"
        for i in range(8, len(A) - 5, 3):
            t = i / len(A); v = W.unit(W.unit(np.cross(A[i + 1] - A[i - 1], g)) * -1); v = v if v @ o > 0 else -v; w.plate(A[i] + v * (122 - 92 * t), v, g, (34, 42, 34), W.BLUE)
    lump(w, at(560, -330, 700), X, Y, Z, (74, 34, 74), 30, 32, lambda i, d: MEN, "puck", 36)   # it's got hold of the puck


def rink(w):
    r = 300
    while r < 1010:
        n = int(math.tau * r / 112)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r - Y * 660; w.part = "ice"
            if np.linalg.norm(p) < 1085:
                w.plate(p, Y, o, (math.tau * r / n * 0.9, 24, 102), W.BLUE if abs(r - 636) < 40 or abs(p @ X) < 50 else ICE)
        r += 112
    for i in range(40):                                                    # and everybody cheers
        a = math.radians(188 + 164 * i / 39); o = X * math.cos(a) + Z * math.sin(a)
        for k in range(4):
            p = o * (930 - 26 * k) + Y * (-480 + 110 * k); w.part = "board"
            if np.linalg.norm(p) < 1088:
                w.plate(p, o, Y, (62, 26, 104), W.BLUE if k == 3 else ICE)
        if i % 2:
            lump(w, o * 880 + Y * 60 + Y * 34 * (i % 4 == 1), X, Y, Z, (52, 60, 52), 18, 32, lambda i, d: W.BLUE if d[1] > 0.4 else ICE, "crowd", 28)


def men(w):
    for m in (-1, 1):
        b = at(850 * m, -580, 260); h, _ = man_(w, b, 500, W.unit(at(-0.7 * m, 0.35, 0.65)), MEN, MEN, "man"); w.part = "helmet"
        for i in range(12):
            a = i / 12 * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = h + Y * 46 + o * 62
            if np.linalg.norm(p) < 1100:
                w.plate(p, W.unit(o + Y * 0.7), Y, (32, 34, 56), W.BLUE if i % 3 == 0 else MEN)
        S = [at((760 - 34 * k) * m, -180 - 40 * k, 500 + 26 * k) for k in range(11)]; w.part = "stick"; rd(w, S, 38, 40, 48, MEN); rd(w, [S[-1] + at(-36 * j * m, -10, 6 * j) for j in range(1, 5)], 66, 38, 35, W.BLUE)
        lump(w, at(730 * m, -160, 490), X, Y, Z, (52, 52, 52), 16, 32, lambda i, d: MEN, "glove", 34)


def build(w):
    octopus(w)
    men(w)
    rink(w)
    B.first(w, "pupil", "eye", "brow", "mantle", "puck", "sucker", "arm", "glove", "stick", "helmet", "manface", "man", "crowd", "board", "ice")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(180, 760, 1340).tolist(), "target": at(0, 600, 60).tolist(), "fov": 74},
    "man": {"pos": at(980, -40, 1080).tolist(), "target": at(620, -240, 260).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Anemone", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Squid", "Mass"), ("Crab", "Time"), ("Gull", "Charge"), ("Minnow", "Space"))]
HIVES = []
