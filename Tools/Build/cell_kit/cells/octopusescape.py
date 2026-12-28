"""The inside of a drain pipe that goes down to the sea, with the core in the end of it and an octopus coming along it round the walls.

Somebody left the lid open. It was only a bit.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "octopusescape"
SEED = 1618
NAME = "He Did Not Say Goodbye to Anybody"
DESCRIPTION = "He'd come in off a reef in a crayfish pot. He was about as big as a rugby ball, he'd got some bits missing, he'd been fighting fish. And he was ever so good, he was a favourite. He could do a jar. And there was a lad came in to clean and he didn't quite put the lid back. It was about so much. And in the morning there's a tank with a lot of water in it and nobody else. There's a wet line. It goes down the glass, and it goes over the floor, about eight feet, and there's a drain. It's a pipe as wide as that, it's a hundred and sixty foot long and it goes out in the bay. Well, he's got no bones. If his beak'll go then he'll go. There was another one in there with him, he was called Blotchy, they asked him. He'd stayed. And they put up a sign that said that they weren't cross. And they left the light on, that night, just in case, and the lid off."
SUBJECT = "A living octopus escaping from an aquarium down a drain pipe to the sea."
PARTS = {"nucleus": "Octopus", "membrane": "Sewers", "cytoplasm": ("Elementary", "streams"), "sky": "Rightthroughthemiddle"}
ORIGIN = {
    "maker": "a living octopus, and a lid that wasn't quite on",
    "today": "a lad who came in to clean",
    "needs": "an aquarium in Napier, early in 2016",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PIPE, WET, OCTOPUS = W.TEAMS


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


def octopus(w):
    for i, d in enumerate(W.fibonacci(300)):                               # he's got no bones
        c = ring(math.radians(122), 660, 60); q = d * np.array([250, 185, 200]); s = ring(math.radians(122) + math.pi / 2, 1); r = ring(math.radians(122), 1); p = c + s * q[0] + r * q[1] + Z * q[2]; o = W.unit(s * d[0] / 250 + r * d[1] / 170 + Z * d[2] / 190); w.part = "mantle"
        if 486 < np.linalg.norm(p) < 1000:
            w.plate(p, o, Z if abs(o @ Z) < 0.9 else r, (44, 16, 44), W.BLUE if i % 9 == 0 else OCTOPUS)
    c = ring(math.radians(80), 640, 230); r = ring(math.radians(80), 1); s = ring(math.radians(170), 1); w.part = "head"; ball(w, c, (s, r, Z), (150, 120, 140), 200, (38, 14, 38), lambda i, d: W.BLUE if i % 11 == 0 else OCTOPUS)
    for m in (-1, 1):
        o = W.unit(Z * 0.72 + s * m * 0.62 + r * 0.30); e = c + o * 142; w.part = "eyeball"; ball(w, e, (s, r, Z), (74, 70, 74), 44, (34, 14, 34), lambda i, d: W.BLUE); w.part = "eye"; w.plate(e + o * 92, o, s, (112, 22, 44), WET); w.plate(e + o * 74, o, s, (124, 12, 96), W.BLUE)
    for q in range(8):                                                     # eight of them, all round the walls and out
        a0 = math.radians(80 - 30 + 8 * q); turn = -1 if q % 2 == 0 else 1; L = 1.35 + 0.33 * (q // 2)
        V = curve([ring(a0 + turn * L * t * 1.25, 640 + 90 * math.sin(math.pi * t) + 34 * math.sin(7 * t + q), 150 + (140 * (q // 2) - 330) * t + 60 * math.sin(5 * t + 2 * q)) for t in np.linspace(0, 1, 13)], 540, 960, 22); n = len(V)
        for i, p in enumerate(V):
            t = i / (n - 1); d = W.unit(V[min(i + 1, n - 1)] - V[max(i - 1, 0)]); g = W.unit(np.cross(d, W.unit(p))); h = np.cross(g, d); R = 60 - 44 * t; k = 8 if R > 30 else 6
            for j in range(k):
                b = j / k * math.tau; o = g * math.cos(b) + h * math.sin(b); w.part = "arm%d" % q
                if np.linalg.norm(p + o * R) > 484:
                    w.plate(p + o * R, o, d, (math.tau * R / k * 0.86, 13, 20), W.BLUE if i % 7 == 6 else OCTOPUS)
            if i % 3 == 0 and t < 0.85:                                    # and suckers
                w.part = "sucker"; z = p - W.unit(p) * (R + 17)
                if np.linalg.norm(z) > 484:
                    w.plate(z, W.unit(p), d, (R * 0.8, 14, R * 0.8), W.BLUE)


def pipe(w):
    for k in range(-6, 8):
        z = 92 * k; R = math.sqrt(1075 ** 2 - (z * 1.0) ** 2) if abs(z) > 560 else 930; R = min(930, R); n = 48
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; p = ring(a, R, z); w.part = "pipe"
            if np.linalg.norm(p) < 1118:
                w.plate(p, ring(a, 1), Z, (math.tau * R / n * 0.9, 5, 84), W.BLUE if k % 4 == 0 else PIPE)
    for k in range(-5, 7):                                                 # there's a wet line
        for i in range(-4, 5):
            p = ring(math.radians(270 + 5.6 * i), 890 - 1.5 * i * i, 92 * k + 14 * math.sin(i + k)); w.part = "wet"
            if np.linalg.norm(p) < 1112:
                w.plate(p, ring(math.radians(270 + 5.6 * i), 1), Z, (76, 32, 78), W.BLUE if (i + 2 * k) % 5 == 0 else WET)
    for i in range(20):                                                    # it was only a bit
        a = math.radians(238 + 64 * i / 19); p = ring(a, 740, 640); w.part = "grate"
    for q in range(5):
        x = -260 + 130 * q; V = [at(x, -560 - 50 * i, 560) for i in range(6)]; w.part = "grate"; rd(w, V, 28, 28, 47, lambda i, *_: W.BLUE if i == 0 else WET)
    for q in range(3):
        y = -600 - 105 * q; w.part = "grate"; rd(w, [at(-330 + 60 * i, y, 596) for i in range(12)], 22, 22, 56, WET)


def build(w):
    octopus(w)
    pipe(w)
    B.first(w, "eye", "eyeball", "head", "sucker", "mantle", "arm0", "arm1", "arm2", "arm3", "arm4", "arm5", "arm6", "arm7", "grate", "wet", "pipe")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "eye": {"pos": at(220, 660, 980).tolist(), "target": at(120, 620, 180).tolist(), "fov": 84},
    "arms": {"pos": at(-760, -240, 760).tolist(), "target": at(-420, -200, 60).tolist(), "fov": 100},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.45},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Minnow", "Time"), ("Krill", "Charge"), ("Squid", "Space"))]
HIVES = []
