"""Looking down on a walrus asleep in somebody's boat, all the way round the core, with one end of the boat going under.

She's tried eleven. This one's got cushions.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "walrusboat"
SEED = 1582
NAME = "It Was a Very Nice Boat"
DESCRIPTION = "She came up the fjord by herself in the summer. She's from the ice, and there wasn't any, and you've got to lie on something. You can't sleep in the water, not properly. And there was this place with hundreds of them, all tied up in rows, all flat, with nobody in. She thought, well, that's kind. So she put her tusks over the side of one and got in. She weighs six hundred kilos. It went down a bit at the back. She had a look round, and she had a scratch, and she went to sleep. It went down a bit more. And in the morning there's people on the bank with coffee, and there's a man in a suit who's just come down with his keys. He's not saying anything. It was new in April. She's got one flipper over the edge. She slept for twenty hours in one last week. They put a statue up. She opened an eye when the camera went, and she turned over, and that was the other side of the boat."
SUBJECT = "Freya the walrus sleeping on and sinking small boats in the Oslo fjord in 2022, marina."
PARTS = {"nucleus": "Halfanhourround", "membrane": "Grandhotel", "cytoplasm": ("Waxed", "even"), "sky": "Gondolas"}
ORIGIN = {
    "maker": "a living walrus, and somebody else's boat",
    "today": "somebody who'd come down with their keys",
    "needs": "a marina in Oslo, in July 2022",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FJORD, BOAT, WALRUS = W.TEAMS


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


def outline(t):
    """the edge of the boat, sharp at the top of the picture: t goes once round"""
    a = t * math.tau; return 640 + 60 * abs(math.cos(a)) if False else at(700 * math.sin(a) * (1 - 0.30 * max(0, math.cos(a)) ** 2), 960 * math.cos(a), 0)


def walrus(w):
    P = curve([ring(math.radians(70 - 285 * t), 600 + 16 * math.sin(math.pi * t), 120) for t in np.linspace(0, 1, 18)], 560, 680, 20); tube_(w, P, [(0, 130), (0.12, 158), (0.4, 166), (0.75, 120), (0.95, 60), (1, 50)], "walrus", 34, 8, lambda t, f, i, q: W.BLUE if i % 5 == 4 else WALRUS, Z)
    c = ring(math.radians(88), 640, 330); f = W.unit(at(0.10, -0.30, 0.95)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"; ball(w, c, (s, u, f), (176, 150, 140), 300, (33, 15, 33), lambda i, d: W.BLUE if i % 13 == 0 else WALRUS)
    for m in (-1, 1):
        w.part = "cheek"; ball(w, c + f * 118 - u * 48 + s * m * 66, (s, u, f), (82, 66, 62), 70, (28, 15, 28), lambda i, d: W.BLUE if i % 3 == 0 else WALRUS); w.part = "tusk"; w.rod([c + f * (140 + 3 * i) - u * (110 + 28 * i) + s * m * (54 + 3 * i) for i in range(9)], 44, 38, 28, lambda i, *_: W.BLUE if i > 6 else BOAT, taper=lambda t: 1.15 - 0.5 * t)
        o = W.unit(s * m * 0.56 + u * 0.42 + f * 0.74); w.part = "eye"; w.rod([c + o * 160 + np.cross(u, o) * 17 * k - u * (3 * k * k) for k in (-1, 0, 1)], 24, 22, 17, FJORD, normal=o)      # fast asleep
        for j in range(4):
            w.part = "whisker"; rd(w, [c + f * 190 + s * m * (84 + 20 * i) - u * (30 + 15 * j + 5 * i) for i in range(4)], 11, 11, 20, W.BLUE)
    w.part = "nose"; w.plate(c + f * 186 - u * 14, f, s, (34, 24, 62), FJORD)
    for a0, r0, sg in ((30, 690, 1), (150, 700, -1)):                       # one flipper over the edge
        o = ring(math.radians(a0), 1); g = ring(math.radians(a0 + 90 * sg), 1)
        for i in range(8):
            for j in (-1, 0, 1):
                p = o * (r0 + 38 * i) + Z * (170 - 16 * i) + g * j * 40 * (1 - 0.05 * i); w.part = "flipper"; w.plate(p, W.unit(Z + o * 0.3), o, (36, 20, 36), W.BLUE if i == 7 or (i == 3 and j == 0) else WALRUS)
    e = P[-1]; d = W.unit(P[-1] - P[-3])
    for m in (-1, 1):
        g = W.unit(d + W.unit(e) * 0.75 * m)
        for i in range(5):
            for j in (-1, 0, 1):
                w.part = "tailfin"; w.plate(hold(e + g * (40 + 34 * i) + np.cross(Z, g) * j * 26, 484, 1000), Z, g, (24, 18, 32), W.BLUE if i == 4 else WALRUS)


def boat(w):
    n = 64
    for k in range(5):                                                     # the planks, and the edge
        for i in range(n):
            t = i / n; p = outline(t); q = outline((i + 1) / n); d = W.unit(q - p); o = W.unit(np.cross(d, Z)); o = o if o @ p > 0 else -o; tilt = -0.20 * (p @ Y) ; h = p * (1 - 0.055 * (4 - k)) + Z * (-190 + 62 * k); w.part = "side"
            if 484 < np.linalg.norm(h) < 1140:
                w.plate(h, W.unit(o - Z * 0.35) if k < 4 else Z, d, (54 if k < 4 else 44, 17, np.linalg.norm(q - p) * 0.90), W.BLUE if k == 4 and i % 2 == 0 else BOAT)
    for y in range(-9, 10):
        for x in range(-6, 7):
            p = at(98 * x, 94 * y, -200); lim = outline(0.25 if y == 0 else math.acos(max(-1, min(1, 94 * y / 960))) / math.tau) @ X
            if abs(98 * x) < abs(lim) * 0.80 and np.linalg.norm(p) > 490:
                w.part = "deck"; w.plate(p, Z, Y, (88, 15, 86), W.BLUE if x % 3 == 0 and y % 2 else BOAT)
    c = at(0, -900, -30); w.part = "engine"; ball(w, c, (X, Y, Z), (70, 60, 90), 60, (32, 18, 32), lambda i, d: W.BLUE if i % 6 == 0 else BOAT)


def fjord(w):
    for k in range(5):
        r = 780 + 74 * k; m = int(math.tau * r / 92)
        for i in range(m):
            a = (i + 0.4 * k) / m * math.tau; p = ring(a, r, -250 + 12 * math.sin(7 * a + k)); w.part = "fjord"
            if np.linalg.norm(p) < 1110:
                w.plate(p, W.unit(Z + ring(a, 0.25 * math.sin(5 * a + 1.4 * k))), ring(a + math.pi / 2, 1), (56, 17, math.tau * r / m * 0.86), W.BLUE if (i + 2 * k) % 8 == 0 else FJORD)


def build(w):
    walrus(w)
    boat(w)
    fjord(w)
    B.first(w, "nose", "eye", "tusk", "whisker", "cheek", "head", "flipper", "tailfin", "walrus", "engine", "side", "deck", "fjord")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, 420, 1100).tolist(), "target": at(40, 620, 300).tolist(), "fov": 84},
    "side": {"pos": at(-900, -300, 560).tolist(), "target": at(-300, 0, 60).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Tern", "Time"), ("Gull", "Charge"), ("Crab", "Space"))]
HIVES = []
