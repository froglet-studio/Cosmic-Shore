"""A stag at the end of summer with the core caged in his antlers, the velvet coming off in strips.

He looks out from under it. The two beams go out, back and up, and their tines come round until the points nearly meet in front.
Spiders have strung the gaps overnight, and he stands to the neck in bracken.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import setting
import world as W

KEY = "stag"
SEED = 229
NAME = "The Crown"
DESCRIPTION = "A stag carries the core in his antlers. Thread the tines, duck the strips of velvet hanging from them, cut the webs strung between the points, and drop past his face into the bracken."
PARTS = {"nucleus": "Itsuitsyou", "membrane": "Bothends", "cytoplasm": ("Moosecall", "streams"), "sky": "Stagline"}
ORIGIN = {
    "maker": "a living stag, and the living spiders that found his antlers standing still at dusk",
    "today": "a body keeps the parts it has until something eats them",
    "needs": "shedding: a creature that grows a great thing, drops it whole once a year, and leaves it for others to live in",
}
Y = W.unit(np.array([0.05, 0.99, 0.10]))
Z = W.unit(np.array([-0.86, 0.0, -0.50]) - Y * (np.array([-0.86, 0.0, -0.50]) @ Y))      # the way he faces
X = np.cross(Y, Z)
HORN, HIDE, VELVET = W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=480.0, hi=1130.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


HC = at(0, -700, 40)
LOOK = W.unit(Z * 0.93 - Y * 0.36)
CROWN = W.unit(Y - LOOK * (Y @ LOOK))
HEAD = B.Body(lambda s: HC + LOOK * (-190 + 690 * s) - CROWN * 90 * s, [(0, 150), (0.22, 196), (0.42, 176), (0.68, 104), (0.88, 92), (0.96, 74), (1, 30)],
              [(0, 130), (0.22, 164), (0.42, 156), (0.68, 104), (0.88, 86), (0.96, 66), (1, 24)], back=CROWN)
NECK = B.Body(B.path([at(0, -620, -200), at(0, -740, -520), at(0, -860, -560), at(0, -960, -330)]), [(0, 160), (0.5, 290), (1, 330)], [(0, 130), (0.5, 160), (1, 110)])


def beam(m):
    return [at(m * 100, -560, -60), at(m * 520, -640, -420), at(m * 1010, -230, -460), at(m * 1010, 420, -200), at(m * 620, 800, 120)]


#        where on the beam, its curve (x, y, z for the right side), width
TINES = ((0.05, [(230, -560, 260), (420, -430, 620), (330, -120, 860)], 46),
         (0.20, [(620, -520, 60), (830, -330, 420), (700, -20, 740)], 42),
         (0.46, [(1010, -60, 0), (1010, 60, 420), (800, 330, 640)], 44),
         (0.70, [(1060, 420, -120), (1010, 660, 60), (860, 700, 260)], 36),
         (0.84, [(820, 720, -300), (640, 860, -360), (420, 960, -330)], 36),
         (0.94, [(620, 900, 80), (420, 1000, 60), (200, 1040, 0)], 34))


def antler(w, m):
    P = B.path([hold(p) for p in beam(m)], 90)
    main = B.Body(P, [(0, 74), (0.06, 60), (0.5, 50), (0.85, 40), (1, 14)])
    limbs = [main]
    w.part = "beam"
    main.lay(w, 34, 30, HORN, thick=15, stagger=0.5, fill=0.9)
    w.ring(P(0.015), main.frame(0.02)[1], 92, 40, 34, 13, VELVET, face="axis")    # the burr where it leaves the skull
    for s, pts, wide in TINES:
        root = P(s)
        c = B.path([root] + [hold(at(m * x, y, z), hi=1110) for x, y, z in pts], 60)
        t = B.Body(c, [(0, wide), (0.6, wide * 0.66), (1, 8)])
        w.part = "tine"
        t.lay(w, max(7, int(t.length() / 52)), 27, HORN, thick=13, stagger=0.5, fill=0.9)
        limbs.append(t)
    w.part = "velvet"                                    # strips that have come away and hang
    for i, b in enumerate(limbs):
        for q in ((0.24, 0.40, 0.58, 0.74) if i == 0 else (0.36, 0.62)):
            p = b.path(q)
            L = 120 + 110 * ((i * 0.618 + q * 3) % 1)
            z = b.frame(q)[1]
            for sgn in (-1, 1):
                Q = [hold(p + W.unit(p) * 30 * sgn - Y * (36 + L * t) + z * 26 * math.sin(4 * t + i) * sgn, 440, 1150) for t in np.linspace(0, 1, 5)]
                w.rod(Q, 38, 9, 46, VELVET, normal=W.unit(np.cross(z, Y) + z * 0.2), taper=lambda t: 1.1 - 0.6 * t)
        n = max(3, int(b.length() / 170))
        for j in range(n):                               # and patches still on
            s = 0.1 + 0.7 * j / n
            for k in range(3):
                f = j * 2.1 + k * 0.7
                c, z, o, side = b.frame(s)
                w.plate(b.at(s, f, 13), b.out(s, f), z, (24, 10, 74), VELVET)
    return limbs


def webs(w, limbs):
    """Orb webs strung between two tines, each spoke tied to one or the other."""
    w.part = "web"
    for a, b, q in ((1, 2, 0.72), (2, 3, 0.74), (4, 6, 0.66)):
        A, C = limbs[a].path, limbs[b].path
        p, r = A(q), C(q)
        mid = (p + r) / 2
        mid = hold(mid, 520)
        R = np.linalg.norm(p - r) * 0.44
        u = W.unit(p - r)
        n = W.unit(np.cross(u, W.unit(mid)) * 0.35 + W.unit(mid))
        n = W.unit(n - u * (n @ u))
        v = np.cross(n, u)
        for k in range(11):
            t = k * math.tau / 11
            g = u * math.cos(t) + v * math.sin(t)
            w.rod([mid + g * R * x for x in (0.10, 0.4, 0.7, 1.0)], 6, 6, R * 0.3, W.BLUE, normal=n)
            for j in range(4):
                x = 0.26 + 0.22 * j
                g2 = u * math.cos(t + math.tau / 11) + v * math.sin(t + math.tau / 11)
                c = mid + (g + g2) / 2 * R * x * 0.96
                e = W.unit(g2 - g)
                w.plate(c, n, e, (6, 6, np.linalg.norm(g2 - g) * R * x * 0.9), W.BLUE)


def face(w):
    w.part = "neck"
    B.tufts(w, NECK, 12, 62, lambda s, f, i, k: HIDE, along=1, out=0.22, long=1.6, thick=20, seed=1)
    w.part = "head"

    def paint(s, f, i, k):
        if s > 0.90 and abs(f) < 2.4:
            return W.BLUE                                # the wet nose
        if s > 0.72 and abs(f) > 1.1:
            return HORN                                  # pale lips and chin
        return HIDE
    HEAD.lay(w, 21, 40, paint, thick=20, stagger=0.5, fill=0.9)
    side = np.cross(CROWN, LOOK)
    for m in (-1, 1):
        w.part = "eye"
        p, n = HEAD.at(0.42, m * 1.05, 12), W.unit(HEAD.out(0.42, m * 1.05) + LOOK * 0.35)
        w.plate(p + n * 30 + CROWN * 12, n, LOOK - n * (LOOK @ n), (12, 9, 14), HORN)
        w.ring(p + n * 22, n, 17, 34, 18, 7, W.BLUE, face="axis")
        w.ring(p + n * 10, n, 48, 24, 18, 13, HORN, face="axis")
        w.ring(p - n * 2, n, 70, 20, 20, 17, HIDE, face="axis")
        w.part = "nostril"
        w.ring(HEAD.at(0.95, m * 0.8, 6), HEAD.out(0.95, m * 0.8), 15, 13, 14, 7, HIDE, face="axis")
        w.part = "ear"                                   # long leaves laid back under the beams
        root = HEAD.at(0.10, m * 1.25, 6)
        g = W.unit(side * m * 1.0 - CROWN * 0.10 + LOOK * 0.20)
        nn = W.unit(LOOK + CROWN * 0.2 - g * ((LOOK + CROWN * 0.2) @ g))
        s = np.cross(g, nn)
        for i in range(8):
            t = (i + 0.5) / 8
            h = 104 * math.sin(math.pi * (0.12 + 0.82 * t)) ** 0.7
            for q in (-1, 1):
                w.plate(root + g * 380 * t + s * q * h * 0.54 + nn * h * 0.22, W.unit(nn - s * q * 0.5), g, (h, 20, 44), HIDE)
                if 0 < i < 7:
                    w.plate(root + g * 380 * t + s * q * h * 0.30 + nn * (h * 0.12 + 14), W.unit(nn - s * q * 0.5), g, (h * 0.45, 8, 34), HORN)
    w.part = "beard"
    for k in range(26):                                  # the ruff of a rutting stag
        a = (k / 25 - 0.5) * 2.6
        p = HC - LOOK * 100 + side * 190 * math.sin(a) - CROWN * 170 * math.cos(a)
        g = W.unit(-Y * 0.9 + side * math.sin(a) * 0.6 + LOOK * 0.25)
        for q in range(3):
            w.plate(hold(p + g * (50 + 78 * q), hi=1140), W.unit(LOOK - g * (LOOK @ g)), g, (34 - 7 * q, 12, 88), HIDE)


def bracken(w):
    """Fronds rooted at the wall below him, each arched outward, turning at the tips."""
    rng = np.random.default_rng(SEED)
    rm = D.Room(w)
    n = 0
    for d in D.scatter(rng, 700, 0.10):
        h = d @ Y
        if n >= 46 or h > -0.20 or (d @ Z > 0.35 and h > -0.72):
            continue
        out = W.unit(d - Y * h)
        out = W.unit(out - d * (out @ d))
        a = rng.uniform(-0.9, 0.9)
        out = out * math.cos(a) + np.cross(d, out) * math.sin(a)
        L = rng.uniform(300, 430)
        P = np.array([hold(d * (1145 - L * 0.80 * math.sin(1.5 * t)) + out * L * 0.62 * t * t, hi=1145) for t in np.linspace(0, 1, 13)])
        if not all(rm.free(q, 58, 8) for q in P[4::3]):
            continue
        w.part = "frond"
        w.rod(P, 15, 13, 40, W.BLUE, normal=lambda p: -W.unit(p))
        dom = VELVET if n % 3 else HORN
        for i in range(3, 13):
            z = W.unit(P[i] - P[i - 1])
            nrm = -W.unit(P[i])
            nrm = W.unit(nrm - z * (nrm @ z))
            s = np.cross(z, nrm)
            half = L * 0.36 * (1 - (i - 3) / 10.5) + 14
            for m in (-1, 1):
                g = W.unit(s * m + z * 0.42)
                for q in range(2):
                    w.plate(P[i] + g * half * (0.27 + 0.48 * q) - nrm * half * 0.10 * q, W.unit(nrm + s * m * 0.2), g, ((26 - 9 * q), 8, half * 0.45), dom)
        if n % 4 == 0:
            w.sow(P[6] - W.unit(P[6]) * 20, -W.unit(P[6]), W.LEDGE)
        rm.see()
        n += 1


def wood(w):
    """The edge of the wood he has walked out of: boughs let down all round him, the first leaves turning."""
    e = setting.Empty(w, Z, 640)
    way = lambda p: np.cross(Y, p) - Y * 380 + 260 * X * math.sin(p @ Y / 200)
    for k, L in enumerate(e.lines(20, way, 560, 125, 330)):
        setting.bough(w, L, W.BLUE, HIDE, VELVET, 20, seed=k)



def build(w):
    face(w)
    for m in (-1, 1):
        webs(w, antler(w, m))
    bracken(w)
    wood(w)
    B.first(w, "eye", "nostril", "ear")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, air=(430, 480))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    B.plots(w, W.LEDGE, 5, air=(640, 1080))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (Z * 1165 + Y * 40).tolist(), "target": (-Y * 40).tolist(), "fov": 108},
    "side": {"pos": (X * 780 + Z * 860 + Y * 160).tolist(), "target": (-Y * 80 - Z * 60).tolist(), "fov": 104},
    "face": {"pos": (Z * 1090 - Y * 230 + X * 330).tolist(), "target": (HC + LOOK * 160).tolist(), "fov": 84},
    "under": {"pos": (X * 430 + Y * 860 + Z * 560).tolist(), "target": (-Y * 160 - X * 130).tolist(), "fov": 98},
}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "ReindeerLichen", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Stag", "Time"), ("Stag", "Space"), ("Firefly", "Charge"), ("BarnOwl", "Mass"), ("LeafInsect", "Space"))]
HIVES = []
