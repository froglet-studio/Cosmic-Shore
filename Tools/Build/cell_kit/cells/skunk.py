"""A spotted skunk standing on its hands, with everything it has pointing at you, and the core against its chest.

It has stamped its feet. It has hissed. This is the last of the three, and it is only polite.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "skunk"
SEED = 563
NAME = "You Were Told Twice"
DESCRIPTION = "A spotted skunk is standing on its hands with its tail up and the core against its chest. There were two warnings before this one. Fly between its arms, up behind the core along the stripes, out over a back foot, and through the tail."
PARTS = {"nucleus": "Allthewayround", "membrane": "Pawprints", "cytoplasm": ("Lawn", "streams"), "sky": "Hush"}
ORIGIN = {
    "maker": "a living spotted skunk, out of patience",
    "today": "a creature that is attacked was never given the chance to say so first",
    "needs": "a creature with three warnings, each plainer than the last, and one thing after them that a pilot flies through for a long time",
}
Y = W.unit(np.array([0.06, 0.99, -0.08]))
Z = W.unit(np.array([-0.84, 0.0, 0.54]) - Y * (np.array([-0.84, 0.0, 0.54]) @ Y))
X = np.cross(Y, Z)
MARK, LEAF, COAT = W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def coat(stripes):
    def dom(s, f, i, q):
        if stripes(s, f):
            return MARK
        return W.BLUE if (3 * i + 5 * q) % 21 == 0 else COAT
    return dom


def trunk(w):
    body = B.Body(B.path(B.bezier([at(0, -520, 40), at(0, -560, -330), at(0, -260, -640), at(0, 200, -680), at(0, 560, -560), at(0, 640, -230)], 70), 60),
                  [(0, 170), (0.2, 300), (0.45, 440), (0.7, 450), (0.9, 320), (1, 190)], [(0, 110), (0.2, 125), (0.5, 135), (0.8, 140), (1, 120)], back=-Z)
    # the marks run head to tail, broken into dashes, which is why it is called spotted
    def marks(s, f):
        a = abs(((f + math.pi) % (2 * math.pi)) - math.pi)
        lane = a / 0.52
        return (lane % 1) < 0.42 and (s * 5.5 + 0.5 * (int(lane) % 2)) % 1 < 0.72
    w.part = "body"
    B.tufts(w, body, 40, 47, coat(marks), along=1, out=0.10, long=1.45, thick=16, seed=3)
    return body


def limb(w, part, P, r, dom, seed):
    b = B.Body(B.path(P, 40), r, back=Z)
    w.part = part
    B.tufts(w, b, max(6, int(b.length() / 40)), 36, dom, along=1, out=0.10, long=1.35, thick=15, seed=seed)
    return b


def paw(w, c, down, fwd, k, claws):
    side = W.unit(np.cross(down, fwd))
    w.part = "paw"
    for j in range(5):
        u = (j - 2) / 2
        g = W.unit(fwd + side * u * 0.62 + down * 0.12)
        w.rod([c + side * u * 34 * k + g * e * k for e in (10, 46, 80)], 30 * k, 26 * k, 34 * k, COAT, normal=down)
        w.part = "claw"
        w.rod([c + side * u * 34 * k + g * e * k + down * (e - 92) * 0.35 * k for e in (100, 128, 160 * claws)], 13 * k, 13 * k, 34 * k, MARK, normal=down, taper=lambda t: 1.2 - 0.7 * t)
        w.part = "paw"


def limbs(w):
    plain = coat(lambda s, f: False)
    for m in (-1, 1):
        limb(w, "arm", [at(m * 215, -520, -170), at(m * 400, -600, 30), at(m * 420, -730, 190), at(m * 395, -820, 250)], [(0, 118), (0.4, 88), (0.8, 62), (1, 56)], coat(lambda s, f: 0.40 < s < 0.52), 11 + m)
        paw(w, at(m * 395, -842, 270), -Y, W.unit(Z + X * m * 0.15), 0.95, 1.05)
        limb(w, "leg", [at(m * 260, 560, -390), at(m * 520, 640, -240), at(m * 670, 520, -10), at(m * 715, 610, 170)], [(0, 165), (0.4, 138), (0.75, 78), (1, 60)], coat(lambda s, f: 0.44 < s < 0.56), 21 + m)
        paw(w, at(m * 722, 640, 195), W.unit(Z), W.unit(Y * 0.9 + X * m * 0.35), 0.95, 0.95)


def head(w):
    c = at(0, -610, 420)
    look = W.unit(Z + Y * 0.10)
    up = W.unit(Y - look * (Y @ look))
    x = np.cross(up, look)
    for m in (-1, 1):
        o = W.unit(look * 0.86 + x * m * 0.52 + up * 0.24)
        p = c + x * m * 116 + up * 48 + look * 156
        w.part = "eye"
        w.plate(p + o * 26, o, up, (42, 16, 42), W.BLUE)
        w.ring(p + o * 16, o, 56, 28, 18, 12, LEAF, face="axis")
        w.part = "ear"
        e = c + x * m * 180 + up * 152 - look * 10
        for j in range(5):
            f = (j - 2) * 0.42
            d = W.unit(up * math.cos(f) + x * (math.sin(f) + m * 0.35))
            w.rod([e + d * t for t in (8, 52, 96)], 40, 16, 42, MARK if j == 2 else COAT, normal=look)
    w.part = "nose"
    n = c + look * 330 - up * 50
    for d in W.fibonacci(12):
        w.plate(n + d * 36, d, W.unit(np.cross(d, up) + x * 1e-3), (27, 14, 27), LEAF)
    snout = B.Body(B.path([c + look * 130 - up * 40, c + look * 230 - up * 48, c + look * 300 - up * 50], 14), [(0, 114), (0.6, 76), (1, 48)], [(0, 96), (0.6, 64), (1, 42)], back=up)
    w.part = "snout"
    B.tufts(w, snout, 5, 26, lambda s, f, i, q: COAT, along=-1, out=0.08, long=1.3, thick=13, seed=31)
    w.part = "mark"                                                        # one white patch between the eyes
    for j in range(4):
        for q in range(-1, 2):
            if abs(q) < 2 - (j in (0, 3)):
                w.plate(c + up * (66 + 40 * j) + look * (208 - 16 * j - 6 * j * j) + x * q * 40, W.unit(look + up * 0.22 * j), up, (37, 18, 38), MARK)
    skull = B.Body(B.path([c - look * 160, c - look * 10, c + look * 150], 20), [(0, 160), (0.5, 214), (1, 124)], [(0, 146), (0.5, 194), (1, 112)], back=up)
    w.part = "head"
    B.tufts(w, skull, 10, 34, coat(lambda s, f: abs(abs(((f + math.pi) % (2 * math.pi)) - math.pi) - 1.55) < 0.22 and s < 0.5), along=-1, out=0.10, long=1.35, thick=14, seed=33)
    w.part = "whisker"
    for m in (-1, 1):
        for j in range(3):
            g = W.unit(x * m + look * 0.35 + up * (0.25 * (j - 1)))
            w.rod([c + look * 250 - up * 60 + x * m * 66 + g * e for e in (10, 84, 158)], 7, 7, 58, W.BLUE, normal=look)


def tail(w):
    """The tail, on end: every hair of it. This is the part to look at."""
    root = at(0, 650, -200)
    w.part = "tail bone"
    w.rod([root + Y * e + Z * 0.0006 * e * e for e in np.linspace(0, 330, 8)], 60, 44, 44, COAT, normal=Z, taper=lambda u: 1.2 - 0.6 * u)
    for lay, (cnt, reach, z) in enumerate(((35, 760, -90), (31, 700, 10), (25, 560, 110))):
        for j in range(cnt):
            f = (j / (cnt - 1) - 0.5) * 2 * (1.62 - 0.12 * lay)
            base = root + Y * (330 * (1 - (abs(f) / 1.5) ** 1.2)) * 0.8 + Z * z * 0.4
            d = W.unit(X * math.sin(f) + Y * math.cos(f) + Z * (z / 330))
            P = []
            for e in np.linspace(24, reach * (1 - 0.16 * (j % 2)), 15):
                p = base + d * e + Z * 0.00062 * e * e + X * math.sin(f) * 0.00020 * e * e - Y * 0.00050 * e * e * abs(math.sin(f)) - Y * 0.00016 * e * e
                if np.linalg.norm(p) > 1140:
                    break
                P.append(p)
            for a in range(len(P) - 1):
                w.part = "tail"
                u = a / 13
                L = np.linalg.norm(P[a + 1] - P[a])
                w.plate((P[a] + P[a + 1]) / 2, W.unit(Z + d * 0.1), P[a + 1] - P[a], (40 * (1.1 - 0.45 * u), 13, L * 0.90), MARK if u > 0.52 else W.BLUE if j % 5 == 0 else COAT)


def floor(w):
    """Last year's leaves, blown away from where it stamped."""
    rm = D.Room(w)
    n = 0
    for i in range(1500):
        r = 250 + 760 * math.sqrt((i + 0.5) / 1500)
        a = i * W.GOLDEN
        d = X * math.cos(a) + Z * math.sin(a)
        p = d * r + Y * (-868 + 0.00042 * r * r + 16 * math.sin(i * 1.7))
        if not 560 < np.linalg.norm(p) < 1140 or min(np.linalg.norm(p - at(m * 395, -900, 320)) for m in (-1, 1)) < 150:
            continue
        k = 0.80 + 0.40 * ((i * 0.377) % 1)
        if not rm.free(p, 46 * k, 4):
            continue
        g = W.unit(d + np.cross(Y, d) * 0.8 * math.sin(i * 2.3))
        nn = W.unit(Y + d * 0.25 * math.sin(i))
        s_ = np.cross(nn, g)
        w.part = "leaf"
        for j, wd in enumerate((26, 50, 42, 18)):
            for h in (-1, 1):
                w.plate(p + (g * (34 * j - 51) + s_ * h * (wd * 0.5 + 4)) * k + nn * wd * 0.10 * k, W.unit(nn - s_ * h * 0.32), g, (wd * k, 13, 31 * k), W.BLUE if n % 9 == 4 else LEAF)
        rm.see()
        n += 1
        if n >= 150:
            break


def build(w):
    trunk(w)
    limbs(w)
    head(w)
    tail(w)
    floor(w)
    B.first(w, "eye", "nose", "mark", "ear", "claw", "snout", "whisker", "paw", "head", "tail bone", "tail", "arm", "leg", "body", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1150).tolist(), "target": at(0, 0, 0).tolist(), "fov": 108},
    "face": {"pos": at(150, -330, 1080).tolist(), "target": at(0, -560, 300).tolist(), "fov": 84},
    "back": {"pos": at(520, 200, -1040).tolist(), "target": at(0, 40, -300).tolist(), "fov": 108},
    "tail": {"pos": at(-560, 420, 980).tolist(), "target": at(40, 700, -100).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Earthstar", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cholla", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Skunk", "Time"), ("Skunk", "Space"), ("Fox", "Charge"), ("Moth", "Mass"))]
HIVES = []
