"""An octopus with seven arms round the core and the other one hitting a fish.

They've written it down. It does it for no reason they can find.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "octopunch"
SEED = 1495
NAME = "It Was Not Even Doing Anything"
DESCRIPTION = "They go hunting together. It's true, the octopus goes along the bottom poking its arms down the holes, and there's four or five fish who come with it, all sorts, and whatever runs out one of them gets. It's a good arrangement. Everybody has dinner. There was somebody filming it. And they're all going along nicely, and there's a grouper there on the left, just swimming, and an arm comes out, quite slowly at first, and then it goes bop. Right on the side of the head. The fish goes over sideways. Then it comes back, and it goes to the other end of the queue. They watched all of it, eight times it did that. They could see why for some of them. One of them had been hogging. But there's two where nobody'd done a thing. They put in the paper that it might be spite."
SUBJECT = "An octopus punching a fish."
PARTS = {"nucleus": "Griffin", "membrane": "Seaserpent", "cytoplasm": ("Reef", "even"), "sky": "Rightthroughthemiddle"}
ORIGIN = {
    "maker": "living octopuses, and fish to come along",
    "today": "somebody clever who's in a mood",
    "needs": "a dinner party on the bottom of the sea",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FISH, REEF, OCTOPUS = W.TEAMS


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


def octopus(w):
    look = lambda t, f, i, q: W.BLUE if i % 7 == 6 else OCTOPUS
    P = curve([at(-330, 640, 60), at(-480, 760, 0), at(-640, 820, -100), at(-760, 720, -200)], 640, 1080, 21); tube_(w, P, [(0, 120), (0.3, 168), (0.7, 190), (1, 96)], "mantle", 33, 15, look, Z)
    c = at(-270, 600, 130); w.part = "head"; ball(w, c, (X, Y, Z), (142, 128, 132), 230, (31, 16, 31), lambda i, d: OCTOPUS)
    for m in (-1, 1):
        e = c + at(96 * m, 104, 66); w.part = "eye"; ball(w, e, (X, Y, Z), (52, 50, 52), 44, (25, 17, 25), lambda i, d: FISH if d[2] < 0.72 else W.BLUE); w.part = "brow"; w.rod([hold(e + at(17 * i, 52 + 6 * i * m, 34), 484, 1140) for i in range(-3, 4)], 30, 24, 17, OCTOPUS, normal=Z)   # in a mood
    A = [[(-170, 540, 200), (120, 640, 280), (420, 640, 250), (640, 560, 200), (760, 490, 170)]]            # bop
    K = [[(-330, 520, 180), (-640, 330, 240), (-740, -20, 210), (-600, -380, 220), (-360, -560, 300), (-420, -700, 400)],
         [(-250, 500, 230), (-520, 260, 380), (-560, -60, 420), (-360, -420, 460), (-40, -600, 440), (200, -560, 500)],
         [(-380, 540, 60), (-800, 260, 40), (-900, -100, 60), (-780, -440, 120), (-900, -600, 60)],
         [(-330, 520, -80), (-640, 240, -260), (-660, -160, -300), (-420, -560, -260), (0, -720, -200), (340, -700, -120)],
         [(-160, 560, -80), (240, 640, -260), (560, 430, -340), (700, 60, -330), (620, -330, -280), (700, -620, -200)],
         [(-120, 600, 20), (300, 720, -60), (660, 420, -80), (820, 40, -40), (760, -360, 20), (480, -640, 80), (560, -800, 200)],
         [(-300, 500, 0), (-520, 120, -480), (-240, -240, -620), (200, -260, -640), (420, 60, -620)]]
    for q, L in enumerate(A + K):
        C = curve([at(*p) for p in L], 510, 1080, 20); g = 30 if q else 34; tube_(w, C, [(0, 74), (0.35, 56), (0.85, g), (1, 58 if q == 0 else 16)], "punch" if q == 0 else "arm", 25, 13, lambda t, f, i, k: W.BLUE if i % 7 == 6 else FISH if math.cos(f) > 0.75 and i % 2 else OCTOPUS, Y if q == 0 else Z)
    w.part = "fist"; ball(w, at(770, 484, 168), (X, Y, Z), (78, 74, 74), 80, (28, 17, 28), lambda i, d: OCTOPUS)


def fish(w, c, g, k, up, tag):
    s = np.cross(up, g)
    for i in range(11):
        t = i / 10; h = k * (0.35 + 1.3 * math.sin(math.pi * min(1, 0.12 + 0.86 * t)) ** 0.9)
        for j in range(-3, 4):
            v = c + g * k * 3.4 * (0.5 - t) + up * h * j / 3.4; w.part = tag
            if 484 < np.linalg.norm(v) < 1130:
                w.plate(v + s * 0, s, up, (k * 0.31, 40 - 7 * abs(j), h / 3.4 * 0.9), W.BLUE if i in (3, 6) else FISH)
    for j in (-1, 1):
        for i in range(4):
            v = c - g * k * (1.85 + 0.26 * i) + up * j * k * (0.22 + 0.26 * i); w.part = tag
            if 484 < np.linalg.norm(v) < 1130:
                w.plate(v, s, g, (k * 0.24, 18, k * 0.24), FISH)
    for m in (-1, 1):
        w.part = "fisheye"; w.plate(c + g * k * 1.25 + up * k * 0.35 + s * m * 32, s * m, up, (k * 0.30, 18, k * 0.30), W.BLUE)


def queue(w):
    fish(w, at(905, 330, 190), W.unit(at(-0.35, 0.92, 0.1)), 84, W.unit(at(0.92, 0.35, 0)), "bopped")
    for q in range(9):                                                     # stars
        a = q / 9 * math.tau; o = ring(a, 1); V = [at(850, 520, 200) + o * (96 + 20 * i) for i in range(3)]; w.part = "star"
        if all(484 < np.linalg.norm(v) < 1140 for v in V):
            w.rod(V, 18, 18, 20, W.BLUE, normal=Z)
    for x, y, z, k in ((820, -440, 400, 46), (560, -620, 420, 38), (290, -700, 440, 42), (30, -730, 430, 34)):   # not looking
        fish(w, at(x, y, z), W.unit(at(-1, 0.06, 0.1)), k, Y, "fish")
    for i in range(400):
        a = i * W.GOLDEN; r = 54 * math.sqrt(i); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -830 + 50 * math.sin(0.009 * x) * math.cos(0.008 * z), z); w.part = "reef"
        if np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(Y + at(math.sin(3 * i), 0, math.cos(2 * i)) * 0.35), at(math.cos(a), 0, math.sin(a)), (74, 24, 66), W.BLUE if i % 9 == 0 else REEF)
    for q in range(20):
        a = q * W.GOLDEN; r = 480 + 320 * ((q * 0.7549) % 1); b = at(r * math.cos(a), -800, r * math.sin(a))
        for j in range(4):
            d = W.unit(at(0.6 * math.cos(1.6 * j + q), 1, 0.6 * math.sin(1.6 * j + q))); w.part = "coral"; V = [v for v in [b + d * (20 + 24 * i) for i in range(5 + (q + j) % 4)] if 500 < np.linalg.norm(v) < 1100]
            if len(V) > 1:
                w.rod(V, 32, 30, 24, lambda i, *_: W.BLUE if i % 4 == 3 else REEF, taper=lambda t: 1.2 - 0.4 * t)


def build(w):
    octopus(w)
    queue(w)
    B.first(w, "eye", "brow", "fisheye", "fist", "bopped", "star", "head", "punch", "arm", "mantle", "fish", "coral", "reef")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "bop": {"pos": at(900, 620, 960).tolist(), "target": at(760, 440, 180).tolist(), "fov": 78},
    "face": {"pos": at(-420, 760, 1080).tolist(), "target": at(-280, 620, 150).tolist(), "fov": 74},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Crab", "Time"), ("Seahorse", "Charge"), ("Krill", "Space"))]
HIVES = []
