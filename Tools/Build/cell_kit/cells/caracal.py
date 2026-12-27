"""A caracal four metres up, with both front paws round the core, and the birds it was really after.

It was going so well.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "caracal"
SEED = 1242
NAME = "It Was Going So Well"
DESCRIPTION = "It is a sandy cat with a long black tassel on each ear, and it can jump twice its own length straight up from sitting down. It goes in among the birds as they leave the ground and hits them out of the air with both hands, two at once if it can, and works out where the floor is afterwards. This time there was a core in the way. Come up from where its back feet left, along its belly, round between its arms, past its ears, and out with the birds, who are going everywhere."
PARTS = {"nucleus": "Mummycase", "membrane": "Templesteps", "cytoplasm": ("Feather", "even"), "sky": "Catwatch"}
ORIGIN = {
    "maker": "a living caracal in dry grass, and the birds that live there",
    "today": "a creature waits for its dinner to come down",
    "needs": "a creature that goes up for it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BIRD, GRASS, CAT = W.TEAMS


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


def cat(w):
    P = curve([at(470, -760, 330), at(720, -560, 350), at(830, -200, 330), at(760, 160, 370), at(610, 400, 420)], 560, 1050, 33); n = len(P)
    r = [(0, 130), (0.18, 196), (0.5, 140), (0.82, 206), (1, 128)]
    skin(w, B.Body(B.path(P), r, r, back=X), n, 41, 11, lambda s, f, i, q: ("body", W.BLUE if i % 6 == 5 else CAT))
    for T, th in (([at(640, 250, 540), at(360, 220, 700), at(40, 330, 720), at(-260, 330, 620)], 60), ([at(700, 60, 520), at(520, -260, 680), at(200, -400, 670), at(-110, -340, 620)], 60),
                  ([at(560, -680, 460), at(330, -640, 640), at(150, -800, 560), at(-30, -960, 420)], 70), ([at(640, -720, 230), at(620, -880, 40), at(330, -980, -60), at(90, -1050, -100)], 70)):
        Q = curve(T, 505, 1080, 30); k = len(Q)
        skin(w, B.Body(B.path(Q), [(0, th * 1.9), (0.35, th * 1.15), (0.8, th * 0.72), (1, th * 1.12)], [(0, th * 1.9), (0.35, th * 1.15), (0.8, th * 0.72), (1, th * 0.8)], back=Y), k, 31, 12, lambda s, f, i, q: ("leg", W.BLUE if i % 7 == 6 else CAT))
        g = W.unit(Q[-1] - Q[-3]); u = W.unit(np.cross(g, Q[-1])); v = np.cross(g, u)
        for j in range(4):                                                 # claws, all out
            w.part = "claw"
            w.rod([hold(Q[-1] + u * (j - 1.5) * 30 + g * (40 + 23 * i) - v * 0 - W.unit(Q[-1]) * 7 * i * i, 470, 1132) for i in range(4)], 22 - j % 2, 22, 22, W.BLUE)
    T = curve([at(600, -780, 280), at(840, -720, 60), at(930, -480, -200), at(860, -220, -420)], 600, 1100, 30)
    skin(w, B.Body(B.path(T), [(0, 58), (1, 34)], [(0, 58), (1, 34)], back=Y), len(T), 32, 22, lambda s, f, i, q: ("tail", W.BLUE if i % 6 == 5 or i > len(T) - 5 else CAT))
    c = at(300, 560, 490); f = W.unit(at(-0.50, -0.34, 0.80)); u = W.unit(Y + 0.25 * X - f * ((Y + 0.25 * X) @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (182, 160, 160), 250, (36, 22, 36), lambda q, d: W.BLUE if d[2] > 0.5 and 0.16 < abs(d[0]) < 0.30 and d[1] > 0 else CAT, keep=lambda d: d[2] > -0.7)
    for m in (-1, 1):
        w.part = "muzzle"
        ball(w, c + f * 150 - u * 52 + s * m * 42, (s, u, f), (54, 44, 48), 26, (27, 22, 27), CAT, keep=lambda d: d[2] > -0.2)
        n_ = W.unit(f * 0.84 + s * m * 0.52 + u * 0.20); a_ = W.unit(np.cross(n_, u)); b_ = np.cross(a_, n_); e = c + n_ * 168; w.part = "eye"
        w.plate(hold(e + n_ * 14, 470, 1130), n_, b_, (30, 30, 42), W.BLUE)
        for q in range(12):
            t = q / 12 * math.tau; g = a_ * math.cos(t) * 1.2 + b_ * math.sin(t) * 0.95; w.part = "eye ring"
            w.plate(hold(e + n_ * 8 + g * 50, 470, 1130), n_, W.unit(g), (28, 32, 26), BIRD)
        o = c + s * m * 122 + u * 128; g = W.unit(u + s * m * 0.30)
        for j in range(5):
            wd = 112 * (1 - j / 5.8)
            for h in (-1, 1):
                w.part = "ear"
                w.plate(hold(o + g * (26 + 38 * j) + s * h * wd * 0.5, 480, 1130), W.unit(f + s * h * 0.35), g, (wd * 0.94, 24, 35), CAT)
        w.part = "tassel"                                                  # nobody knows what they are for
        w.rod([hold(o + g * (222 + 25 * j) + s * m * 5 * j * j, 480, 1134) for j in range(6)], 24, 22, 24, W.BLUE, taper=lambda t: 1.2 - 0.6 * t)
    w.part = "nose"
    w.plate(hold(c + f * 200 - u * 18, 470, 1130), f, s, (30, 30, 44), W.BLUE)


def dove(w, c, f, up, k, flap, seed):
    f = W.unit(f); up = W.unit(up - f * (up @ f)); s = np.cross(up, f)
    b = B.Body(B.path([c - f * 90 * k, c, c + f * 74 * k, c + f * 112 * k + up * 16 * k], 20), [(0, 18 * k), (0.45, 46 * k), (0.8, 30 * k), (1, 26 * k)], [(0, 16 * k), (0.45, 44 * k), (0.8, 30 * k), (1, 26 * k)], back=up)
    skin(w, b, 8, 30, 22, lambda s_, f_, i, q: ("dove", BIRD))
    w.part = "bill"
    w.plate(c + f * 146 * k + up * 14 * k, up, f, (16, 16, 32), W.BLUE)
    for q in range(5):
        g = W.unit(-f + s * (q - 2) * 0.26); w.part = "fan"
        w.rod([c - f * 84 * k + g * (22 + 34 * j) * k for j in range(4)], 24 * k + 3, 14, 30 * k, lambda j, *_: W.BLUE if j == 3 else BIRD, normal=up)
    for m in (-1, 1):
        a = W.unit(s * m * math.cos(flap) + up * math.sin(flap)); n_ = W.unit(np.cross(a, f)) * m
        for j in range(8):
            o = c + f * (44 - 5 * j) * k + a * (44 + 28 * j) * k; g = W.unit(-f + a * (0.10 + 0.17 * j)); w.part = "feather"
            w.rod([o + g * (14 + 34 * i) * k for i in range(3 + (j > 2))], 25 * k + 2, 14, 31 * k, lambda i, *_: W.BLUE if i == 0 else BIRD, normal=n_)


def birds(w):
    for q, (x, y, z, k) in enumerate(((-640, 560, 440, 1.15), (-860, 180, 420, 1.1), (-250, 960, 260, 0.95), (-780, -240, 520, 1.05), (-900, 440, 60, 1.0), (-520, 860, -100, 1.0), (60, 980, -170, 0.95), (-960, -60, -160, 1.0), (-420, -560, 640, 0.95), (640, 700, -420, 1.0), (930, 260, -320, 0.95), (-700, -600, 260, 0.9))):
        c = at(x, y, z); d = W.unit(c); away = W.unit(at(-0.9 if x < 300 else 0.8, 0.55, 0.25 * math.sin(3 * q))); f = W.unit(away - 0.55 * d * (away @ d))
        dove(w, hold(c, 640, 890), f, W.unit(Y + 0.5 * Z), k, (0.75, -0.25, 1.05, 0.2)[q % 4], q)


def ground(w):
    for q, d in enumerate(W.fibonacci(2600)):
        if d @ Y > -0.74 + 0.05 * math.sin(6 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "ground"
        w.plate(d * 1142, -d, W.unit(np.cross(d, X)), (56, 22, 56), W.BLUE if q % 9 == 0 else GRASS)
    for q in range(150):
        a = q * W.GOLDEN; h = -0.60 - 0.36 * ((q * 0.7549) % 1); r = math.sqrt(1 - h * h); d = at(math.sin(a) * r, h, math.cos(a) * r); g = W.unit(Y * 0.8 - d * 0.4 + 0.3 * at(math.sin(3 * q), 0, math.cos(2 * q))); w.part = "grass"
        w.rod([hold(d * 1116 + g * (20 + 40 * j) + X * 4 * j * j * math.sin(q), 640, 1130) for j in range(4 + int(5 * ((q * 0.5698) % 1)))], 24, 17, 38, lambda j, *_: W.BLUE if j % 5 == 4 else GRASS)


def build(w):
    cat(w)
    birds(w)
    ground(w)
    B.first(w, "eye", "nose", "eye ring", "muzzle", "tassel", "ear", "head", "claw", "leg", "body", "tail", "bill", "dove", "feather", "fan", "grass", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-60, 420, 1120).tolist(), "target": at(370, 540, 460).tolist(), "fov": 84},
    "birds": {"pos": at(-240, 300, 1110).tolist(), "target": at(-640, 360, 300).tolist(), "fov": 96},
    "below": {"pos": at(260, -900, 740).tolist(), "target": at(260, 40, 240).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Marram", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Saxifrage", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Starling", "Mass"), ("Grasshopper", "Charge"), ("Hare", "Time"), ("Hobby", "Space"))]
HIVES = []
