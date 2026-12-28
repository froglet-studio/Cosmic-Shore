"""Two flamingos face to face, and the shape their necks make round the core.

Neither of them has noticed. They are standing in still water, bill to bill, and everything they do goes out from their feet in rings
until the two sets of rings meet.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "flamingos"
SEED = 359
NAME = "Bill to Bill"
DESCRIPTION = "Two flamingos stand face to face, and their necks close round the core. Fly the whole curve from one breast to the other, slip out where the bills nearly touch, and skim the water where their rings meet."
PARTS = {"nucleus": "Ballelephant", "membrane": "Nothingtowear", "cytoplasm": ("Krill", "streams"), "sky": "Couldifitried"}
ORIGIN = {
    "maker": "two living flamingos in the middle of a dance that a thousand others are also doing",
    "today": "two creatures of a kind meet and nothing comes of it to look at",
    "needs": "a courtship: two of a kind that turn to each other, mirror each other's moves, and hold still in a shape while it lasts",
}
Y = W.unit(np.array([0.03, 0.99, 0.09]))
Z = W.unit(np.array([0.28, 0.0, 0.96]) - Y * (np.array([0.28, 0.0, 0.96]) @ Y))      # towards whoever is looking
X = np.cross(Y, Z)
PLUME, FLAME, WATER = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=468.0, hi=1124.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def bird(w, m):
    """m is the side it stands on: -1 or 1."""
    q = lambda x, y, z=0.0: at(m * x, y, z)
    # the neck: half a heart
    neck = B.Body(B.path(B.bezier([q(250, -650), q(330, -470), q(700, -330), q(845, 60), q(810, 500), q(560, 800), q(290, 790), q(215, 640)], 110)),
                  [(0, 104), (0.12, 74), (0.35, 52), (0.8, 44), (1, 52)], [(0, 100), (0.12, 72), (0.35, 52), (0.8, 44), (1, 52)])
    w.part = "neck"
    B.tufts(w, neck, 42, 27, lambda s, f, i, k: W.BLUE if i % 6 == 5 else PLUME, along=1, out=0.10, long=1.25, thick=11, seed=2 + m)
    # the head hangs from the end of it, and the bill has a bend in the middle
    c = q(203, 588)
    down = W.unit(q(-0.22, -0.97))
    skull = B.Body(B.path([c - down * 60, c, c + down * 62], 20), [(0, 50), (0.45, 74), (1, 50)], [(0, 54), (0.45, 80), (1, 54)], back=W.unit(q(1, 0.2)))
    w.part = "head"
    skull.lay(w, 6, 25, PLUME, thick=13, stagger=0.5, fill=0.89)
    for side in (-1, 1):
        w.part = "eye"
        p, o = skull.at(0.52, side * 1.45, 6), skull.out(0.52, side * 1.45)
        w.ring(p + o * 8, o, 10, 13, 12, 6, W.BLUE, face="axis")
        w.ring(p, o, 26, 16, 12, 10, FLAME, face="axis")
    w.part = "bill"
    P = W.resample(B.bezier([c + down * 58, q(170, 505), q(120, 478), q(58, 486), q(34, 494)], 40), 24)
    n = len(P) - 1
    for i in range(n):
        g = W.unit(P[i + 1] - P[i])
        t = (i + 0.5) / n
        wd = 52 * (1 - 0.55 * t ** 2)
        for s in (-1, 1):
            w.plate((P[i] + P[i + 1]) / 2 + Z * s * wd * 0.3, W.unit(Z * s), g, (wd * 0.9, wd * 0.46, 21), W.BLUE if t > 0.55 else FLAME)
    # the body, an egg on its side, and a short tail
    trunk = B.Body(B.path(B.bezier([q(235, -668), q(420, -640), q(640, -680), q(830, -590)], 40)), [(0, 88), (0.35, 156), (0.7, 118), (1, 34)], [(0, 90), (0.35, 142), (0.7, 104), (1, 30)], back=Y)
    w.part = "body"
    B.tufts(w, trunk, 13, 42, lambda s, f, i, k: W.BLUE if (i + 2 * k) % 11 == 0 else PLUME, along=1, out=0.18, long=1.55, thick=11, seed=7 + m)
    # wings raised a little from the back, showing the colour that is kept underneath
    for side in (-1, 1):
        for row, (count, L, dom, lift) in enumerate(((6, 200, PLUME, 66), (7, 350, FLAME, 22))):
            for k in range(count):
                t = k / (count - 1)
                r0 = q(320 + 330 * t, -590 - 40 * t, side * (112 + lift - 30 * t))
                g = W.unit(q(0.80 + 0.30 * t, 0.66 - 0.62 * t, side * (0.56 - 0.18 * t)))
                P = [hold(r0 + g * L * u - Y * 34 * u * u, 474) for u in np.linspace(0.02, 1, 7)]
                w.part = "wing"
                w.rod(P, 48, 26 if row else 13, 44, W.BLUE if row and k > count - 2 else dom, normal=Z * side, taper=lambda u: 0.75 + 0.45 * math.sin(math.pi * min(1, 0.2 + 0.8 * u)))
    for k in range(7):
        t = (k - 3) / 3
        w.part = "tail"
        w.rod([hold(q(800 + L, -596 - 0.10 * L, t * (22 + 0.35 * L))) for L in np.linspace(4, 150, 5)], 26, 11, 32, PLUME if k % 2 else FLAME, normal=Y, taper=lambda u: 1.1 - 0.5 * u)
    # one leg straight down, one folded up against the breast
    hip, knee, foot = q(470, -790, 34), q(520, -905, 40), q(440, -1010, 44)
    w.part = "leg"
    w.rod([hip, knee], 30, 30, 36, FLAME, normal=Z)
    w.rod([knee, foot], 24, 24, 36, FLAME, normal=Z)
    w.part = "knee"
    w.ring(knee, foot - knee, 26, 22, 16, 8, W.BLUE)
    w.part = "web"
    for k in range(5):
        a = (k - 2) * 0.34
        g = W.unit(q(-math.cos(a), -0.12, math.sin(a)))
        w.rod([foot + g * L - Y * 12 for L in (10, 44, 78, 108)], 15 if k % 2 else 21, 12, 30, W.BLUE if k % 2 else FLAME, normal=Y)
    w.part = "leg"
    hip, knee, foot = q(420, -790, -40), q(235, -900, -46), q(420, -930, -50)
    w.rod([hip, knee], 28, 28, 36, FLAME, normal=Z)
    w.rod([knee, foot], 22, 22, 36, FLAME, normal=Z)
    w.part = "knee"
    w.ring(knee, foot - knee, 24, 20, 16, 8, W.BLUE)
    w.sow(trunk.at(0.5, 0, 16), trunk.out(0.5, 0), W.LEDGE)
    return neck


def water(w):
    """Two sets of rings, one from each pair of feet, as far as the middle where they meet."""
    rm = D.Room(w)
    w.part = "ring"
    feet = [W.unit(at(m * 440, -1010, 30)) for m in (-1, 1)]
    n = 0
    for s, c in enumerate(feet):
        u, v = W.tangent_pair(c)
        for ring in range(12):
            a = 0.115 + 0.118 * ring
            count = max(9, int(2 * math.pi * 1130 * math.sin(a) / 62))
            for k in range(count):
                q = 2 * math.pi * (k + 0.5 * (ring % 2)) / count
                d = W.unit(c * math.cos(a) + (u * math.cos(q) + v * math.sin(q)) * math.sin(a))
                other = math.acos(max(-1, min(1, d @ feet[1 - s])))
                if d @ Y > 0.10:
                    continue
                if other < a - 0.02:                                        # each has its own half of the water
                    continue
                p = d * 1140
                if not rm.free(p, 30, 5):
                    continue
                z = W.unit(np.cross(c, d))
                w.plate(p, W.unit(d * 0.9 + np.cross(z, d) * 0.42), z, (39, 12, 54), W.BLUE if ring % 4 == 3 else WATER)
                if n % 60 == 0:
                    w.sow(p - d * 20, -d, W.CLIMB)
                n += 1
        rm.see()


def flock(w):
    """The other thousand, far off: a rank of them round the edge of the water, each one a stroke and a hook."""
    rm = D.Room(w)
    lens = Z
    for i in range(64):
        a = 2 * math.pi * i / 64
        flat = W.unit(X * math.cos(a) + Z * math.sin(a))
        if abs(flat @ lens) > 0.80 and flat @ lens > 0:
            continue
        d = W.unit(flat - Y * (0.06 + 0.05 * math.sin(5 * a)))
        s = np.cross(Y, d)
        s = s if i % 3 else -s
        o = d * 1085
        k = 0.92 + 0.22 * math.sin(2.7 * i)
        if not rm.free(o + Y * 60, 90, 8):
            continue
        p = lambda x, y: hold(o + (s * x + Y * y) * k, 474, 1120)
        w.part = "far"
        w.rod([p(0, -66), p(4, -20), p(0, 26)], 15, 15, 30, FLAME, normal=d)
        w.plate(p(4, 52), d, s, (40 * k, 34 * k, 44 * k), PLUME)
        w.plate(p(-36, 58), d, W.unit(s * -1 + Y * 0.25), (27 * k, 24 * k, 38 * k), FLAME)
        w.rod([p(28, 62), p(46, 90), p(34, 122), p(42, 154), p(64, 160), p(72, 142)], 13 * k, 13 * k, 21, PLUME, normal=d)
        w.plate(p(76, 126), d, Y, (13 * k, 13 * k, 20 * k), W.BLUE)


def build(w):
    for m in (-1, 1):
        bird(w, m)
    flock(w)
    water(w)
    B.first(w, "eye", "bill", "head", "knee", "leg", "web", "tail")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 3, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-140, 60, 1110).tolist(), "target": at(0, -60, 0).tolist(), "fov": 100},
    "bills": {"pos": at(260, 860, 560).tolist(), "target": at(0, 540, 0).tolist(), "fov": 90},
    "side": {"pos": at(-960, -240, 560).tolist(), "target": at(0, -200, 0).tolist(), "fov": 100},
    "water": {"pos": at(120, -560, 880).tolist(), "target": at(0, -760, -100).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Papyrus", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "WaterHyacinth", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cattail", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spoonbill", "Time"), ("Krill", "Mass"), ("Egret", "Charge"), ("Dragonfly", "Space"))]
HIVES = []
