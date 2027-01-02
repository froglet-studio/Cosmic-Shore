"""An ant that has picked up the core and is taking it home.

It is the size of the floor and the thing it carries is bigger. Its feet are wide apart, its jaws have closed on either side, and behind it
round the wall comes the rest of the line, each with a piece of leaf held up like a sail.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "ant"
SEED = 353
NAME = "Fifty Times Its Weight"
DESCRIPTION = "One ant has picked up the core and is walking home with it. Fly between its jaws, through the arches of its six legs, and back along the line of leaf carriers that follow it round the wall."
PARTS = {"nucleus": "Andhold", "membrane": "Itpicksupeverything", "cytoplasm": ("Foragers", "streams"), "sky": "Fairyring"}
ORIGIN = {
    "maker": "a living ant, one of the many, who happened to find it",
    "today": "the core stays in the middle",
    "needs": "a core that can be carried: very slowly, by something very determined, with the whole cell coming along",
}
Y = W.unit(np.array([0.05, 0.99, 0.07]))
Z = W.unit(np.array([0.60, 0.0, -0.80]) - Y * (np.array([0.60, 0.0, -0.80]) @ Y))      # the way home
X = np.cross(Y, Z)
SHELL, JOINT, LEAF = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=462.0, hi=1130.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def leg(w, P, thick, step, m):
    """Hip, knee, ankle, foot: long straight bones and dark hoops where they meet."""
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        L = np.linalg.norm(b - a)
        g = (b - a) / L
        r0, r1 = thick * (1 - 0.26 * i), thick * (1 - 0.26 * (i + 1))
        w.part = "leg"
        bone = B.Body(B.path(np.array([a + g * 14, (a + b) / 2, b - g * 14]), 12), [(0, r0 * 0.8), (0.25, r0), (1, r1 * 0.9)])
        bone.lay(w, max(3, int(L / step)), thick * 0.72, JOINT if i == 1 else SHELL, thick=max(8, thick * 0.26), fill=0.90)
        w.part = "knee"
        w.ring(b, g, r1 * 1.15, r1 * 0.62, max(8, thick * 0.28), 8, W.BLUE)
        if i:
            w.part = "spine"
            u, v = W.tangent_pair(g)
            for k in range(3):
                q = a + g * L * (0.3 + 0.25 * k)
                n = u * math.cos(2.4 * k) + v * math.sin(2.4 * k)
                w.plate(q + n * (r0 + thick * 0.5), np.cross(n, g), W.unit(n + g * 0.7), (7, 7, thick * 1.1), W.BLUE)


def ant(w):
    # three beads on a string: the great one behind, the narrow middle one that carries the legs, and the head
    gaster = B.Body(B.path(B.bezier([at(0, -640, -330), at(0, -560, -470), at(0, -420, -780), at(0, -200, -960)], 60)), [(0, 34), (0.22, 178), (0.52, 226), (0.8, 156), (1, 34)], [(0, 32), (0.22, 150), (0.52, 178), (0.8, 130), (1, 30)])
    thorax = B.Body(B.path(B.bezier([at(0, -735, -230), at(0, -730, -90), at(0, -770, 80), at(0, -700, 260)], 50)), [(0, 62), (0.3, 104), (0.7, 142), (1, 62)], [(0, 60), (0.3, 104), (0.7, 128), (1, 58)])
    head = B.Body(B.path([at(0, -760, 330), at(0, -640, 445), at(0, -490, 520)], 30), [(0, 70), (0.3, 176), (0.65, 190), (1, 122)], [(0, 62), (0.3, 118), (0.65, 122), (1, 84)])

    def bands(n):
        return lambda s, f, i, k: W.BLUE if i % n == n - 1 else SHELL
    w.part = "gaster"
    gaster.lay(w, 21, 40, bands(5), thick=20, stagger=0.5, fill=0.90)
    w.part = "thorax"
    thorax.lay(w, 13, 34, bands(5), thick=18, stagger=0.5, fill=0.90)
    w.part = "waist"
    for k, (y, z, r) in enumerate(((-668, -292, 46), (-712, -262, 62))):
        w.ring(at(0, y, z), at(0, -0.5, 0.8), r, 26, 20, 11, JOINT)
    w.part = "head"
    head.lay(w, 11, 36, bands(12), thick=18, stagger=0.5, fill=0.90)
    for m in (-1, 1):
        w.part = "eye"
        p, o = head.at(0.55, m * 1.30, 8), head.out(0.55, m * 1.30)
        for i, r in enumerate((14, 34, 52)):
            w.ring(p + o * (20 - 7 * i), o, r, 17, 14, (5, 11, 17)[i], W.BLUE if i == 0 else LEAF, face="axis")
        # jaws: sickles that go up on either side of the core, toothed on the inner edge
        w.part = "jaw"
        root = head.path(0.97) + X * m * 92
        P = np.array([hold(q, 484) for q in B.bezier([root, at(m * 330, -470, 640), at(m * 590, -170, 450), at(m * 500, 130, 160)], 50)])
        w.rod(P, 74, 42, 46, SHELL, normal=W.unit, taper=lambda t: 1.15 - 0.85 * t ** 1.6)
        w.part = "tooth"
        for k in range(8):
            t = 0.30 + 0.085 * k
            q = P[int(t * (len(P) - 1))]
            g = W.unit(P[int(t * (len(P) - 1)) + 1] - q)
            s = np.cross(W.unit(q), g)
            s = s if s @ at(0, 0, -1) > 0 else -s
            w.plate(q + s * (62 - 26 * t), W.unit(q), s, (30, 16, 44), W.BLUE)
        # feelers, elbowed, going ahead
        w.part = "feeler"
        r0 = head.at(0.80, m * 0.62, 8)
        elbow = at(m * 300, -690, 850)
        tip = at(m * 520, -250, 960)
        w.rod([r0, (r0 + elbow) / 2 - Y * 16, elbow], 24, 24, 42, JOINT, normal=Y)
        w.rod(B.bezier([elbow, at(m * 420, -590, 940), tip], 20), 21, 21, 30, lambda k, n: W.BLUE if k % 4 == 3 else JOINT, normal=Y, taper=lambda t: 0.8 + 0.6 * t)
        for k, (s, kz, fz) in enumerate(((0.84, 390, 330), (0.58, 60, -30), (0.30, -330, -520))):
            hip = thorax.at(s, m * 1.75, 0)
            knee = at(m * (440 + 40 * (k == 1)), -520 + 30 * k, kz)
            ankle = at(m * (690 + 30 * (k == 1)), -700, (kz + fz) / 2)
            foot = hold(at(m * (640 + 60 * (k == 1)), -850, fz), 462, 1098)
            leg(w, [hip, knee, ankle, foot], 42, 42, m)
            w.part = "claw"
            for q in (-1, 1):
                g = W.unit(at(m * 0.5, -0.4, q * 0.6))
                w.plate(foot + g * 28, Y, g, (12, 12, 44), W.BLUE)
    for s in (0.35, 0.65):
        w.sow(gaster.at(s, 0, 16), gaster.out(s, 0), W.CLIMB)


def carrier(w, d, go, k, seed):
    """One of the line, on the wall, with its leaf."""
    y = -d
    z = W.unit(go - d * (go @ d))
    x = np.cross(y, z)
    o = d * 1118
    p = lambda a, b, c: o + (x * a + y * b + z * c) * k
    for name, z0, z1, h, wd in (("gaster", -330, -90, 92, 86), ("thorax", -70, 90, 84, 44), ("head", 110, 230, 100, 66)):
        w.part = name
        b = B.Body(B.path(np.array([p(0, h, z0), p(0, h + 10, (z0 + z1) / 2), p(0, h, z1)]), 16), [(0, wd * 0.35 * k), (0.5, wd * k), (1, wd * 0.35 * k)], back=y)
        b.lay(w, 5 if wd > 50 else 4, 30, lambda s, f, i, j: W.BLUE if i == 3 and name == "gaster" else SHELL, thick=10, fill=0.9)
    w.part = "leg"
    for m in (-1, 1):
        for a, b in ((60, 130), (10, 0), (-40, -150)):
            w.rod([p(m * 40, 80, a), p(m * 130, 150, (a + b) / 2), p(m * 215, 12, b)], 15 * k + 3, 15 * k + 3, 52 * k, JOINT, normal=y)
        w.rod([p(m * 26, 130, 225), p(m * 90, 180, 300), p(m * 130, 130, 390)], 10, 10, 46 * k, JOINT, normal=y)
        w.rod([p(m * 40, 104, 226), p(m * 34, 130, 272), p(m * 8, 176, 262)], 15, 12, 30 * k, W.BLUE, normal=x)
    # the leaf: cut round, one straight side, veins left standing
    w.part = "leaf"
    rng = np.random.default_rng(seed)
    lean = rng.uniform(-0.35, 0.35)
    g = W.unit(y + z * -0.25 + x * lean)
    s = W.unit(z - g * (z @ g))
    n = np.cross(g, s)
    base = p(0, 176, 240)
    rows = 7
    for i in range(rows):
        t = (i + 0.5) / rows
        half = 205 * k * math.sqrt(max(0.05, 1 - (1.72 * t - 0.80) ** 2))
        m = max(2, int(2 * half / (46 * k + 8)))
        for j in range(m):
            q = ((j + 0.5) / m * 2 - 1) * half
            c = base + g * 420 * k * t + s * (q - 50 * k) + n * 0.0011 / k * q * q
            if np.linalg.norm(c) > 480:
                w.plate(c, W.unit(n - s * 0.0022 / k * q), g, (2 * half / m * 0.88, 19, 420 * k / rows * 0.86), W.BLUE if i == j or i + j == m else LEAF)


def line(w):
    """The rest of them, nose to tail round the wall and up over the top."""
    rm = D.Room(w)
    n = 0
    for lane in (-1, 1):
        for i in range(13):
            a = 0.36 + 0.40 * i + (0.2 if lane > 0 else 0)
            if a > 4.7:
                continue
            tilt = lane * (0.46 + 0.10 * math.sin(1.7 * i))
            u = lambda q: W.unit((-Y * math.cos(q) - Z * math.sin(q)) * math.cos(tilt) + X * math.sin(tilt))
            d = u(a)
            k = 0.56 + 0.05 * math.sin(2.1 * i + lane)
            if d @ W.unit(at(1040, 60, 330)) > 0.45 or not all(rm.free(d * r + g * q, 78, 8) for r in (1080, 960, 850) for g in (u(a - 0.1) - d,) for q in (0, 800)):
                continue
            carrier(w, d, u(a - 0.02) - d, k, 100 + i + 20 * (lane > 0))
            if n % 3 == 0:
                w.sow(W.unit(d + X * 0.12 * lane) * 1112, -d, W.LEDGE)
            n += 1


def road(w):
    """The way they have come so often that it has worn: a paved strip, edged, right round under them."""
    rm = D.Room(w)
    w.part = "road"
    for lane in (-1, 1):
        for i in range(96):
            a = 2 * math.pi * i / 96
            for j in range(3):
                tilt = lane * (0.33 + 0.13 * j)
                d = W.unit((-Y * math.cos(a) - Z * math.sin(a)) * math.cos(tilt) + X * math.sin(tilt))
                e = W.unit(-Z * math.cos(a) + Y * math.sin(a))
                if (i + j) % 23 == 0 or not rm.free(d * 1140, 26, 3):
                    continue
                w.plate(d * 1142, d, W.unit(e - d * (e @ d)), (104, 9, 62), W.BLUE if j == 1 else JOINT)
            if i % 16 == 0:
                w.sow(d * 1120, -d, W.CLIMB)


def build(w):
    ant(w)
    line(w)
    road(w)
    B.first(w, "eye", "jaw", "tooth", "feeler", "claw", "knee", "waist", "head")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 3, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(1040, 60, 330).tolist(), "target": at(0, -260, -40).tolist(), "fov": 100},
    "face": {"pos": at(330, -180, 1060).tolist(), "target": at(0, -330, 200).tolist(), "fov": 96},
    "line": {"pos": at(300, 760, 560).tolist(), "target": at(200, 100, -900).tolist(), "fov": 100},
    "legs": {"pos": at(-820, -420, -360).tolist(), "target": at(0, -560, 160).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Time"), ("Ant", "Mass"), ("LeafInsect", "Charge"), ("Ladybird", "Space"))]
HIVES = []
