"""A bittern in the reeds, with its bill straight up in the air, being a reed.

When the wind blows it sways. It has thought of everything except where it is standing.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bittern"
SEED = 1084
NAME = "There Is Nobody Here"
DESCRIPTION = "A bittern has stripes like reeds, and when it hears anybody coming it stands up very straight, points its bill at the sky and becomes one. If the wind moves the reeds, it sways with them. It can see you perfectly well, under its own chin. It is standing next to the core, on its nest, where there are no reeds. Say nothing. Fly round behind the stems."
PARTS = {"nucleus": "Milkmaid", "membrane": "Ducklings", "cytoplasm": ("Reedbed", "streams"), "sky": "Rushes"}
ORIGIN = {
    "maker": "a living bittern and the reed bed that it is a part of",
    "today": "a creature can always be told from a plant",
    "needs": "a creature that is taken for a plant until it moves: it holds the shape of what grows round it, and leans when they lean",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
REED, STRIPE, STRAW = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def sway(p, k):
    """The wind, from one side: what is higher leans further."""
    return p + X * k * 62 * ((p @ Y + 900) / 1800) ** 2


def bird(w):
    line = [at(330, -640, 150), at(560, -600, 200), at(660, -300, 200), at(590, -60, 210), at(560, 260, 190), at(570, 520, 170)]
    P = B.path(np.array([hold(p, 500, 1085) for p in B.bezier(line, 60)]))
    b = B.Body(P, [(0, 60), (0.12, 170), (0.30, 212), (0.46, 150), (0.62, 112), (0.86, 96), (1, 90)], [(0, 60), (0.12, 170), (0.30, 215), (0.46, 156), (0.62, 104), (0.86, 82), (1, 74)], back=W.unit(at(1, 0, -0.25)))

    def look(s, f, i, q):
        front = abs(abs(f) - math.pi) < 1.45
        if front and s > 0.2:
            return ("stripe", STRIPE) if q % 2 else ("feather", STRAW)
        return "feather", W.BLUE if (i * 3 + q * 2) % 10 == 0 else STRAW
    skin(w, b, 34, 42, 13, look)
    c, z, o, s_ = b.frame(1.0)
    U = W.unit(at(0.06, 1, -0.03))
    F = W.unit(Z - U * (Z @ U))                                            # its throat is to us, and so are both eyes
    S_ = np.cross(U, F)
    h = c + U * 66
    w.part = "head"
    ball(w, h, (S_, F, U), (108, 100, 112), 90, (36, 17, 36), lambda q, d: STRIPE if d[1] > 0.4 and abs(d[0]) < 0.35 and q % 2 else STRAW)
    for m in (-1, 1):
        w.part = "eye"
        n_ = W.unit(F * 0.72 + S_ * m * 0.70)
        e = h + F * 76 + S_ * m * 80 - U * 0
        w.ring(e + n_ * 14, n_, 40, 20, 28, 28, REED, face="axis")
        w.ring(e + n_ * 20, n_, 11, 12, 12, 28, W.BLUE, face="axis")
    for m in (-1, 1):                                                      # the bill, very slightly open
        w.part = "bill"
        w.rod([hold(h + U * L + F * m * (14 + 0.02 * L), 500, 1138) for L in np.arange(104, 460, 40)], 56, 30, 38, STRIPE, normal=F * m, taper=lambda t: 1.15 - 0.85 * t)
    for m in (-1, 1):                                                      # big green feet with a stem in each
        root = at(520 + 100 * m, -770, 200)
        w.part = "leg"
        w.rod([root + Y * 120, root + Y * 78, root + Y * 36], 42, 42, 38, REED, normal=Z)
        for j in range(4):
            f = (-0.8, 0.0, 0.8, math.pi)[j]
            d = W.unit(Z * math.cos(f) + X * math.sin(f))
            w.part = "toe"
            w.rod([hold(root + d * L, 500, 1130) for L in np.arange(28, 190, 36)], 24, 22, 33, REED, normal=Y, taper=lambda t: 1.1 - 0.4 * t)
    for i in range(7):                                                     # a short tail
        w.part = "feather"
        d = W.unit(at(-0.85, -0.35, -0.15 + 0.05 * i))
        w.plate(hold(at(250 - 26 * (i % 2), -660 - 6 * i, 60 + 34 * i), 500, 1120), Y, d, (30, 15, 96), STRIPE if i % 2 else STRAW)


def reeds(w):
    """Everywhere else."""
    rng = np.random.default_rng(3)
    n = 0
    for i in range(116):
        a = i * 2.39996
        r = 520 + 500 * ((i * 37) % 116) / 116
        x, z = r * math.cos(a), r * math.sin(a)
        if z > 470 and abs(x) < 560 or z > 760 or math.hypot(x - 560, z - 200) < 330:
            continue
        y1 = math.sqrt(max(0, 1105 ** 2 - r * r))
        tall = y1 * (0.62 + 0.38 * ((i * 13) % 7) / 6)
        P = [sway(at(x, y, z), 1 + 0.3 * math.sin(i)) for y in np.linspace(-min(860, y1), tall, 40)]
        P = [p for p in P if 470 < np.linalg.norm(p) < 1125]
        if len(P) < 8:
            continue
        w.part = "reed"
        R = W.resample(np.array(P), 92)
        w.rod(R, 25, 15, 88, W.BLUE if i % 9 == 0 else REED, normal=Z, taper=lambda t: 1.15 - 0.4 * t)
        e = R[-1]
        if i % 3 == 0:                                                     # a plume at the top
            w.part = "plume"
            for j in range(6):
                f = 2.4 * j
                d = W.unit(at(0.75 + 0.2 * math.cos(f), 0.35 - 0.16 * j, 0.45 * math.sin(f)))
                w.plate(hold(e + Y * (16 + 17 * j) + d * 40, 480, 1138), W.unit(np.cross(d, Z)), d, (16, 30, 66), STRIPE)
        elif i % 3 == 1:                                                   # leaves, all blown the same way
            w.part = "blade"
            for j in range(3):
                p = R[min(len(R) - 1, 3 + 3 * j)]
                d = W.unit(at(0.85, 0.55, 0.2 * math.sin(i + j)))
                w.rod([hold(p + d * L - Y * 0.0016 * L * L, 480, 1130) for L in np.arange(28, 230, 42)], 26, 10, 40, REED, normal=np.cross(d, Z), taper=lambda t: 1.2 - 0.9 * t)
        n += 1


def nest(w):
    """A heap of last year's reeds, trodden flat, and the water round it."""
    for row in range(5):
        r = 250 + 62 * row
        y = -800 - 32 * row
        k = int(math.tau * r / 96)
        for i in range(k):
            a = (i + 0.5 * (row % 2)) / k * math.tau
            p = at(r * math.cos(a), y, 150 + r * math.sin(a) * 0.86)
            if not 480 < np.linalg.norm(p) < 1128:
                continue
            w.part = "nest"
            w.plate(p, W.unit(at(0.3 * math.cos(a), 1, 0.3 * math.sin(a))), W.unit(at(-math.sin(a) + 0.4 * math.sin(i * 2.0), 0.0, math.cos(a))), (30, 28, 104), W.BLUE if (i + row) % 6 == 0 else STRIPE)
    for i in range(4):
        w.part = "egg"
        a = 0.8 + i * math.pi / 2
        ball(w, at(-20 + 86 * math.cos(a), -748, 160 + 76 * math.sin(a)), (X, Z, Y), (58, 50, 50), 26, (30, 18, 30), W.BLUE)


def build(w):
    bird(w)
    nest(w)
    reeds(w)
    B.first(w, "eye", "bill", "head", "toe", "leg", "stripe", "feather", "egg", "plume", "reed", "blade", "nest")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "bird": {"pos": at(420, 520, 1000).tolist(), "target": at(520, 300, 100).tolist(), "fov": 104},
    "among": {"pos": at(-820, 60, -600).tolist(), "target": at(100, 60, 60).tolist(), "fov": 110},
    "nest": {"pos": at(-420, -420, 960).tolist(), "target": at(80, -640, 120).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Cattail", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "WaterHyacinth", "element": "Time", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Heron", "Space"), ("Eel", "Charge"), ("Tadpole", "Time"), ("Crayfish", "Mass"))]
HIVES = []
