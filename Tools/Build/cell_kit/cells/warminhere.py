"""A sweat gland: one long tube tangled in a knot round the core, a corkscrew up from it, and a drop standing on the skin at the top.

The knot fills with salt water, squeezed out of the blood that runs over it. On the way up the tube takes most of the salt back, because salt is dear.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball, bend, hide, limb

KEY = "warminhere"
SEED = 1367
NAME = "Is It Warm in Here"
DESCRIPTION = "Somebody has been asked a question in front of the whole class. This is one of the places it shows. It is a single long tube with its bottom end in a tangle, and the core is in the tangle. The tube fills with warm salt water and sends it up a corkscrew to the skin, and on the way it takes most of the salt back, because salt is dear. There are three million of these and they have all just gone off at once. Fly in at the slot along the tube, go round and round until you find the corkscrew, and come out under the drop."
ORIGIN = {
    "maker": "a body that is too hot, or has been looked at",
    "today": "water in a cell stands or falls, and nothing sends it anywhere",
    "needs": "a tube that fills from the blood beside it and pushes a drop out at the far end when the cell runs hot",
}
WET, BLOOD, SALT = W.TEAMS
UP = W.unit([0.06, 1.0, 0.10])
Z = np.array([0.20, 0.0, 1.0])
Z = W.unit(Z - UP * float(Z @ UP))
X = np.cross(UP, Z)


def at(r, f, y):
    return (X * math.cos(f) + Z * math.sin(f)) * r + UP * y


def knot():
    """The tangle: a line that goes seven times round while it rocks up and down, near the core on one lap and far on the next."""
    P = []
    for t in np.linspace(0, 1, 700):
        f = math.tau * 7 * t
        lat = 1.12 * math.sin(math.tau * 3 * t + 0.4) * (0.75 + 0.25 * math.cos(math.tau * 5 * t))
        r = 610 + 92 * math.sin(math.tau * 5 * t + 1.0) + 26 * math.sin(math.tau * 11 * t)
        P.append((X * math.cos(f) * math.cos(lat) + Z * math.sin(f) * math.cos(lat) + UP * math.sin(lat)) * r * np.array(1.0) - UP * 90)
    return P


def apart(P, wide):
    """Push the laps of a line off one another until a tube of this width fits, keeping clear of the core."""
    P = W.resample(np.array(P), 40)
    n = len(P)
    for _ in range(160):
        D = P[:, None] - P[None]
        L = np.linalg.norm(D, axis=2) + 1e-6
        far = np.abs(np.arange(n)[:, None] - np.arange(n)[None]) > 7
        push = np.clip(wide - L, 0, None) * far
        P = P + (D / L[..., None] * push[..., None]).sum(1) * 0.16
        P[1:-1] = P[1:-1] * 0.6 + 0.2 * (P[:-2] + P[2:])
        r = np.linalg.norm(P, axis=1, keepdims=True)
        P = P / r * np.clip(r, 520, 850)
    return P


def tube(w, P, R, part, dom, slot=None, band=6, sides=9, thick=11):
    """A tube along a line, with a slot left open on the side that faces away from the core."""
    P = W.resample(np.array(P), 42)
    for i in range(len(P) - 1):
        c, g = (P[i] + P[i + 1]) / 2, W.unit(P[i + 1] - P[i])
        o = c - g * float(c @ g)
        x = W.unit(o)
        y = np.cross(g, x)
        for j in range(sides):
            a = math.tau * (j + 0.5) / sides
            if slot and abs((a + math.pi) % math.tau - math.pi) < slot:
                continue
            q = x * math.cos(a) + y * math.sin(a)
            w.part = part
            w.plate(c + q * R, q, g, (math.tau * R / sides * 0.86, thick, 38), W.BLUE if i % band == 0 else dom)


def build(w):
    P = apart(knot(), 205)
    half = int(len(P) * 0.52)                                                # the first half fills; the second takes the salt back
    tube(w, P[:half], 78, "coil", WET, slot=0.75)
    tube(w, P[half:], 70, "duct", SALT, slot=0.75)
    end = P[-1]
    start = math.atan2(float(end @ Z), float(end @ X))
    Q = [end]                                                                # the corkscrew up to the skin
    for t in np.linspace(0, 1, 90):
        f = start + 0.5 + math.tau * 2.6 * t
        Q.append(at(330 - 70 * t, f, 610 + 330 * t) if t > 0.12 else end * (1 - t / 0.12) + at(330, start + 0.5 + math.tau * 2.6 * 0.12, 610 + 330 * 0.12) * (t / 0.12))
    Q = [q if np.linalg.norm(q) > 500 else W.unit(q) * 500 for q in Q]
    tube(w, Q, 52, "duct", SALT, band=4, sides=7)
    pore = at(150, start + 0.5 + math.tau * 2.6, 935)
    for i, x in enumerate(np.arange(-760, 761, 62)):                         # the skin, in ridges, with the pore in it
        for j, z in enumerate(np.arange(-760, 761, 62)):
            r = math.hypot(x, z)
            p = X * (x + 31 * (j % 2)) + Z * z
            away = float(np.linalg.norm(p - (pore - UP * float(pore @ UP))))
            y = 900 + 22 * math.sin(x / 62 * 1.05) - 0.00030 * r * r
            if away < 105 or np.linalg.norm(p + UP * y) > 1140 or (z > 160 and abs(x) < 520):
                continue
            w.part = "skin"
            w.plate(p + UP * y, W.unit(UP - X * 0.32 * math.cos(x / 62 * 1.05)), Z, (55, 13, 56), BLOOD if away < 170 or i % 6 == 0 else W.BLUE)
    ball(w, pore + UP * 78, ((UP, 0.86), (X, 1), (Z, 1)), 104, 62, "drop", WET, lambda q: q[0] > 0.72 and q[1] > 0, 13)
    for k, (x, z) in enumerate(((-420, -260), (380, -330), (-120, -560), (470, 90), (-560, 120))):
        p = X * x + Z * z + UP * (960 - 0.0003 * (x * x + z * z))
        if np.linalg.norm(p) < 1120:
            ball(w, p, ((UP, 0.8), (X, 1), (Z, 1)), 46 + 12 * (k % 2), 26, "drop", WET, lambda q: q[0] > 0.72 and q[1] > 0, 12)
    for m in range(5):                                                       # the blood that comes to be cooled
        f0 = math.tau * m / 5 + 0.93
        V = [W.unit(at(math.cos(b), f0 + 0.55 * math.sin(2.4 * b + m), math.sin(b))) * (935 + 34 * math.sin(5 * b + m)) - UP * 60 for b in np.linspace(-1.35, 0.62, 40)]
        limb(w, V, (44, 30, 26, 24), 6, 36, 10, "vessel", BLOOD, band=5)
        for s in (-1, 1) if m else ():                                       # none across the front, where the pilot looks in
            b = -0.55 + 0.4 * s
            a0 = W.unit(at(math.cos(b), f0 + 0.55 * math.sin(2.4 * b + m), math.sin(b))) * 935 - UP * 60
            b2 = b + 0.35
            a1 = W.unit(at(math.cos(b2), f0 + math.tau / 5 + 0.55 * math.sin(2.4 * b2 + m + 1), math.sin(b2))) * 935 - UP * 60
            mid = W.unit(a0 + a1) * 900 - UP * 60
            limb(w, bend([a0, mid, a1]), (18, 14, 18), 5, 34, 9, "vessel", BLOOD, band=0)
    rng = np.random.default_rng(SEED)
    e = setting.Empty(w, Z, 260)
    for k, p in enumerate(e.places(46, 34, 105, low=430)):                   # salt, on its way back
        w.part = "salt"
        d = W.unit(rng.normal(size=3))
        w.plate(p, d, W.tangent_pair(d)[0], (30, 30, 30), SALT)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 930), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "coil", "duct", "drop", "skin", "vessel", "salt")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 1140 + UP * 60, UP * 120, 112),
    "drop": eye(Z * 620 + UP * 970 - X * 160, UP * 860, 100),
    "slot": eye(Z * 860 + X * 520 + UP * 420, UP * 260, 100),
    "back": eye(-Z * 1040 + X * 380 + UP * 120, UP * 60, 104),
}
PARTS = {"nucleus": "Helterskelter", "membrane": "Lightning", "cytoplasm": ("Bakersdozen", "even"), "sky": "Neitherletgo"}
FLORA = [
    {"species": "Tendril", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Haircap", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Rosette", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.4},
    {"species": "Diatom", "element": "Time", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Phage", "Charge", 4), ("Vorticella", "Time", 5), ("Tripos", "Space", 3), ("Tardigrade", "Mass", 3))]
HIVES = []
