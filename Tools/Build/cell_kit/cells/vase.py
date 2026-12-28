"""A tintinnid: one cell of the open sea that builds itself a glass vase, lives in it on a stalk, and rows the whole thing about by its crown.

The core is the animal's own middle. Every kind makes its own shape of vase, and the sea floor keeps them long after, so there are others about.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "vase"
SEED = 1283
NAME = "Mind the Vase"
DESCRIPTION = "A tintinnid, which is one cell, and it has a vase. It makes the vase itself, out of glue and whatever was going past, and lives at the bottom of it on a bit of elastic, and puts its crown out of the top to eat. When anything touches it, it is back inside before you have finished being sorry. Come in through a window, up between the glass and the owner, and out over the lip between two oars. The other vases are to let."
ORIGIN = {
    "maker": "one animal that built its house out of what drifted by",
    "today": "a hermit crab moves into a shell somebody else grew, and structures are laid with the world",
    "needs": "a creature that lays prisms round itself as it feeds, and leaves the shell behind for another to live in",
}
CROWN, FOOD, VASE = W.TEAMS
UP = W.unit([0.24, 1.0, 0.30])
FRONT = W.unit(np.array([0.35, 0.0, 1.0]) - UP * (np.array([0.35, 0.0, 1.0]) @ UP))
SIDE = np.cross(UP, FRONT)
OUTLINE = np.array([(-1120, 9), (-960, 26), (-800, 60), (-660, 160), (-520, 300), (-340, 412), (-120, 496), (110, 520), (320, 468), (480, 398), (600, 372), (700, 396), (780, 470), (832, 566)], float)


def smooth(z):
    """The outline of the great vase, with the corners taken off."""
    return sum(np.interp(z + s, OUTLINE[:, 0], OUTLINE[:, 1]) for s in (-60, -20, 20, 60)) / 4


def vase(w, c, up, outline, size, dom, k, step=50, big=False):
    """Any vase: courses of plates up an outline of (height, radius), a coil showing on the outside, windows, a pale lip."""
    x, y = W.tangent_pair(up)
    if big:
        x, y = FRONT, SIDE
    z0, z1 = outline[0][0], outline[-1][0]
    f = smooth if big else (lambda z: np.interp(z, [p[0] for p in outline], [p[1] for p in outline]))
    P = [z0]
    while P[-1] < z1:
        z = P[-1]
        P.append(z + step / math.hypot(1, (f(z + 6) - f(z - 6)) / 12))
    n_rows = len(P) - 1
    for i in range(n_rows):
        za, zb = P[i], min(P[i + 1], z1)
        ra, rb = f(za), f(zb)
        r, z = (ra + rb) / 2, (za + zb) / 2
        long = math.hypot(rb - ra, zb - za)
        n = max(5, int(math.tau * r / (step * 1.12)))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n + 0.13 * k
            o = x * math.cos(a) + y * math.sin(a)
            g = W.unit(o * (rb - ra) + up * (zb - za))
            nrm = W.unit(o * (zb - za) - up * (rb - ra))
            pale = i == n_rows - 1 or (big and i % 5 == 3)                  # the coil it was laid down in
            if big:
                lens = 0.0
                for q in range(7):                                           # tall windows round the belly, and small ones in the neck
                    for zz, turn, wa, ha in ((60, 0.0, 92, 175), (-330, 0.5, 70, 100), (560, 0.5, 46, 74)):
                        da = (a - math.tau * (q + turn) / 7 + math.pi) % math.tau - math.pi
                        lens = max(lens, 1.35 - math.hypot(da * r / wa, (z - zz) / ha))
                if lens > 0.35:
                    continue
                pale |= lens > 0.02
            elif (i + 2 * j) % 7 == 0 and 1 < i < n_rows - 2:
                continue
            w.part = "vase" if big else "small vase"
            w.plate(c + up * z + o * r, nrm, g, (math.tau * r / n * 0.91, 7 if big else 6, long * 0.91), W.BLUE if pale else dom)
            if big and z < 470 and (i * 11 + j * 7) % 17 == 0:               # what was going past at the time
                w.part = "grain"
                s = 34 + 20 * ((i * 0.618 + j * 0.382) % 1)
                w.plate(c + up * z + o * r + nrm * (s * 0.5 + 12), W.unit(nrm + 0.6 * g * math.sin(3 * j)), W.unit(g + 0.7 * np.cross(o, up) * math.cos(5 * i + j)), (s, s * 0.7, s * 1.3), FOOD)


def owner(w):
    """The animal between the core and the lip: strands up out of the belly, drawn in at the neck, and a wide rim."""
    at = lambda z, a: UP * z + (FRONT * math.cos(a) + SIDE * math.sin(a))
    for j in range(15):
        a = math.tau * j / 15
        L = []
        for t in np.linspace(0, 1, 16):
            z = 395 + 330 * t
            r = 190 - 60 * math.sin(math.pi * min(1, t * 1.25)) + 135 * t ** 3
            b = a + 0.55 * t
            L.append(UP * z + (FRONT * math.cos(b) + SIDE * math.sin(b)) * r)
        w.part = "body"
        w.rod(L, 40, 11, 40, CROWN if j % 5 else W.BLUE, normal=lambda p: p - UP * (p @ UP))
    w.part = "lip"
    for i in range(3):
        w.ring(UP * (742 + 9 * i), UP, 262 + 30 * i, 25, 15, 34, CROWN if i != 1 else W.BLUE, face="axis")
    for q in range(3):                                                       # the elastic, from the belly to the bottom of the vase
        L = [-UP * z + (FRONT * math.cos(0.024 * z + math.tau * q / 3) + SIDE * math.sin(0.024 * z + math.tau * q / 3)) * (30 + 70 * max(0, (560 - z) / 140)) for z in np.linspace(432, 770, 40)]
        w.part = "elastic"
        w.rod(L, 20, 14, 30, CROWN if q else W.BLUE)


def oar(w, a, k):
    """One plume of the crown: a bent shaft with a comb of long hairs down both sides, caught at one point of the stroke."""
    o = FRONT * math.cos(a) + SIDE * math.sin(a)
    s = np.cross(UP, o)
    beat = math.sin(3 * a)                                                   # the stroke runs round the crown three times over
    P = []
    for t in np.linspace(0, 1, 26):
        out = 338 + 400 * math.sin(t * 1.50) * (1 + 0.10 * beat)
        z = 752 + (150 + 70 * beat) * math.sin(math.pi * min(1, 0.72 * t)) - (120 - 90 * beat) * t ** 3
        P.append(o * out + UP * z + s * (120 * t * t * (0.4 + beat)))
    P = [p * min(1, 1120 / np.linalg.norm(p)) for p in P]
    w.part = "oar"
    w.rod(P, 28, 22, 32, CROWN, normal=UP, taper=lambda t: 1.15 - 0.6 * t)
    R = W.resample(np.array(P), 25)
    for i in range(2, len(R) - 1):
        t = i / (len(R) - 1)
        g = W.unit(R[i + 1] - R[i - 1])
        e = W.unit(np.cross(UP, g))
        long = 118 * math.sin(math.pi * min(1, 0.16 + 0.80 * t)) ** 0.7
        for m in (-1, 1):
            w.part = "hair"
            A, B = R[i] + e * m * 15, R[i] + e * m * long + g * long * 0.55 - UP * long * 0.22
            w.rod([A, (A + B) / 2 + g * long * 0.05, B], 14, 9, long * 0.42, W.BLUE if i % 6 == 0 else CROWN, normal=UP)


def swimmer(w, c, ahead, size, k):
    """Supper: a small round thing with a belt, a pale eye and two whips."""
    ahead = W.unit(ahead)
    x, y = W.tangent_pair(ahead)
    n = 34
    w.part = "food"
    for d in W.fibonacci(n):
        q = x * d[0] + ahead * d[1] * 1.25 + y * d[2]
        w.plate(c + q * size, W.unit(x * d[0] + ahead * d[1] / 1.25 + y * d[2]), W.tangent_pair(W.unit(q))[0], (size * 0.52, size * 0.46, size * 0.52), W.BLUE if abs(d[1]) < 0.12 else FOOD)
    w.part = "whip"
    for m in (-1, 1):
        L = [c + ahead * size * (1.35 + 2.0 * t) * (1 if m > 0 else -1) + (x * math.sin(5.5 * t + k) + y * math.cos(4.4 * t + k)) * size * 0.55 * t for t in np.linspace(0, 1, 18)]
        w.rod(L, 15, 13, 25, FOOD)


SHAPES = (
    ((-190, 6), (-120, 14), (-70, 52), (0, 84), (70, 84), (118, 66), (140, 78), (166, 118)),      # a flask with a flared lip
    ((-150, 40), (-120, 74), (0, 78), (110, 74), (150, 92)),                                       # a tumbler
    ((-230, 5), (-150, 22), (-40, 46), (60, 58), (170, 62), (196, 88)),                            # a long trumpet
    ((-110, 20), (-90, 78), (-20, 112), (50, 96), (84, 58), (112, 62), (130, 96)),                 # a bowl drawn in at the neck
)


def build(w):
    vase(w, np.zeros(3), UP, OUTLINE, 1.0, VASE, 0, 50, big=True)
    owner(w)
    for k in range(16):
        oar(w, math.tau * (k + 0.5) / 16, k)
    e = setting.Empty(w, FRONT, 330)
    for k, p in enumerate(e.places(9, 190, 400, low=700, high=960)):         # to let
        up = W.unit(p + 700 * np.array([math.sin(2.1 * k), math.cos(1.7 * k), math.sin(3.3 * k + 1)]))
        vase(w, p, up, SHAPES[k % 4], 1.0, VASE, k, 33)
    e = setting.Empty(w, FRONT, 300)
    for k, p in enumerate(e.places(30, 84, 180)):
        swimmer(w, p, UP * 1000 - p + 500 * np.array([math.sin(k), math.cos(2 * k), math.sin(3 * k)]), 42 + 16 * ((k * 0.618) % 1), k)
    for k in range(6):                                                       # and some that have come too near
        a = math.tau * (k + 0.2) / 6
        swimmer(w, UP * 905 + (FRONT * math.cos(a) + SIDE * math.sin(a)) * (170 + 60 * (k % 2)), UP * 200 - (FRONT * math.cos(a) + SIDE * math.sin(a)) * 300, 34, k)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 940), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "vase", "oar", "body", "lip", "elastic", "hair", "small vase", "food", "whip", "grain")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(FRONT * 1130 + UP * 120, UP * 130, 112),
    "crown": eye(FRONT * 830 + UP * 760 + SIDE * 160, UP * 740, 104),
    "inside": eye(FRONT * 455 + UP * 150 + SIDE * 40, UP * 760 + SIDE * 120, 112, FRONT),
    "behind": eye(-FRONT * 1080 - UP * 300 + SIDE * 200, UP * 60, 108),
}
PARTS = {"nucleus": "Microscope", "membrane": "Pondwater", "cytoplasm": ("Jelly", "layers"), "sky": "Flukes"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Calla", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Octopus", "Space"), ("Krill", "Time"), ("Vorticella", "Charge"), ("Copepod", "Mass"))]
HIVES = []
