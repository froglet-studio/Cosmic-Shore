"""A frigatebird on its nest with its throat blown up, and the core is what it has blown it up with.

It takes twenty minutes. Then it puts its head back and rattles its bill, and waits.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "frigatebird"
SEED = 1063
NAME = "It Took Me Twenty Minutes"
DESCRIPTION = "For most of the year this is a plain black bird. This week it has a balloon. It has put its wings out and its head right back, and it is rattling its bill at everybody who flies over. The core is inside the balloon. Go in through the net of it and round, then out along a wing and up to the end of that long hooked bill."
PARTS = {"nucleus": "Thismaytakesometime", "membrane": "Doorstomanual", "cytoplasm": ("Quayside", "even"), "sky": "Nextcounty"}
ORIGIN = {
    "maker": "a living frigatebird and the salt bushes that it sits on to be seen",
    "today": "a creature shows all that it has all the time",
    "needs": "a thing kept folded away: a creature that is plain until the right week, and then blows up something enormous and holds it there for as long as anybody is passing",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FEATHER, BALLOON, BILL = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def polar(keys, n=60):
    """A line round the core from (degrees, distance, depth) keys. 0 degrees is +X, 90 is up."""
    k = np.asarray(keys, float)
    t = np.linspace(0, 1, len(k))
    out = []
    for s in np.linspace(0, 1, n):
        a, r, z = (float(np.interp(s, t, k[:, j])) for j in range(3))
        a = math.radians(a)
        out.append(hold(at(r * math.cos(a), r * math.sin(a), z), 480, 1125))
    out = np.array(out)
    for _ in range(3):
        out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
    return B.path(out, 40)


def body(w, line, wide, tall, n, pane, look, thick=16):
    b = B.Body(line, wide, tall)
    skin(w, b, n, pane, thick, look)
    return b



def wing(w, pts, broad, face):
    """Long and narrow, with the hand feathers standing out separately at the end."""
    P = W.resample(np.array([hold(p, 520, 1120) for p in B.bezier(pts, 50)]), 50)
    n = len(P)
    for i in range(n):
        t = i / (n - 1)
        g = W.unit(P[min(n - 1, i + 1)] - P[max(0, i - 1)])
        o = W.unit(face - g * (face @ g))
        s = np.cross(g, o)
        s = s if s @ P[i] > 0 else -s                                      # feathers trail outwards
        h = broad * (0.75 + 0.9 * t - 1.35 * t * t)
        w.part = "arm"
        w.plate(P[i], o, g, (54, 24, 46), FEATHER)
        k = max(1, int(h / 46))
        for q in range(k):
            p = P[i] + s * (50 + (q + 0.5) * h / k) - o * 6 * q - g * 14 * q
            if 490 < np.linalg.norm(p) < 1130:
                w.part = "wing"
                w.plate(p, o, W.unit(s - g * 0.35), (45, 10, h / k * 0.92), W.BLUE if q == k - 1 and i % 2 else BILL if q == 0 and i % 3 == 0 else FEATHER)


def beast(w):
    # the balloon: seams from the chin to the chest, open between
    top, low = at(-150, 0.98 * 100 + 900, 0), None
    ax = W.unit(at(-0.35, 0.93, 0.05))
    e1 = W.unit(X - ax * (X @ ax))
    e2 = np.cross(ax, e1)
    for j in range(12):
        f = j / 12 * math.tau
        pts = []
        for i in range(24):
            t = 0.30 + 2.52 * i / 23
            r = 505 + 24 * math.sin(t)
            pts.append((ax * math.cos(t) + (e1 * math.cos(f) + e2 * math.sin(f)) * math.sin(t)) * r)
        w.part = "balloon"
        R = W.resample(np.array(pts), 52)
        for i in range(1, len(R) - 1):
            w.plate(R[i], W.unit(R[i]), W.unit(R[i + 1] - R[i - 1]), (46 + 34 * math.sin(math.pi * i / len(R)), 16, 47), W.BLUE if i % 6 == 3 else BALLOON)
    # the bird behind it
    b = body(w, polar([(205, 1010, -40), (196, 880, -20), (184, 780, 0), (166, 750, 0), (146, 760, 0), (124, 760, 0), (106, 750, 10), (94, 770, 30)]),
             [(0, 40), (0.2, 90), (0.42, 176), (0.6, 160), (0.78, 90), (1, 74)], [(0, 34), (0.2, 80), (0.42, 170), (0.6, 150), (0.78, 88), (1, 72)], 26, 44,
             lambda s, f, i, q: ("body", W.BLUE if (3 * i + q) % 11 == 0 else FEATHER), thick=9)
    c, z, o, s_ = b.frame(1.0)
    g = W.unit(at(0.72, 0.62, 0.32))                                       # head right back, bill to the sky
    o = W.unit(Y - g * (Y @ g))
    s_ = np.cross(o, g)
    h = hold(c + z * 60, 480, 850)
    w.part = "head"
    ball(w, h, (s_, o, g), (92, 90, 120), 100, (38, 18, 38), lambda q, d: W.BLUE if q % 9 == 0 else FEATHER)
    for m, dn in ((1, 0.0), (-1, 0.17)):
        pts = [h + g * L + o * (m * 20 - dn * (L - 110) - (0.010 * max(0, L - 330) ** 2 * (1 if m > 0 else 0.4))) for L in range(110, 430 if m > 0 else 390, 34)]
        for x in (-1, 1):
            w.part = "bill"
            w.rod([hold(p + s_ * x * 19, 480, 1138) for p in pts], 34, 28, 32, BILL, normal=s_, taper=lambda t: 1.25 - 0.55 * t)
    for m in (-1, 1):
        w.part = "eye"
        e = h + s_ * m * 88 + g * 30 + o * 18
        w.ring(e, s_ * m, 34, 22, 28, 12, BILL, face="axis")
        w.plate(e + s_ * m * 6, s_ * m, g, (32, 26, 32), W.BLUE)
    wing(w, (at(-560, 330, -180), at(-420, 900, -420), at(260, 1000, -380), at(930, 420, -420)), 400, W.unit(Z - Y * 0.2))
    wing(w, (at(-640, -40, 230), at(-900, -420, 480), at(-420, -900, 420), at(300, -930, 380)), 360, W.unit(Z + Y * 0.3))
    # a long forked tail
    c = b.path(0.0)
    for m in (-1, 1):
        for r in range(3):
            d = W.unit(at(-0.35, -0.85, 0.0) + Z * m * (0.28 + 0.10 * r))
            w.part = "tail"
            w.rod([hold(c + d * L, 520, 1128) for L in range(20, 420 - 80 * r, 46)], 44, 16, 43, FEATHER, normal=X, taper=lambda t: 1.2 - 0.7 * t)


def nest(w):
    """Sticks, not many, and mostly stolen."""
    rng = np.random.default_rng(4)
    for i in range(150):
        a = rng.uniform(0, math.tau)
        r = 330 + rng.uniform(-90, 110)
        p = at(-150 + r * math.cos(a) * 1.2, -700 - 40 * rng.uniform(0, 1) + 0.0002 * r * r, r * math.sin(a) * 1.1)
        if not 560 < np.linalg.norm(p) < 1100:
            continue
        g = W.unit(at(-math.sin(a), rng.normal(0, 0.25), math.cos(a)) + rng.normal(0, 0.25, 3))
        w.part = "stick"
        w.plate(p, W.unit(np.cross(g, Y)), g, (24, 24, 130), BILL if i % 4 else W.BLUE)


def build(w):
    beast(w)
    nest(w)
    B.first(w, "eye", "bill", "head", "balloon", "body", "arm", "wing", "tail", "stick")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 500, 960).tolist(), "target": at(140, 820, 80).tolist(), "fov": 100},
    "back": {"pos": at(-900, 420, 640).tolist(), "target": at(-200, 160, 0).tolist(), "fov": 112},
    "under": {"pos": at(640, -560, 760).tolist(), "target": at(-60, -80, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.4},
    {"species": "PricklyPear", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
    {"species": "Palm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Skua", "Charge"), ("Tern", "Time"), ("Flyingfish", "Space"), ("Crab", "Mass"))]
HIVES = []
