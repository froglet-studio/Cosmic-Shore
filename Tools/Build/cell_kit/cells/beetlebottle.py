"""A beer bottle on its side with the core in it, and a beetle on top who's very taken with it.

It's brown and it's shiny and it's got little bumps. She's never said a word against him.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "beetlebottle"
SEED = 1846
NAME = "She Is a Bit Bigger Than Her Picture"
DESCRIPTION = "There's a beetle in Australia, and the lady beetles are brown and they're shiny and they've got little dimples. And they're big, and they don't fly. And the men fly about looking for one. And somebody's had a beer and he's thrown the bottle out of the car. And it's brown, and it's shiny. And round the bottom it's got little dimples, so it doesn't slip. And he's come down. He's thought, hello. He's never seen anybody like her. And he's stopped on it all day in the sun, and there's three more waiting. And he wouldn't leave her, there was ants on him. And there was two men wrote it all down and they got a prize for it. And the beer people had a look, and they've changed the bottle. They took the dimples off. They did it for the beetles. And there's one or two of the old ones left about. There's one he goes back to."
SUBJECT = "jewel beetles mating with brown beer bottles in Western Australia, a beetle on a stubby bottle"
PARTS = {"nucleus": "Shewonitatthefair", "membrane": "Veins", "cytoplasm": ("Bubbles", "even"), "sky": "Andthenthemouse"}
ORIGIN = {
    "maker": "three living beetles who have never seen anybody like her",
    "today": "somebody who threw it out of the car",
    "needs": "the side of a road in Western Australia, in the sun",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROAD, BOTTLE, BEETLES = W.TEAMS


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



def bottle(w):
    prof = [(-620, 470), (-560, 520), (-440, 535), (300, 535), (430, 500), (540, 400), (640, 270), (720, 190), (960, 165), (990, 190), (1040, 190)]
    xs = np.arange(-620, 1041, 76)
    for g, x in enumerate(xs):
        R = np.interp(x, [p[0] for p in prof], [p[1] for p in prof]); n = max(12, int(math.tau * R / (76 if x < 560 else 60)))
        for i in range(n):
            a = i / n * math.tau; o = Y * math.cos(a) + Z * math.sin(a); p = X * x + o * R - Y * 30
            if x < -300 or x > 520 or i % 3 == 0 or g % 4 == 0:            # you can see the core in it
                if 470 < np.linalg.norm(p) < 1105:
                    w.part = "glass"; w.plate(p, o, X, (math.tau * R / n * 0.86, 24, 66), W.BLUE if g % 4 == 0 or x > 900 else BOTTLE)
            if x < -380 and i % 2 == g % 2:                                # it's got little bumps
                p = X * x + o * (R + 34) - Y * 30; w.part = "bump"
                if 470 < np.linalg.norm(p) < 1105:
                    w.plate(p, o, X, (34, 34, 34), W.BLUE)
    for g in range(1, 6):
        R = 460 * g / 5; n = int(math.tau * R / 88)
        for i in range(n):
            a = i / n * math.tau; o = Y * math.cos(a) + Z * math.sin(a); w.part = "base"; w.plate(at(-650, -30, 0) + o * R, X * -1, o, (math.tau * R / n * 0.88, 30, 84), W.BLUE if g % 2 else BOTTLE)


def beetle(w, c, d, up, k):
    """one of them: c the middle of it, d the way it's going, up its back, k how big"""
    s = W.unit(np.cross(up, d)); d = W.unit(d); up = W.unit(up)
    for m in (-1, 1):                                                      # two halves with a line down
        for g in range(7):
            for i in range(11):
                a = math.radians(4 + 86 * g / 6); t = -1 + 2 * (i + 0.5) / 11; r = math.sqrt(1 - abs(t) ** 2.4); p = c + d * (-60 + 250 * t) * k + s * m * (140 * r * math.sin(a) + 6) * k + up * 120 * r * math.cos(a) * k
                if np.linalg.norm(p) < 1120:
                    n = W.unit(s * m * math.sin(a) + up * math.cos(a) + d * 0.5 * t); w.part = "shell"; w.plate(p, n, d, (31 * k * max(0.6, r), 22, 42 * k), W.BLUE if g == 0 or (g + 2 * i) % 7 == 0 else BEETLES)
    lump(w, c + d * 236 * k + up * 14 * k, s, up, d, (116 * k, 82 * k, 62 * k), int(70 * k * k) + 12, 28, lambda i, e: ROAD if e[1] > 0.55 else BEETLES, "neck", 26)
    h = c + d * 330 * k - up * 4 * k; lump(w, h, s, up, d, (76 * k, 62 * k, 50 * k), int(40 * k * k) + 10, 28, lambda i, e: BEETLES, "head", 26)
    for m in (-1, 1):
        w.part = "eye"; w.plate(h + s * m * 66 * k + up * 26 * k + d * 20 * k, W.unit(s * m + up * 0.6), d, (44 * k, 46, 48 * k), ROAD)
        w.part = "feeler"; rd(w, [h + d * (44 + 24 * j) * k + s * m * (34 + 24 * j) * k + up * (30 + 22 * j - 1.8 * j * j) * k for j in range(7)], 18, 34, 34 * k, lambda j, *_: W.BLUE if j % 2 else BEETLES)
        for q, (b, sw) in enumerate(((170, 0.8), (10, 0.05), (-130, -0.8))):
            B0 = c + d * b * k + s * m * 118 * k; J = [B0, B0 + s * m * 90 * k + up * 40 * k + d * 50 * sw * k, B0 + s * m * 190 * k - up * 60 * k + d * 120 * sw * k, B0 + s * m * 220 * k - up * 170 * k + d * 170 * sw * k]; J = [p for p in W.resample(np.array(J), 22) if 470 < np.linalg.norm(p) < 1110]
            if len(J) > 3:
                tube_(w, np.array(J), [(0, 30 * k), (1, 20 * k)], "leg", 24, 20, lambda t, a, i, q: W.BLUE if 0.34 < t < 0.42 else BEETLES, Z)


def beetles(w):
    beetle(w, at(-40, 690, 60), W.unit(at(1, 0.02, 0.24)), W.unit(at(0, 0.88, 0.46)), 1.5)
    beetle(w, at(-640, -560, 430), W.unit(at(0.8, 0.55, 0.0)), W.unit(at(-0.3, 0.7, 0.7)), 0.78)
    beetle(w, at(560, -600, 500), W.unit(at(-0.75, 0.6, 0)), W.unit(at(0.3, 0.7, 0.7)), 0.74)


def road(w):
    for j in range(7):
        z = -600 + 210 * j
        for i in range(15):
            p = at(-980 + 140 * i, -720 + 10 * math.sin(i * 2 + j), z); w.part = "road"
            if np.linalg.norm(p) < 1108:
                w.plate(p, Y, X, (200, 12, 132), W.BLUE if j == 3 and i % 2 else ROAD)


def build(w):
    beetles(w)
    bottle(w)
    road(w)
    B.first(w, "eye", "feeler", "head", "neck", "shell", "leg", "bump", "glass", "base", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(620, 820, 1160).tolist(), "target": at(240, 560, 100).tolist(), "fov": 78},
    "waiting": {"pos": at(-340, -240, 1260).tolist(), "target": at(-160, -300, 240).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "BarrelCactus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Gecko", "Time"), ("Bee", "Charge"), ("Butterfly", "Space"))]
HIVES = []
