"""A round springtail in the middle of a jump, with the core for its body.

It keeps a fork folded under itself on a catch. Let go, the fork hits the ground and the animal is somewhere else. It cannot steer, and it has no
plan for landing. The rest of the family are in the air as well, each at the end of the line it has drawn from the leaf below.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "springtail"
SEED = 1289
NAME = "Anywhere but Here"
DESCRIPTION = "A springtail, which is the size of a full stop and lives under leaves. Something breathed on it. It has a fork folded up underneath on a catch, for exactly this, and it has let go of the catch, and now it is in the air, upside down some of the time, with no idea. It will be fine. It weighs nothing. Come up between the prongs, under the belly, round the back of the neck and off along a feeler, and mind the relatives."
ORIGIN = {
    "maker": "one animal and its spring, and a crowd that all let go together",
    "today": "creatures steer everywhere they go, and a startled shoal turns away as one",
    "needs": "a creature that flees in one leap it cannot steer, and rests where it falls",
}
FORK, LEAF, BODY = W.TEAMS
LEG = BODY
UP = W.unit([0.30, 1.0, -0.12])
AHEAD = W.unit(np.array([1.0, 0.0, 0.10]) - UP * (np.array([1.0, 0.0, 0.10]) @ UP))
SIDE = np.cross(AHEAD, UP)
FRONT = W.unit(SIDE + 0.35 * AHEAD + 0.05 * UP)


def ball(w, c, axes, R, n, part, dom, pale, thick, cut=None):
    """An egg of plates. axes: three directions with their lengths in R. pale(q) says which plates are left pale."""
    A = np.array([a for a, _ in axes]).T
    L = np.array([l for _, l in axes])
    for i, q in enumerate(W.fibonacci(n)):
        if cut and cut(q):
            continue
        p, nrm = A @ (q * L * R), W.unit(A @ (q / L))
        e = R * float(np.mean(L)) * 3.15 / math.sqrt(n)
        w.part = part
        w.plate(c + p, nrm, W.unit(np.cross(nrm, axes[1][0]) + 1e-6), (e, thick, e), W.BLUE if pale(q) else dom)


def hide(w, c, axes, R, step, part, dom, thick, pale, skip=lambda q: False):
    """A round body in courses from nose to tail, like a drum hooped many times over."""
    (a, la), (u, lu), (s, ls) = axes
    m = int(math.pi * R / step)
    for i in range(m):
        b = math.pi * (i + 0.5) / m
        n = max(5, int(math.tau * R * math.sin(b) / (step * 1.05)))
        for j in range(n):
            f = math.tau * (j + 0.5 * (i % 2)) / n
            q = np.array([math.cos(b), math.sin(b) * math.cos(f), math.sin(b) * math.sin(f)])
            if skip(q):
                continue
            nrm = W.unit(a * q[0] / la + u * q[1] / lu + s * q[2] / ls)
            g = W.unit(np.cross(nrm, np.cross(a, nrm))) if abs(nrm @ a) < 0.999 else u
            w.part = part
            w.plate(c + (a * q[0] * la + u * q[1] * lu + s * q[2] * ls) * R, nrm, g, (math.tau * R * math.sin(b) / n * 0.89, thick, math.pi * R / m * 0.90), W.BLUE if pale(q, i) else dom)


def limb(w, P, radii, sides, step, thick, part, dom, band=4):
    """A hollow jointed limb: rings of staves along a bent line, a pale ring every `band`, thicker at the joints as `radii` says."""
    P = W.resample(np.array(P), step)
    n = len(P) - 1
    for i in range(n):
        g = W.unit(P[i + 1] - P[i])
        x, y = W.tangent_pair(g)
        r = np.interp((i + 0.5) / n, np.linspace(0, 1, len(radii)), radii)
        for j in range(sides):
            a = math.tau * (j + 0.5 * (i % 2)) / sides
            o = x * math.cos(a) + y * math.sin(a)
            w.part = part
            w.plate((P[i] + P[i + 1]) / 2 + o * r, o, g, (max(5, math.tau * r / sides * 0.86), thick, step * 0.90), W.BLUE if band and i % band == band - 1 else dom)


def bend(P, n=9):
    """The same bent line with its corners rounded."""
    P = [np.array(p, float) for p in P]
    out = [P[0]]
    for a, b, c in zip(P[:-2], P[1:-1], P[2:]):
        u, v = b + (a - b) * 0.28, b + (c - b) * 0.28
        out += [u * (1 - t) ** 2 + 2 * b * t * (1 - t) + v * t * t for t in np.linspace(0, 1, n)]
    return out + [P[-1]]


def animal(w, c, a, u, S, k, great=False):
    """The whole of one, S to its own body's radius: a round body, a round head on it, elbowed feelers, six legs, and the fork let go."""
    a, u = W.unit(a), W.unit(u - W.unit(a) * (u @ W.unit(a)))
    s = np.cross(a, u)
    at = lambda x, y, z: c + (a * x + u * y + s * z) * S
    pre = "" if great else "small "
    ax = ((a, 1.06), (u, 1.0), (s, 0.95))
    if great:
        spots = [W.unit(v) for v in ((0.1, 0.9, 0.5), (-0.6, 0.6, 0.55), (0.55, 0.55, 0.65), (-0.85, 0.05, 0.6), (-0.2, 0.35, 0.95), (-0.8, 0.65, 0))]
        marks = lambda q: max(max(q @ v, q * np.array([1, 1, -1]) @ v) for v in spots) > 0.965
        belly = lambda q: (q[1] < -0.62 and abs(q[2]) < 0.55) or max(max(q @ v, q * np.array([1, 1, -1]) @ v) for v in spots[2:5]) > 0.985
        hide(w, c, ax, S, 58, "body", BODY, 13, lambda q, i: marks(q) or i % 5 == 2, belly)
    else:
        ball(w, c, ax, S, 40, "small body", BODY, lambda q: abs(q[0] - 0.4) < 0.12, S * 0.24)
    h = at(1.42, 0.12, 0)
    skull = ((a, 1.0), (u, 1.12), (s, 0.98))
    if great:
        hide(w, h, skull, S * 0.40, 42, "head", BODY, 11, lambda q, i: q[0] > 0.80 and q[1] < 0, lambda q: q[0] < -0.72)
    else:
        ball(w, h, skull, S * 0.40, 16, "small head", BODY, lambda q: False, S * 0.10, lambda q: q[0] < -0.72)
    for m in (-1, 1):
        for j in range(8 if great else 1):                                    # eight plain eyes a side, in a patch
            f = math.tau * j / 7
            e = np.array([0.45 + (0.24 * math.cos(f) if j < 7 else 0), 0.62 + (0.24 * math.sin(f) if j < 7 else 0), m * 0.62])
            e = W.unit(e)
            q = a * e[0] + u * e[1] + s * e[2]
            w.part = pre + "eye"
            if great:
                w.plate(h + q * S * 0.475, q, u, (23, 26, 23), LEAF)
            else:
                w.plate(h + q * S * 0.50, q, a, (S * 0.20, S * 0.10, S * 0.20), LEAF)
        r = S * (0.052 if great else 0.075)                                   # an elbowed feeler
        P = bend([at(1.56, 0.50, m * 0.14), at(1.46, 1.05, m * 0.42), at(1.78, 1.24, m * 0.66)])
        if great:
            limb(w, P, (r, r * 1.05, r * 0.85, r * 1.0, r * 0.45), 7, 27, 8, "feeler", LEG, 4)
        else:
            w.part = "small feeler"
            w.rod(P, r, r, S * 0.36, LEG)
        for q in range(3):                                                    # legs, all anyhow: nobody is standing on them
            t = (0.62, 0.05, -0.45)[q]
            kick = 0.22 * math.sin(2.1 * q + 1.3 * m + k)
            P = bend([at(t, -0.80, m * 0.52), at(t * 1.5 + kick, -0.62, m * 1.28), at(t * 1.9 + kick, -1.12, m * 1.52), at(t * 2.1 + 1.6 * kick, -1.42, m * 1.40)])
            if great:
                limb(w, P, (46, 33, 40, 26, 30, 17, 12), 7, 30, 9, "leg", LEG, 5)
                w.part = "claw"
                g = W.unit(P[-1] - P[-2])
                for z in (-1, 1):
                    w.rod([P[-1] + g * 12 + a * z * 9, P[-1] + g * 44 + a * z * 24, P[-1] + g * 70 + a * z * 12], 11, 11, 22, W.BLUE)
            else:
                w.part = "small leg"
                w.rod(P, S * 0.10, S * 0.10, S * 0.42, LEG)
        P = bend([at(-0.42, -1.62, m * 0.14), at(-0.50, -1.80, m * 0.40), at(-0.86, -2.02, m * 0.56)])
        if great:                                                             # a prong, with its flat toe
            limb(w, P, (58, 56, 47, 34), 9, 30, 20, "fork", FORK, 4)
            g = W.unit(P[-1] - P[-2])
            w.part = "toe"
            for z in range(3):
                w.plate(P[-1] + g * (16 + 17 * z), u, g, (80 - 12 * z, 16, 15), W.BLUE if z == 1 else FORK)
        else:
            w.part = "small fork"
            w.rod(P, S * 0.13, S * 0.11, S * 0.30, FORK)
    if great:
        limb(w, bend([at(-0.58, -0.92, 0), at(-0.50, -1.30, 0), at(-0.42, -1.62, 0)]), (88, 98, 84), 13, 32, 22, "fork", FORK, 4)
        for z in range(5):                                                    # the little sticky tube it drinks by and lands on
            w.part = "tube"
            w.ring(at(0.18, -1.06 - 0.055 * z, 0), u, 38 + 4 * (z == 4) * 3, 24, 9, 10, W.BLUE)
        for i, q in enumerate(W.fibonacci(90)):                               # hairs, each with a curl
            if q[1] > -0.35 and q[0] < 0.75:
                o = a * q[0] + u * q[1] + s * q[2]
                b = c + (a * q[0] * 1.06 + u * q[1] + s * q[2] * 0.95) * S + o * 16
                t = W.unit(-a - o * (-a @ o))
                w.part = "hair"
                w.rod([b, b + o * 44 + t * 8, b + o * 72 + t * 34], 8, 6, 26, W.BLUE)
    else:
        w.part = "small fork"
        w.rod([at(-0.55, -0.95, 0), at(-0.42, -1.55, 0)], S * 0.24, S * 0.20, S * 0.30, FORK)


