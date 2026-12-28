"""A tailorbird's nest, two living leaves sewn together with the core in it, and the bird with the thread.

She makes the holes with her bill and pulls the thread through. The leaves stay green, so nobody notices.
"""
import math

import numpy as np

import birds
import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tailorbird"
SEED = 911
NAME = "With Her Own Bill"
DESCRIPTION = "A tailorbird sews. She takes two leaves that are still growing, makes a row of holes down each edge with her bill, and pulls them together with spider silk. The core is where the eggs go. Fly down in between the leaves and round it, out through a gap in the stitches, and up along the thread to the bird, who has not finished."
PARTS = {"nucleus": "Bigmantis", "membrane": "Workbasket", "cytoplasm": ("Hatchery", "even"), "sky": "Yarnballs"}
ORIGIN = {
    "maker": "a living tailorbird, two leaves and some spider silk",
    "today": "a plant and a creature share a cell and take no notice of each other",
    "needs": "sewing: a creature that joins two living plants with a thread, makes a room between them, and leaves both growing",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, BIRD, SILK = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


def blade(m, u, v):
    """Leaf m: u from the stalk at the top to the point, v from edge to edge. Each is half a pocket."""
    wide = math.sin(math.pi * (0.10 + 0.86 * u)) ** 0.7
    f = (0.0 if m > 0 else math.pi) + v * (1.14 if u > 0.25 else 1.14 * (0.35 + 2.6 * u)) * (0.55 + 0.45 * wide)
    y = 640 - 1420 * u
    r = 300 + 330 * math.sin(math.pi * min(1.0, 0.10 + 0.80 * u)) ** 0.8 + 90 * (1 - u) ** 3
    return at(r * math.cos(f + 0.16), y, r * math.sin(f + 0.16) * 0.98)


def leaves(w):
    nu, nv = 24, 15
    for m in (-1, 1):
        for i in range(nu):
            for j in range(nv):
                u, v = (i + 0.5) / nu, (j + 0.5) / nv * 2 - 1
                c = blade(m, u, v)
                if not 496 < np.linalg.norm(c) < 1110:
                    c = hold(c, 510, 1100)
                a = blade(m, u + 0.01, v) - blade(m, u - 0.01, v)
                b = blade(m, u, v + 0.01) - blade(m, u, v - 0.01)
                vein = (i + int(abs(j - 7) * 0.6)) % 4 == 0
                if not vein and j != 7 and (i * 5 + j * 3) % 11 == 0:
                    continue                                               # a caterpillar has been here
                w.part = "midrib" if j == 7 else "leaf"
                w.plate(c, W.unit(np.cross(b, a)), W.unit(a), (np.linalg.norm(b) / 0.02 * 2 / nv * 0.80, 16 if j == 7 else 6.5, np.linalg.norm(a) / 0.02 / nu * 0.84), W.BLUE if vein or j == 7 else LEAF)
        top = blade(m, 0.0, 0.0)                                           # the stalk, up to the bough
        w.part = "stalk"
        w.rod(W.resample(np.array([hold(q, 520, 1120) for q in B.bezier([top, top + at(0, 170, 0), at(top[0] * 0.9, 940, top[2] * 0.6)], 16)]), 40), 44, 40, 39, LEAF, normal=X)


def stitches(w):
    """Across both seams, over and under."""
    for side in (-1, 1):
        for i in range(11):                                                # to and fro
            u, t = 0.28 + 0.058 * i, 0.06 * (-1) ** i
            p, q = blade(1, u - t / 2, side * 0.90), blade(-1, u + t / 2, -side * 0.90)
            o = W.unit((p + q) / 2 * np.array([1, 0, 1]))
            P = [hold(p + o * 26 - (q - p) * 0.10, 500, 1100), hold((p + q) / 2 + o * 60 + Y * 0, 500, 1100), hold(q + o * 26 + (q - p) * 0.10, 500, 1100)]
            w.part = "stitch"
            w.rod(W.resample(np.array(B.bezier(P, 16)), 36), 34, 32, 35, SILK, normal=o)


def bough(w):
    tube(w, (at(-900, 640, -240), at(-420, 960, -120), at(60, 1010, 0), at(520, 960, 60), at(900, 620, 160)), [(0, 48), (0.5, 60), (1, 40)], [(0, 48), (0.5, 60), (1, 40)], 34, 40,
         lambda s, f, i, q: ("bough", W.BLUE if (i + 2 * q) % 6 == 0 else LEAF), hi=1125, thick=7)
    # the twig she stands on
    tube(w, (at(960, -330, 300), at(800, -215, 400), at(640, -196, 455), at(420, -235, 560)), [(0, 34), (1, 20)], [(0, 34), (1, 20)], 15, 36,
         lambda s, f, i, q: ("twig", W.BLUE if i % 5 == 4 else BIRD), hi=1120, thick=24)


def bird(w):
    """On the lip of the pocket, with the thread in her bill."""
    o = at(640, -170, 450)
    b = birds.Bird(w, o, W.unit(at(0.12, 0.98, 0.10)), at(-0.76, -0.10, 0.36), 0.86, BIRD, SILK, 911)
    look = W.unit(at(-0.86, 0.06, 0.52))
    b.draw(look, False)
    c = b.p(0, 690, 225) + look * 214 * 0.86
    P = B.bezier([c, c + look * 60 + Y * 90, at(200, 700, 800), at(-200, 640, 840), at(-330, 330, 860), hold(blade(-1, 0.30, -0.86), 600)], 60)
    w.part = "thread"
    R = W.resample(np.array([hold(q, 540, 1110) for q in P]), 38)
    w.rod(R, 28, 26, 37, SILK, normal=lambda q: q)


def build(w):
    bird(w)
    stitches(w)
    leaves(w)
    bough(w)
    B.first(w, "bird eye", "bill", "bird head", "bird neck", "bird body", "wing", "bird leg", "bird tail", "thread", "stitch", "twig", "midrib", "stalk", "leaf", "bough")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-60, 80, 1160).tolist(), "target": at(40, 30, 0).tolist(), "fov": 116},
    "bird": {"pos": at(420, 560, 1010).tolist(), "target": at(480, 330, 300).tolist(), "fov": 96},
    "seam": {"pos": at(-980, 60, 560).tolist(), "target": at(0, -40, 0).tolist(), "fov": 106},
    "inside": {"pos": at(300, 1010, 420).tolist(), "target": at(0, 0, 0).tolist(), "fov": 106},
}
FLORA = [
    {"species": "Heliconia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Orchid", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("WeaverBird", "Space"), ("LeafInsect", "Mass"), ("Mayfly", "Time"), ("Ladybird", "Charge"))]
HIVES = []
