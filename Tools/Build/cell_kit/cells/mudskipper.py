"""A mudskipper standing on its elbows over the core, with its sail up, a long way from the sea.

It is a fish. It breathes through its skin and climbs trees. It would rather not discuss it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mudskipper"
SEED = 1031
NAME = "Perfectly Happy Up Here"
DESCRIPTION = "Somewhere along the line this fish went for a walk and did not go back. It props itself up on two fins like elbows, keeps a mouthful of water for later, and rolls its eyes to keep them wet. The core is the puddle it is standing over. Fly in under its chin, between its arms, along its belly and up over the sail."
PARTS = {"nucleus": "Snailhouse", "membrane": "Mangrove", "cytoplasm": ("Seabed", "clumps"), "sky": "Mermaids"}
ORIGIN = {
    "maker": "a living mudskipper and a bank of mud at low tide",
    "today": "what swims stays in the water",
    "needs": "a crossing: a creature of one medium that can spend a while in another, and has to come back to wet its skin",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MUD, FISH, SAIL = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def fish(w):
    P = [at(-930, -330, 120), at(-930, 180, 160), at(-640, 640, 200), at(-120, 830, 230), at(330, 770, 280), at(540, 620, 330)]
    b = tube(w, P, [(0, 34), (0.3, 78), (0.6, 112), (0.85, 138), (1, 142)], [(0, 46), (0.3, 92), (0.6, 124), (0.85, 146), (1, 146)], 32, 46,
             lambda s, f, i, q: ("belly", W.BLUE) if math.cos(f) < -0.62 else ("fish", MUD if (i * 5 + q * 7) % 19 == 0 else FISH), lo=560, hi=1125, thick=10)
    h = at(610, 520, 380)
    g = W.unit(at(0.66, -0.52, 0.52))
    o = W.unit(Y - g * (Y @ g))
    s_ = np.cross(o, g)
    w.part = "head"
    ball(w, h, (s_, o, g), (176, 146, 170), 190, (47, 20, 47), lambda q, d: W.BLUE if d @ o < -0.55 else MUD if q % 19 == 0 else FISH)
    for m in (-1, 1):                                                      # eyes on top like two lamps
        e = h + o * 160 + s_ * m * 78 + g * 26
        w.part = "eye"
        ball(w, e, (s_, o, g), (62, 62, 62), 38, (34, 24, 34), lambda q, d, m=m: SAIL)
        w.plate(e + W.unit(s_ * m * 0.5 + g * 0.8 + o * 0.1) * 70, W.unit(s_ * m * 0.5 + g * 0.8 + o * 0.1), o, (46, 26, 46), W.BLUE)
        w.part = "lip"
        for a in np.linspace(0.05, 1.5, 8):
            for j in (0, 1):
                v = W.unit(g * math.cos(a) + s_ * m * math.sin(a) - o * (0.20 + 0.17 * j))
                w.plate(h + v * 186, v, W.unit(-g * math.sin(a) + s_ * m * math.cos(a)), (24, 60, 33), SAIL)
        # the elbows
        r = b.at(0.88, m * 1.7, -10)
        elb = r + s_ * m * 150 + Z * 40 * m - Y * 90
        f = at(330 + 60 * m, 90 - 60 * m, 330) + s_ * m * 330
        f = hold(f, 560, 900)
        tube(w, (hold(r, 520, 1125), hold(elb, 520, 1125), f), [(0, 66), (0.5, 50), (1, 56)], [(0, 58), (0.5, 44), (1, 48)], 8, 36, lambda s, q_, i, q: ("arm", FISH), back=Z, lo=520, hi=1125)
        dn = W.unit(f - elb)
        for i in range(9):
            a = -1.0 + 0.25 * i
            sd = W.unit(np.cross(dn, Z))
            v = W.unit(dn * math.cos(a) + sd * math.sin(a) + Z * 0.25)
            w.part = "hand"
            w.rod([hold(f + v * L, 470, 1125) for L in (40, 78, 116, 150)], 30, 26, 36, SAIL if i % 3 else W.BLUE, normal=Z, taper=lambda t: 0.75 + 0.6 * t)
    # the sail
    for s0, s1, top, n in ((0.62, 0.86, 250, 11), (0.28, 0.56, 120, 12)):
        for i in range(n):
            s = s0 + (s1 - s0) * i / (n - 1)
            c, z, o_, sd = b.frame(s)
            v = W.unit(o_ - z * (0.35 - 0.5 * i / n))
            L = top * (0.55 + 0.45 * math.sin(math.pi * (0.15 + 0.75 * i / n)))
            base = b.at(s, 0.0, 6)
            m_ = max(3, int(L / 38))
            for j in range(m_):
                p = base + v * L * (j + 0.6) / m_
                if np.linalg.norm(p) < 1135:
                    w.part = "sail"
                    w.plate(p, sd, v, (34, 40, L / m_ * 0.88), W.BLUE if j == m_ - 1 or (i + j) % 5 == 0 else SAIL)
    c, z, o_, sd = b.frame(0.02)
    for i in range(9):
        a = -0.9 + 0.225 * i
        v = W.unit(-z * math.cos(a) + o_ * math.sin(a))
        w.part = "tail"
        w.rod([hold(c + v * L, 520, 1130) for L in (40, 80, 120, 160, 196)], 27, 34, 36, SAIL if i % 3 else W.BLUE, normal=sd, taper=lambda t: 0.7 + 0.7 * t)


def bank(w):
    """Mud, in ripples, with holes in it that somebody lives down."""
    holes = [at(-430, -720, 460), at(260, -820, 420), at(640, -640, 120), at(-120, -900, -120)]
    for q, d in enumerate(W.fibonacci(620)):
        if d @ Y > -0.42:
            continue
        r = 905 + 40 * math.sin(11 * (d @ X) + 3 * (d @ Z)) - 60 * (d @ Y + 0.42)
        p = d * r
        near = min(np.linalg.norm(p - W.unit(h_) * r) for h_ in holes)
        if near < 74:
            continue
        lip = near < 134
        w.part = "mud"
        w.plate(p - d * (46 if lip else 0), W.unit(-d + X * 0.25 * math.cos(11 * (d @ X) + 3 * (d @ Z))), W.unit(np.cross(d, X)), (86, 30 if lip else 12, 64), W.BLUE if lip or q % 9 == 0 else MUD)


def build(w):
    fish(w)
    bank(w)
    B.first(w, "eye", "lip", "head", "hand", "arm", "sail", "tail", "belly", "fish", "mud")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-20, 100, 1165).tolist(), "target": at(0, 60, 0).tolist(), "fov": 120},
    "face": {"pos": at(660, 340, 1010).tolist(), "target": at(540, 600, 300).tolist(), "fov": 96},
    "belly": {"pos": at(-420, -200, 820).tolist(), "target": at(120, 420, 160).tolist(), "fov": 104},
    "sail": {"pos": at(-560, 860, 620).tolist(), "target": at(260, 560, 160).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Halimeda", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Heron", "Space"), ("Copepod", "Time"), ("Mayfly", "Charge"))]
HIVES = []
