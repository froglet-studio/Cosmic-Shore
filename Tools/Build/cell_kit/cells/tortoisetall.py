"""Two giant tortoises with their necks stretched up over the core as far as they go, seeing who's the tallest.

It can take all morning.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tortoisetall"
SEED = 1423
NAME = "The Tall One Wins and That Is All"
DESCRIPTION = "Neither of them can bite the other, there's nothing to get hold of. So they've agreed to do it this way. They walk up to each other, which takes until about eleven, and then they put their necks up. That's it. They open their mouths as well, but that's for show. Whoever's higher gets the cactus. The low one looks at it for a while and then pulls his head in and goes to find a different cactus. Nobody's ever been hurt. They come from two islands, and the one from the dry island's got a shell that's cut up at the front like a saddle, so he can get his neck right back, and between you and me it isn't fair. They're both about a hundred and ten. They did this last year. The same one won."
SUBJECT = "Two giant tortoises (Galapagos) settling dominance by stretching their necks up."
PARTS = {"nucleus": "Worldturtle", "membrane": "Headinthesand", "cytoplasm": ("Drought", "even"), "sky": "Ithoughtitwasfifty"}
ORIGIN = {
    "maker": "living tortoises, the enormous kind, and a cactus worth having",
    "today": "a way of settling things that hurts nobody",
    "needs": "an island where nothing has ever needed to hurry",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BELLY, SHELL, SKIN = W.TEAMS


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


def tortoise(w, m, top, k):
    c = at(m * 770, -170, -40); R = (330, 330, 380)
    for h in range(9):                                                     # a shell in rings of plates, each with its own middle
        th = 0.10 + 0.175 * h; r = math.sin(th); n = max(1, int(2 * r * 10)); w.part = "shell"
        for q in range(n):
            a = (q + 0.5 * (h % 2)) / n * math.tau; d = at(math.cos(a) * r, math.cos(th), math.sin(a) * r); p = c + X * (d @ X) * R[0] + Y * (d @ Y) * R[1] + Z * (d @ Z) * R[2]; o = W.unit(X * (d @ X) / R[0] + Y * (d @ Y) / R[1] + Z * (d @ Z) / R[2]); t = W.unit(np.cross(Y, o)) if abs(o @ Y) < 0.99 else X
            if 480 < np.linalg.norm(p) < 1120:
                w.plate(p, o, t, (math.tau * r * 350 / n * 0.88 if n > 1 else 60, 26, 54), W.BLUE if (q + 2 * h) % 5 == 0 else SHELL if h % 3 else SKIN)
    P = curve([c + at(-m * 210, 40, 90), at(m * 520, 190, 90), at(m * 505, 430, 60), at(m * 390, 640, 30), at(m * 250, top, 20)], 560, 1000, 23); tube_(w, P, [(0, 112), (0.3, 82), (0.8, 62), (1, 58)], "neck", 28, 15, lambda t, f, i, q: BELLY if abs(f) < 0.45 and i % 2 == 0 else W.BLUE if i % 5 == 4 else SKIN, X * -m)
    h = P[-1] + at(-m * 34, 34, 10); f = W.unit(at(-m * 0.93, 0.28, 0.24)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, h, (s, u, f), (78 * k, 74 * k, 96 * k), 84, (30, 17, 30), lambda i, d: W.BLUE if i % 9 == 0 else SKIN)
    for g, C in ((W.unit(f + u * 0.18), SKIN), (W.unit(f - u * 0.62), BELLY)):
        w.part = "jaw"; w.rod([hold(h + g * (78 + 21 * i) * k, 474, 1140) for i in range(3)], 62 * k, 26, 21, lambda i, *_, C=C: BELLY if i == 2 else C, normal=u, taper=lambda t: 1.1 - 0.4 * t)
    for e in (-1, 1):
        o = W.unit(s * e * 0.85 + u * 0.30 + f * 0.35); w.part = "eye"; w.plate(hold(h + o * 92 * k, 474, 1140), o, u, (34, 24, 32), BELLY); w.plate(hold(h + o * 114 * k, 474, 1140), o, u, (17, 17, 17), W.BLUE)
    for x, z in ((-m * 170, 230), (m * 170, 230), (-m * 150, -260), (m * 170, -250)):
        q0 = c + at(x, -90, z); leg_(w, [q0, q0 + at(-m * 10, -150, 24), q0 + at(0, -330, 18)], [(0, 84), (0.6, 74), (1, 84)], "leg", SKIN, BELLY, 34, 13)
    w.part = "belly"
    for i in range(-3, 4):
        for j in range(-4, 5):
            if (i / 3.6) ** 2 + (j / 4.6) ** 2 < 1:
                w.plate(hold(c + at(66 * i, -26, 70 * j), 480, 1110), -Y, X, (58, 18, 62), W.BLUE if (i + j) % 5 == 0 else BELLY)


def lava(w):
    for i in range(-15, 16):
        for j in range(-14, 15):
            x, z = 70 * i + 35 * (j % 2), 70 * j; p = at(x, -540 + 20 * math.sin(0.6 * i + j) - 0.00028 * (x * x + z * z), z); w.part = "ground"
            if np.linalg.norm(p) < 1108:
                w.plate(p, W.unit(at(0.10 * math.sin(3 * i + j), 1, 0.10 * math.cos(2 * j))), X, (64, 18, 62), W.BLUE if (2 * i + j) % 9 == 0 else SHELL)
    b0 = at(0, -650, -640); w.part = "cactus"                              # what it's about
    for a, L in ((0, 0),):
        for q, (dx, y, n) in enumerate(((0, 0, 9), (150, 130, 5), (-160, 180, 5), (120, 420, 4), (-110, 450, 4))):
            for h in range(n):
                for e in range(7):
                    t = e / 7 * math.tau; d = at(math.cos(t), 0, math.sin(t)); p = b0 + at(dx, y + 62 * h, 0) + d * 58
                    if 480 < np.linalg.norm(p) < 1105:
                        w.plate(p, d, Y, (46, 20, 54), W.BLUE if (h + e) % 5 == 0 else BELLY if h == n - 1 else SHELL)


def build(w):
    tortoise(w, 1, 850, 1.12); tortoise(w, -1, 770, 1.05)
    lava(w)
    B.first(w, "eye", "jaw", "head", "neck", "leg", "shell", "belly", "cactus", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "heads": {"pos": at(60, 760, 1000).tolist(), "target": at(0, 830, 20).tolist(), "fov": 74},
    "shell": {"pos": at(900, 220, 800).tolist(), "target": at(760, -100, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "BarrelCactus", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
