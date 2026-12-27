"""One krill, very much enlarged, with the core in the basket of its legs.

There are about four hundred million million others, and everything south of them is made of them.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "krill"
SEED = 1127
NAME = "There Are Quite a Few of Them"
DESCRIPTION = "One of them weighs about as much as a paper clip, and all of them together weigh more than all of us. You can see its dinner through its side, which is green, and its lights, which are blue, and it turns those off when something big goes by underneath. It combs the water with its legs and eats what is on the comb. The core has got into the basket. Go in between two legs, round, and out by the tail before it flicks."
PARTS = {"nucleus": "Whitebear", "membrane": "Germs", "cytoplasm": ("Thereshe", "streams"), "sky": "Knowsthistune"}
ORIGIN = {
    "maker": "a living krill under the ice, one of a cloud",
    "today": "a creature that eats has to go and find one thing at a time",
    "needs": "a creature that makes a basket of itself and strains a whole sea through it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
KRILL, COMB, LIGHT = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def polar(keys, n=60):
    """A line round the core from (degrees, distance, depth) keys. 0 degrees is +X, 90 is up."""
    k = np.asarray(keys, float)
    t = np.linspace(0, 1, len(k))
    out = []
    for s in np.linspace(0, 1, n):
        a, r, z = (float(np.interp(s, t, k[:, j])) for j in range(3))
        a = math.radians(a)
        out.append(hold(at(r * math.cos(a), r * math.sin(a), z), 480, 1125))
    out = np.array(out)
    for _ in range(3):
        out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
    return B.path(out, 40)


def body(w, line, wide, tall, n, pane, look, thick=16):
    b = B.Body(line, wide, tall)
    skin(w, b, n, pane, thick, look)
    return b


KEYS = [(32, 800, 0), (52, 790, 0), (75, 760, 0), (100, 750, 0), (125, 770, 0), (150, 800, 0), (175, 830, 0), (198, 850, 0)]


def trunk(w):
    line = polar(KEYS, 90)
    b = B.Body(line, [(0, 70), (0.12, 130), (0.34, 140), (0.40, 118), (0.7, 100), (1, 58)], [(0, 74), (0.12, 146), (0.34, 156), (0.42, 124), (0.7, 104), (1, 56)])

    def look(s, f, i, q):
        if s < 0.38:
            return "shield", W.BLUE if i % 6 == 5 else KRILL
        return "hoop", W.BLUE if i % 4 == 3 else KRILL
    skin(w, b, 42, 42, 12, look)
    for k in range(24):                                                    # its dinner shows through its side
        s = 0.10 + 0.012 * k
        for f in (math.pi / 2, -math.pi / 2):
            w.part = "dinner"
            o = b.out(s, f)
            w.plate(hold(b.at(s, f + 0.3 * math.sin(k), 24), 480, 1138), o, W.unit(np.cross(o, Z + 0.3 * Y)), (44, 34, 26), LIGHT)
    return b


def ends(w, b):
    p0 = hold((b.at(0, 0, 0) + b.at(0, math.pi, 0)) / 2, 480, 1080)
    F = W.unit(p0 - (b.at(0.03, 0, 0) + b.at(0.03, math.pi, 0)) / 2)
    o = W.unit(p0 - F * (p0 @ F))
    for m in (-1, 1):
        e = hold(p0 + F * 40 + Z * m * 122 + o * 26, 520, 1040)
        w.part = "eye"
        ball(w, e, (o, F, Z), (84, 84, 84), 74, (28, 20, 28), lambda q, d: W.BLUE if d[1] > 0.6 else LIGHT)
        P = [p0 + F * 60 + Z * m * 40, p0 + F * 200 + Z * m * 120 + o * 60, at(1050, 160, m * 330), at(1010, -330, m * 430), at(760, -720, m * 420)]
        w.part = "feeler"
        w.rod(W.resample(np.array([hold(p, 560, 1125) for p in B.bezier(P, 70)]), 40), 30, 27, 38, lambda i, *_: W.BLUE if i % 4 == 3 else KRILL, normal=Z, taper=lambda t: 1.4 - 0.9 * t)
        P = [p0 + F * 70 + Z * m * 30, p0 + F * 190 + Z * m * 60 + o * 60, p0 + F * 260 + Z * m * 160 + o * 40]
        w.part = "feeler"
        w.rod(W.resample(np.array([hold(p, 560, 1130) for p in B.bezier(P, 30)]), 34), 38, 34, 32, KRILL, normal=Z, taper=lambda t: 1.3 - 0.8 * t)
    p1 = (b.at(1, 0, 0) + b.at(1, math.pi, 0)) / 2
    F = W.unit(p1 - (b.at(0.97, 0, 0) + b.at(0.97, math.pi, 0)) / 2)
    for k in range(5):                                                     # a fan to flick with
        f = (k - 2) / 2
        d = W.unit(F + Z * f * 0.85)
        s = W.unit(np.cross(d, W.unit(p1)))
        for j in range(5):
            u = (j + 0.5) / 5
            w.part = "fan"
            w.plate(hold(p1 + d * (40 + 270 * u), 500, 1134), W.unit(p1), d, (74 * math.sin(math.pi * (0.2 + 0.7 * u)), 20, 50), W.BLUE if j == 4 else KRILL)


def basket(w):
    """Eight pairs of legs, combs all down them, and the combs overlap."""
    for az in (10, 27, 44, 61, -24, -54, -84, -114):
        a = math.radians(az)
        o = X * math.cos(a) + Z * math.sin(a)
        back = 1 if az > 0 else -1
        P = []
        for t in np.linspace(0, 1, 40):
            th = math.radians(24 + 128 * t)
            r = 600 - 60 * math.sin(math.pi * t) + 34 * abs(math.sin(2.5 * math.pi * t))
            P.append(hold((Y * math.cos(th) + o * math.sin(th)) * r + X * 80 * (1 - t), 500, 1120))
        R = W.resample(np.array(P), 44)
        w.part = "leg"
        w.rod(R, 44, 38, 43, lambda i, *_: W.BLUE if i % 8 == 7 else COMB, normal=o, taper=lambda t: 1.35 - 0.7 * t)
        for i in range(3, len(R)):
            g = W.unit(R[min(len(R) - 1, i + 1)] - R[i - 1]); n_ = W.unit(R[i]); s = W.unit(np.cross(n_, g))
            for m in (-1, 1):
                d = W.unit(s * m + g * 0.35)
                L = 44 + 26 * math.sin(math.pi * i / len(R))
                w.part = "comb"
                w.plate(hold(R[i] + d * (26 + L / 2) + n_ * 8 * m, 484, 1130), n_, d, (13, 12, L), COMB)
    for i in range(16):                                                    # lights
        a = math.radians(48 + 9.4 * i)
        for z in (-1, 1):
            w.part = "lamp"
            ball(w, hold(at(math.cos(a), math.sin(a)) * 604 + Z * z * 84, 500, 1100), (X, Y, Z), (30, 30, 30), 10, (26, 24, 26), LIGHT)


def paddles(w, b):
    for k in range(5):
        s = 0.47 + 0.095 * k
        c = (b.at(s, 0, 0) + b.at(s, math.pi, 0)) / 2
        g = W.unit(b.at(s + 0.01, 0, 0) - b.at(s - 0.01, 0, 0))
        dn = -W.unit(c)
        for m in (-1, 1):
            d = W.unit(dn * 0.5 + Z * m * 0.9 + g * 0.6 * math.sin(k * 1.1))
            for j in range(5):
                w.part = "paddle"
                w.plate(hold(c + Z * m * 90 + d * (30 + 42 * j), 486, 1130), W.unit(np.cross(d, dn + Z * 0.1)), d, (38 + 12 * math.sin(math.pi * j / 4), 22, 39), W.BLUE if j == 4 else COMB)


def others(w):
    """Quite a few of them."""
    for k in range(30):
        y = 1 - 2 * ((k * 0.618) % 1); a = math.tau * ((k * 0.7549) % 1)
        d = X * math.sqrt(1 - y * y) * math.cos(a) + Y * y + Z * math.sqrt(1 - y * y) * math.sin(a)
        c = d * (1010 + 50 * math.sin(k))
        g = W.unit(np.cross(d, W.unit(at(0.3, 0.9, 0.2)))); u = np.cross(g, d)
        for j in range(8):
            t = j / 7
            w.part = "other"
            w.plate(hold(c + g * (78 - 24 * j) - u * 40 * t * t, 520, 1130), d, g, (34 - 20 * t, 24, 22), LIGHT if j == 0 else KRILL if j % 3 else W.BLUE)


def build(w):
    b = trunk(w)
    ends(w, b)
    basket(w)
    paddles(w, b)
    others(w)
    B.first(w, "eye", "dinner", "lamp", "leg", "shield", "hoop", "fan", "comb", "paddle", "feeler", "other")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(980, 560, 640).tolist(), "target": at(520, 420, 0).tolist(), "fov": 102},
    "basket": {"pos": at(420, -560, 940).tolist(), "target": at(0, -60, 0).tolist(), "fov": 112},
    "tail": {"pos": at(-1000, 300, 520).tolist(), "target": at(-100, 100, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Diatom", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.55},
    {"species": "SeaPen", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GhostBells", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Krill", "Mass"), ("Whale", "Charge"), ("Penguin", "Time"), ("SeaAngel", "Space"))]
HIVES = []
