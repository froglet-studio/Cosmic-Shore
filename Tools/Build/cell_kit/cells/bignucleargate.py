"""The gate in the wall of a cell's nucleus: three rings of eight, arms out in front, a basket behind, and the core half way through.

The wall is two skins with a space between, joined round every gate. Anything small drifts through the hole. Anything big is stopped by a tangle of
threads, unless a carrier has it by the hand.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball, bend, limb

KEY = "bignucleargate"
SEED = 1307
NAME = "Small Things Go Straight Through"
DESCRIPTION = "The place where the instructions are kept has a wall round it, and a few thousand gates in the wall. This is one, with something large half way through. It is eight of everything, set in a ring. If you are small nobody will stop you. If you are big you need somebody who works there to come and take you in, and they do, about a thousand times a second, and nobody has ever seen a queue. You are small. Go in past the arms, round the core, and out between the bars of the basket."
ORIGIN = {
    "maker": "a cell, which built its gates out of the same few parts eight times over",
    "today": "a membrane stops everything or nothing",
    "needs": "a wall with a gate that reads size: small pilots pass, a great body passes only with a carrier beside it",
}
SKIN, WORKS, RING = W.TEAMS
UP = W.unit([0.0, 1.0, 0.0])
N = W.unit([0.30, 0.72, 0.62])                                               # out of the nucleus, toward the pilot
X = W.unit(np.cross(UP, N))
Y = np.cross(N, X)


def way(a):
    return X * math.cos(a) + Y * math.sin(a)


def at(r, a, z):
    return way(a) * r + N * z


def hoop(w, r, z, thick, many, sides, part, dom, swell=0.0):
    """One ring of the gate: a round tube that swells eight times on its way round."""
    for i in range(many):
        a = math.tau * i / many
        t = thick * (1 + swell * math.cos(8 * a))
        c, along = at(r, a, z), np.cross(N, way(a))
        for j in range(sides):
            f = math.tau * (j + 0.5 * (i % 2)) / sides
            o = way(a) * math.cos(f) + N * math.sin(f)
            w.part = part
            w.plate(c + o * t, o, along, (math.tau * t / sides * 0.86, 10, math.tau * (r + t * math.cos(f)) / many * 0.88), W.BLUE if i % 12 == 6 else dom)


def skin(w):
    """Two sheets with a space between, folded into one round the hole."""
    for s in (-1, 1):
        for k, r in enumerate(np.arange(856, 1120, 56)):
            n = int(math.tau * r / 60)
            for i in range(n):
                a = math.tau * (i + 0.5 * (k % 2)) / n
                w.part = "skin"
                w.plate(at(r, a, s * 108), N * s, way(a), (math.tau * r / n * 0.90, 10, 50), W.BLUE if k % 3 == 1 else SKIN)
    n = 84
    for k in range(6):
        b = math.pi * (k + 0.5) / 6
        r, z = 826 - 54 * math.sin(b), 108 * math.cos(b)
        for i in range(n):
            a = math.tau * (i + 0.5 * (k % 2)) / n
            w.part = "lip"
            w.plate(at(r, a, z), N * math.cos(b) - way(a) * math.sin(b), way(a) * math.cos(b) + N * math.sin(b), (math.tau * r / n * 0.88, 10, 44), W.BLUE if k in (2, 3) else SKIN)


def carrier(w, c, d, k, load=True, R=56):
    """A carrier: a flat coil like a spring washer, wound round the parcel it is taking in."""
    d = W.unit(d)
    x, y = W.tangent_pair(d)
    P = [c + (x * math.cos(t) + y * math.sin(t)) * R * (1.0 + 0.10 * t) + d * R * (t / math.tau - 0.75) * 0.95 for t in np.linspace(0.4 * k, 0.4 * k + 1.55 * math.tau, 34)]
    w.part = "carrier"
    w.rod(P, 30, 13, 25, WORKS, normal=lambda p: W.unit((p - c) - d * float((p - c) @ d)))
    if load:
        ball(w, c, ((d, 1.15), (x, 0.9), (y, 0.9)), R * 0.62, 26, "parcel", RING, lambda q: abs(q[0]) < 0.18, 13)


def build(w):
    for z in (-196, 196):
        hoop(w, 672, z, 50, 112, 8, "ring", RING, 0.30)
    hoop(w, 566, 0, 36, 104, 7, "ring", RING, 0.22)
    for j in range(8):
        a = math.tau * j / 8
        for s in (-1, 1):                                                    # the pillars that hold the three together
            limb(w, bend([at(690, a, s * 132), at(706, a, s * 70), at(612, a, s * 14)]), (22, 30, 22), 6, 30, 9, "pillar", RING, band=0)
        ball(w, at(770, a + math.pi / 8, 214), ((N, 0.8), (way(a), 1.0), (np.cross(N, way(a)), 1.2)), 42, 26, "knuckle", RING, lambda q: q[0] > 0.8, 14)
        # an arm out in front, waving
        b = a + math.pi / 8
        sway = 0.22 * math.sin(2.3 * j)
        limb(w, bend([at(690, b, 262), at(790, b + 0.10, 440), at(700, b + 0.16 + sway, 640), at(790, b + sway, 800)]), (24, 20, 16, 11), 5, 32, 8, "arm", WORKS)
        # a bar of the basket behind
        limb(w, bend([at(660, a, -262), at(640, a + 0.05, -470), at(470, a + 0.16, -720), at(236, a + 0.30, -930)]), (24, 20, 20, 24), 5, 32, 8, "bar", WORKS)
        for m in range(3):                                                   # the threads across the hole, that small things push aside
            t = a + (m - 1) * 0.26
            z0 = (m - 1) * 26
            w.part = "thread"
            w.rod([at(520 - 84 * u, t + 0.13 * math.sin(5 * u + j + m), z0 + 40 * u * math.sin(4 * u + 2 * m + j)) for u in np.linspace(0, 1, 8)], 7, 7, 22, W.BLUE)
    hoop(w, 246, -962, 34, 40, 6, "bar", WORKS)
    for r, z, wd in ((598, -560, 20), (440, -748, 20)):
        w.part = "tie"
        w.ring(N * z, N, r, wd, 9, int(math.tau * r / 38), W.BLUE)
    skin(w)
    for k, (r, a, z, d) in enumerate(((470, 0.5, 560, 0.2), (560, 2.1, 860, 0.9), (330, 3.6, 760, -0.5), (610, 4.7, 700, 0.4), (150, 1.3, 990, 0.1), (960, 5.6, 420, 0.8), (930, 2.9, 440, -0.7))):
        carrier(w, at(r, a, z), N + way(d * 3), k, R=62)
    for k, (r, a, z) in enumerate(((250, 0.6, -640), (190, 3.4, -760), (880, 1.4, -560), (850, 4.4, -600))):
        carrier(w, at(r, a, z), N * 0.4 + way(k), k + 9, load=k < 2, R=58)
    e = setting.Empty(w, N, 260)
    for k, p in enumerate(e.places(46, 42, 110)):                            # the small things, which nobody stops
        d = W.unit(np.array([math.sin(3 * k), math.cos(2 * k), math.sin(5 * k)]))
        x, y = W.tangent_pair(d)
        ball(w, p, ((d, 1.3), (x, 1.0), (y, 1.0)), 18, 12, "small", SKIN if k % 4 else RING, lambda q: False, 10)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 930), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "ring", "pillar", "lip", "skin", "arm", "bar", "knuckle", "carrier", "parcel", "small", "tie", "thread")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "front": eye(N * 1130 + X * 120, N * 0, 108),
    "side": eye(X * 1000 + N * 420, -N * 60, 106, N),
    "behind": eye(-N * 1120 + X * 200, N * 0, 106),
    "in": eye(at(760, 0.4, 560), at(560, 2.6, -100), 100, N),
}
PARTS = {"nucleus": "Dirigible", "membrane": "Cathedralworks", "cytoplasm": ("Rod", "even"), "sky": "Itisnotaboutsize"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "LatticeCage", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Protea", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mote", "Charge"), ("Phage", "Mass"), ("Hippo", "Space"), ("Mouse", "Time"))]
HIVES = []
