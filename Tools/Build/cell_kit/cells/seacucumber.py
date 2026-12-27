"""A sea cucumber that has been frightened, with the core and everything else that was inside it on the outside.

The crab is stuck to all of it. The sea cucumber will grow some more.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "seacucumber"
SEED = 1072
NAME = "Have the Lot"
DESCRIPTION = "A sea cucumber has no teeth, no claws, no shell and no hurry. When something comes for it, it turns round and throws its insides at it. They are very sticky. It then walks off and grows new ones, which takes about a month. The core went with them. Fly along the sticky threads from one end of the matter to the other. Mind the crab."
PARTS = {"nucleus": "Crabs", "membrane": "Ammonites", "cytoplasm": ("Seabed", "layers"), "sky": "Kelpbeds"}
ORIGIN = {
    "maker": "a living sea cucumber and one crab that will know better",
    "today": "what is inside a creature stays there until something takes it",
    "needs": "a creature that gives itself away on purpose: it throws what it is made of at whatever wants it, and grows it all again",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SKIN, THREAD, CRAB = W.TEAMS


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


LINE = polar([(-172, 850, 60), (-156, 830, 90), (-134, 800, 110), (-108, 790, 110), (-82, 790, 100), (-56, 800, 90), (-32, 810, 80), (-12, 800, 60), (6, 800, 40)])


def cucumber(w):
    WI = [(0, 96), (0.06, 150), (0.2, 205), (0.6, 215), (0.86, 170), (0.97, 120), (1, 104)]
    b = body(w, LINE, WI, [(s, v * 0.92) for s, v in WI], 44, 50, lambda s, f, i, q: ("skin", W.BLUE if (i * 2 + q * 5) % 13 == 0 else SKIN), 12)
    for i in range(23):                                                    # thorns that are quite soft
        s = 0.05 + 0.90 * i / 22
        c, z, o, s_ = b.frame(s)
        r = float(np.interp(s, *zip(*WI)))
        for j in range(5):
            f = -1.9 + 0.95 * j + 0.35 * (i % 2)
            d = W.unit(o * math.cos(f) * 0.92 + s_ * math.sin(f))
            w.part = "thorn"
            for k in range(2):
                w.plate(hold(c + d * (r * 0.96 + 26 + 36 * k), 470, 1135), z, d, (34 - 13 * k, 34 - 13 * k, 33), W.BLUE if k else SKIN)
    c, z, o, s_ = b.frame(0.0)                                             # a mop to eat with
    for i in range(11):
        f = i / 11 * math.tau
        d = W.unit(-z + (o * math.cos(f) + s_ * math.sin(f)) * 0.62)
        P = [hold(c + (o * math.cos(f) + s_ * math.sin(f)) * 52 + d * L, 470, 1130) for L in (20, 62, 104, 146)]
        w.part = "mop"
        w.rod(P, 26, 26, 38, CRAB, normal=o)
        for k in range(4):
            g = k / 4 * math.tau
            u = W.unit(np.cross(d, o))
            v = np.cross(d, u)
            w.plate(hold(P[-1] + d * 34 + (u * math.cos(g) + v * math.sin(g)) * 30, 470, 1135), d, u * math.cos(g) + v * math.sin(g), (22, 16, 36), CRAB)
    return b


def insides(w, b):
    """White threads, thrown. They go up over the core, round it, and on to the crab."""
    c, z, o, s_ = b.frame(1.0)
    w.part = "rim"
    w.ring(c + z * 26, z, 112, 40, 46, 30, THREAD, face="axis")
    N = 17
    for i in range(N):
        f = i / N * math.tau
        root = c + (o * math.cos(f) + s_ * math.sin(f)) * 60 * (0.4 + 0.6 * (i % 2)) + z * 40
        spread = -1 + 2 * i / (N - 1)
        end = 118 + 34 * math.sin(i * 2.4)
        rad = 560 + 200 * ((i * 5) % N) / N
        zed = 460 * math.sin(i * 1.9)
        keys = [(math.degrees(math.atan2(root @ Y, root @ X)), math.hypot(root @ X, root @ Y), root @ Z), (30, 850 - 60 * (i % 3), zed * 0.45 + 30), (62, rad + 130, zed * 0.9), (92, rad + 90, zed), (end, rad + 110, zed * 0.7)]
        L_ = polar(keys)
        L = [L_(u) for u in np.linspace(0, 1, 50)]
        n = len(L)
        out = []
        for j, p in enumerate(L):
            t = j / (n - 1)
            out.append(hold(p + W.unit(p) * 26 * math.sin(t * 19 + i) * min(1, 3 * t) + Z * 24 * math.cos(t * 16 + 2 * i) * min(1, 3 * t), 440, 1125))
        w.part = "thread"
        w.rod(W.resample(np.array(out), 46), 24, 24, 42, W.BLUE if i % 6 == 5 else THREAD, taper=lambda t: 1.45 - 0.7 * t)
        w.part = "end"
        ball(w, hold(out[-1] + W.unit(out[-1] - out[-3]) * 40, 450, 1110), (X, Y, Z), (24, 24, 24), 9, (20, 18, 20), THREAD)
    for k in range(3):                                                     # and three turns round the core itself
        ax = W.unit(at(0.25 - 0.4 * k, 0.5, 0.85 - 0.5 * k))
        w.part = "thread"
        w.ring(at(0, 0, 0), ax, 432 + 24 * k, 40, 26, 22, THREAD, face="axis")


def crab(w):
    c = at(-420, 800, 260)
    F = W.unit(at(0.30, -0.45, 0.85))
    U = W.unit(at(-0.25, 0.85, 0.55))
    U = W.unit(U - F * (U @ F))
    S_ = np.cross(U, F)
    w.part = "shell"
    ball(w, c, (S_, U, F), (215, 100, 140), 190, (44, 20, 40), lambda q, d: W.BLUE if d[1] > 0.55 and q % 5 == 0 else CRAB)
    for m in (-1, 1):
        w.part = "eye"
        p = c + S_ * m * 66 + F * 130 + U * 76
        w.rod([p, p + U * 34, p + U * 68], 18, 18, 30, CRAB, normal=F)
        ball(w, p + U * 104, (S_, U, F), (38, 38, 38), 26, (25, 18, 25), THREAD)
        for j in range(4):
            a = -0.75 + 0.42 * j
            d = W.unit(S_ * m * math.cos(a) - F * math.sin(a) * 0.9)
            r = c + d * 178
            K = [r, r + d * 120 + U * 90, r + d * 235 + U * 10, r + d * 290 - U * 120]
            w.part = "leg"
            w.rod(W.resample(np.array([hold(q, 450, 1130) for q in B.bezier(K, 24)]), 42), 30, 26, 39, CRAB, normal=U, taper=lambda t: 1.25 - 0.8 * t)
        K = [c + S_ * m * 150 + F * 80, c + S_ * m * 330 + F * 130 - U * 40, c + S_ * m * 290 + F * 270 - U * 60]
        w.part = "arm"
        w.rod(W.resample(np.array([hold(q, 450, 1130) for q in B.bezier(K, 24)]), 42), 48, 44, 39, CRAB, normal=U)
        e = hold(K[-1] + F * 64, 480, 1080)
        w.part = "claw"
        ball(w, e, (S_, U, F), (78, 54, 84), 50, (34, 20, 34), CRAB)
        for k in (-1, 1):
            w.rod([hold(e + F * L + S_ * k * (54 - 0.0040 * (L - 100) ** 2), 450, 1125) for L in (104, 140, 176)], 28, 26, 32, CRAB if k < 0 else W.BLUE, normal=U, taper=lambda t: 1.3 - 0.8 * t)


def build(w):
    b = cucumber(w)
    crab(w)
    insides(w, b)
    B.first(w, "eye", "claw", "mop", "rim", "shell", "arm", "leg", "thread", "end", "thorn", "skin")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "crab": {"pos": at(-140, 460, 1000).tolist(), "target": at(-520, 600, 200).tolist(), "fov": 100},
    "burst": {"pos": at(980, 380, 480).tolist(), "target": at(400, 100, 0).tolist(), "fov": 112},
    "mop": {"pos": at(-1000, -260, 520).tolist(), "target": at(-500, -300, 60).tolist(), "fov": 110},
}
FLORA = [
    {"species": "SeaFan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaPen", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Space"), ("Brittlestar", "Time"), ("Starfish", "Mass"), ("Diadem", "Charge"))]
HIVES = []
