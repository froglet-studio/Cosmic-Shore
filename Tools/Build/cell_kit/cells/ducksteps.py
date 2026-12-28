"""A fountain in the front hall of a hotel, seen from over it, with five ducks going round the core and a man in a red coat.

They live on the roof. They come down in the lift.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ducksteps"
SEED = 1626
NAME = "They Come Down in the Lift at Eleven"
DESCRIPTION = "It was a joke. He'd been shooting, the manager, it was 1933, and he and his friend had had some whisky, and they put some ducks in the fountain. In the hotel. It's a big marble one, it's in the middle of where you have your drinks. And everybody was so pleased. So then there was a bellman who'd used to be in the circus, and he said, I can teach them to do that. And he did it for fifty years. So at eleven o'clock the lift comes down and it goes ping, and there's a red carpet, and there's a march on, and out they come. There's five. They've got their heads up. They know. They go all the way along with everybody sat on the floor on both sides, and up three little steps, and in, plop, plop. And they do a day's work, they go round. And at five o'clock he taps with his stick, and they get out, and they go home. They've got a palace up there. And they never have duck, in the restaurant, they never have."
SUBJECT = "Living mallard ducks swimming in a hotel lobby fountain, the Peabody ducks, with a red carpet."
PARTS = {"nucleus": "Mindthestep", "membrane": "Grandhotel", "cytoplasm": ("Noneofthese", "stairs"), "sky": "Cygnets"}
ORIGIN = {
    "maker": "living ducks, and some whisky",
    "today": "a bellman who'd been in the circus",
    "needs": "the front hall of the Peabody Hotel, at eleven in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MARBLE, CARPET, DUCK = W.TEAMS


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


def duck(w, a, r, z, k, q):
    c = ring(a, r, z); f = W.unit(ring(a + math.pi / 2, 1)); s = ring(a, -1); w.part = "duck"
    for i, d in enumerate(W.fibonacci(260)):
        g = np.array([d @ s, d @ f, d @ Z]); p = c + s * g[0] * k * 0.46 + f * g[1] * k * 0.78 + Z * (g[2] * k * 0.36 + (k * 0.22 if g[1] < -0.75 else 0)); o = W.unit(s * g[0] / 0.46 + f * g[1] / 0.78 + Z * g[2] / 0.36)
        if g[2] > -0.5 and 490 < np.linalg.norm(p) < 1118:
            w.plate(p, o, f if abs(o @ f) < 0.9 else s, (k * 0.125, 12, k * 0.15), W.BLUE if abs(g[0]) > 0.55 and -0.35 < g[1] < 0.0 else DUCK)
    H = ring(a + 0.40, r - 6, z + k * 0.62); N = [c + f * k * 0.50 + Z * k * 0.22 + (H - c - f * k * 0.50 - Z * k * 0.22) * (i / 4) for i in range(4)]; w.part = "neck"; w.rod(N, k * 0.32, k * 0.32, k * 0.13, lambda i, *_: W.BLUE if i == 1 else DUCK)
    h = H; e = W.unit(ring(a + 0.40 + math.pi / 2, 0.86) + s * 0.3 * math.sin(2 * q) + Z * 0.05); t = W.unit(np.cross(Z, e)); w.part = "head"; ball(w, h, (t, Z, e), (k * 0.25, k * 0.25, k * 0.30), 70, (k * 0.11, 16, k * 0.11), lambda i, d: MARBLE if q == 0 else W.BLUE if i % 10 == 0 else DUCK); w.part = "bill"; w.rod([h + e * k * (0.33 + 0.10 * i) - Z * k * 0.05 for i in range(4)], k * 0.24, k * 0.09, k * 0.10, CARPET, normal=Z)
    for m in (-1, 1):
        eye_(w, h + t * m * k * 0.17 + Z * k * 0.18 + e * k * 0.08, W.unit(t * m * 0.6 + Z), e, k * 0.11, CARPET)
    w.part = "dtail"; w.rod([c - f * k * (0.70 + 0.10 * i) + Z * k * (0.16 + 0.05 * i) for i in range(4)], k * 0.40, 26, k * 0.10, lambda i, *_: W.BLUE if i == 3 else DUCK, normal=Z, taper=lambda t: 1.2 - 0.7 * t)
    for i in range(3):                                                     # and a bit of a wave
        for m in (-1, 1):
            w.part = "wake"; rd(w, [c - f * k * (0.5 + 0.30 * j) + s * m * k * (0.34 + 0.20 * i + 0.16 * j) - Z * k * 0.30 for j in range(4)], 20, 12, k * 0.28, W.BLUE)


def fountain(w):
    for r, z in ((520, -90), (585, -96), (650, -100), (715, -100), (780, -96), (845, -90)):
        n = int(math.tau * r / 74)
        for i in range(n):
            a = (i + 0.3 * (r % 4)) / n * math.tau; w.part = "water"; w.plate(ring(a, r, z), Z, ring(a, 1), (66, 9, 56), W.BLUE if (r // 65) % 2 else MARBLE)
    for r, z, h in ((985, -20, 24), (1012, -110, 44)):     # it's a big marble one
        n = 56
        for i in range(n):
            a = i / n * math.tau; w.part = "rim"; q = abs((math.degrees(a) - 270 + 180) % 360 - 180); w.plate(ring(a, r + 14 * math.sin(4 * a), z), Z, ring(a, 1), (math.tau * r / n * 0.88, h, 50), CARPET if q < 10 or i % 4 == 0 else W.BLUE if i % 4 == 2 else MARBLE)
    for i in range(12):                                                    # there's a red carpet
        for x in (-124, -62, 0, 62, 124):
            p = at(x, -1050 + 10 * i, -170 - 62 * i); w.part = "carpet"
            if np.linalg.norm(p) < 1112:
                w.plate(p, Y * -1, Z, (57, 40, 57), W.BLUE if abs(x) == 124 else CARPET)
    for q in range(12):
        a = q / 12 * math.tau; V = [ring(a, 520 + 34 * i, 60 + 46 * i - 13 * i * i) for i in range(6)]; w.part = "jet"; rd(w, V, 18, 18, 36, W.BLUE)
    c = at(330, -850, 130); w.part = "coat"; ball(w, c, (X, Y, Z), (92, 62, 60), 70, (36, 34, 36), lambda i, d: W.BLUE if abs(d[0]) < 0.12 else CARPET); w.part = "face"; ball(w, c + at(0, 16, 84), (X, Y, Z), (44, 46, 40), 34, (28, 18, 28), lambda i, d: CARPET if d[2] > 0.2 else DUCK); w.part = "stick"; w.rod([c + at(-90 - 22 * i, 26 * i, 60) for i in range(8)], 20, 20, 32, W.BLUE)


def build(w):
    for q in range(5):
        duck(w, math.radians(64 + 64 * q), 716, 30, 330, q)
    fountain(w)
    B.first(w, "eye", "bill", "head", "neck", "dtail", "duck", "face", "stick", "coat", "wake", "carpet", "jet", "rim", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "duck": {"pos": at(-160, 900, 840).tolist(), "target": at(-60, 640, 60).tolist(), "fov": 80},
    "man": {"pos": at(420, -760, 960).tolist(), "target": at(300, -800, 60).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Lotus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Butterfly", "Time"), ("Bee", "Charge"), ("Swallow", "Space"))]
HIVES = []
