"""A llama visiting somebody in hospital, over the bed, and the core's under the blanket.

He's got a badge. It says volunteer.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "llamaward"
SEED = 1646
NAME = "He Does Tuesdays and Thursdays"
DESCRIPTION = "There's an old gentleman in the end bed, he hasn't said anything since August. They've tried the choir. And the lift opens and there's a llama. He's got a bandana on, he's got a badge with his photo. He comes down the ward and he's got soft feet, he doesn't slip, he says hello to everybody on the left and then he says hello to everybody on the right. The sister says, visiting's at two. She says it to the llama. And he gets to the end bed and he stops, and he puts his neck out, right over, over all the tubes, he doesn't touch one of them. And he breathes on him. That's how they say hello. It's grass, mostly. And the old gentleman's looking at him. They've both got the same sort of a face. And it goes on for a bit. And he says, are you the new doctor. He says it quite loud. He's had a farm, it turned out, he'd had sheep. He talked till supper. The llama went to sleep standing up."
SUBJECT = "A living therapy llama visiting a patient in a hospital ward."
PARTS = {"nucleus": "Onehumportwo", "membrane": "Underthebed", "cytoplasm": ("Highpasture", "even"), "sky": "Hush"}
ORIGIN = {
    "maker": "a living llama, and visiting time",
    "today": "an old gentleman in the end bed",
    "needs": "Ward Seven, by the window, at two o'clock",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BLANKET, CURTAIN, LLAMA = W.TEAMS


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


def llama(w):
    P = curve([at(1000, 60, -160), at(860, 80, -60), at(700, 130, 50), at(640, 260, 110)], 660, 1040, 20); tube_(w, P, [(0, 150), (0.4, 215), (0.85, 190), (1, 130)], "llama", 40, 18, lambda t, f, i, q: W.BLUE if (i + 2 * q) % 6 == 0 else LLAMA, Y)
    N = curve([at(650, 250, 120), at(620, 480, 150), at(480, 700, 190), at(250, 800, 230)], 640, 1000, 21); tube_(w, N, [(0, 146), (0.5, 108), (1, 96)], "neck", 36, 17, lambda t, f, i, q: CURTAIN if 0.62 < t < 0.74 else W.BLUE if i % 5 == 4 else LLAMA, Z)
    c = at(130, 830, 290); f = W.unit(at(-0.74, -0.42, 0.52)); s, u = hd(w, c, f, (112, 112, 122), 200, (34, 18, 34), lambda i, d: W.BLUE if i % 10 == 0 else LLAMA); w.part = "muzzle"; w.rod([hold(c + f * (112 + 22 * i) - u * (22 + 6 * i), 500, 1130) for i in range(6)], 96, 78, 22, lambda i, *_: CURTAIN if i == 5 else W.BLUE if i in (3, 4) else LLAMA, normal=u, taper=lambda t: 1.12 - 0.34 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 98 + u * 24 + f * 58, W.unit(s * m + f * 0.5), u, 54, CURTAIN); w.part = "ear"; E = [hold(c + s * m * (62 + 10 * i + 14 * math.sin(math.pi * i / 6)) + u * (96 + 26 * i) - f * 20, 500, 1128) for i in range(7)]; rd(w, E, 56, 26, 26, lambda i, *_: W.BLUE if i in (2, 3) else LLAMA, normal=f, taper=lambda t: 0.8 + 0.5 * math.sin(math.pi * t) - 0.4 * t)
        for x0 in (700, 940):
            w.part = "leg"; rd(w, [at(x0 + 4 * i, -90 - 34 * i, -30 + 110 * m + (60 if x0 < 800 else -90)) for i in range(17)], 82, 78, 34, lambda i, *_: CURTAIN if i > 14 else W.BLUE if i % 6 == 5 else LLAMA, taper=lambda t: 1.35 - 0.6 * t)
    for q in range(9):                                                     # his hair's all up
        w.part = "tuft"; rd(w, [hold(c + u * (108 + 24 * k) + s * (12 * q - 48) * (1 + 0.25 * k) - f * (10 + 6 * k), 500, 1125) for k in range(3)], 18, 24, 24, LLAMA if q % 2 else W.BLUE)
    b = at(690, 60, 270); w.part = "badge"; w.plate(b, W.unit(Z + X * 0.2), Y, (90, 24, 118), W.BLUE); w.plate(b + Z * 24, W.unit(Z + X * 0.2), Y, (54, 14, 60), CURTAIN)


def ward(w):
    for q in range(-6, 7):                                                 # that's the blanket, it goes right over
        x = 78 * q; R = math.sqrt(max(0, 530 ** 2 - x * x * 0.72))
        for i in range(19):
            a = math.radians(-24 + 228 * i / 18); r = R if R > 330 else 330; p = at(x, r * math.sin(a) * 0.94, r * math.cos(a)) + at(0, -10, 0)
            if 492 < np.linalg.norm(p) < 1110 and not (math.cos(a) > 0.05 and math.sin(a) < 0.80 and abs(q) < 6):
                w.part = "blanket"; w.plate(p, W.unit(at(x * 0.6, r * math.sin(a), r * math.cos(a))), X, (72, 18, math.radians(12.6) * r * 0.86), W.BLUE if (q + i) % 2 else BLANKET)
    for i in range(-12, 13):                                               # and the sheet, tucked in
        for j in range(-5, 7):
            p = at(76 * i, -560, 76 * j); w.part = "sheet"
            if np.linalg.norm(p) < 1104:
                w.plate(p, Y, X, (71, 12, 71), W.BLUE if j in (5, 6) else BLANKET)
        p = at(76 * i, -640, 500); w.part = "rail"
        if np.linalg.norm(p) < 1104:
            w.plate(p, Z, X, (30, 32, 72), CURTAIN); w.plate(p - Y * 90, Z, Y, (24, 24, 120), CURTAIN) if i % 2 == 0 else None
    for m in (-1, 1):
        for i in range(-3, 4):
            w.part = "bedend"; rd(w, [at(m * 900, -520 + 40 * k, 84 * i) for k in range(9 if m < 0 else 5)], 28, 28, 40, W.BLUE if i % 2 else CURTAIN)
    h = at(-690, -330, 250); f = W.unit(at(0.42, 0.62, 0.66)); s, u = hd(w, h, f, (108, 116, 108), 170, (32, 14, 32), lambda i, d: CURTAIN if d[1] > 0.55 else W.BLUE if i % 9 == 0 else LLAMA, "oldface")
    for m in (-1, 1):
        eye_(w, h + s * m * 44 + u * 22 + f * 98, f, u, 32, CURTAIN, "oldeye"); w.part = "brow"; w.plate(h + s * m * 46 + u * 56 + f * 96, f, s, (48, 26, 16), W.BLUE); w.part = "hand"; rd(w, [at(-560 + 34 * i, -300 - 14 * i + 40 * m, 470 + 10 * i) for i in range(4)], 60, 46, 32, LLAMA)
    w.part = "nose"; w.plate(h + f * 122 - u * 14, f, u, (30, 40, 52), LLAMA); w.part = "smile"; rd(w, [h + s * 15 * i - u * (62 - 0.9 * i * i * 3) + f * 100 for i in range(-3, 4)], 16, 18, 14, CURTAIN)
    for i in range(-3, 4):
        for j in range(-2, 3):
            p = at(-830 + 0.42 * 60 * j, -400 + 58 * j, 160 + 62 * i); w.part = "pillow"
            if np.linalg.norm(p) < 1106:
                w.plate(p, W.unit(at(0.8, 0.5, 0)), Z, (58, 44, 54), W.BLUE if (i + j) % 2 else BLANKET)
    for i in range(-11, 12):                                               # with the curtain round
        for j in range(12):
            a = math.radians(-90 + 6.2 * i); p = at(960 * math.sin(math.radians(6.2 * i)), -520 + 92 * j, -470 - 330 * math.cos(math.radians(7 * i)) + 26 * (i % 2)); w.part = "curtain"
            if 700 < np.linalg.norm(p) < 1106:
                w.plate(p, W.unit(Z + X * (0.5 if i % 2 else -0.5)), Y, (74, 22, 86), W.BLUE if j == 0 or i % 4 == 0 else CURTAIN)
    for i in range(16):                                                    # all the tubes
        w.part = "tube"
    T = curve([at(-900, 440, 160), at(-820, 240, 300), at(-900, 40, 330), at(-760, -170, 380), at(-560, -260, 480)], 640, 1080, 24); w.rod(list(T), 15, 15, 24, W.BLUE); w.part = "bag"; ball(w, at(-900, 520, 160), (X, Y, Z), (52, 78, 34), 50, (26, 16, 26), lambda i, d: BLANKET if d[1] < 0.2 else W.BLUE)


def build(w):
    llama(w)
    ward(w)
    B.first(w, "eye", "ear", "muzzle", "tuft", "badge", "head", "neck", "leg", "llama", "oldeye", "nose", "brow", "smile", "oldface", "hand", "bag", "tube", "pillow", "blanket", "rail", "bedend", "sheet", "curtain")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-60, 800, 1180).tolist(), "target": at(60, 760, 260).tolist(), "fov": 82},
    "old": {"pos": at(-640, -100, 1160).tolist(), "target": at(-660, -320, 260).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Bee", "Time"), ("Moth", "Charge"), ("Swallow", "Space"))]
HIVES = []
