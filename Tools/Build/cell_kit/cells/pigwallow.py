"""Looking down on a pig lying round the core in the best bit of mud on the farm.

It won't be getting out.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pigwallow"
SEED = 1472
NAME = "Come In, It Is Lovely"
DESCRIPTION = "It's thirty degrees. A pig can't sweat. It's got nowhere to put it, and it goes pink, it really does, it can get sunburn on its ears like anybody. So it's got in. It goes down on its elbows first, and then the front, and then the back all at once with a noise. It's lying there with its eyes shut. It's got it exactly even all over, it rolled, and the mud keeps the flies off and the sun off and it's cold for hours. Pigs are clean, everybody says that, they'll go to the far end of the field to be excused. It isn't dirt, this. It's more of a cream. Another one's coming over to see if there's any room. The farmer makes it for them with a hose. He's stood there with his boots on, thinking."
SUBJECT = "A pig lying in a mud wallow."
PARTS = {"nucleus": "Cementmixer", "membrane": "Windmill", "cytoplasm": ("Splashing", "even"), "sky": "Notoverinthestalls"}
ORIGIN = {
    "maker": "living pigs, and a hot day",
    "today": "a puddle that somebody's in charge of",
    "needs": "somebody who's got exactly what they wanted",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HOOF, MUD, PIG = W.TEAMS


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


def pig(w):
    A = np.linspace(-0.75, 3.75, 66); P = [ring(a, 700, 0) for a in A]; tube_(w, P, [(0, 118), (0.18, 186), (0.45, 212), (0.75, 204), (0.92, 158), (1, 110)], "pig", 40, 9, lambda t, f, i, q: MUD if (math.sin(1.1 * i + 0.9 * q) + math.sin(0.7 * i - 1.7 * q)) > 1.15 else W.BLUE if i % 9 == 8 else PIG, Z)
    a = -1.12; c = ring(a, 725, 170); f = W.unit(ring(a - math.pi / 2, 1) * 0.52 + Z * 0.85); s = W.unit(ring(a, 1)); u = np.cross(f, s); u = u if u @ Z > 0 else -u; w.part = "head"; ball(w, c, (s, u, f), (206, 186, 196), 460, (34, 17, 34), lambda i, d: W.BLUE if i % 14 == 0 else PIG)
    for k in range(4):                                                     # the good end
        w.part = "snout"; w.plate(hold(c + f * (196 + 25 * k), 480, 1140), f, u, (168 - 8 * k, 23, 146 - 7 * k), HOOF if k == 3 else W.BLUE if k == 1 else PIG)
    for m in (-1, 1):
        w.part = "nostril"; w.plate(hold(c + f * 294 + s * m * 38, 480, 1146), f, u, (32, 17, 50), W.BLUE); w.part = "eye"; w.rod([hold(c + s * (m * 112 + 15 * i) + u * (104 - 4 * i * i) + f * 128, 480, 1140) for i in range(-2, 3)], 24, 28, 16, W.BLUE, normal=W.unit(u + f))
        for i in range(8):                                                 # it can get sunburn on these
            t = i / 7; g = W.unit(s * m * 0.8 + u * 0.45 + f * (0.1 + 0.9 * t)); wd = 176 * math.sin(math.pi * min(1, 0.36 + 0.60 * t))
            for j in (-1, 0, 1):
                w.part = "ear"; w.plate(hold(c + s * m * (130 + 17 * i) + u * (138 - 3 * i * i * 0.6) + f * (10 + 17 * i) + W.unit(f - s * m * 0.4) * j * wd / 3, 480, 1140), W.unit(u + s * m * 0.35), W.unit(s * m + f * 0.6), (wd / 3 * 0.88, 17, 24), W.BLUE if j == 0 and i % 3 == 1 else HOOF)
    T = []
    b = P[-1]; g = ring(A[-1] + math.pi / 2, 1); o = ring(A[-1], 1)
    for i in range(24):                                                    # yes
        t = i * 0.42; T.append(b + g * (30 + 8.5 * i) + (o * math.cos(t) + Z * math.sin(t)) * 46 + Z * 40)
    w.part = "tail"; w.rod(T, 28, 28, 20, lambda i, *_: W.BLUE if i % 6 == 5 else HOOF)
    for a, m in ((-0.42, 1), (-0.18, -1), (2.75, 1), (3.05, -1)):          # out to the side, like a rug
        o = ring(a, 1); L = [ring(a + 0.012 * i, 850 + 25 * i, 40 - 3 * i) for i in range(8)]; w.part = "leg"; w.rod(L, 92, 70, 25, lambda i, *_: W.BLUE if i == 4 else PIG, normal=Z, taper=lambda t: 1.1 - 0.35 * t)
        for q in (-1, 1):
            w.part = "hoof"; w.rod([ring(a + 0.10, 1056 + 21 * i, 14) + ring(a + math.pi / 2, 21 * q) for i in range(3)], 34, 50, 21, HOOF, normal=Z, taper=lambda t: 1.1 - 0.4 * t)


def mud(w):
    for k in range(13):
        r = 475 + 50 * k; n = int(math.tau * r / 66)
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; e = 1000 + 60 * math.sin(3 * a + 1) + 34 * math.sin(7 * a); p = ring(a, r, -150 + 20 * math.sin(0.9 * k)); w.part = "mud"
            if r < e and np.linalg.norm(p) < 1108:
                w.plate(p, W.unit(Z + ring(a, 0.3 * math.cos(0.9 * k))), ring(a, 1), (math.tau * r / n * 0.90, 14, 44), W.BLUE if k % 4 == 1 else HOOF if k % 4 == 3 else MUD)
    for q in range(44):                                                    # when the back end went in
        a = q * W.GOLDEN; r = 560 + 420 * ((q * 0.7549) % 1); d = W.unit(Z + ring(a, 0.5)); w.part = "blob"; w.rod([v for v in [ring(a, r, -120) + d * 24 * i for i in range(3 + q % 4)] if np.linalg.norm(v) < 1110] or [ring(a, 600, -100)] * 2, 30, 30, 24, lambda i, *_: W.BLUE if i == 3 else MUD, taper=lambda t: 0.8 + 0.6 * math.sin(math.pi * t))


def build(w):
    pig(w)
    mud(w)
    B.first(w, "nostril", "eye", "snout", "ear", "head", "hoof", "tail", "leg", "pig", "mud", "blob")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, -760, 1030).tolist(), "target": at(180, -660, 150).tolist(), "fov": 76},
    "tail": {"pos": at(-1000, -420, 640).tolist(), "target": at(-620, -380, 60).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Beetle", "Time"), ("TreeFrog", "Charge"), ("Butterfly", "Space"))]
HIVES = []