def leaf(w):
    """The dead leaf they have all just left: a midrib, side veins, and what is left of it between them."""
    x, y = AHEAD, SIDE
    R = 1108.0
    for i in range(-19, 20):
        for j in range(-13, 14):
            p, q = i / 19.5, j / 13.5
            edge = (1 - abs(p) ** 2.2) * 0.98
            if abs(q) > edge + 0.05 * math.sin(9 * p):
                continue
            A, B = p * 1.02, q * 0.72
            d = W.unit(-UP + x * math.tan(A) + y * math.tan(B))
            mid = j == 0
            rib = not mid and abs(((p * 19.5 - abs(j) * 0.8) % 5) - 0) < 1
            gone = math.sin(7.1 * p + 1) + math.sin(8.3 * q + 2 * p) + math.sin(5.2 * p * q * 4 + 3) > 1.05
            if gone and not mid and not rib:
                continue
            g = W.unit(np.cross(y, d)) if not rib else W.unit(np.cross(y, d) * 0.65 + np.sign(q) * np.cross(d, x))
            w.part = "vein" if mid or rib else "leaf"
            w.plate(d * (R + 14 * math.sin(3 * p + 2 * q) - (10 if mid else 0)), d, g, ((26, 22, 58) if mid else (18, 14, 66) if rib else (47, 9, 50)), W.BLUE if mid or rib else LEAF)


