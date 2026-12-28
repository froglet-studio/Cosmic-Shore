"""A white horse coming down off a tower with somebody on its back, going past the core, and a tank of water.

It's got its ears back. You would.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "divinghorse"
SEED = 1674
NAME = "Nobody Pushed Her, She Just Went"
DESCRIPTION = "There's a pier, and there's a tower on the end of it, and there's a ramp, and there's a horse walks up the ramp by itself. It goes four times a day. And there's a girl up there, she's sat on the rail in a bathing suit and a helmet, and it comes past and she gets on it. And it has a look. It puts its feet down over the edge on the slopey bit, and it thinks. It'd stand there sometimes for five minutes. You couldn't make it. And there's all these people with their hats on, eating things, nobody's breathing. And it goes. It's forty feet. It goes in head first and it's a tank, it's not even a big tank. And up it comes and it gets a carrot. There was a girl, she hit it wrong and it did her eyes, and she couldn't see, and she did it for another eleven years. She said it was the only bit where it didn't matter. They stopped all that. They were right to. The horse got a field."
SUBJECT = "diving horse of the Steel Pier, Atlantic City, Sonora Webster Carver, high platform into a tank"
PARTS = {"nucleus": "Dontletgo", "membrane": "Neverputmuchin", "cytoplasm": ("Drop", "streams"), "sky": "Downabitleftabit"}
ORIGIN = {
    "maker": "a living white horse, and four thousand people eating things",
    "today": "a girl on a rail, in a helmet",
    "needs": "the Steel Pier, Atlantic City, on a warm evening",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POOL, TOWER, HORSE = W.TEAMS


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


def horse(w):
    P = curve([at(520, 720, 110), at(330, 760, 130), at(60, 730, 170), at(-220, 610, 220), at(-420, 450, 250)], 690, 960, 21); tube_(w, P, [(0, 128), (0.2, 158), (0.55, 142), (0.85, 152), (1, 120)], "horse", 40, 17, lambda t, f, i, q: W.BLUE if i % 8 == 7 else HORSE, Z)
    N = curve([at(-430, 440, 250), at(-600, 340, 290), at(-720, 170, 320)], 640, 1000, 21); tube_(w, N, [(0, 112), (1, 72)], "neck", 34, 16, lambda t, f, i, q: W.BLUE if i % 6 == 5 else HORSE, Z)
    c = at(-765, 90, 350); f = W.unit(at(-0.36, -0.86, 0.34)); s = W.unit(np.cross(X, f)); u = np.cross(f, s); u = u if u @ X < 0 else -u; w.part = "head"; ball(w, c, (s, u, f), (80, 84, 104), 130, (30, 18, 30), lambda i, d: W.BLUE if i % 13 == 0 else HORSE); w.part = "muzzle"; w.rod([hold(c + f * (90 + 22 * i), 500, 1110) for i in range(8)], 88, 72, 22, lambda i, *_: TOWER if i == 7 else W.BLUE if i == 3 else HORSE, normal=u, taper=lambda t: 1.15 - 0.35 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 72 + u * 26 + f * 30, W.unit(s * m + u * 0.3), u, 44, TOWER); w.part = "ear"; rd(w, [c - f * (84 + 24 * i) + u * (50 - 14 * i) + s * m * (34 + 5 * i) for i in range(5)], 40, 24, 25, lambda i, *_: W.BLUE if i == 1 else HORSE, taper=lambda t: 1.2 - 0.6 * t)
        F = curve([at(-440, 420, 230 + 90 * m), at(-560, 160, 250 + 130 * m), at(-600, -130, 270 + 130 * m), at(-640 - 40 * (m > 0), -430, 280 + 120 * m)], 560, 1000, 22); w.part = "foreleg"; w.rod(list(F), 62, 56, 22, lambda i, *_: TOWER if i > len(F) - 4 else W.BLUE if i % 6 == 5 else HORSE, taper=lambda t: 1.35 - 0.5 * t)
        K = curve([at(510, 660, 110 + 90 * m), at(650, 480, 120 + 110 * m), at(620 + 60 * (m > 0), 260, 130 + 120 * m), at(760 + 40 * (m > 0), 120, 130 + 130 * m)], 640, 1000, 22); w.part = "hindleg"; w.rod(list(K), 78, 70, 22, lambda i, *_: TOWER if i > len(K) - 4 else W.BLUE if i % 6 == 5 else HORSE, taper=lambda t: 1.4 - 0.75 * t)
    for i in range(16):
        k = int(i / 16 * (len(N) - 1)); w.part = "mane"; p = N[k] + W.unit(at(-0.5, 0.85, 0)) * 168; w.plate(p, Z, W.unit(at(-0.5, 0.85, 0.2 * math.sin(3 * i))), (26, 34, 96), W.BLUE if i % 3 == 0 else TOWER)
    for q in (-1, 0, 1):
        w.part = "tail"; rd(w, [at(600 + 30 * k, 800 + 14 * k - 0.6 * k * k + 14 * q * k * 0.3, 110 + 46 * q) for k in range(9)], 34, 28, 38, lambda k, *_: W.BLUE if q == 0 else TOWER)
    b = at(20, 890, 170); d = W.unit(at(-0.55, 0.8, 0.1)); w.part = "girl"     # and a helmet
    ball(w, b + d * 60, (W.unit(np.cross(d, Z)), d, Z), (46, 84, 46), 60, (28, 18, 28), lambda i, d1: TOWER if d1 @ d > -0.2 else HORSE); w.part = "helmet"; ball(w, b + d * 176 - Y * 16, (X, Y, Z), (48, 50, 48), 40, (26, 18, 26), lambda i, d1: W.BLUE if d1 @ Y < -0.1 else TOWER); w.part = "limb"
    for m in (-1, 1):
        rd(w, [b + d * 104 + at(-24 * k, -13 * k, 40 * m) for k in range(1, 8)], 24, 24, 26, HORSE); rd(w, [b + at(-14 * k, -26 * k, m * (70 + 16 * min(k, 4))) for k in range(6)], 32, 32, 27, HORSE)


def pier(w):
    for q, (x, z) in enumerate(((730, -330), (980, -330), (730, -90), (980, -90))):    # there's a tower on the end of it
        w.part = "post"; rd(w, [at(x - 40 * (k / 20), -660 + 60 * k, z) for k in range(24)], 44, 44, 58, lambda k, *_: W.BLUE if k % 5 == 0 else TOWER)
    for j in range(5):
        for m in (-1, 1):
            w.part = "brace"; rd(w, [at(745 + 24 * k if m > 0 else 965 - 24 * k, -600 + 230 * j + 22 * k, -90) for k in range(10)], 26, 24, 32, TOWER)
    for i in range(4):
        for j in range(5):
            p = at(690 + 74 * i, 610 - 30 * (3 - i), -350 + 74 * j); w.part = "deck"; w.plate(p, W.unit(at(-0.3, 1, 0)), X, (70, 30, 70), W.BLUE if i == 0 else TOWER) if np.linalg.norm(p) < 1100 else None
    for j in range(4):                                                     # it's not even a big tank
        r = 640
        for i in range(44):
            a = i / 44 * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = at(-120, -800 + 68 * j, 100) + o * r; w.part = "tank"; w.plate(p, o, Y, (math.tau * r / 44 * 0.88, 26, 63), W.BLUE if j == 3 or i % 11 == 0 else TOWER) if np.linalg.norm(p) < 1106 else None
    for i in range(300):
        a = i * W.GOLDEN; r = 610 * math.sqrt((i + 0.5) / 300); p = at(-120 + r * math.cos(a), -600 + 16 * math.sin(r / 40), 100 + r * math.sin(a)); w.part = "water"
        if 505 < np.linalg.norm(p) < 1104:
            w.plate(p, W.unit(Y - at(math.cos(a), 0, math.sin(a)) * 0.3 * math.cos(r / 40)), X, (56, 40, 56), W.BLUE if math.sin(r / 40) > 0.7 else POOL)
    for i in range(330):                                                   # eating things
        a = i * W.GOLDEN; r = 720 + 340 * ((i * 0.7549) % 1); p = at(r * math.cos(a), -760 + 0.42 * (r - 720), r * math.sin(a)); w.part = "crowd"
        if np.linalg.norm(p) < 1080 and not (p @ X > 640 and p @ Z < 0):
            w.plate(p, W.unit(-p), Y, (34, 34, 50), POOL); w.plate(p + Y * 48, W.unit(-p), Y, (30, 30, 26), W.BLUE if i % 3 else POOL)


def build(w):
    horse(w)
    pier(w)
    B.first(w, "eye", "ear", "muzzle", "helmet", "limb", "girl", "head", "mane", "neck", "foreleg", "hindleg", "horse", "tail", "deck", "post", "brace", "tank", "water", "crowd")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-860, 300, 1160).tolist(), "target": at(-480, 260, 280).tolist(), "fov": 84},
    "tower": {"pos": at(900, 520, 1120).tolist(), "target": at(480, 460, 60).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Swallow", "Time"), ("Moth", "Charge"), ("Tern", "Space"))]
HIVES = []
