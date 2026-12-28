"""Two zebras standing with their heads over each other's backs, and the core in the space between.

It is a comfortable way to rest, and between them they can see all the way round. From a distance nobody can tell where one stops.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "zebras"
SEED = 541
NAME = "Where One Stops"
DESCRIPTION = "Two zebras are resting with their necks crossed over the core, so that each can watch the other's back. Fly along the stripes from tail to nose, over the crossing, and back down the stripes of the other one."
PARTS = {"nucleus": "Rockinghorse", "membrane": "Viewfromuphere", "cytoplasm": ("Tracks", "layers"), "sky": "Tuskers"}
ORIGIN = {
    "maker": "two living zebras, in the middle of the day",
    "today": "a hunter that sees two creatures side by side always knows which one it is after",
    "needs": "a herd that dazzles: creatures whose bands run together when they stand close, so that a hunter picks out one that is alone and cannot pick out one that is not",
}
Y = W.unit(np.array([-0.08, 0.99, 0.12]))
Z = W.unit(np.array([-0.95, 0.0, -0.30]) - Y * (np.array([-0.95, 0.0, -0.30]) @ Y))
X = np.cross(Y, Z)
ONE, OTHER, PLAIN = W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def zebra(w, m, coat):
    """`m` 1 or -1: which side it stands on. The body goes up round the core and the head comes down on the far side."""
    lean = 135 * m
    q = lambda a, r, z=0.0: X * m * math.cos(a) * r + Y * math.sin(a) * r + Z * (z * m)
    K = [q(-0.62, 850, -60), q(-0.36, 850, -40), q(0.0, 838, 0), q(0.34, 820, 40), q(0.72, 812, 90), q(1.10, 836, 150), q(1.38, 915, 178), q(1.55, 968, 184)]
    body = B.Body(B.path(W.resample(np.array(K), 30)), [(0, 70), (0.10, 176), (0.28, 186), (0.42, 168), (0.56, 112), (0.76, 78), (1, 62)], [(0, 90), (0.10, 214), (0.28, 226), (0.42, 206), (0.56, 146), (0.76, 104), (1, 84)])
    n = 74
    for i in range(n):
        s = (i + 0.5) / n
        L = body.length(40) / n
        g = W.unit(body.path(min(1, s + 0.01)) - body.path(max(0, s - 0.01)))
        k = max(8, int(math.pi * (body.wide(s) + body.tall(s)) / 48))
        for j in range(k):
            f = (math.tau * (j + 0.5) / k + math.pi) % math.tau - math.pi
            p, o = body.at(s, f), body.out(s, f)
            if not 474 < np.linalg.norm(p) < 1150:
                continue
            # the bands lean back over the haunch and stand upright on the neck
            ph = 74 * s + (2.6 * (1 - s) ** 2 * math.cos(f) * 3.2) + 0.5 * math.sin(3 * f + 9 * s)
            dark = math.sin(ph) > 0.10
            wd = np.linalg.norm(body.at(s, f + math.pi / k) - body.at(s, f - math.pi / k))
            w.part = "stripe" if not dark else "dark stripe"
            w.plate(p + o * (0 if dark else 7), o, g, (wd * 0.92, 12 if dark else 18, L * 0.90), W.BLUE if dark else coat)
    w.part = "mane"
    for i in range(34):                                                     # upright, cut like a brush, striped too
        s = 0.45 + 0.54 * i / 33
        g = W.unit(body.path(min(1, s + 0.01)) - body.path(max(0, s - 0.01)))
        p, o = body.at(s, 0, 8), body.out(s, 0)
        w.plate(p + o * 42, np.cross(o, g), o, (17, 24, 78), W.BLUE if i % 3 == 2 else coat)
    # the head, hanging over the other one's back
    c = body.path(1.0)
    look = W.unit(-X * m * 0.95 - Y * 0.26 + Z * m * 0.16)
    up = W.unit(Y - look * (Y @ look))
    x = np.cross(up, look)
    skull = B.Body(B.path([c + look * 6, c + look * 110 - up * 6, c + look * 240 - up * 14, c + look * 350 - up * 20], 30), [(0, 62), (0.22, 82), (0.6, 52), (0.86, 54), (1, 34)], [(0, 84), (0.22, 106), (0.6, 70), (0.86, 62), (1, 40)], back=up)
    w.part = "face"
    skull.lay(w, 13, 33, lambda s, f, i, j: PLAIN if s > 0.80 else W.BLUE if i % 3 == 2 else coat, thick=16, fill=0.90)
    for h in (-1, 1):
        w.part = "eye"
        p, o = skull.at(0.30, h * 1.05, 6), skull.out(0.30, h * 1.05)
        w.plate(p + o * 18, o, look, (24, 13, 24), PLAIN)
        w.ring(p + o * 9, o, 29, 19, 13, 9, W.BLUE, face="axis")
        w.part = "nostril"
        p, o = skull.at(0.92, h * 0.9, 6), skull.out(0.92, h * 0.9)
        w.ring(p + o * 8, o, 14, 14, 12, 6, W.BLUE, face="axis")
        w.part = "ear"
        r = c + look * 30 + up * 96 + x * h * 52
        d = W.unit(up * 0.9 + x * h * 0.42 - look * 0.25)
        w.rod([hold(r + d * e, 480, 1160) for e in (2, 38, 74, 104)], 42, 16, 33, lambda i, n_: W.BLUE if i == 2 else coat, normal=W.unit(look + x * h * 0.5), taper=lambda u: 0.75 + 0.6 * math.sin(math.pi * min(1, 0.2 + 0.75 * u)))
    for j, (s, dz) in enumerate(((0.12, 82), (0.12, -82), (0.38, 82), (0.38, -82))):    # legs, banded to the hoof
        hip = body.path(s) + Z * dz
        foot = hold(np.array(X * (hip @ X) * (0.86 if j > 1 else 0.66) + Y * -905 + Z * (hip @ Z + dz * 0.3)), 480, 1120)
        kn = (hip + foot) / 2 + X * m * (28 if j > 1 else -34)
        P = B.bezier([hip - Y * 110, kn, kn, foot], 30)
        leg = B.Body(B.path(np.array(P)), [(0, 84), (0.35, 44), (0.52, 42), (0.62, 28), (0.9, 26), (1, 38)])
        rows = max(8, int(leg.length() / 24))
        w.part = "leg"
        leg.lay(w, rows, 31, lambda s_, f, i, j_: PLAIN if i >= rows - 2 else W.BLUE if i % 3 == 2 else coat, thick=15, fill=0.90)
    r = body.at(0.03, 0.35, 10)                                             # tail
    w.part = "tail"
    T = [hold(r + X * m * 26 * t - Y * 62 * t, 480, 1140) for t in np.linspace(0, 5, 12)]
    w.rod(T, 24, 20, 27, lambda i, n_: W.BLUE if i % 3 == 2 else coat, normal=Z)
    for i in range(7):
        a = 0.9 * i
        w.rod([hold(T[-1] - Y * e + (X * math.cos(a) + Z * math.sin(a)) * (20 + 0.25 * e), 480, 1150) for e in (4, 48, 92)], 15, 12, 40, PLAIN, normal=Z)
    w.sow(body.at(0.28, 0, 70), body.out(0.28, 0), W.LEDGE)


def plain(w):
    """Short grass in the heat, every blade leaning from the same wind."""
    rm = D.Room(w)
    wind = W.unit(X * 0.4 + Z)
    n = 0
    for i, d in enumerate(W.fibonacci(3000)):
        if d @ Y > -0.44 + 0.05 * math.sin(5 * math.atan2(d @ X, d @ Z)):
            continue
        ph = 12 * (d @ Z) + 2.2 * math.sin(5 * d @ X)
        if math.sin(ph) < -0.55:                                            # game paths, trodden bare
            continue
        p = d * (1126 - 14 * math.sin(ph))
        if not rm.free(p - d * 30, 30, 3):
            continue
        g = W.unit(wind - d * (wind @ d))
        s_ = np.cross(d, g)
        q = W.unit(-d + g * (0.5 + 0.25 * math.sin(ph)) + s_ * 0.3 * math.sin(i * 2.1))
        L = 66 + 30 * math.sin(i * 1.7)
        w.part = "grass"
        w.rod([p + q * L * t for t in (0.02, 0.5, 1)], 25, 12, L * 0.47, W.BLUE if i % 11 == 0 else PLAIN, normal=W.unit(np.cross(q, s_)), taper=lambda u: 1.15 - 0.65 * u)
        if n % 70 == 0:
            w.sow(p - d * 110, -d, W.CLIMB)
        n += 1


def build(w):
    zebra(w, 1, ONE)
    zebra(w, -1, OTHER)
    plain(w)
    B.first(w, "eye", "nostril", "ear", "face", "mane", "stripe", "dark stripe", "leg", "tail")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 60, 1150).tolist(), "target": at(0, 60, 0).tolist(), "fov": 110},
    "crossing": {"pos": at(120, 740, 860).tolist(), "target": at(0, 860, 0).tolist(), "fov": 96},
    "flank": {"pos": at(-560, 60, 980).tolist(), "target": at(-760, 0, 0).tolist(), "fov": 96},
    "grass": {"pos": at(500, -560, 830).tolist(), "target": at(-160, 60, -60).tolist(), "fov": 106},
}
FLORA = [
    {"species": "Barley", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Acacia", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Baobab", "element": "Time", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Zebra", "Charge"), ("Gazelle", "Space"), ("Egret", "Mass"), ("Grasshopper", "Time"))]
HIVES = []
