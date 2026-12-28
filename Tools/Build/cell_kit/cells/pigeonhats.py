"""Three pigeons in cowboy hats, standing about on a sign with light bulbs all round it, and the core is the big bulb in the middle.

Nobody knows who did it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pigeonhats"
SEED = 1609
NAME = "It Came Up and Asked Him for a Light"
DESCRIPTION = "There's a man eating a sandwich behind a hotel, and there's a pigeon. That's not anything. It's got a hat on. It's red, it's got a little brim, it's about as big as an egg cup. And he looks at the sandwich. And there's another one comes round the bin, and that's got a grey one. And they're just walking about, they're doing what pigeons do, they're looking for crumbs, only it looks like they're looking for somebody. He says to his friend, there's a pigeon there with a hat on. She says where. It was on the news. There's people went out with a net and a bag of seed, because they're stuck on, and they shouldn't be. They got one called Cluck and one called Billy. They had the hats off very gently and they had a sit down for a week, and they were let go. And that's the right thing. But there's still one about. He's been seen on the sign outside the wedding chapel, at about four in the morning, looking down the road."
SUBJECT = "Pigeons wearing tiny cowboy hats in Las Vegas in 2019, neon sign, light bulbs."
PARTS = {"nucleus": "Heisgoodatthis", "membrane": "Postroom", "cytoplasm": ("Eightseconds", "even"), "sky": "Hewasageneral"}
ORIGIN = {
    "maker": "living pigeons, and somebody who should not have",
    "today": "two people with a net and a bag of seed",
    "needs": "a street in Las Vegas, at four in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SIGN, HATS, PIGEON = W.TEAMS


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


def pigeon(w, c, k, m, q):
    """c its middle, k how big, m which way it goes along X"""
    G = X * m; tag = lambda s: s
    P = curve([c - G * k * 1.15 - Y * k * 0.24, c - G * k * 0.35 - Y * k * 0.02, c + G * k * 0.42 + Y * k * 0.10, c + G * k * 0.72 + Y * k * 0.62, c + G * k * 0.70 + Y * k * 1.02], 500, 1060, k * 0.10); tube_(w, P, [(0, k * 0.16), (0.3, k * 0.50), (0.55, k * 0.52), (0.8, k * 0.30), (1, k * 0.22)], "pigeon", k * 0.17, 14, lambda t, f, i, j: W.BLUE if (i % 5 == 4 and t < 0.6) or 0.72 < t < 0.84 else PIGEON, Z)
    h = c + G * k * 0.76 + Y * k * 1.22 + Z * k * 0.05; f = W.unit(G * 0.86 + Z * 0.50 - Y * 0.06); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, h, (s, u, f), (k * 0.30, k * 0.31, k * 0.35), 62, (k * 0.15, 15, k * 0.15), lambda i, d: W.BLUE if i % 12 == 0 else PIGEON); w.part = "bill"; w.rod([h + f * k * (0.37 + 0.10 * i) - u * k * (0.04 + 0.02 * i) for i in range(4)], k * 0.15, k * 0.12, k * 0.09, HATS, taper=lambda t: 1.2 - 0.7 * t)
    for g in (-1, 1):
        eye_(w, h + s * g * k * 0.31 + f * k * 0.08 + u * k * 0.02, s * g, f, k * 0.19, HATS)
    b = h + u * k * 0.30; w.part = "hat"                                   # it's got a little brim
    for r, n in ((k * 0.62, 24), (k * 0.45, 18)):
        for i in range(n):
            a = i / n * math.tau; o = s * math.cos(a) + f * math.sin(a); y = 0.34 * math.cos(a) ** 2 * (r / k) ** 2 * k; p = b + o * r + u * y
            if 484 < np.linalg.norm(p) < 1122:
                w.plate(p, W.unit(u - s * math.cos(a) * abs(math.cos(a)) * 0.6), o, (math.tau * r / n * 0.88, 28, k * 0.15), W.BLUE if r > k * 0.4 and i % 2 else HATS)
    for j in range(4):
        r = k * (0.33 - 0.022 * j)
        for i in range(14):
            a = i / 14 * math.tau; o = s * math.cos(a) + f * math.sin(a); p = b + o * r + u * k * (0.08 + 0.120 * j - (0.07 if j == 3 and abs(math.cos(a)) < 0.4 else 0))
            if 484 < np.linalg.norm(p) < 1122:
                w.plate(p, o, u, (math.tau * r / 14 * 0.88, 30, k * 0.11), W.BLUE if j == 0 else HATS)
    for g in (-1, 1):
        for i in range(4):
            for j in range(8 - i):
                p = c + Z * g * k * (0.55 - 0.03 * i) + G * k * (0.42 - 0.19 * j) + Y * k * (0.26 - 0.17 * i - 0.035 * j); w.part = "wing"
                if 484 < np.linalg.norm(p) < 1115:
                    w.plate(p, W.unit(Z * g + Y * 0.12), G, (k * 0.155, 15, k * 0.175), W.BLUE if i in (1, 3) else PIGEON)
        L = [c + Z * g * k * 0.20 + G * k * 0.10 - Y * k * (0.50 + 0.10 * i) for i in range(5)]; w.part = "leg"; rd(w, L, k * 0.10, k * 0.10, k * 0.10, HATS)
        for j in (-1, 0, 1):
            rd(w, [L[-1] + G * k * 0.085 * i + Z * j * k * 0.05 * i - Y * k * 0.05 for i in range(1, 4)], k * 0.075, 15, k * 0.085, HATS)
    w.part = "tail"; rd(w, [c - G * k * (1.12 + 0.13 * i) - Y * k * (0.24 + 0.04 * i) for i in range(4)], k * 0.44, 18, k * 0.13, lambda i, *_: W.BLUE if i == 2 else PIGEON, normal=Y)


def sign(w):
    for r, z, k in ((470, 40, 52), (560, 0, 60)):
        for i in range(k):
            a = i / k * math.tau; w.part = "ring"; w.plate(ring(a, r, z), W.unit(Z + ring(a, 0.3)), ring(a, 1), (math.tau * r / k * 0.9, 11, 74), W.BLUE if r < 500 and i % 2 else SIGN)
    for i in range(26):                                                    # light bulbs all round it
        a = i / 26 * math.tau; w.part = "bulb"; ball(w, ring(a, 560, 66), (X, Y, Z), (30, 30, 34), 12, (26, 15, 26), lambda j, d: W.BLUE if i % 2 else HATS)
    for y, X0 in ((-560, 930), (596, 330)):
        n = int(X0 / 66)
        for i in range(-n, n + 1):
            for j in range(4):
                p = at(66 * i, y - 14, -110 + 74 * j); w.part = "ledge"
                if 500 < np.linalg.norm(p) < 1115:
                    w.plate(p, Y, X, (62, 10, 70), W.BLUE if j == 3 and i % 2 else SIGN)
    for i in range(-13, 14):
        for j in range(4):
            p = at(66 * i, -610 - 62 * j, 90); w.part = "board"
            if np.linalg.norm(p) < 1110:
                w.plate(p, Z, Y, (62, 9, 58), W.BLUE if (i + j) % 4 == 0 else SIGN)
    A = [at(760, -900 + 0 * i, 100) for i in range(1)]
    for i in range(18):                                                    # an arrow, this way to the chapel
        t = i / 17; p = at(-900 + 230 * math.sin(math.pi * t), 760 - 1100 * t, -160); w.part = "arrow"
        if 520 < np.linalg.norm(p) < 1100:
            w.plate(p, Z, W.unit(at(math.cos(math.pi * t) * 0.65, -1)), (84, 20, 58), W.BLUE if i % 3 == 0 else HATS)


def build(w):
    pigeon(w, at(690, -270, 190), 255, 1, 0)
    pigeon(w, at(-690, -270, 190), 255, -1, 1)
    pigeon(w, at(20, 715, 90), 165, 1, 2)
    sign(w)
    B.first(w, "eye", "bill", "hat", "head", "leg", "tail", "wing", "pigeon", "bulb", "ring", "ledge", "arrow", "board")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "hat": {"pos": at(420, 160, 1160).tolist(), "target": at(560, 0, 180).tolist(), "fov": 80},
    "top": {"pos": at(160, 820, 1120).tolist(), "target": at(80, 800, 80).tolist(), "fov": 76},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Beetle", "Time"), ("Swallow", "Charge"), ("Gecko", "Space"))]
HIVES = []
