"""A panda sitting in a bamboo grove with the core in its lap, eating.

It is drawn in two solid colours, patch by patch, the way the animal is. One arm keeps the core where it is, the other
holds a cane across the mouth, and both feet are stuck out in front with their soles showing.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "panda"
SEED = 373
NAME = "Second Breakfast"
DESCRIPTION = "A panda sits in the bamboo with the core in its lap and a cane across its mouth. Fly in between the soles of its feet, up past its chin, and out through the grove in long climbs from joint to joint."
PARTS = {"nucleus": "Twolefttofind", "membrane": "Bamboo", "cytoplasm": ("Lastofafly", "streams"), "sky": "Bambootime"}
ORIGIN = {
    "maker": "a living panda, and the grove it has not quite finished",
    "today": "a plant that has been eaten is gone, and what ate it moves on",
    "needs": "a sitter: a creature that stays in one grove and eats it at the speed it grows, so that neither ever runs out",
}
Y = W.unit(np.array([-0.04, 0.99, 0.05]))
Z = W.unit(np.array([0.76, 0.0, 0.65]) - Y * (np.array([0.76, 0.0, 0.65]) @ Y))        # the way it faces
X = np.cross(Y, Z)
PALE, DARK, CANE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def lo(P, m=600.0, h=1080.0):
    return np.array([hold(p, m, h) for p in P])


TORSO = B.Body(B.path(B.bezier([at(0, 560, -470), at(0, 330, -760), at(0, -120, -840), at(0, -560, -730), at(0, -800, -420)], 60)),
               [(0, 230), (0.2, 350), (0.5, 390), (0.8, 380), (1, 240)], [(0, 130), (0.2, 176), (0.5, 196), (0.8, 186), (1, 130)])


def fur(w, part, body, rows, pane, dom, long=1.55, along=1, out=0.17, seed=1, skip=None):
    w.part = part
    B.tufts(w, body, rows, pane, dom, along=along, out=out, long=long, thick=11, seed=seed, skip=skip)


def cane(w, walk, r, seg, team, sides=7):
    """A length of bamboo: smooth between the joints, with a lip at every joint."""
    n = len(walk) - 1
    for i in range(n):
        g = W.unit(walk[i + 1] - walk[i])
        L = np.linalg.norm(walk[i + 1] - walk[i])
        node = i % seg == 0
        w.ring((walk[i] + walk[i + 1]) / 2, g, r * (1.20 if node else 1.0), L * (0.30 if node else 0.93), 15, sides, W.BLUE if node else team)


def spray(w, p, g, o, size, team, rm=None):
    """Bamboo leaves: a few long blades from one point, all falling the same way."""
    s = np.cross(g, o)
    for q in range(4):
        a = (q - 1.5) * 0.52
        d = W.unit(g * math.cos(a) + s * math.sin(a))
        P = [p + d * L - Y * 0.0016 * L * L for L in np.linspace(10, size * (1 - 0.1 * abs(q - 1.5)), 5)]
        if rm is None or all(rm.free(x, 13, 3) for x in P[1:]):
            w.rod(P, 34, 10, size / 4.6, team, normal=o, taper=lambda t: 0.55 + 0.9 * math.sin(math.pi * min(1, 0.2 + 0.74 * t)))


def face(w):
    look = W.unit(at(-0.05, -0.36, 0.93))
    up = W.unit(Y - look * (Y @ look))
    s = np.cross(up, look)
    c = at(0, 780, -130)
    skull = B.Body(B.path([c - look * 190, c, c + look * 110], 20), [(0, 150), (0.45, 265), (1, 222)], [(0, 140), (0.45, 235), (1, 196)], back=up)
    front = c + look * 128

    def disc(x, y, z=0.0):
        return front + s * x + up * y + look * z
    for m in (-1, 1):
        w.part = "eye"
        p = disc(m * 92, 26, 36)
        o = W.unit(look + s * m * 0.22)
        w.plate(p + o * 15, o, up, (24, 12, 24), W.BLUE)
        w.ring(p + o * 5, o, 27, 18, 14, 9, CANE, face="axis")
        w.part = "ear"
        r0 = c + s * m * 185 + up * 160 - look * 20
        g = W.unit(up + s * m * 0.95)
        b = np.cross(look, g)
        for i in range(4):
            for q in range(7):
                t = (q - 3) * 0.40
                d = g * math.cos(t) + b * math.sin(t)
                w.plate(r0 + d * (40 + 28 * i), W.unit(look + d * 0.25), d, ((40 + 28 * i) * 0.35, 17, 26), DARK)
    w.part = "snout"
    hub = disc(0, -66, 12)
    for i, (r, z) in enumerate(((104, 0), (94, 30), (76, 56), (50, 74), (24, 82))):
        n = max(6, int(2 * math.pi * r / 28))
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (i % 2)) / n
            d = s * math.cos(a) * 1.10 + up * math.sin(a) * 0.84
            w.plate(hub + d * r + look * z, W.unit(look * (0.35 + 0.22 * i) + d * (0.9 - 0.2 * i)), W.unit(-s * math.sin(a) + up * math.cos(a)), (28, 18, 2 * math.pi * r / n * 0.9), PALE)
    w.part = "nose"
    for q in (-1, 0, 1):
        w.plate(hub + up * (38 - 6 * abs(q)) + s * q * 30 + look * (102 - 8 * abs(q)), W.unit(look + up * 0.4 + s * q * 0.3), up, (28, 24, 34), DARK)
    w.part = "mask"                                                        # the face, with the two dark tears over the eyes
    for i in range(15):
        y = 212 - 29 * i
        half = 236 * math.sqrt(max(0.06, 1 - (y / 226) ** 2))
        n = max(3, int(2 * half / 34))
        for k in range(n):
            x = ((k + 0.5) / n * 2 - 1) * half
            if min(math.hypot(x - m * 92, y - 26) for m in (-1, 1)) < 45 or math.hypot(x / 1.1, (y + 66) / 0.84) < 108:
                continue
            u, v = abs(x) - 104, y - 12
            a, b = u * 0.80 - v * 0.60, u * 0.60 + v * 0.80                 # the patch leans out and down
            dark = (a / 118) ** 2 + (b / 84) ** 2 < 1.0
            w.plate(disc(x, y, 16 - (x * x + y * y) / 1100), W.unit(look + (s * x + up * y) / 420), up, (2 * half / n * 0.88, 16, 26), DARK if dark else PALE)
    fur(w, "crown", skull, 9, 34, lambda q, f, i, k: PALE, along=-1, seed=3, skip=lambda q, f, i, k: q > 0.86)
    w.part = "ruff"
    for i in range(2):
        for k in range(32):
            a = 2 * math.pi * (k + 0.5 * i) / 32
            d = s * math.cos(a) * 1.12 + up * math.sin(a)
            g = W.unit(d - look * (0.35 + 0.35 * i))
            w.rod([disc(0, 0, -18 - 36 * i) + d * 226 + g * L for L in (2, 36)], 40, 12, 34, PALE, normal=look)


def paw(w, end, go, out, dom):
    go = W.unit(go)
    out = W.unit(out - go * (out @ go))
    s = np.cross(go, out)
    w.part = "paw"
    for k in range(5):
        q = k - 2
        w.rod([hold(end + s * q * 34 + go * L, 470) for L in (0, 34, 68, 100 - 9 * abs(q))], 32, 42, 32, dom, normal=out, taper=lambda t: 1.08 - 0.25 * t)
        w.plate(hold(end + s * q * 34 + go * (128 - 9 * abs(q)), 470), out, go, (14, 20, 34), W.BLUE)


def beast(w):
    face(w)
    # white behind, with the dark yoke across the shoulders that both arms grow out of
    fur(w, "back", TORSO, 21, 48, lambda s, f, i, k: DARK if s < 0.24 else PALE, seed=1)
    grip = at(300, 430, 330)
    for m, P in ((1, [at(270, 420, -600), at(690, 330, -420), at(800, 60, 60), at(600, 140, 390), grip + at(30, -70, 0)]),
                 (-1, [at(-270, 420, -600), at(-700, 300, -420), at(-840, -60, 0), at(-640, -270, 420), at(-330, -300, 560)])):
        arm = B.Body(B.path(lo(B.bezier(P, 60), 610)), [(0, 180), (0.35, 142), (0.7, 118), (1, 88)])
        end = arm.path(1.0)
        paw(w, end, at(-0.35, 0.90, 0.1) if m > 0 else at(1, -0.10, 0.25), W.unit(end), DARK)
        fur(w, "arm", arm, 19, 38, lambda s, f, i, k: DARK, seed=6 + m)
    for m in (-1, 1):
        leg = B.Body(B.path(lo(B.bezier([at(m * 230, -720, -380), at(m * 660, -700, -60), at(m * 700, -560, 380), at(m * 545, -470, 660)], 60), 660, 985)), [(0, 210), (0.5, 170), (1, 134)])
        fur(w, "leg", leg, 16, 40, lambda s, f, i, k: DARK if s > 0.16 else PALE, seed=9 + m)
        c, g, _o, _b = leg.frame(1.0)
        w.part = "sole"                                                    # flat to the front: dark, with a pale pad and five toes
        o = W.unit(g * 0.55 + Z * 0.6 + Y * 0.12)
        a0 = W.unit(Y - o * (Y @ o))
        b0 = np.cross(a0, o)
        h = c + o * 34
        for i in range(4):
            r = 22 + 33 * i
            n = max(5, int(2 * math.pi * r / 34))
            for k in range(n):
                a = 2 * math.pi * k / n
                d = a0 * math.cos(a) + b0 * math.sin(a)
                w.plate(h + d * r - o * 3 * i, o, d, (2 * math.pi * r / n * 0.86, 22, 28), PALE if i < 2 else DARK)
        for k in range(5):
            a = (k - 2) * 0.46
            d = a0 * math.cos(a) + b0 * math.sin(a)
            w.ring(h + d * 168 - o * 6, o, 21, 20, 18, 6, PALE, face="axis")
    # breakfast
    g = W.unit(at(-0.95, 0.24, -0.26))
    walk = [hold(grip + g * L, 500) for L in np.linspace(-330, 640, 21)]
    w.part = "breakfast"
    cane(w, walk, 27, 4, CANE)
    for i in (2, 18, 19):
        spray(w, walk[i] + Y * 30, W.unit(g + Y * (1 if i % 2 else -0.6)), Z, 200, CANE)
    for s in (0.35, 0.65):
        w.sow(TORSO.at(s, 0, 14), TORSO.out(s, 0), W.LEDGE)


def grove(w):
    """Canes all round, straight up from the floor and bent over by the wall, thick as the arms and jointed all the way."""
    rm = D.Room(w)
    n = 0
    for k in range(120):
        a = 2.39996 * k
        r = 1010 * math.sqrt((k + 10) / 130)
        x, z = r * math.sin(a), r * math.cos(a)
        if z > 420 and abs(x) < 560 or r < 480:
            continue
        thick = 25 + 13 * ((k * 0.618) % 1)
        run = []
        top = 760 + 200 * math.sin(k * 1.9)
        for y in np.linspace(-1040, top, 34):
            p = at(x + 50 * math.sin(y / 420 + k), y, z + 40 * math.cos(y / 380 + k))
            q = np.linalg.norm(p)
            if q > 1085:
                p = p * (1085 / q)
            if rm.free(p, thick + 14, 4) and np.linalg.norm(p) > 560:
                run.append(p)
            elif run:
                break
        if len(run) < 8:
            continue
        walk = W.resample(np.array(run), 50)
        w.part = "cane"
        cane(w, walk, thick, 5, CANE, 6)
        rm.see()
        w.part = "leaf"
        for i in range(5, len(walk) - 1, 4):
            t = 2.4 * i + k
            d = W.unit(X * math.cos(t) + Z * math.sin(t) - W.unit(walk[i]) * 0.5)
            spray(w, walk[i] + d * (thick + 14), W.unit(d + Y * 0.25), W.unit(np.cross(d, np.cross(Y, d))), 190, CANE, rm)
        if n % 3 == 0:
            q = walk[len(walk) // 2]
            w.sow(q - W.unit(q) * (thick + 16), -W.unit(q), W.CLIMB)
        rm.see()
        n += 1


def shoots(w):
    """The floor of the grove: new canes coming up in their sheaths, and the ones that have been bitten off."""
    rm = D.Room(w)
    w.part = "shoot"
    n = 0
    for k, d in enumerate(W.fibonacci(420)):
        if -d @ Y < 0.42 or d @ Z > 0.22 and abs(d @ X) > 0.22 or not rm.free(d * 1050, 70, 4):
            continue
        size = 40 + 16 * math.sin(k * 2.7)
        bitten = k % 4 == 1
        u, v = W.tangent_pair(d)
        for i in range(3 if bitten else 6):
            r = size * (1.0 if bitten else 1 - 0.155 * i)
            m = 6
            for q in range(m):
                a = 2 * math.pi * (q + 0.5 * (i % 2)) / m
                o = u * math.cos(a) + v * math.sin(a)
                z = W.unit(-d + o * (0.0 if bitten else -0.12))
                w.plate(d * (1132 - 40 * i) + o * r, W.unit(o - z * (o @ z)), z, (2 * math.pi * r / m * 0.86, 14, 50 if not bitten else 36), DARK if i == 0 and not bitten else CANE)
        if n % 9 == 0:
            w.sow(d * 860, -d, W.CLIMB)
        rm.see()
        n += 1


def build(w):
    beast(w)
    grove(w)
    shoots(w)
    B.first(w, "eye", "nose", "snout", "mask", "ear", "breakfast", "paw", "sole", "ruff")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 3, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-60, 120, 1100).tolist(), "target": at(0, 70, 0).tolist(), "fov": 104},
    "face": {"pos": at(-60, 700, 760).tolist(), "target": at(0, 690, 0).tolist(), "fov": 88},
    "feet": {"pos": at(120, -300, 1080).tolist(), "target": at(0, -420, 0).tolist(), "fov": 100},
    "grove": {"pos": at(700, 420, 780).tolist(), "target": at(-200, 60, -100).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Bamboo", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Magnolia", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Panda", "Space"), ("Silkmoth", "Charge"), ("Crane", "Time"), ("Squirrel", "Mass"))]
HIVES = []
