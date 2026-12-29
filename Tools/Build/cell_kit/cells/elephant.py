"""An old elephant with the core before her brow, like something she is trying to remember.

Her face is a shell bent round the back of the core: the double dome of the forehead over it, an eye on either side, and the ears
carried on round until they are the walls. Below it the trunk comes out in rings, goes down and forward and curls up at one side.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "elephant"
SEED = 227
NAME = "What She Remembers"
DESCRIPTION = "An old elephant holds the core before her brow like a thought. Dive between her tusks, ride the rings of the trunk down and round, look her in the eye, and slip out through a tear in her ear."
PARTS = {"nucleus": "Itusedtobecolder", "membrane": "Roundandup", "cytoplasm": ("Trunkcall", "even"), "sky": "Tuskers"}
ORIGIN = {
    "maker": "a living elephant so old that grass has grown up round where she stands",
    "today": "creatures wander, and no place means more to them than another",
    "needs": "memory: a creature that walks back to where it once fed well, and leads the others there",
}
Y = W.unit(np.array([-0.08, 0.99, 0.12]))
Z = W.unit(np.array([0.10, 0.0, 0.99]) - Y * (np.array([0.10, 0.0, 0.99]) @ Y))      # the way she faces
X = np.cross(Y, Z)
HIDE, EAR, GRASS = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def at(x, y, z):
    return X * x + Y * y + Z * z


def clear_core(p, r):
    d = np.linalg.norm(p)
    return p * max(1.0, r / d)


def turn(a, h):
    """A direction: `a` round from straight behind the core, `h` up from its middle."""
    return (-Z * math.cos(a) + X * math.sin(a)) * math.cos(h) + Y * math.sin(h)


def skull(a, h, lift=0.0):
    r = 800 + 80 * math.exp(-((abs(a) - 0.52) / 0.42) ** 2 - ((h - 0.92) / 0.42) ** 2)      # the two domes
    r -= 70 * math.exp(-((abs(a) - 1.12) / 0.22) ** 2 - ((h - 0.50) / 0.25) ** 2)           # the hollow of the temple
    r += 46 * math.exp(-((abs(a) - 1.0) / 0.35) ** 2 - ((h - 0.22) / 0.10) ** 2)            # the brow
    return turn(a, h) * (r + lift)


def face_half(h):
    """How far round the face goes at each height."""
    return float(np.interp(h, (-0.86, -0.55, -0.2, 0.3, 0.8, 1.45), (0.46, 0.86, 1.26, 1.34, 1.42, 1.9)))


_wide = [(0, 214), (0.12, 176), (0.4, 116), (0.75, 78), (0.95, 58), (1, 68)]
TRUNK = B.path([at(0, -500, -520), at(0, -900, -100), at(20, -900, 420), at(500, -900, 640), at(1040, -480, 560), at(1000, 160, 380), at(560, 420, 560)], 160)
_T = [clear_core(TRUNK(s), 440 + float(np.interp(s, [q[0] for q in _wide], [q[1] for q in _wide]))) for s in np.linspace(0, 1, 160)]
NOSE = B.Body(B.path(_T), _wide, [(q, r * 0.92) for q, r in _wide])


def ear_at(m, u, v, lift=0.0):
    """u 0..1 from her head to the edge, v 0..1 from the top hem to the lobe: carried forward round the core."""
    a = 1.30 + 1.02 * u
    top = 700 - 330 * u ** 2.4
    low = 60 - 840 * math.sin(math.pi * min(1, 0.06 + 0.78 * u)) ** 1.1 * (1 - 0.30 * u)
    y = top + (low - top) * v
    r = 900 + 130 * u + 46 * math.sin(3.2 * v + 2 * u) * u + 26 * math.sin(11 * v) * u
    h = math.sqrt(max(200.0 ** 2, r * r - y * y))
    p = Y * y + (-Z * math.cos(a) + X * m * math.sin(a)) * h
    return p + W.unit(p) * lift


def ears(w):
    U, V = 15, 19
    for m in (-1, 1):
        for i in range(U):
            for j in range(V):
                u, v = (i + 0.5) / U, (j + 0.5) / V
                if m > 0 and u > 0.72 and 0.42 < v < 0.56:   # the tear
                    continue
                if m < 0 and u > 0.86 and 0.62 < v < 0.72:
                    continue
                w.part = "ear"
                p = ear_at(m, u, v)
                x = ear_at(m, u + 0.5 / U, v) - ear_at(m, u - 0.5 / U, v)
                y = ear_at(m, u, v + 0.5 / V) - ear_at(m, u, v - 0.5 / V)
                w.plate(p, np.cross(x, y), y, (np.linalg.norm(x) * 0.88, 12, np.linalg.norm(y) * 0.88), EAR)
        w.part = "hem"
        for a, b in (((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (0, 1))):
            P = [ear_at(m, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, 16)]
            w.rod(P, 38, 26, 50, HIDE, normal=lambda p: W.unit(p))
        w.part = "vein"                                  # the vessels on the inner face, forking toward the hem
        for k in range(5):
            v0, v1 = 0.30 + 0.07 * k, 0.06 + 0.21 * k
            f = lambda t: ear_at(m, 0.04 + 0.88 * t, v0 + (v1 - v0) * t ** 0.8, -24)
            w.rod([f(t) for t in np.linspace(0, 1, 12)], 24, 18, 50, W.BLUE, normal=lambda p: W.unit(p), taper=lambda t: 1.3 - 0.8 * t)
            for q in (0.45, 0.7):
                for s in (-1, 1):
                    g = lambda t: ear_at(m, 0.04 + 0.88 * (q + 0.24 * t), min(0.97, max(0.03, v0 + (v1 - v0) * q ** 0.8 + s * 0.09 * t)), -22)
                    w.rod([g(t) for t in np.linspace(0, 1, 5)], 14, 13, 38, W.BLUE, normal=lambda p: W.unit(p), taper=lambda t: 1.1 - 0.5 * t)


def face(w):
    rows = 38
    for i in range(rows):
        h = -0.84 + 2.24 * (i + 0.5) / rows
        half = face_half(h)
        n = max(3, int(2 * half * math.cos(h) * 830 / 54))
        for k in range(n):
            a = -half + 2 * half * (k + 0.5) / n
            if math.hypot((abs(a) - 1.02) * math.cos(h), h - 0.06) < 0.13:       # the eyes go here
                continue
            p = skull(a, h)
            x = skull(a + 0.02, h) - skull(a - 0.02, h)
            y = skull(a, h + 0.02) - skull(a, h - 0.02)
            w.part = "face"
            crease = i % 5 == 2 and abs(a) < half * 0.9
            pale = h < -0.42 and (i * 7 + k * 3) % 5 < 2                           # the skin fades in freckles toward the trunk
            w.plate(p, np.cross(x, y), y, (np.linalg.norm(x) * half * 2 / n / 0.04 * 0.88, 15, np.linalg.norm(y) * 2.24 / rows / 0.04 * 0.88),
                    W.BLUE if crease else EAR if pale else HIDE)
    for m in (-1, 1):
        w.part = "eye"
        p = skull(m * 1.02, 0.06, -20)
        n = W.unit(-W.unit(p) * 0.8 + Z * 0.6)                                    # turned a little, to look out past the core
        w.ring(p + n * 34, n, 17, 36, 20, 6, W.BLUE, face="axis")
        w.ring(p + n * 22, n, 52, 34, 18, 13, GRASS, face="axis")
        for q, r in enumerate((86, 116, 146)):                                    # lids and wrinkles
            w.ring(p + n * (8 - 16 * q), n, r, 22, 20, 18 + 4 * q, W.BLUE if q == 1 else HIDE, face="axis")
        w.part = "lash"
        for k in range(9):
            b = math.radians(30 + 15 * k)
            u = W.unit(X - n * (X @ n))
            v = np.cross(n, u)
            v = v if v @ Y > 0 else -v
            o = u * math.cos(b) + v * math.sin(b)
            g = W.unit(o + n * 0.9)
            w.plate(p + o * 112 + n * 20 + g * 40, W.unit(v - g * (v @ g)), g, (9, 8, 84), W.BLUE)
        w.part = "tusk"
        c = B.path([skull(m * 0.52, -0.62, -20), at(m * 520, -720, 60), at(m * 640, -620, 640), at(m * 330, -150, 900)], 60)
        B.Body(B.path([clear_core(c(q), 500) for q in np.linspace(0, 1, 60)]), [(0, 72), (0.5, 56), (1, 14)]).lay(w, 18, 38, EAR, thick=15, stagger=0.5)
    w.part = "trunk"                                     # ring after ring, each lapping the next
    rows = int(NOSE.length(120) / 46)
    for i in range(rows):
        s = (i + 0.5) / rows
        c, z, o, b = NOSE.frame(s)
        n = max(6, int(round(math.tau * NOSE.wide(s) / 48)))
        big = 1.0 + 0.10 * (i % 2)
        for k in range(n):
            f = ((k + 0.5 * (i % 2)) / n * math.tau + math.pi) % math.tau - math.pi
            q = NOSE.out(s, f)
            g = W.unit(z + q * 0.16)
            w.plate(c + (NOSE.at(s, f) - c) * big, W.unit(q - g * (q @ g)), g, (math.tau * NOSE.wide(s) * big / n * 0.88, 13, 44), W.BLUE if i % 6 == 5 else HIDE)
    tip, z = NOSE.path(1.0), NOSE.frame(1.0)[1]
    for m, L in ((1, 96), (-1, 60)):                     # the finger at the end
        o = NOSE.frame(1.0)[2]
        w.rod([tip + o * m * 46 + z * L * t - o * m * 40 * t * t for t in np.linspace(0, 1, 4)], 44, 26, 32, EAR, normal=o, taper=lambda t: 1.1 - 0.5 * t)


def grass(w):
    """Long grass rooted at the wall below and behind, bent away from her feet."""
    rm = D.Room(w)
    n = 0
    for i, d in enumerate(W.fibonacci(900)):
        h = d @ Y
        if h > -0.30 or (d @ Z > 0.15 and h > -0.80) or not rm.free(d * 1050, 34, 5):
            continue
        out = W.unit(d - Y * h + Z * 1e-3)
        out = W.unit(out - d * (out @ d))
        L = 210 + 170 * ((i * 0.618) % 1)
        lean = 0.3 + 0.35 * math.sin(7 * h + 3 * (d @ X))
        P = [d * (1150 - L * t) + out * L * lean * t * t for t in np.linspace(0, 1, 6)]
        w.part = "grass"
        w.rod(P, 34, 19, 52, GRASS, normal=out, taper=lambda t: 1.2 - 0.8 * t)
        if n % 14 == 0:
            w.sow(d * 1060, -d, W.LEDGE)
        if n % 3 == 0:
            w.part = "seedhead"
            z = W.unit(P[-1] - P[-2])
            for k in range(6):
                u, v = W.tangent_pair(z)
                a = k * 2.4
                q = W.unit(z + (u * math.cos(a) + v * math.sin(a)) * 0.7)
                w.plate(P[-1] + z * 14 * k + q * 14, W.unit(u - q * (u @ q)), q, (13, 7, 32), GRASS)
        n += 1
        if n % 20 == 0:
            rm.see()


def build(w):
    face(w)
    ears(w)
    grass(w)
    B.first(w, "eye", "lash", "hem", "tusk", "vein")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, air=(430, 480))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    B.plots(w, W.LEDGE, 5, air=(640, 1080))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (Z * 1160 + Y * 60 - X * 90).tolist(), "target": (-Y * 10).tolist(), "fov": 108},
    "side": {"pos": (-X * 760 + Z * 860 + Y * 160).tolist(), "target": (Y * 160 - Z * 200).tolist(), "fov": 104},
    "face": {"pos": (-X * 330 + Z * 640 + Y * 330).tolist(), "target": (X * 620 - Z * 330 + Y * 60).tolist(), "fov": 92},
    "under": {"pos": (-X * 560 - Y * 660 + Z * 720).tolist(), "target": (Y * 60).tolist(), "fov": 98},
}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.6},
    {"species": "VeilLantern", "element": "Space", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Elephant", "Mass"), ("Elephant", "Time"), ("Elephant", "Space"), ("Egret", "Time"), ("Butterfly", "Charge"))]
HIVES = []
