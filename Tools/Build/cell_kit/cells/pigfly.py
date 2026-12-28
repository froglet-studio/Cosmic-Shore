"""A very early aeroplane with a pig in a wicker basket on one side and a man on the other, and the core's the engine.

There's a sign on him. It says I am the first pig to fly.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pigfly"
SEED = 1692
NAME = "People Had Been Saying It for Years"
DESCRIPTION = "People say it, don't they. They say, he'll buy a round, and pigs might fly. And there's a man with an aeroplane. It's 1909, there's only about six of them, it's all string and bedsheets. And he's got to thinking about it. So he's gone to a farm. And he's come back with a little one, a clean one, and he's got a waste paper basket, a wicker one, and he's tied it on the strut. And he's put the pig in it. And he's made it a sign. And off they've gone, over the mud, bump bump bump, and then there wasn't any bump. And the pig's got its ears straight out behind. It's got its nose up. It's looking at Kent. They went about three and a half miles. And they've come down, and everybody's run over. And nobody could say it any more. The whole way home, on the train, all the people who'd said it were sat there thinking what they'd promised."
SUBJECT = "Icarus II, the first pig to fly, taken up in a wicker basket on a biplane by J. T. C. Moore-Brabazon at Leysdown in November 1909, pigs might fly."
PARTS = {"nucleus": "Heisgoodatthis", "membrane": "Fairsfair", "cytoplasm": ("Pappus", "streams"), "sky": "Notoverinthestalls"}
ORIGIN = {
    "maker": "a living piglet, and a man with an aeroplane and a sense of humour",
    "today": "everybody who ever said it",
    "needs": "the marshes at Leysdown, on the fourth of November 1909",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MARSH, CANVAS, PIG = W.TEAMS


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


def pig(w):
    c = at(-600, 330, 420); f = W.unit(at(-0.42, 0.14, 0.90)); s, u = hd(w, c, f, (172, 164, 160), 330, (35, 44, 35), lambda i, d: W.BLUE if i % 19 == 0 else PIG)
    w.part = "snout"; w.rod([hold(c + f * (158 + 21 * k), 500, 1112) for k in range(4)], 104, 92, 21, lambda k, *_: W.BLUE if k == 2 else PIG); e = c + f * 246
    for m in (-1, 1):                                                      # it's got its ears straight out behind
        w.part = "nostril"; w.plate(e + s * m * 24, f, u, (22, 26, 34), MARSH); eye_(w, c + s * m * 92 + u * 52 + f * 116, W.unit(f + s * m * 0.5), u, 46, MARSH); w.part = "ear"; rd(w, [c + s * m * (110 + 21 * k) + u * (118 + 10 * k) - f * (6 + 15 * k) for k in range(8)], 92, 44, 26, lambda k, *_: W.BLUE if k == 7 else PIG, normal=W.unit(u + f * 0.6), taper=lambda t: 1.15 - 0.75 * t)
        w.part = "trotter"; rd(w, [c + s * m * 92 - u * (150 - 6 * k) + f * (110 + 22 * k) for k in range(4)], 54, 50, 22, lambda k, *_: MARSH if k == 3 else PIG)
    for j in range(8):                                                     # a wicker one, and he's tied it on the strut
        r = 206 - 7 * j
        for i in range(22):
            a = (i + 0.5 * (j % 2)) / 22 * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = at(-600, 170 - 44 * j, 410) + o * r; w.part = "basket"
            if 484 < np.linalg.norm(p) < 1108:
                w.plate(p, o, Y, (math.tau * r / 22 * 0.84, 17, 36), W.BLUE if j == 0 or (i + j) % 6 == 0 else CANVAS)
    for i in range(-3, 4):                                                 # and he's made it a sign
        for j in range(3):
            w.part = "sign"; w.plate(at(-600 + 44 * i, -20 - 42 * j, 646), Z, Y, (40, 30, 38), W.BLUE if j == 1 and i % 2 == 0 else MARSH)


def plane(w):
    for y0, z0, n in ((760, 40, 23), (-470, 60, 23)):                      # it's all string and bedsheets
        for i in range(-n // 2, n // 2 + 1):
            for j in range(-4, 5):
                p = at(82 * i, y0 - 0.00026 * (82 * i) ** 2 * (1 if y0 > 0 else -0.5) - 0.0006 * (66 * j) ** 2, z0 + 62 * j); w.part = "sheet"
                if 500 < np.linalg.norm(p) < 1106:
                    w.plate(p, Y, X, (77, 8, 58), W.BLUE if i % 3 == 0 or j == 4 else CANVAS)
    for x in (-880, -330, 330, 880):
        for z in (-150, 250):
            w.part = "strut"; 
            for lo, hi in ((0, 9), (22, 28)) if abs(x) < 400 else ((0, 28),):
                rd(w, [at(x, 700 - 40 * k, z) for k in range(lo, hi)], 30, 30, 40, lambda k, *_: W.BLUE if k % 7 == 3 else CANVAS)
    for x0, x1 in ((-880, -330), (-330, -880), (330, 880), (880, 330)):
        w.part = "string"; rd(w, list(curve([at(x0, 640, -160), at(x1, -430, -160)], 500, 1100, 30)), 24, 24, 27, CANVAS)
    for q in range(2):
        a = math.radians(35 + 180 * q); w.part = "blade"; rd(w, [ring(a, 100 + 40 * k, -520) for k in range(11)], 92, 24, 40, lambda k, *_: W.BLUE if k in (4, 10) else CANVAS, normal=W.unit(Z + ring(a + 1.57, 0.4)))
    h, s = man_(w, at(600, -400, 330), 520, W.unit(at(0.2, 0.05, 1)), MARSH, PIG, "man"); w.part = "goggles"
    for m in (-1, 1):
        disc_(w, h + at(0.2 * 90 + 44 * m, 14, 104), W.unit(at(0.2, 0, 1)), 34, CANVAS, "goggles", 20, 26)
    w.part = "scarf"; rd(w, [h + at(-30 - 26 * k, -100 + 20 * math.sin(0.8 * k), 40 - 12 * k) for k in range(9)], 44, 30, 28, lambda k, *_: W.BLUE if k % 3 == 2 else CANVAS)


def marsh(w):
    for i in range(560):
        a = i * W.GOLDEN; r = 860 * math.sqrt((i + 0.5) / 560); p = at(r * math.cos(a), -800 + 16 * math.sin(r / 70 + 3 * a), r * math.sin(a)); w.part = "marsh"
        if np.linalg.norm(p) < 1100:
            w.plate(p, Y, X, (62, 7, 62), W.BLUE if math.sin(r / 60 + 2 * math.sin(3 * a)) > 0.72 else MARSH)
    for q in range(5):
        a = math.radians(38 + 26 * q); b = at(700 * math.cos(a), -770, 700 * math.sin(a)); man_(w, b, 250, W.unit(at(-b @ X, 900, -300)), MARSH, PIG, "run")


def build(w):
    pig(w)
    plane(w)
    marsh(w)
    B.first(w, "nostril", "eye", "snout", "trotter", "ear", "head", "sign", "basket", "goggles", "manface", "scarf", "man", "strut", "blade", "string", "sheet", "runface", "run", "marsh")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "pig": {"pos": at(-760, 420, 1240).tolist(), "target": at(-480, 220, 280).tolist(), "fov": 80},
    "pilot": {"pos": at(720, 120, 1240).tolist(), "target": at(480, 40, 240).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Egret", "Time"), ("Gull", "Charge"), ("Mouse", "Space"))]
HIVES = []
