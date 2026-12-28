"""A basking shark coming straight on with its mouth open, and the core in the middle of the mouth.

It has hundreds of teeth and has never found a use for them.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "baskingshark"
SEED = 1097
NAME = "It Only Wants the Small Ones"
DESCRIPTION = "It is as long as a bus and its mouth is as wide as a garage, and it is coming this way with the door open. It is all right. It wants soup. It swims along with its mouth open and the sea goes in at the front and out at the sides, and whatever was in the sea stays behind. The core is in the doorway. Go in at the front and out by one of the gills."
PARTS = {"nucleus": "Kickfromthehip", "membrane": "Ithasbeenfed", "cytoplasm": ("Feeding", "streams"), "sky": "Onlyuptoyourknees"}
ORIGIN = {
    "maker": "a living basking shark, and a great deal of soup",
    "today": "a creature eats one thing at a time",
    "needs": "a creature that is a net, that things can pass right through if they are big enough to say so",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HIDE, GILL, SOUP = W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def mouth(a, k=0.0):
    """The edge of it: taller than it is wide, and a little square. k is how far down the throat."""
    c, s = math.cos(a), math.sin(a)
    r = (590 if s > 0 else 700) - 20 * math.cos(4 * a)
    r = r * (1 - 0.18 * k) + 0 * k
    return at(r * c * 0.94, r * s - 20, 330 - 640 * k - 90 * abs(c) * (1 - k))


def lips(w):
    n = 64
    for i in range(n):
        a = (i + 0.5) / n * math.tau
        p = mouth(a)
        t = W.unit(mouth(a + 0.02) - mouth(a - 0.02))
        o = W.unit(at(math.cos(a), math.sin(a), 0) - t * (at(math.cos(a), math.sin(a), 0) @ t))
        L = np.linalg.norm(mouth(a + 0.05) - mouth(a - 0.05)) * math.tau / n / 0.1
        for q in range(3):
            f = (-0.9, 0.0, 0.9)[q]
            v = W.unit(Z * math.cos(f) + o * math.sin(f))
            w.part = "lip"
            w.plate(p + v * 40, v, t, (36, 16, L * 0.92), W.BLUE if q == 1 else HIDE)
        for q in range(2):                                                 # the teeth, such as they are
            w.part = "tooth"
            w.plate(hold(p - o * (30 + 0 * q) - Z * (14 + 30 * q), 440, 1100), t, W.unit(-o + Z * 0.2), (10, 10, 30), GILL)


def throat(w):
    """Five great hoops, with a comb on each, and the way out between them."""
    for h in range(5):
        k = 0.22 + 0.17 * h
        n = 56
        for i in range(n):
            a = (i + 0.5 * (h % 2)) / n * math.tau
            p = mouth(a, k)
            t = W.unit(mouth(a + 0.02, k) - mouth(a - 0.02, k))
            o = W.unit(at(math.cos(a), math.sin(a), 0))
            L = np.linalg.norm(mouth(a + 0.05, k) - mouth(a - 0.05, k)) * math.tau / n / 0.1
            w.part = "hoop"
            w.plate(hold(p, 450, 1100), o, t, (40, 34, L * 0.92), W.BLUE if i % 7 == 0 else GILL)
            w.part = "comb"
            w.plate(hold(p - Z * 52, 450, 1100), t, W.unit(-Z + o * 0.25), (14, 16, 62), GILL)


def hide(w):
    """The outside of him, back from the lips: five long slits, and a body that goes away behind."""
    def skin_at(k, a):
        c, s = math.cos(a), math.sin(a)
        r = np.interp(k, (0, 0.2, 0.55, 0.8, 1.0), (1.06, 1.14, 1.0, 0.72, 0.52))
        m = mouth(a)
        return at((m @ X) * r, (m @ Y) * r + 30 * k, 250 - 1130 * k)
    N = 21
    for i in range(N):
        k = (i + 0.5) / N
        ring = [skin_at(k, a) for a in np.linspace(0, math.tau, 121)]
        girth = sum(np.linalg.norm(ring[q + 1] - ring[q]) for q in range(120))
        m = int(girth / 62)
        slit = 2 <= i <= 11 and i % 2 == 0
        for j in range(m):
            a = (j + 0.5 * (i % 2)) / m * math.tau
            if slit and abs(math.sin(a)) < 0.88:
                continue
            p = skin_at(k, a)
            if not 470 < np.linalg.norm(p) < 1120:
                continue
            t = W.unit(skin_at(k, a + 0.02) - skin_at(k, a - 0.02))
            z = W.unit(skin_at(min(1, k + 0.02), a) - skin_at(max(0, k - 0.02), a))
            w.part = "hide"
            w.plate(p, np.cross(z, t), t, (50, 6, 56), W.BLUE if (i * 5 + j * 3) % 31 == 0 or slit else HIDE)


def face(w):
    P = [at(0, 640, 200), at(0, 720, 420), at(0, 800, 620)]                # a nose, up out of the way
    b = B.Body(B.path(W.resample(np.array(B.bezier(P, 30)), 30)), [(0, 210), (0.5, 128), (0.9, 62), (1, 24)], [(0, 90), (0.5, 80), (0.9, 48), (1, 20)], back=Y)
    skin(w, b, 12, 42, 16, lambda s, f, i, q: ("nose", W.BLUE if i % 4 == 0 else HIDE))
    for m in (-1, 1):
        e = at(m * 300, 700, 260)
        w.part = "eye"
        ball(w, e, (X, Y, Z), (52, 52, 52), 40, (26, 18, 26), lambda q, d: W.BLUE if d @ W.unit(at(m * 0.3, 0.1, 1)) > 0.72 else SOUP)
        for (x, y, z, dx, dy, dz, L, chord) in ((560, -360, -330, 0.86, -0.42, -0.30, 520, 230),):
            d = W.unit(at(m * dx, dy, dz)); c = at(m * x, y, z)
            g = W.unit(-Z - d * (-Z @ d)); n = np.cross(d, g)
            rows = int(L / 42)
            for q in range(rows):
                t = (q + 0.5) / rows
                ch = chord * (1 - 0.72 * t)
                k = max(1, round(ch / 46))
                for j in range(k):
                    w.part = "fin"
                    w.plate(hold(c + d * L * t + g * (170 * t * t + ch * ((j + 0.5) / k - 0.5)), 470, 1138), n, d, (ch / k * 0.9, 18, 39), W.BLUE if q == rows - 1 or j == 0 else HIDE)
    for q in range(7):
        ch = 260 * (1 - q / 8)
        for j in range(max(1, round(ch / 48))):
            w.part = "fin"
            w.plate(hold(at(0, 700 + 42 * q, -420 - 30 * q - ch * ((j + 0.5) / max(1, round(ch / 48)) - 0.5)), 470, 1138), X, Y, (44, 18, 39), W.BLUE if q == 6 else HIDE)


def soup(w):
    """Small things with long feelers, all on their way in."""
    rng = np.random.default_rng(1097)
    done = []
    tries = 0
    while len(done) < 68 and tries < 9000:
        tries += 1
        a = rng.uniform(0, math.tau)
        r = rng.uniform(420, 1000)
        z = rng.uniform(330, 860)
        p = at(r * math.cos(a), r * math.sin(a), z)
        n = np.linalg.norm(p)
        if not 640 < n < 1075 or any(np.linalg.norm(p - q) < 124 for q in done) or p @ Y > 470 and abs(p @ X) < 300 or (p @ Z) > 0.80 * n:
            continue
        done.append(p)
        F = W.unit(rng.normal(size=3) * 0.5 - W.unit(p) - Z * 0.3)
        U = W.unit(np.cross(F, rng.normal(size=3)))
        S_ = np.cross(U, F)
        g = rng.uniform(0.7, 1.0)
        for t, wd in ((26, 20), (0, 30), (-26, 22), (-50, 11)):
            w.part = "soup"
            w.plate(p + F * t * g, U, F, (wd * 1.3 * g, 66 * g, 23 * g), W.BLUE if t == 0 else SOUP)
        for m in (-1, 1):
            w.part = "soup feeler"
            w.plate(p + F * 24 * g + S_ * m * 48 * g, U, W.unit(S_ * m - F * 0.35), (9, 9, 66 * g), SOUP)


def build(w):
    lips(w)
    throat(w)
    face(w)
    hide(w)
    soup(w)
    B.first(w, "eye", "tooth", "lip", "hoop", "comb", "nose", "fin", "hide", "soup", "soup feeler")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "side": {"pos": at(1010, 120, 540).tolist(), "target": at(0, 0, -100).tolist(), "fov": 112},
    "in": {"pos": at(-240, -460, 900).tolist(), "target": at(0, 40, 0).tolist(), "fov": 108},
    "above": {"pos": at(-420, 960, 420).tolist(), "target": at(0, 100, -100).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaPen", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Time"), ("Krill", "Charge"), ("Remora", "Space"), ("Mola", "Mass"))]
HIVES = []
