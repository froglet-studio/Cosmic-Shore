"""Two white rhinos, a mother and her daughter, the mother standing over the core and the daughter with her chin on the grass, and a person who sits up with them.

There used to be more.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lastrhinos"
SEED = 1392
NAME = "That Is Everybody"
DESCRIPTION = "They're called Najin and Fatu. Najin is the mother, she's the one who leans on things. There were two thousand of them when somebody last thought to worry, and now there's a field in Kenya with a good fence, and that's everybody. They don't know. They think it's a quiet part of the day. They have grass, and a mud bath, and a rhino of another sort next door to talk to, and a man called Zacharia who knows which ear likes scratching, and people with torches who walk round them all night. There's something in a freezer in Berlin at a hundred and ninety-six below that's got their name on. People are working very hard on it. She has put her chin down on the grass, and the small one, who's twenty-six, has put hers next to it."
SUBJECT = "The last two northern white rhinos, Najin and Fatu, with their guard."
PARTS = {"nucleus": "Elephants", "membrane": "Hourglasses", "cytoplasm": ("Waiting", "even"), "sky": "Savanna"}
ORIGIN = {
    "maker": "living rhinos, and somebody to sit up with them",
    "today": "the last two of something, being looked after",
    "needs": "a field that everybody's trying to fill again",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, GUARD, RHINO = W.TEAMS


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


def rhino(w, P, V, H, U, horn, legs, name, k):
    n = len(P); tube_(w, P, V, name, 44, 13, lambda t, f, i, q: W.BLUE if i % 7 == 6 or (i % 7 == 3 and abs(f) > 1.3) else RHINO)
    tube_(w, H, [(0, 136 * k), (0.3, 122 * k), (0.66, 82 * k), (0.9, 98 * k), (1, 78 * k)], name + " head", 32, 14, lambda t, f_, i, q: W.BLUE if i % 5 == 4 else RHINO, U)
    f = W.unit(H[-1] - H[-4]); u = W.unit(U - f * (U @ f)); s = np.cross(f, u); h = lambda t: H[int(t * (len(H) - 1))]
    for q0, L, wd, lean in ((h(0.93) + u * 92 * k, horn, 58 * k, 0.16), (h(0.66) + u * 82 * k, 5, 42 * k, 0.05)):
        w.part = "horn"; w.rod([hold(q0 + u * 23 * i - f * lean * 1.6 * i * i, 474, 1135) for i in range(L)], wd, wd, 22, lambda i, *_: W.BLUE if i % 4 == 3 else GRASS, taper=lambda t: 1.4 - 1.05 * t)
    for j in (-1, 1):
        e = h(0.48) + s * j * 104 * k + u * 30; w.part = "eye"; w.plate(hold(e, 474, 1145), s * j, f, (38, 22, 32), GRASS); w.plate(hold(e + s * j * 20, 474, 1145), s * j, f, (18, 17, 18), W.BLUE); w.part = "nostril"; w.plate(hold(h(1) + f * 14 + s * j * 60 * k + u * 20, 474, 1145), W.unit(f * 0.5 + s * j), u, (22, 18, 28), W.BLUE)
        for g in range(6):
            w.part = "ear"; w.plate(hold(h(0.14) + s * j * (74 + 9 * g) * k + u * (118 * k + 23 * g), 474, 1140), W.unit(s * j + f * 0.5), u, ([34, 52, 58, 50, 34, 18][g], 16, 22), W.BLUE if g == 2 else RHINO)
        w.part = "lip"; w.rod([hold(h(1) + f * 16 - u * 34 * k + s * 24 * i, 474, 1140) for i in range(-2, 3)], 40, 26, 23, GRASS, normal=f)
    for K in legs:
        leg_(w, K, [(0, 122 * k), (0.35, 84 * k), (0.8, 66 * k), (1, 80 * k)], "leg", RHINO, GRASS, 32, 15)
    d = W.unit(P[0] - P[2]); w.part = "tail"; w.rod([hold(P[0] + d * (V[0][1] * 0.7 + 7 * i) + at(0, 40 - 26 * i, 0), 500, 1112) for i in range(8)], 22, 22, 25, lambda i, *_: GRASS if i > 5 else RHINO)


def rhinos(w):
    P = curve([at(-600, 480, -60), at(-380, 660, -30), at(0, 730, 0), at(350, 710, 30), at(600, 540, 70)], 640, 920, 28); H = curve([P[-1] + at(20, 0, 20), at(730, 420, 190), at(790, 220, 300), at(780, 20, 370)], 640, 1000, 26)
    rhino(w, P, [(0, 128), (0.2, 186), (0.5, 192), (0.78, 206), (1, 158)], H, at(1, 0.12, 0.1), 9, ([P[-4] + Z * 70, at(540, 290, 170), at(560, -40, 190), at(520, -380, 200), at(530, -720, 210)], [P[-5] - Z * 90, at(600, 260, -140), at(620, -60, -160), at(570, -400, -170), at(560, -720, -170)],
        [P[2] + Z * 80, at(-600, 270, 150), at(-560, -30, 170), at(-640, -360, 170), at(-600, -720, 180)], [P[2] - Z * 90, at(-560, 250, -160), at(-540, -60, -180), at(-620, -390, -190), at(-570, -720, -200)]), "rhino", 1.0)
    P = curve([at(330, -680, 170), at(140, -640, 210), at(-90, -640, 230), at(-280, -680, 260)], 640, 900, 26); H = curve([P[-1] + at(-20, 0, 10), at(-420, -700, 300), at(-560, -730, 330), at(-690, -720, 350)], 700, 1060, 25)
    rhino(w, P, [(0, 96), (0.3, 138), (0.7, 140), (1, 104)], H, at(0, 1, 0.1), 7, ([at(-200, -760, 370), at(-290, -790, 420), at(-390, -800, 440)], [at(240, -740, 330), at(160, -790, 400), at(60, -800, 430)]), "daughter", 0.74)


def guard(w):
    c = at(820, -640, 210)                                                  # on the grass, with a chair and a hat
    for i in range(4):
        w.part = "chair"; w.plate(c + at(0, 46 + 0 * i, -40 + 26 * i), Y, X, (24, 15, 96), GRASS); w.plate(c + at(0, 70 + 28 * i, -62), Z, X, (26, 15, 96), GRASS)
    for h in range(5):
        for q in range(8):
            t = q / 8 * math.tau; r = (44, 48, 48, 50, 34)[h]; w.part = "guard"; w.plate(c + at(r * math.cos(t), 78 + 27 * h, r * 0.8 * math.sin(t)), at(math.cos(t), 0.1, math.sin(t)), Y, (28, 14, 25), W.BLUE if h == 1 else GUARD)
    for d in W.fibonacci(26):
        w.part = "face"; w.plate(c + at(0, 246, 6) + d * 38, d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (24, 14, 24), GUARD)
    for h, r in ((0, 74), (0, 48), (1, 42), (2, 34), (3, 14)):
        for q in range(int(math.tau * r / 27)):
            t = q / int(math.tau * r / 27) * math.tau; w.part = "hat"; w.plate(c + at(r * math.cos(t), 284 + 18 * h, 6 + r * math.sin(t)), Y if h in (0, 3) else at(math.cos(t), 0.2, math.sin(t)), at(-math.sin(t), 0, math.cos(t)), (22, 14, 25), W.BLUE if r == 42 else GRASS)
    for m in (-1, 1):
        w.part = "knee"; w.rod([c + at(24 * m, 64, 40 + 24 * i) for i in range(4)] + [c + at(24 * m, 40 - 24 * i, 124) for i in range(4)], 26, 26, 23, lambda i, *_: W.BLUE if i == 7 else GUARD)
        w.part = "guard arm"; w.rod([c + at(m * (60 - 6 * i), 178 - 18 * i, 14 + 20 * i) for i in range(5)], 24, 24, 23, GUARD)


def field(w):
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 74 * i + 37 * (j % 2), 74 * j; p = at(x, -800 - 0.0001 * (x * x + z * z) + 16 * math.sin(0.5 * i), z); w.part = "field"
            if 560 < np.linalg.norm(p) < 1112:
                w.plate(p, Y, X, (66, 20, 66), W.BLUE if (i * 2 + j) % 8 == 0 else GUARD if (i * i + 2 * j) % 5 < 2 else GRASS)
    for q in range(70):
        a = q * W.GOLDEN; r = 260 + 640 * math.sqrt((q * 0.7549) % 1); w.part = "grass"; L = 2 + q % 3; w.rod([v for v in [at(r * math.cos(a) + 4 * i * math.sin(q), -785 - 0.0001 * r * r + 25 * i, r * math.sin(a)) for i in range(L + 1)] if 500 < np.linalg.norm(v) < 1112] or [at(0, -900, 0)], 20, 13, 23, lambda i, *_, q=q: GUARD if q % 2 else GRASS)


def build(w):
    rhinos(w)
    guard(w)
    field(w)
    B.first(w, "eye", "nostril", "horn", "ear", "lip", "rhino head", "daughter head", "leg", "rhino", "daughter", "tail", "face", "hat", "guard", "guard arm", "knee", "chair", "field", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "mother": {"pos": at(420, 160, 1100).tolist(), "target": at(740, 180, 260).tolist(), "fov": 80},
    "guard": {"pos": at(300, -300, 1060).tolist(), "target": at(300, -620, 250).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Egret", "Time"), ("Swallow", "Charge"), ("Moth", "Space"))]
HIVES = []