def build(w):
    animal(w, np.zeros(3), AHEAD, UP, 478, 0, great=True)
    leaf(w)
    e = setting.Empty(w, FRONT, 300)
    got = e.places(15, 150, 340, low=640, high=960)
    for k, p in enumerate(got):
        S = 40 + 15 * ((k * 0.618) % 1)
        spin = W.unit(np.array([math.sin(2.3 * k), math.cos(1.9 * k), math.sin(1.1 * k + 2)]))
        animal(w, p, spin, W.unit(np.cross(spin, [0.3, 0.2, 1.0])), S, k)
        foot = W.unit(W.unit(p) * 0.55 - UP * 0.95) * 1050                    # the line it has drawn getting here
        top = (p + foot) / 2 + W.unit(p - UP * (p @ UP) + 1e-6) * 60 + UP * 190
        L = [foot * (1 - t) ** 2 + 2 * top * t * (1 - t) + p * t * t for t in np.linspace(0.03, 1, 40)]
        L = [q for q in L if np.linalg.norm(q) > 590 and np.linalg.norm(q - p) > 3.0 * S]
        w.part = "leap"
        for i, q in enumerate(W.resample(np.array(L), 44)[:-1] if len(L) > 4 else ()):
            if i % 2 == 0:
                w.plate(q, W.unit(q), W.unit(np.array(L[-1]) - q), (13, 13, 24), W.BLUE)
    e = setting.Empty(w, FRONT, 330)
    for k, p in enumerate(e.places(20, 84, 200, low=560)):                    # dew, shaken off when they all went
        r = 40 + 18 * ((k * 0.618) % 1)
        ball(w, p, ((AHEAD, 1.0), (UP, 1.0), (SIDE, 1.0)), r, 44, "dew", FORK, lambda q: q[1] > 0.80, r * 0.40)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 930), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "body", "head", "eye", "leg", "fork", "toe", "feeler", "tube", "small body", "small fork", "vein", "leaf", "hair")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(FRONT * 1140, UP * -40 + AHEAD * 60, 114),
    "face": eye(AHEAD * 1120 + FRONT * 260 + UP * 160, AHEAD * 560 + UP * 100, 100),
    "fork": eye(-UP * 640 - AHEAD * 860 + SIDE * 330, -UP * 700 - AHEAD * 180, 104),
    "leaf": eye(UP * 640 - AHEAD * 760 + SIDE * 480, -UP * 500, 100),
}
PARTS = {"nucleus": "Druse", "membrane": "Veins", "cytoplasm": ("Spore", "even"), "sky": "Abyss"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Earthstar", "element": "Time", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.8},
    {"species": "LanternCap", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Time"), ("Beetle", "Space"), ("Wisp", "Mass"), ("Firefly", "Charge"))]
HIVES = []
