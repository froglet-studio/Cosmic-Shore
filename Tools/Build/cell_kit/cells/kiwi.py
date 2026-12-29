"""A kiwi walking through ferns at night with an egg in it that is far too big, and the egg is the core.

The bird is drawn open on both sides, the way an old plate would show it, so that you can fly in and see how little room is left.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "kiwi"
SEED = 379
NAME = "Nearly Time"
DESCRIPTION = "A kiwi is out in the ferns with an egg inside it that takes up nearly all the room, and the egg is the core. Fly in through its side, all the way round the egg, and out along the bill to where it is sniffing the ground."
PARTS = {"nucleus": "Allotment", "membrane": "Dinosaurs", "cytoplasm": ("Understorey", "streams"), "sky": "Moonrise"}
ORIGIN = {
    "maker": "a living kiwi, a day or two before it lays",
    "today": "a creature that breeds has its young appear beside it, all at once",
    "needs": "a bearer: a creature whose young grow inside it where everyone can see, and that slows down as they do",
}
Y = W.unit(np.array([0.05, 0.99, 0.04]))
Z = W.unit(np.array([0.10, 0.0, 0.99]) - Y * (np.array([0.10, 0.0, 0.99]) @ Y))        # toward the open side
X = np.cross(Y, Z)                                                          # the way it walks
HAIR, HORN, FERN = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


HULL = B.Body(B.path(np.array([at(-690, -40), at(-330, 10), at(0, 20), at(330, 60), at(640, 190)])),
              [(0, 70), (0.10, 300), (0.25, 480), (0.48, 570), (0.70, 470), (0.86, 300), (1, 150)],
              [(0, 70), (0.10, 300), (0.25, 490), (0.48, 575), (0.70, 480), (0.86, 300), (1, 150)], back=Y)


def window(s, f, grow=1.0):
    return ((s - 0.47) / (0.27 * grow)) ** 2 + ((abs(f) - 1.55) / (0.66 * grow)) ** 2 < 1.0


def fur(w, part, body, rows, pane, long=1.9, along=1, out=0.17, seed=1, skip=None, dom=None):
    w.part = part
    B.tufts(w, body, rows, pane, dom or (lambda s, f, i, k: W.BLUE if (3 * i + k) % 10 == 0 else HAIR), along=along, out=out, long=long, thick=10, seed=seed, skip=skip)


def bird(w):
    fur(w, "coat", HULL, 33, 37, along=-1, seed=1, skip=lambda s, f, i, k: window(s, f))
    w.part = "rim"                                                         # the edge of the opening, bound like a page
    for m in (-1, 1):
        n = 64
        for k in range(n):
            a = 2 * math.pi * k / n
            q = lambda t: HULL.at(0.47 + 0.262 * math.cos(t), m * (1.55 + 0.64 * math.sin(t)), 4)
            p, z = q(a), W.unit(q(a + 0.03) - q(a - 0.03))
            o = HULL.out(0.47 + 0.262 * math.cos(a), m * (1.55 + 0.64 * math.sin(a)))
            w.plate(p, o, z, (30, 26, np.linalg.norm(q(a + math.pi / n) - q(a - math.pi / n)) * 0.86), HORN)
    neck = B.Body(B.path(B.bezier([at(560, 150), at(690, 260), at(740, 400), at(800, 440)], 40)), [(0, 175), (0.5, 128), (1, 96)])
    fur(w, "neck", neck, 9, 32, seed=2)
    c = at(815, 405)
    look = W.unit(at(0.80, -0.60))
    up = W.unit(Y - look * (Y @ look))
    skull = B.Body(B.path([c - look * 105, c, c + look * 125], 20), [(0, 80), (0.4, 134), (1, 60)], [(0, 80), (0.4, 130), (1, 56)], back=up)
    for m in (-1, 1):
        w.part = "eye"
        p, o = skull.at(0.55, m * 1.25, 7), skull.out(0.55, m * 1.25)
        w.plate(p + o * 12, o, up, (22, 12, 22), W.BLUE)
        w.ring(p + o * 5, o, 27, 17, 14, 9, FERN, face="axis")
        w.part = "whisker"
        for k in range(4):
            r0 = skull.at(0.97, m * (0.5 + 0.55 * k), 6)
            g = W.unit(look * 0.75 + skull.out(0.97, m * (0.5 + 0.55 * k)))
            w.rod([hold(r0 + g * L - Y * 0.0011 * L * L) for L in np.linspace(8, 150, 4)], 9, 9, 42, W.BLUE, normal=up)
    # the bill: two long blades, down to the ground, with the nostrils right at the tip
    P = np.array([hold(p, 600, 1092) for p in B.bezier([c + look * 108, at(1020, 150), at(1050, -180), at(900, -600)], 60)])
    walk = W.resample(P, 46)
    w.part = "bill"
    for i in range(len(walk) - 1):
        t = i / (len(walk) - 1)
        g = W.unit(walk[i + 1] - walk[i])
        o = W.unit(W.unit(walk[i]) - g * (W.unit(walk[i]) @ g))
        s = np.cross(g, o)
        r = 50 - 27 * t
        for q in range(6):
            a = 2 * math.pi * (q + 0.5) / 6
            d = o * math.cos(a) + s * math.sin(a)
            w.plate((walk[i] + walk[i + 1]) / 2 + d * r, d, g, (r * 0.98, 19, 41), W.BLUE if i == len(walk) - 2 else HORN)
    fur(w, "head", skull, 8, 27, long=1.5, along=-1, seed=3)
    # legs like a much bigger bird's, one in front of the other
    for m, hip, knee, heel, toe in ((1, 60, 210, 20, 170), (-1, -150, -30, -330, -190)):
        z = m * 175
        thigh = B.Body(B.path(B.bezier([at(hip, -520, z), at(hip + 90, -610, z * 1.2), at(knee, -720, z * 1.3)], 30)), [(0, 120), (0.5, 112), (1, 62)])
        fur(w, "thigh", thigh, 8, 33, long=1.7, seed=6 + m)
        w.part = "shank"
        P = B.bezier([at(knee, -710, z * 1.3), at((knee + heel) / 2 - 20, -800, z * 1.4), at(heel, -880, z * 1.4), at(toe, -1000, z * 1.4)], 40)
        walk = W.resample(np.array([hold(p, 560, 1075) for p in P]), 40)
        for i in range(len(walk) - 1):
            g = W.unit(walk[i + 1] - walk[i])
            w.ring((walk[i] + walk[i + 1]) / 2, g, 40 - 0.4 * i, 34, 17, 7, W.BLUE if i % 4 == 3 else HORN)
        w.part = "toe"
        end = walk[-1]
        for q in (-1, 0, 1):
            g = W.unit(X + Z * q * 0.55)
            far = 250 if q == 0 else 205
            w.rod([hold(end + g * L - Y * 8, 600, 1112) for L in np.linspace(14, far, 7)], 40, 36, far / 6.5, HORN, normal=W.unit, taper=lambda t: 1.05 - 0.40 * t)
            w.rod([hold(end + g * L - Y * 14, 600, 1122) for L in (far + 24, far + 58)], 20, 20, 32, W.BLUE, normal=W.unit)
    for s in (0.3, 0.6):
        w.sow(HULL.at(s, 0, 16), HULL.out(s, 0), W.LEDGE)


def frond(w, rm, P, wide, seed):
    """One frond: a rib, and pairs of leaflets that shorten to the tip."""
    walk = W.resample(P, 44)
    n = len(walk) - 1
    m = next((i for i, p in enumerate(walk) if not rm.free(p, 30, 4)), n + 1)
    if m < 7:
        return False
    walk = walk[:m]
    n = len(walk) - 1
    w.part = "rib"
    w.rod(walk, 23, 23, 40, HORN if seed % 5 else W.BLUE, normal=W.unit, taper=lambda t: 1.2 - 0.6 * t)
    w.part = "leaflet"
    for i in range(1, n):
        t = i / n
        g = W.unit(walk[i + 1] - walk[i - 1])
        o = -W.unit(walk[i])
        o = W.unit(o - g * (o @ g))
        s = np.cross(g, o)
        far = wide * math.sin(math.pi * min(1, 0.22 + 0.76 * t)) ** 0.8
        for q in (-1, 1):
            d = W.unit(s * q + g * 0.42)
            for e0, e1, wd in ((0.08, 0.52, 30), (0.54, 1.0, 21)):
                L = (e0 + e1) / 2 * far + 10
                p = walk[i] + d * L - o * 0.0014 * L * L
                if rm.free(p, 14, 3):
                    w.plate(p, W.unit(o + d * 0.0028 * L), d, (wd, 14, (e1 - e0) * far * 0.94), FERN)
    return True


def ferns(w):
    """The gully: fronds that come up from the floor and lie back along the wall, and the new ones still rolled up."""
    rm = D.Room(w)
    n = 0
    for k in range(58):
        a = 2.39996 * k
        r = 0.30 + 0.62 * ((k * 0.618) % 1)
        if math.cos(a) > 0.86 and r < 0.8:
            continue
        d = X * math.sin(a) + Z * math.cos(a)
        lean = W.unit(d + np.cross(Y, d) * 0.5 * math.sin(k * 1.7))
        far = 1.35 + 0.35 * math.sin(k * 2.9)
        P = []
        for t in np.linspace(0, 1, 40):
            b = r + far * t
            q = W.unit(-Y * math.cos(b) + lean * math.sin(b))
            if q @ Z > 0.34 and q @ Y > -0.72:                              # the open side stays open
                break
            P.append(q * (1118 - 250 * math.sin(math.pi * min(1, t * 1.05)) ** 0.8 * (0.6 + 0.4 * math.sin(k))))
        if len(P) > 9 and frond(w, rm, np.array(P), 132, k):
            if n % 4 == 0:
                w.sow(hold(P[0], 474, 1080), -W.unit(P[0]), W.CLIMB)
            rm.see()
            n += 1
    w.part = "crozier"
    n = 0
    for k, d in enumerate(W.fibonacci(170)):
        if not 0.38 < -d @ Y < 0.99 or (k * 3) % 4 == 0 or d @ Z > 0.50:
            continue
        size = 62 + 24 * math.sin(k * 1.3)
        up = -d
        s = W.unit(np.cross(up, X * math.cos(k) + Z * math.sin(k)))
        root = d * 1130
        stem = 150 + 60 * math.sin(k * 2.1)
        c = root + up * stem + s * size
        if not rm.free(c, size + 16, 4) or not rm.free(root + up * stem * 0.5, 24, 3):
            continue
        P = [root + up * q for q in np.linspace(6, stem, 5)]
        P += [c + (-s * math.cos(t) + up * math.sin(t)) * size * (1 - 0.118 * t) for t in np.linspace(0.3, 7.0, 26)]
        w.rod(W.resample(np.array(P), 30), 24, 24, 27, W.BLUE if k % 6 == 0 else FERN, normal=np.cross(up, s), taper=lambda t: 1.25 - 0.55 * t)
        rm.see()
        n += 1


def build(w):
    bird(w)
    ferns(w)
    B.first(w, "eye", "bill", "whisker", "rim", "toe", "shank", "head")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 3, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(120, 0, 1110).tolist(), "target": at(90, -20, 0).tolist(), "fov": 106},
    "head": {"pos": at(620, 300, 860).tolist(), "target": at(860, 160, 0).tolist(), "fov": 84},
    "inside": {"pos": at(-60, 330, 560).tolist(), "target": at(260, -120, -300).tolist(), "fov": 100},
    "ferns": {"pos": at(-420, -560, 860).tolist(), "target": at(240, -120, 0).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MossBeard", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "StarMoss", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Weevil", "Mass"), ("VelvetWorm", "Time"), ("StickInsect", "Space"), ("Moth", "Charge"))]
HIVES = []
