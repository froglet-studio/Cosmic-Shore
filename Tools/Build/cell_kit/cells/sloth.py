"""A sloth slung under a bough by its claws, with the core asleep on its belly.

The body is the hammock: it hangs in one long curve below the core, its four arms go up past the core on either side,
and twelve hooked claws hold the bough over the top. Its fur is parted on the belly and hangs to the back.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "sloth"
SEED = 353
NAME = "The Hammock"
DESCRIPTION = "A sloth hangs from a bough with the core asleep on its belly. Fly between its long arms, up to the twelve claws that hold it all, and down through the fur that hangs from its back."
PARTS = {"nucleus": "Anyminutenow", "membrane": "Monkeyvines", "cytoplasm": ("Roost", "layers"), "sky": "Horizon"}
ORIGIN = {
    "maker": "a living sloth, which has not let go of this bough for a year",
    "today": "a core hangs in empty space and nothing holds it up",
    "needs": "a hanger: a creature that grips one bough and carries a core in its lap while others feed in its fur",
}
Y = W.unit(np.array([0.06, 0.99, 0.05]))
Z = W.unit(np.array([0.42, 0.0, 0.90]) - Y * (np.array([0.42, 0.0, 0.90]) @ Y))        # toward the open side, where the face looks
X = np.cross(Y, Z)
HAIR, BARE, LEAF = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def over(a, r=905.0, z=0.0):
    """A place on the bough: `a` is the angle from straight up, toward the head."""
    return at(r * math.sin(a), r * math.cos(a), z + 40 * math.sin(2.3 * a))


BOUGH = B.Body(B.path([over(a) for a in np.linspace(-1.12, 1.12, 40)]), [(0, 96), (0.5, 84), (1, 58)])
TRUNK = B.Body(B.path(B.bezier([at(-560, -470, -30), at(-430, -790, -30), at(0, -900, -30), at(430, -790, -30), at(650, -470, 90)], 60)),
               [(0, 170), (0.25, 275), (0.6, 265), (0.85, 210), (1, 150)], [(0, 130), (0.25, 172), (0.6, 168), (0.85, 150), (1, 120)])


def hair(w, body, rows, pane, long, seed, part="hair", skip=None):
    w.part = part
    B.tufts(w, body, rows, pane, lambda s, f, i, k: W.BLUE if (3 * i + k) % 10 == 0 else HAIR, along=1, out=0.20, long=long, thick=8, seed=seed, skip=skip)


def claws(w, a, side, wrist):
    """Three long hooks, up one side of the bough and over it."""
    w.part = "claw"
    for k in range(3):
        b = a + (k - 1) * 0.075
        c = over(b)
        o = W.unit(c)
        P = [wrist + X * (k - 1) * 34 + o * 6, wrist + X * (k - 1) * 50 + o * 80 + Z * side * 14]
        for t in np.linspace(-0.15, 3.35, 10):
            P.append(c + (Z * side * math.cos(t) + o * math.sin(t)) * (128 - 5 * max(0.0, t)))
        w.rod(P, 54, 40, 50, BARE, normal=W.unit, taper=lambda t: 1.15 - 0.70 * t)


def face(w):
    """Turned to the open side: a pale round mask, a dark band running back from each eye, and a mouth that always smiles."""
    look = W.unit(at(-0.34, 0.22, 0.90))
    up = W.unit(Y - look * (Y @ look))
    s = np.cross(up, look)
    c = at(800, -370, 310)
    skull = B.Body(B.path([c - look * 170, c, c + look * 120], 20), [(0, 120), (0.45, 215), (1, 180)], [(0, 120), (0.45, 205), (1, 172)], back=up)
    front = c + look * 138

    def disc(x, y, z=0.0):
        return front + s * x + up * y + look * z
    for m in (-1, 1):
        w.part = "eye"
        p = disc(m * 74, 14, 26)
        o = W.unit(look + s * m * 0.25)
        w.plate(p + o * 14, o, up, (22, 12, 22), W.BLUE)
        w.ring(p + o * 5, o, 25, 17, 14, 9, LEAF, face="axis")
        w.part = "band"                                                    # the dark stripe, from the eye down and back
        for j in range(4):
            q = 52 + 30 * j
            for e in (-1, 0, 1):
                w.plate(disc(m * (74 + q * 0.80), 10 - 0.42 * q + e * 27, 12 - 0.26 * q), W.unit(look + s * m * (0.35 + 0.16 * j)), up, (27, 16, 23), HAIR)
    w.part = "snout"
    hub = disc(0, -44, 26)
    for i, (r, z) in enumerate(((84, 0), (70, 28), (48, 48), (24, 58))):
        n = max(6, int(2 * math.pi * r / 26))
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (i % 2)) / n
            d = s * math.cos(a) * 1.12 + up * math.sin(a) * 0.86
            w.plate(hub + d * r + look * z, W.unit(look * (0.35 + 0.25 * i) + d * (0.9 - 0.25 * i)), W.unit(-s * math.sin(a) + up * math.cos(a)), (25, 18, 2 * math.pi * r / n * 0.9), BARE)
    w.part = "nose"
    for m in (-1, 0, 1):
        w.plate(disc(m * 26, -18 - 5 * abs(m), 102 - 8 * abs(m)), W.unit(look + up * 0.35 + s * m * 0.3), up, (24, 22, 32), HAIR)
    w.part = "smile"
    for k in range(13):
        q = (k - 6) / 6
        w.plate(disc(q * 116, -112 + 62 * q * q, 66 - 62 * q * q), W.unit(look + s * q * 0.7 - up * 0.2), W.unit(s + up * q * 1.0), (13, 18, 19), HAIR)
    w.part = "brow"                                                        # the bare face above and beside the eyes
    for i in range(9):
        y = 142 - 27 * i
        half = math.sqrt(max(0.0, 146 ** 2 - y * y))
        n = max(3, int(2 * half / 34))
        for k in range(n):
            x = ((k + 0.5) / n * 2 - 1) * half
            near = min(math.hypot(x - m * 74, y - 14) for m in (-1, 1)) < 46
            stripe = abs(x) > 74 and abs(y - 10 + 0.52 * (abs(x) - 74)) < 52
            if near or stripe or math.hypot(x / 1.12, (y + 44) / 0.86) < 94:
                continue
            w.plate(disc(x, y, 10 - (x * x + y * y) / 1500), W.unit(look + (s * x + up * y) / 420), up, (2 * half / n * 0.88, 16, 24), BARE)
    w.part = "mask"
    for i in range(4):
        r = 152 + 25 * i
        n = 30 + 4 * i
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (i % 2)) / n
            d = s * math.cos(a) + up * math.sin(a)
            r0 = disc(0, 0, -8 - 21 * i) + d * r
            w.plate(r0, W.unit(look * (1.0 - 0.18 * i) + d * (0.35 + 0.2 * i)), d, (28, 14, 26), W.BLUE if i == 3 and k % 3 == 0 else BARE)
    hair(w, skull, 9, 32, 1.6, 3, part="crown", skip=lambda q, f, i, k: q > 0.88)


def beast(w):
    face(w)
    hair(w, TRUNK, 21, 42, 1.6, 1, part="back")
    for fore, a in ((1, 0.36), (-1, -0.46)):
        for m in (-1, 1):
            b = a + (0.10 if m > 0 else -0.10)
            end = over(b) + Z * m * 185 - W.unit(over(b)) * 205
            P = [at(fore * 440, -560, m * 110), at(fore * 500, -330, m * 400), at(fore * 450, 110, m * 520), at(fore * 400, 520, m * 430), end]
            limb = B.Body(B.path(np.array([hold(p, 590) for p in B.bezier(P, 70)])), [(0, 122), (0.3, 90), (0.7, 74), (1, 62)])
            claws(w, b, m, end)
            hair(w, limb, 25, 32, 1.7, 10 + m + 3 * fore, part="arm")
            w.part = "drape"                                               # what hangs clear of the arm
            for k in range(13):
                q0 = 0.22 + 0.62 * k / 12
                r0 = limb.path(q0) - Y * 74 + W.unit(limb.path(q0)) * 22
                far = 120 + 120 * math.sin(math.pi * k / 12) + 36 * math.sin(k * 2.4 + m)
                w.rod([hold(r0 - Y * q, 474) for q in np.linspace(8, far, 5)], 27, 9, 42, W.BLUE if k % 5 == 0 else HAIR, normal=W.unit, taper=lambda t: 1.1 - 0.7 * t)
    w.part = "fall"                                                        # the long fur of the back, hanging straight down
    for i in range(23):
        for j in range(5):
            t = 0.06 + 0.88 * i / 22
            p = TRUNK.at(t, (j - 2) * 0.42, 4)
            far = 105 + 45 * math.sin(i * 1.9 + j * 2.3)
            w.rod([hold(p - Y * q + at(0, 0, (j - 2) * 0.10 * q), 474, 1140) for q in np.linspace(12, far, 4)], 28, 9, 38, W.BLUE if (i + j) % 6 == 0 else HAIR, normal=W.unit, taper=lambda t: 1.1 - 0.6 * t)


def palm(w, c, o, go, size, team):
    """One leaf of the bough: nine fingers round a middle, each folded down its rib."""
    go = W.unit(go - o * (go @ o))
    s = np.cross(o, go)
    n = 9
    for k in range(n):
        a = (k - (n - 1) / 2) * 0.62
        d = go * math.cos(a) + s * math.sin(a)
        far = size * (1.0 - 0.055 * abs(k - 4))
        P = [c + d * q - o * (0.00075 * q * q) for q in np.linspace(20, far, 8)]
        w.rod(P, size * 0.21, 10, far / 8.6, team, normal=o, taper=lambda t: 0.42 + 1.05 * math.sin(math.pi * min(1.0, 0.16 + 0.80 * t)))


def tree(w):
    w.part = "bough"
    n = 34
    for i in range(n):
        t = (i + 0.5) / n
        r = BOUGH.path(t)
        g = W.unit(BOUGH.path(min(1, t + 0.01)) - BOUGH.path(max(0, t - 0.01)))
        rad = 82 - 18 * abs(t - 0.4)
        w.ring(r, g, rad, 58, 20, 11, W.BLUE if i % 7 == 3 else LEAF)
        if i % 5 == 1:
            w.sow(r + W.unit(r) * (rad + 14), W.unit(r), W.LEDGE)
    rm = D.Room(w)
    for i, d in enumerate(W.fibonacci(230)):
        h = d @ Y
        size = 185 + 34 * math.sin(i * 1.7)
        c = d * (1040 + 30 * math.sin(i * 2.9))
        if h < -0.15 and (i * 5) % 7 > 1 or (d @ Z > 0.72 and abs(h) < 0.55) or not rm.free(c, size * 0.62, 14):
            continue
        w.part = "leaf"
        palm(w, c, -d, -Y + X * 0.7 * math.sin(i * 2.1), size, LEAF)
        w.part = "catkin"
        s = np.cross(d, Y)
        for k in range(0 if h > 0.72 else 3):                              # and the catkins that hang where the leaf joins
            g = W.unit(-Y * 1.3 - d * 0.55 + s * (k - 1) * 0.95)
            w.rod([c - d * 26 + g * q - d * 0.0012 * q * q for q in np.linspace(34, 34 + size * 0.86, 6)], 36, 34, size * 0.155, BARE, normal=d, taper=lambda t: 0.8 + 0.5 * math.sin(math.pi * t))
        rm.see()


def build(w):
    beast(w)
    tree(w)
    B.first(w, "eye", "nose", "smile", "band", "claw", "snout", "brow", "mask")
    B.plots(w, W.BED, 8, air=(430, 460))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(230, 20, 1110).tolist(), "target": at(120, -20, 0).tolist(), "fov": 104},
    "face": {"pos": at(560, -140, 940).tolist(), "target": at(790, -350, 330).tolist(), "fov": 70},
    "claws": {"pos": at(60, 480, 900).tolist(), "target": at(30, 780, 0).tolist(), "fov": 86},
    "under": {"pos": at(-300, -640, 860).tolist(), "target": at(160, -300, 0).tolist(), "fov": 96},
}
FLORA = [
    {"species": "Bromeliad", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Monstera", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Heliconia", "element": "Time", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Sloth", "Charge"), ("Moth", "Space"), ("TreeFrog", "Mass"), ("Toucan", "Time"))]
HIVES = []
