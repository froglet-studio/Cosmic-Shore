"""A hippopotamus with its mouth open as far as it goes, which is a very long way, and the core on its tongue.

People have thought this was a yawn, and have been wrong, once.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "hippo"
SEED = 503
NAME = "That Is Not a Yawn"
DESCRIPTION = "A hippopotamus has opened its mouth all the way, and the core is on its tongue. Fly in between the tusks, round the back of the core where the throat is, out at the corner of the jaw, and low over the water where the others are watching."
PARTS = {"nucleus": "Hippopool", "membrane": "Mudflat", "cytoplasm": ("Rightofway", "even"), "sky": "Nottired"}
ORIGIN = {
    "maker": "a living hippopotamus, making something clear",
    "today": "a creature either attacks or it does not, and there is no way to be told first",
    "needs": "a warning: a creature that shows what it could do, plainly and from a long way off, to anything that comes near its water, and that only means it if you stay",
}
Y = W.unit(np.array([-0.12, 0.99, 0.05]))
Z = W.unit(np.array([-0.22, 0.0, 0.97]) - Y * (np.array([-0.22, 0.0, 0.97]) @ Y))
X = np.cross(Y, Z)
HIDE, GUM, TOOTH = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
HINGE = -330.0
LOW, HIGH = -0.60, 1.12                                                      # how far down and up the two jaws have gone


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def gape(p):
    """The angle of `p` about the hinge of the jaw, as seen from the side."""
    return math.atan2(p @ Y, p @ Z - HINGE)


def shell(w, part, rx, ry, rz, n, pane, thick, inward, dom, grow=0.0):
    for i, d in enumerate(W.fibonacci(n)):
        p = X * (d @ X) * rx + Y * (d @ Y) * ry + Z * (d @ Z) * rz
        a = gape(p)
        if LOW - grow < a < HIGH + grow:
            continue
        o = W.unit(X * (d @ X) / rx + Y * (d @ Y) / ry + Z * (d @ Z) / rz)
        g = W.unit(np.cross(o, X) + X * 1e-3)
        w.part = part
        w.plate(p, -o if inward else o, g, (pane, thick, pane), dom(i, p, a))


def lip(m_y, r, u):
    """A point on a lip: `m_y` 1 the upper, -1 the lower; `u` from -1 to 1, corner to corner round the front."""
    a = HIGH if m_y > 0 else LOW
    t = u * math.pi * 0.5
    rx, rl = r
    # out from the hinge along the plane of the open jaw
    e = Z * math.cos(a) + Y * math.sin(a)
    return Z * HINGE + X * math.sin(t) * rx + e * (math.cos(t) ** 0.62) * rl


def head(w):
    shell(w, "gum", 540, 545, 600, 1500, 44, 15, True, lambda i, p, a: W.BLUE if i % 23 == 0 else GUM)
    shell(w, "hide", 660, 690, 745, 1750, 52, 17, False, lambda i, p, a: W.BLUE if i % 29 == 0 else HIDE, 0.06)
    for m in (-1, 1):                                                       # the lips, as thick as bolsters
        rl = 1010 if m > 0 else 960
        P = [lip(m, (600, rl), u) for u in np.linspace(-1, 1, 90)]
        P = W.resample(np.array([hold(p, 520, 1080) for p in P]), 42)
        e = Z * math.cos(HIGH if m > 0 else LOW) + Y * math.sin(HIGH if m > 0 else LOW)
        up = W.unit(np.cross(e, X)) * (1 if np.cross(e, X) @ Y > 0 else -1)
        for i in range(1, len(P) - 1):
            g = W.unit(P[i + 1] - P[i - 1])
            out = W.unit(np.cross(g, up))
            out = out if out @ (P[i] - Z * HINGE) > 0 else -out
            for f in np.linspace(-1.9, 1.9, 6):
                o = out * math.cos(f) + up * m * -math.sin(f) * -1
                w.part = "lip"
                w.plate(P[i] + o * 52, o, g, (41, 16, 38), HIDE)
        # the teeth stand on the gum just inside the lip
        def tusk(u, inn, length, r, lean, bend):
            root = lip(m, (600 - inn, rl - inn * 1.25), u)
            root = hold(root, 500, 1080)
            d = W.unit(up * -m * 1.0 + e * lean)
            Q = [root + d * t * length + e * bend * (t * t) for t in np.linspace(0.05, 1, max(4, int(length / 30)))]
            for i in range(len(Q) - 1):
                t = i / (len(Q) - 1)
                rr = r * (1 - t) ** 0.5 + 5
                w.part = "tusk" if length > 120 else "tooth"
                w.ring(Q[i], W.unit(Q[i + 1] - Q[i]), rr, 28, 15, 6, W.BLUE if i == 0 else TOOTH)
        big = 330 if m < 0 else 190
        for h in (-1, 1):
            tusk(h * 0.36, 92, big, 50 if m < 0 else 40, 0.10, -70)
            tusk(h * 0.12, 80, 150 if m < 0 else 105, 27, 0.75 if m < 0 else 0.2, 60)
            for j in range(5):                                              # the grinders, along the side
                tusk(h * (0.55 + 0.075 * j), 86, 66, 30, 0, 0)
    w.part = "nostril"
    e, up = Z * math.cos(HIGH) + Y * math.sin(HIGH), W.unit(Y * math.cos(HIGH) - Z * math.sin(HIGH))
    for h in (-1, 1):
        c = Z * HINGE + e * 985 + X * h * 150 + up * 96
        for i, r in enumerate((30, 50)):
            w.ring(hold(c + up * (18 - 14 * i), 500, 1120), up, r, 20, 17, (9, 14)[i], (W.BLUE, HIDE)[i], face="axis")
    for h in (-1, 1):                                                       # eyes and ears, set on top so that they stay dry
        o = W.unit(X * h * 0.72 + Y * 0.62 + Z * 0.20)
        c = at(h * 300, 640, -360)
        w.part = "eye"
        w.plate(c + o * 44, o, Z, (36, 14, 36), GUM)
        for i, r in enumerate((36, 60, 80)):
            w.ring(c + o * (34 - 18 * i), o, r, 22, 17, (10, 15, 19)[i], (W.BLUE, HIDE, HIDE)[i], face="axis")
        w.part = "ear"
        c = at(h * 330, 660, -580)
        d = W.unit(X * h * 0.55 + Y * 0.8)
        s_ = W.unit(np.cross(d, Z))
        for j in range(5):
            b = (j - 2) * 0.33
            g = W.unit(d * math.cos(b) + s_ * math.sin(b))
            w.rod([c + g * t for t in (20, 58, 96, 124 - 9 * abs(j - 2))], 30, 14, 36, W.BLUE if j == 2 else HIDE, normal=Z, taper=lambda u: 1.0 - 0.3 * u)
        w.sow(at(h * 420, 820, -420), Y, W.LEDGE)


def water(w):
    """The river, flat as a plate, with the rings the jaw made going out across it."""
    level = -470.0
    for i in range(30):
        r = 300 + 29 * i
        if math.hypot(r, level) > 1130:
            break
        m = int(2 * math.pi * r / 58)
        for q in range(m):
            f = 2 * math.pi * (q + 0.5 * (i % 2)) / m
            d = X * math.cos(f) + Z * math.sin(f)
            p = d * r + Y * (level + 11 * math.sin(i * 1.3))
            v = np.array([p @ X / 690, p @ Y / 720, p @ Z / 775])
            if v @ v < 1.06 or (p @ Z > 0 and abs(p @ X) < 660 and gape(p) > LOW - 0.15 and np.linalg.norm(p - Z * HINGE) < 1060):
                continue
            w.part = "water"
            w.plate(p, W.unit(Y - d * 0.22 * math.cos(i * 1.3)), d, (53, 12, 26), W.BLUE if i % 5 == 2 else TOOTH)
        if i % 8 == 5:
            for q in range(4):
                f = 2 * math.pi * (q + 0.4) / 4
                d = X * math.cos(f) + Z * math.sin(f)
                w.sow(hold(d * max(r, 760) + Y * (level + 60), 500, 1100), Y, W.CLIMB)
    for n, (f, r, k) in enumerate(((0.30, 930, 0.62), (2.75, 960, 0.70), (-0.42, 985, 0.52), (3.62, 965, 0.55), (2.2, 985, 0.45))):
        c = (X * math.cos(f) + Z * math.sin(f)) * r + Y * level                # the others: eyes, ears and noses
        z = W.unit(-(X * math.cos(f) + Z * math.sin(f)))
        x = np.cross(Y, z)
        w.part = "watcher"
        for j, (a, wd, h) in enumerate(((-90, 118, 66), (-40, 124, 74), (10, 104, 58), (60, 92, 40), (110, 104, 44))):
            for q in range(6):
                b = math.pi * (q + 0.5) / 6
                p = c + z * a * k + (x * math.cos(b) * wd + Y * math.sin(b) * h * 1.5) * k
                w.plate(p, W.unit(x * math.cos(b) + Y * math.sin(b)), z, (44 * k + 4, 15, 47 * k), HIDE)
        for h in (-1, 1):
            w.plate(c + (x * h * 62 + Y * 138 - z * 40) * k, W.unit(z + Y * 0.4), Y, (30 * k, 16, 30 * k), GUM)
            w.rod([c + (x * h * (70 + 0.4 * t) + Y * (126 + t) - z * 105) * k for t in (4, 40, 76)], 32 * k, 13, 34 * k, HIDE, normal=z)
            w.plate(c + (x * h * 38 + Y * 84 + z * 118) * k, W.unit(z * 0.5 + Y), z, (26 * k, 16, 26 * k), W.BLUE)


def build(w):
    head(w)
    water(w)
    B.first(w, "tusk", "tooth", "eye", "nostril", "ear", "lip", "watcher", "gum", "hide")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 140, 1150).tolist(), "target": at(0, 90, 0).tolist(), "fov": 106},
    "tusks": {"pos": at(330, 60, 930).tolist(), "target": at(-120, -160, 200).tolist(), "fov": 100},
    "side": {"pos": at(1040, 240, 360).tolist(), "target": at(0, 60, 0).tolist(), "fov": 104},
    "water": {"pos": at(-880, -330, 620).tolist(), "target": at(100, 60, -60).tolist(), "fov": 104},
}
FLORA = [
    {"species": "GiantPad", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "WaterHyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hippo", "Charge"), ("Egret", "Space"), ("Crocodile", "Mass"), ("Dragonfly", "Time"))]
HIVES = []
