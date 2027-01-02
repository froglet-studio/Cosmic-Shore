"""A woodpecker's head with one side left off, and the core where its brains are.

Its tongue is too long for its mouth, so it goes round the back of the skull and in again at the nose.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "woodpecker"
SEED = 1067
NAME = "So That Is Where It Keeps It"
DESCRIPTION = "A woodpecker has a tongue that is far too long for it, and it has to be put somewhere. It goes out at the back of the mouth, down round the skull, up over the top and in again at one nostril, like a scarf. The core is what it is wrapped round. Go in at the side, follow the tongue the whole way, and come out along the bill."
PARTS = {"nucleus": "Meander", "membrane": "Headoffice", "cytoplasm": ("Haunting", "streams"), "sky": "Woodland"}
ORIGIN = {
    "maker": "a living woodpecker and the trunk that it has been at since six this morning",
    "today": "what a creature has inside it is nobody's business",
    "needs": "a creature that uses its own head as a hammer: something soft wound round its crystal takes up the blow, and it can hit as hard as it likes",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FACE, BILL, RED = W.TEAMS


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


DOOR = W.unit(Z + X * 0.04 - Y * 0.05)
C0 = at(-50, 20, -30)


def head(w):
    rx, ry, rz = 640, 590, 600
    for q, d in enumerate(W.fibonacci(620)):
        p = C0 + X * d[0] * rx + Y * d[1] * ry + Z * d[2] * rz
        out = W.unit(X * d[0] / rx + Y * d[1] / ry + Z * d[2] / rz)
        c = W.unit(p) @ DOOR
        if c > 0.76 or d[0] > 0.90:
            continue
        g = W.unit(-X - Y * 0.25 - out * ((-X - Y * 0.25) @ out))
        rim = c > 0.68
        cap = d[1] > 0.56
        mask = -0.30 < d[1] < 0.02 and d[0] > -0.6
        w.part = "door" if rim else "cap" if cap else "face"
        w.plate(p, W.unit(out - g * 0.12), g, (74, 26 if rim else 7, 78), RED if cap or rim else W.BLUE if mask and q % 2 or q % 13 == 0 else FACE)
    for i in range(17):                                                    # the crest, blown back
        a = -0.75 + 1.5 * (i % 6) / 5
        r = 1 + i // 6
        b = C0 + X * (150 - 190 * (r - 1)) + Y * 585 + Z * 300 * math.sin(a)
        d0 = W.unit(-X * (0.75 + 0.22 * r) + Y * 0.85 + Z * 0.35 * math.sin(a))
        P = [b, b + d0 * 160, b + d0 * 300 - X * 60, b + d0 * 390 - X * 200 - Y * 30]
        w.part = "crest"
        w.rod(W.resample(np.array([hold(p, 580, 1125) for p in B.bezier(P, 26)]), 46), 54, 20, 42, RED if i % 5 else W.BLUE, normal=W.unit(np.cross(d0, Z) + Z * 0.4), taper=lambda t: 1.15 - 0.75 * t)
    # a chisel
    for m in (1, -1):
        for i in range(12):
            x = 560 + 47 * i
            h = 176 * (1 - i / 12.5) + 12
            for q in range(5):
                f = -1.15 + 2.3 * q / 4
                p = at(x, -40 + m * (12 + h * math.cos(f)), h * 1.05 * math.sin(f) + 30)
                if np.linalg.norm(p) > 1135:
                    continue
                w.part = "bill"
                w.plate(p, W.unit(at(0.12, m * math.cos(f), math.sin(f))), X, (h * 0.56 + 6, 24, 42), W.BLUE if q == 2 and i % 3 == 0 else BILL)
    for m in (-1, 1):
        w.part = "eye"
        n_ = W.unit(at(0.62, 0.36, 0.70 * m))
        e = C0 + at(0.62 * 630, 0.36 * 600, 0.70 * m * 600) + n_ * 14
        for r, dom, th in ((74, BILL, 26), (44, RED, 30), (17, W.BLUE, 34)):
            w.ring(e, n_, r, 34 if r > 20 else 20, 30 if r > 20 else 24, th, dom, face="axis")
        w.part = "nostril"
        for j in range(4):
            w.plate(at(585 + 30 * j, 100 - 11 * j, m * (96 - 10 * j) + 30), W.unit(at(0, 0.6, m)), X, (24, 24, 26), RED)
    # the tongue: from the mouth, under, up the back, over the top and in at the nose
    line = polar([(-7, 640, 40), (-22, 540, 40), (-48, 505, 30), (-90, 500, 20), (-140, 500, 10), (-190, 500, 10), (-240, 500, 20), (-285, 500, 30), (-322, 515, 40), (-344, 590, 40)])
    body(w, line, [(0, 40), (0.1, 48), (0.9, 40), (1, 26)], [(0, 18), (1, 16)], 76, 40, lambda s, f, i, q: ("tongue", W.BLUE if i % 7 == 6 else BILL), thick=16)
    # neck
    tube(w, (at(-330, -430, -60), at(-560, -640, -60), at(-700, -850, -40)), [(0, 330), (0.5, 270), (1, 250)], [(0, 300), (0.5, 240), (1, 220)], 9, 66, lambda s, f, i, q: ("neck", W.BLUE if (i + 2 * q) % 9 == 0 else FACE), back=Y, lo=640, hi=1040, thick=8)


def tree(w):
    """The bark that it is facing, a hole, and what came out of it."""
    rng = np.random.default_rng(8)
    for q, d in enumerate(W.fibonacci(620)):
        if d @ X < 0.80:
            continue
        a = math.hypot(d @ Y + 0.04, d @ Z - 0.03)
        if a < 0.15:
            continue
        w.part = "bark"
        w.plate(d * (1132 - 16 * (q % 3)), d, W.unit(Y - d * (d @ Y)), (58, 18, 96), RED if a < 0.24 else W.BLUE)
    for i in range(46):
        v = rng.normal(0, 1, 3)
        p = at(900, -200, 120) + X * v[0] * 90 + Y * (v[1] * 210 - 120) + Z * v[2] * 240
        if 640 < np.linalg.norm(p) < 1080 and abs(p @ Y + 40) > 150:
            w.part = "chip"
            w.plate(p, W.unit(rng.normal(0, 1, 3)), W.unit(rng.normal(0, 1, 3)), (26, 12, 60), RED if i % 3 == 0 else BILL)


def build(w):
    head(w)
    tree(w)
    B.first(w, "eye", "tongue", "nostril", "bill", "door", "crest", "cap", "face", "neck", "bark", "chip")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(620, 200, 1000).tolist(), "target": at(420, 60, 0).tolist(), "fov": 108},
    "inside": {"pos": at(-60, 60, 610).tolist(), "target": at(-40, 0, -200).tolist(), "fov": 122},
    "crest": {"pos": at(-560, 760, 800).tolist(), "target": at(-120, 360, 0).tolist(), "fov": 110},
}
FLORA = [
    {"species": "BeardLichen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "OakSprig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GreatCap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Ant", "Time"), ("Hornet", "Charge"), ("Squirrel", "Space"))]
HIVES = []
