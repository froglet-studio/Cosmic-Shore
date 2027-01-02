"""A raccoon washing the core in a stream.

It has come down the bank and put its whole back over what it found. Both hands are in the water, turning it over.
Its face is looking somewhere else, because it does this by feel.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "raccoon"
SEED = 367
NAME = "By Feel"
DESCRIPTION = "A raccoon is washing the core in a stream, by feel, with its mind on something else. Fly under the arch of its back, down its arms to the ten long fingers in the water, and through the rings of its tail."
PARTS = {"nucleus": "Behindtheears", "membrane": "Hewashesyoudry", "cytoplasm": ("Dryingday", "streams"), "sky": "Moonring"}
ORIGIN = {
    "maker": "a living raccoon, and the stream it takes everything to",
    "today": "a crystal is eaten the moment it is reached",
    "needs": "a washer: a creature that carries what it finds to water and turns it over for a while before it eats, so that there is time to take it back",
}
Y = W.unit(np.array([0.05, 0.99, -0.06]))
Z = W.unit(np.array([-0.70, 0.0, 0.71]) - Y * (np.array([-0.70, 0.0, 0.71]) @ Y))      # toward the open side
X = np.cross(Y, Z)
FUR, DARK, WATER = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def lo(P, m=600.0, h=1080.0):
    return np.array([hold(p, m, h) for p in P])


TRUNK = B.Body(B.path(lo(B.bezier([at(-560, -640, -60), at(-900, -330, -60), at(-830, 420, -60), at(-440, 860, -60), at(60, 930, -40), at(440, 700, 60)], 70), 690, 930)),
               [(0, 130), (0.25, 235), (0.55, 215), (0.82, 170), (1, 118)], [(0, 110), (0.25, 170), (0.55, 165), (0.82, 150), (1, 112)])


def fur(w, part, body, rows, pane, dom=None, long=1.6, along=1, out=0.2, seed=1, skip=None):
    w.part = part
    B.tufts(w, body, rows, pane, dom or (lambda s, f, i, k: W.BLUE if (3 * i + k) % 10 == 0 else FUR), along=along, out=out, long=long, thick=10, seed=seed, skip=skip)


def face(w):
    look = W.unit(at(0.30, -0.30, 0.90))
    up = W.unit(Y - look * (Y @ look))
    s = np.cross(up, look)
    c = at(625, 560, 170)
    skull = B.Body(B.path([c - look * 170, c, c + look * 100], 20), [(0, 110), (0.5, 205), (1, 170)], [(0, 105), (0.5, 180), (1, 145)], back=up)
    front = c + look * 118

    def disc(x, y, z=0.0):
        return front + s * x + up * y + look * z
    for m in (-1, 1):
        w.part = "eye"
        p = disc(m * 74, 22, 34)
        o = W.unit(look + s * m * 0.25)
        w.plate(p + o * 15, o, up, (24, 12, 24), W.BLUE)
        w.ring(p + o * 5, o, 27, 18, 14, 9, WATER, face="axis")
        w.part = "ear"
        r0 = c + s * m * 138 + up * 128 - look * 10
        g = W.unit(up + s * m * 0.55)
        b = np.cross(look, g)
        for i in range(4):
            for q in range(5):
                t = (q - 2) * 0.42
                d = g * math.cos(t) + b * math.sin(t)
                w.plate(r0 + d * (34 + 27 * i), W.unit(look + d * 0.2), d, ((34 + 27 * i) * 0.36, 15, 25), W.BLUE if i < 2 else FUR)
    w.part = "snout"                                                       # a pointed one, pale, with a big wet nose
    hub = disc(0, -46, 6)
    for i in range(6):
        r = 78 - 9.5 * i
        n = max(6, int(2 * math.pi * r / 27))
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (i % 2)) / n
            d = s * math.cos(a) + up * math.sin(a) * 0.84
            w.plate(hub + d * r + look * 27 * i - up * 3 * i, W.unit(d + look * 0.30), look, (2 * math.pi * r / n * 0.88, 13, 26), FUR if math.sin(a) < 0.72 else DARK)
    w.part = "nose"
    w.plate(hub + look * 172 - up * 12, W.unit(look + up * 0.4), s, (34, 22, 52), W.BLUE)
    w.part = "whisker"
    for m in (-1, 1):
        for k in range(3):
            g = W.unit(s * m + look * 0.35 + up * (0.15 - 0.25 * k))
            w.rod([hub + look * 90 + s * m * 44 - up * 12 * k + g * L - up * 0.0012 * L * L for L in np.linspace(8, 190, 5)], 9, 9, 40, W.BLUE, normal=up)
    w.part = "mask"                                                        # one broad dark band over both eyes, drawn down at the ends
    w2 = 27
    for i in range(12):
        y = 165 - w2 * i
        half = 176 * math.sqrt(max(0.05, 1 - (y / 185) ** 2))
        n = max(3, int(2 * half / 31))
        for k in range(n):
            x = ((k + 0.5) / n * 2 - 1) * half
            if min(math.hypot(x - m * 74, y - 22) for m in (-1, 1)) < 45 or math.hypot(x, (y + 46) / 0.84) < 84:
                continue
            mid = 22 - 0.30 * max(0.0, abs(x) - 60)
            dark = abs(y - mid) < 60 + 0.05 * abs(x) and abs(x) > 18 or abs(x) < 20 and y > 20
            w.plate(disc(x, y, 14 - (x * x + y * y) / 950), W.unit(look + (s * x + up * y) / 330), up, (2 * half / n * 0.88, 15, 24), DARK if dark else FUR)
    fur(w, "crown", skull, 8, 32, along=-1, seed=3, skip=lambda q, f, i, k: q > 0.84)
    w.part = "ruff"
    for i in range(2):
        for k in range(26):
            a = 2 * math.pi * (k + 0.5 * i) / 26
            d = s * math.cos(a) * 1.08 + up * math.sin(a)
            if math.sin(a) > 0.80:
                continue
            g = W.unit(d - look * (0.35 + 0.3 * i))
            w.rod([disc(0, 0, -14 - 34 * i) + d * 186 + g * L for L in (4, 42, 80)], 38, 11, 38, W.BLUE if k % 5 == 0 else FUR, normal=look, taper=lambda t: 1.1 - 0.45 * t)


def hand(w, p, go, face_, m):
    """Five long fingers, spread: the whole animal is in these."""
    go = W.unit(go)
    face_ = W.unit(face_ - go * (face_ @ go))
    s = np.cross(go, face_)
    w.part = "finger"
    for k in range(5):
        q = k - 2
        d = W.unit(go + s * q * 0.30)
        far = 205 - 17 * abs(q)
        w.rod([hold(p + s * q * 25 + d * L, 455) for L in np.linspace(8, far, 7)], 30, 27, far / 6.4, DARK, normal=W.unit, taper=lambda t: 1.1 - 0.42 * t)


def beast(w):
    face(w)
    fur(w, "pelt", TRUNK, 27, 42, seed=1)
    for m in (-1, 1):
        P = lo(B.bezier([at(90, 760, m * 120), at(330, 540, m * 390), at(450, 160, m * 440), at(440, -230, m * 340), at(345, -480, m * 215)], 60), 590)
        arm = B.Body(B.path(P), [(0, 138), (0.4, 98), (0.8, 62), (1, 52)])
        end = arm.path(1.0)
        hand(w, end, at(-0.92, -0.30, -m * 0.30), W.unit(end), m)
        fur(w, "arm", arm, 25, 32, lambda s, f, i, k: DARK if s > 0.72 else W.BLUE if (3 * i + k) % 10 == 0 else FUR, seed=6 + m)
        leg = B.Body(B.path(lo(B.bezier([at(-600, -420, m * 170), at(-420, -470, m * 480), at(-430, -800, m * 460), at(-340, -930, m * 400)], 50), 640, 1030)), [(0, 150), (0.4, 158), (0.8, 78), (1, 60)])
        fur(w, "leg", leg, 14, 35, lambda s, f, i, k: DARK if s > 0.80 else FUR, seed=9 + m)
        w.part = "foot"
        for k in range(5):
            r0 = at(-330, -960, m * 400 + (k - 2) * 31)
            w.rod([hold(r0 + at(L, 0, (k - 2) * 0.12 * L), 560, 1095) for L in np.linspace(0, 210, 6)], 28, 32, 36, DARK, normal=W.unit, taper=lambda t: 1.05 - 0.4 * t)
    # the tail comes out behind, round the front of the bank, in seven rings
    tail = B.Body(B.path(lo(B.bezier([at(-640, -560, 60), at(-900, -520, 420), at(-640, -420, 960), at(-20, -560, 930), at(330, -620, 720)], 80), 860, 985)),
                  [(0, 74), (0.2, 118), (0.75, 128), (0.93, 92), (1, 40)])
    fur(w, "tail", tail, 28, 36, lambda s, f, i, k: DARK if (i // 2) % 2 == 1 or s > 0.93 else FUR, long=1.35, out=0.16, seed=12)
    for s in (0.35, 0.6):
        w.sow(TRUNK.at(s, 0, 14), TRUNK.out(s, 0), W.LEDGE)


def stream(w):
    """Rings going out from the hands over the floor, broken by the stones the water comes round."""
    rm = D.Room(w)
    pole = W.unit(at(0.30, -1.0, 0.05))
    u, v = W.tangent_pair(pole)
    stones = []
    for k, d in enumerate(W.fibonacci(150)):
        if 0.28 < d @ pole < 0.86 and (k * 7) % 5 < 2 and rm.free(d * 1060, 120, 3):
            size = 78 + 34 * ((k * 0.618) % 1)
            stones.append((d, size))
            c = d * (1150 - size * 0.62)
            w.part = "stone"
            a0, b0 = W.tangent_pair(d)
            for r in range(5):
                t = math.pi / 2 * (r + 0.45) / 5
                n = max(4, int(2 * math.pi * size * math.sin(t) / 42))
                for q in range(n):
                    a = 2 * math.pi * (q + 0.5 * (r % 2)) / n
                    o = -d * math.cos(t) + (a0 * math.cos(a) + b0 * math.sin(a)) * math.sin(t)
                    z = -a0 * math.sin(a) + b0 * math.cos(a)
                    p = c + o * size * np.array([1.0, 1.0, 1.0])
                    if np.linalg.norm(p) < 1145:
                        w.plate(p, o, z, (size * 0.27, 20, 2 * math.pi * size * math.sin(t) / n * 0.86), DARK if r else W.BLUE)
            if k % 2 == 0:
                w.sow(c - d * (size + 12), -d, W.CLIMB)
    w.part = "water"
    for i in range(16):
        t = 0.055 + 0.076 * i
        r = 1140 * math.sin(t)
        n = int(2 * math.pi * r / 74)
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (i % 2)) / n
            d = pole * math.cos(t) + (u * math.cos(a) + v * math.sin(a)) * math.sin(t)
            if any(math.acos(max(-1, min(1, d @ q))) < (s + 34) / 1140 for q, s in stones):
                continue
            p = d * (1140 - 14 * (i % 2))
            if not rm.free(p, 30, 3):
                continue
            z = -u * math.sin(a) + v * math.cos(a)
            slope = 0.42 if i % 2 else -0.42
            w.plate(p, W.unit(-d + np.cross(z, d) * slope), z, (56, 17, 2 * math.pi * r / n * 0.88), W.BLUE if i % 5 == 4 else WATER)


def build(w):
    beast(w)
    stream(w)
    B.first(w, "eye", "nose", "finger", "ear", "snout", "mask", "whisker", "foot", "ruff")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 3, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(330, 60, 1080).tolist(), "target": at(0, 20, 0).tolist(), "fov": 104},
    "face": {"pos": at(760, 330, 800).tolist(), "target": at(640, 530, 220).tolist(), "fov": 74},
    "hands": {"pos": at(960, -220, 330).tolist(), "target": at(200, -330, 0).tolist(), "fov": 96},
    "tail": {"pos": at(640, 100, 900).tolist(), "target": at(-420, -420, 420).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Cattail", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "WaterHyacinth", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MossBeard", "element": "Time", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Raccoon", "Charge"), ("Crayfish", "Space"), ("Firefly", "Mass"), ("Polliwog", "Time"))]
HIVES = []
