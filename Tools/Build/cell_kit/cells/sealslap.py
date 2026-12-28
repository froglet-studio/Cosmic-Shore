"""A seal up out of the water with an octopus in its teeth, going right over the core, and a man in a canoe.

It hasn't landed yet. It's about to.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sealslap"
SEED = 1869
NAME = "He Had Only Come for the Quiet"
DESCRIPTION = "There's a man in New Zealand, and he's out in a canoe. It's flat calm. And there's a seal come up. And it's come up with an octopus. And they've been having a disagreement about it, the seal and the octopus, they'd been at it for a while. And it's come right up out of the water next to him, and it's swung round. And it's hit him in the face with it. With an octopus. Right across the chops. And there's his mate behind and he's got it on film. And you can see it coming. He's looking at it. He's got time to go, oh. And it's all arms. And it went slap. And it's gone back down, and the octopus had got hold of the bottom of the canoe, and it stopped there till dinner time. And nobody's said anything. And he's got a big red mark with little circles in it. And he said to the feller off the news, I thought, what's happened there."
SUBJECT = "seal slapping a kayaker in the face with an octopus off the coast of New Zealand"
PARTS = {"nucleus": "Splash", "membrane": "Threemoretogo", "cytoplasm": ("Drop", "even"), "sky": "Donotletgo"}
ORIGIN = {
    "maker": "a living seal and an octopus who disagree",
    "today": "a man who had time to go, oh",
    "needs": "off the coast of New Zealand, on a flat calm day",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, OCTOPUS, SEAL = W.TEAMS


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



def seal(w):
    P = curve([at(-660, -520, 0), at(-700, -200, 10), at(-640, 140, 30), at(-500, 420, 50), at(-380, 560, 80)], 560, 1000, 18); tube_(w, P, [(0, 210), (0.4, 208), (0.8, 146), (1, 112)], "body", 40, 11, lambda t, a, i, q: W.BLUE if (3 * i + 7 * q) % 19 == 0 else SEAL, Z)
    c = at(-330, 640, 150); f = W.unit(at(0.72, 0.06, 0.66)); s, u = hd(w, c, f, (136, 124, 140), 230, (32, 24, 32), lambda i, e: SEAL)
    for m in (-1, 1):
        lump(w, c + f * 124 + s * m * 38 - u * 20, s, u, f, (50, 42, 48), 18, 27, lambda i, e: W.BLUE if i % 2 else SEAL, "pad", 28); eye_(w, c + s * m * 82 + u * 36 + f * 82, W.unit(f + s * m * 0.8), u, 56, SEA)
        for k in range(4):
            w.part = "whisker"; o = c + f * 130 + s * m * 78 - u * (16 * k); rd(w, [o + (s * m - u * 0.2 * k) * 30 * j for j in range(4)], 12, 34, 28, W.BLUE)
        F = curve([at(-600, 60, 30 + 180 * m), at(-700, -40, 60 + 330 * m), at(-800, -180, 60 + 430 * m)], 520, 1050, 26); w.part = "flipper"; rd(w, F, 104, 42, 25, lambda k, *_: W.BLUE if k % 4 == 3 else SEAL, normal=W.unit(X + Y * 0.5))
    lump(w, c + f * 168 + u * 6, s, u, f, (32, 26, 22), 9, 24, lambda i, e: SEA, "nose", 30)


def octopus(w):
    c = at(130, 720, 260); d = W.unit(at(1, -0.10, 0.10))                   # with an octopus, right across the chops
    lump(w, at(-70, 640, 270), d, Y, Z, (130, 92, 100), 130, 34, lambda i, e: W.BLUE if i % 6 == 0 else OCTOPUS, "mantle", 34); lump(w, c, d, Y, Z, (86, 78, 88), 70, 32, lambda i, e: OCTOPUS, "crown", 36)
    for m in (-1, 1):
        eye_(w, c + Z * 84 + Y * 34 + d * 44 * m, Z, Y, 50, SEA)
    for g in range(8):                                                     # and it's all arms
        a = g / 8 * math.tau; e = Y * math.cos(a) + Z * math.sin(a); n = 26
        A = [c + d * (60 + 21 * k) + e * (40 + 9.5 * k + 26 * math.sin(k * 0.42 + g * 1.7)) - Y * 0.72 * k * k * (0.7 + 0.3 * math.cos(g)) for k in range(n)]; A = [p for p in A if 470 < np.linalg.norm(p) < 1085]
        if len(A) > 4:
            tube_(w, W.resample(np.array(A), 18), [(0, 40), (0.5, 28), (1, 14)], "arm", 26, 30, lambda t, b, i, q: W.BLUE if q == 0 and i % 2 else OCTOPUS, Z)


def man(w):
    c = at(740, 170, 330); f = W.unit(at(-0.55, 0.20, 0.80)); s, u = hd(w, c, f, (112, 130, 112), 180, (31, 28, 31), lambda i, e: W.BLUE if e[1] > 0.3 else SEA)
    for m in (-1, 1):
        w.part = "look"; w.plate(c + s * m * 42 + u * 22 + f * 116, f, u, (40, 44, 44), W.BLUE); w.plate(c + s * m * 42 + u * 22 + f * 150, f, u, (20, 32, 22), OCTOPUS)
    for i in range(10):                                                    # he's got time to go, oh
        a = i / 10 * math.tau; w.part = "oh"; w.plate(c - u * 50 + f * 120 + s * 26 * math.cos(a) + u * 32 * math.sin(a), f, s * math.cos(a) + u * math.sin(a), (17, 44, 20), OCTOPUS)
    P = [at(740, -10 - 30 * k, 300) for k in range(13)]; tube_(w, W.resample(np.array(P), 18), [(0, 90), (0.4, 150), (1, 140)], "coat", 36, 16, lambda t, a, i, q: W.BLUE if i % 5 == 0 else OCTOPUS, Z)
    d = W.unit(at(0.30, 0, 1.0)); n = W.unit(np.cross(Y, d))
    for i in range(27):
        x = -520 + 40 * i; t = (i - 13) / 13; wd = 130 * math.sqrt(max(0.01, 1 - t * t))
        for j in range(7):
            a = math.pi * (0.0 + j / 6); p = at(740, -390 + 70 * t * t, 300) + d * x * 0.78 + n * wd * math.cos(a) - Y * 90 * math.sin(a) * (1 - 0.5 * t * t); w.part = "canoe"
            if 480 < np.linalg.norm(p) < 1090:
                w.plate(p, W.unit(n * math.cos(a) - Y * math.sin(a) + Y * 0.01), d, (56, 26, 30), W.BLUE if i % 5 == 0 else OCTOPUS)
    w.part = "paddle"; Q = [at(600 + 40 * k, -20 - 34 * k, 540 - 10 * k) for k in range(10)]; rd(w, [p for p in Q if np.linalg.norm(p) < 1085], 34, 40, 50, lambda k, *_, n=len(Q): W.BLUE if k in (0, 1, 8, 9) else SEA, taper=lambda t: 1 + 1.6 * abs(2 * t - 1) ** 4)


def sea(w):
    for i in range(29):
        for j in range(20):
            x = -980 + 70 * i; z = -860 + 92 * j; r = math.hypot(x + 660, z); y = -500 + 60 * math.exp(-(r / 300) ** 2) + 20 * math.cos(r * 0.026); p = at(x, y, z); w.part = "water"
            if 500 < np.linalg.norm(p) < 1085 and r > 215:
                w.plate(p, Y, X, (84, 10, 66), W.BLUE if int(r / 92) % 3 == 0 else SEA)
    for q in range(34):                                                    # it's come right up out of the water
        a = q * W.GOLDEN; r = 260 + 60 * (q % 3); k = 2 + q % 4; w.part = "splash"; o = X * math.cos(a) + Z * math.sin(a); rd(w, [p for p in (at(-660, -450, 0) + o * (r + 16 * j) + Y * (54 * j - 6 * j * j) for j in range(k + 1)) if 480 < np.linalg.norm(p) < 1085], 34, 34, 40, W.BLUE if q % 2 else SEA)


def build(w):
    octopus(w)
    seal(w)
    man(w)
    sea(w)
    B.first(w, "nose", "eye", "look", "oh", "crown", "mantle", "arm", "pad", "whisker", "head", "flipper", "body", "coat", "paddle", "canoe", "splash", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "slap": {"pos": at(160, 800, 1280).tolist(), "target": at(120, 460, 200).tolist(), "fov": 82},
    "oh": {"pos": at(760, 280, 1320).tolist(), "target": at(560, 120, 260).tolist(), "fov": 74},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Tern", "Time"), ("Minnow", "Charge"), ("Crab", "Space"))]
HIVES = []
