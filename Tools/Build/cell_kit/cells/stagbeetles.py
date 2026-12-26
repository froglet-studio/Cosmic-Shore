"""Two stag beetles wrestling over the core: arched round it from both sides, jaws locked above it.

One has thrown its wing cases open and spread its hind wings to keep its balance; the other is dug in with its cases shut.
Between the two pairs of jaws is a window. Under each belly is a hall with three pairs of legs for pillars.
"""
import math

import numpy as np

import bodies as B
import detail as D
import world as W

KEY = "stagbeetles"
SEED = 73
NAME = "Stag Beetles"
DESCRIPTION = "Two armoured giants are wrestling for the core and neither will let go. Shoot the window between their locked jaws, then run the hall of legs under one belly and out beneath an open wing."
PARTS = {"nucleus": "Ribcage", "membrane": "Canopy", "cytoplasm": ("Samara", "clumps"),
         "sky": "Parting"}
ORIGIN = {
    "maker": "two living beetles in the middle of a fight that neither can win",
    "today": "creatures eat or flee each other (ECOSYSTEM 21); none wrestles its own kind",
    "needs": "a creature that locks jaws with a rival over a place it wants, and a loser that is thrown off and leaves",
}
TOP = W.unit(np.array([-0.24, 0.94, 0.25]))
_A, _S = W.tangent_pair(TOP)


class Beetle:
    def __init__(self, side, team, open_):
        self.go, self.team, self.open = _A * side, team, open_
        self.lean = _S * side * 0.16
        self.body = B.Body(self.line, [(0, 60), (0.05, 104), (0.14, 128), (0.20, 104), (0.24, 158), (0.40, 190), (0.45, 140), (0.52, 196), (0.72, 204), (0.88, 150), (1, 26)],
                           [(0, 38), (0.05, 60), (0.14, 74), (0.20, 58), (0.24, 82), (0.40, 104), (0.45, 80), (0.52, 122), (0.72, 142), (0.88, 104), (1, 18)])

    def line(self, s):
        a = 0.46 + 1.86 * s
        return B.over(TOP, self.go + self.lean * math.sin(3 * s), a, 742 + 62 * math.sin(math.pi * min(1, s * 1.1)) - 46 * max(0, 1 - s / 0.3))


def armour(w, b):
    t = b.team
    body = b.body
    w.part = "head"
    body.lay(w, 13, 38, lambda s, f, i, k: W.BLUE if i in (0, 12) else W.TEAMS[(t + (abs(f) > 1.9)) % 3], 8, first=0.0, last=0.185, stagger=0.5)
    w.part = "collar"                                            # the plate behind the head: one bold shield with a pale rim
    body.lay(w, 16, 42, lambda s, f, i, k: W.BLUE if i in (0, 1, 15) or abs(abs(f) - 1.62) < 0.13 else W.TEAMS[(t + 1 + (abs(f) > 1.7)) % 3], 9, first=0.215, last=0.425, stagger=0.5)
    w.part = "waist"
    body.lay(w, 3, 40, W.TEAMS[(t + 2) % 3], 7, first=0.43, last=0.475)
    w.part = "belly"                                             # hoops underneath, the length of the wing cases
    body.lay(w, 30, 44, lambda s, f, i, k: W.BLUE if i % 5 == 4 else W.TEAMS[(t + i // 5) % 3], 6, first=0.485, last=0.985, skip=lambda s, f, i, k: abs(f) < 1.72)
    if b.open:
        w.part = "back"                                          # what the cases had covered
        body.lay(w, 20, 40, lambda s, f, i, k: W.BLUE if i % 4 == 3 else W.TEAMS[(t + 1 + i // 4) % 3], 5, first=0.485, last=0.97, skip=lambda s, f, i, k: abs(f) > 1.62)
    cases(w, b)
    for m in (-1, 1):
        w.part = "eye"
        p, o = body.at(0.105, m * 1.45, 8), body.out(0.105, m * 1.45)
        for d in W.fibonacci(26):
            if np.dot(d, o) > -0.1:
                w.plate(p + d * 27, d, W.tangent_pair(d)[0], (14, 7, 14), W.BLUE if d @ o > 0.86 else W.TEAMS[(t + 2) % 3])
        w.part = "feeler"                                        # elbowed, with a comb at the end
        c, z, o, x = body.frame(0.05)
        q = body.at(0.05, m * 1.35, 4)
        P = [q, q + x * m * 80 - z * 40 + o * 30, q + x * m * 135 - z * 10 + o * 62, q + x * m * 215 - z * 110 + o * 60]
        w.rod(B.bezier(P, 18), 13, 12, 25, lambda k, n: W.TEAMS[(t + k // 3) % 3], normal=o)
        e = P[-1]
        for k in range(5):
            w.plate(e - z * 13 * k + x * m * 5 * k + o * 24, x, o - z * 0.3, (11, 6, 52 - 4 * k), W.BLUE if k % 2 else W.TEAMS[(t + 1) % 3])


def cases(w, b):
    """The wing cases: shut as a grooved dome, or lifted and swung out like doors."""
    body, t = b.body, b.team
    c, z, o, x = body.frame(0.49)
    for m in (-1, 1):
        hinge = body.at(0.49, m * 0.75, 6)

        def at(s, f, m=m, hinge=hinge):
            p = body.at(s, m * f, 15)
            if not b.open:
                return p
            v = p - hinge                                        # swing the case about its hinge, then lift it
            for ax, ang in ((o, -m * 1.02), (z, -m * 0.80)):
                v = v * math.cos(ang) + np.cross(ax, v) * math.sin(ang) + ax * np.dot(ax, v) * (1 - math.cos(ang))
            return hinge + v + o * 10
        w.part = "case"
        nu, nv = 26, 9
        for i in range(nu):
            for j in range(nv):
                s, f = 0.49 + 0.485 * (i + 0.5) / nu, 0.045 + 1.62 * (j + 0.5) / nv
                p = at(s, f)
                if np.linalg.norm(p) > 1130:
                    continue
                y, u = at(s + 0.485 / nu / 2, f) - at(s - 0.485 / nu / 2, f), at(s, f + 0.81 / nv) - at(s, f - 0.81 / nv)
                rim = i in (0, nu - 1) or j == nv - 1
                w.plate(p, np.cross(u, y) * m, y, (np.linalg.norm(u) * 0.84, 9, np.linalg.norm(y) * 0.90), W.BLUE if rim or j % 4 == 0 else W.TEAMS[(t + (j // 4) * 2 + (m > 0) * b.open) % 3])
                if i == 13 and j == 4:
                    w.sow(p + W.unit(np.cross(u, y) * m) * 14, np.cross(u, y) * m, W.LEDGE)
        if not b.open:
            continue
        w.part = "wing"                                          # the hind wing: long veins, a bent leading edge, clear panes
        root = body.at(0.53, m * 0.8, 22)
        far = W.unit(x * m * 1.0 + z * 0.10 + o * 0.10)

        def sail(u, v, root=root, far=far, m=m):
            chord = 290 * math.sin(math.pi * (0.10 + 0.84 * u)) ** 0.7
            p = root + far * (30 + 640 * u) + z * (chord * v - 50 * math.sin(math.pi * u)) + o * (62 * math.sin(math.pi * u * 0.9) - 235 * u * u + 16 * math.sin(7 * v + 4 * u))
            return p
        nu2, nv2 = 24, 10
        for i in range(nu2):
            for j in range(nv2):
                u, v = (i + 0.5) / nu2, (j + 0.5) / nv2
                p = sail(u, v)
                a, e = sail(u + 0.5 / nu2, v) - sail(u - 0.5 / nu2, v), sail(u, v + 0.5 / nv2) - sail(u, v - 0.5 / nv2)
                fan = int((j + i * 0.34)) % 4
                w.plate(p, np.cross(a, e), a, (np.linalg.norm(e) * 0.84, 4, np.linalg.norm(a) * 0.88), W.BLUE if j == 0 or fan == 0 else W.TEAMS[(t + (j + i // 3) // 4 + 1) % 3])


def jaws(w, b):
    """Antlers: a long inward bow with one great tooth, small teeth, and a forked tip. The points sting."""
    body, t = b.body, b.team
    c, z, o, x = body.frame(0.02)
    over_ = 1 if t == 0 else -1
    for m in (-1, 1):
        root = body.at(0.015, m * 1.25, 4)
        L = 470.0
        P = [root, root - z * L * 0.24 + x * m * 118 + o * 20, root - z * L * 0.66 + x * m * 150 + o * (30 + 34 * over_), root - z * L * 1.0 - x * m * 12 + o * (12 + 44 * over_)]
        C = B.bezier(P, 40)
        w.part = "jaw"
        for q in range(5):                                       # round in section, five faces
            ang = q * math.tau / 5
            rows = []
            for i, p in enumerate(C):
                g = W.unit(C[min(39, i + 1)] - C[max(0, i - 1)])
                n1 = W.unit(np.cross(g, x))
                n2 = np.cross(g, n1)
                r = 31 * (1 - 0.62 * i / 39)
                rows.append(p + (n1 * math.cos(ang) + n2 * math.sin(ang)) * r)
            mid = C
            w.rod(rows, 34, 9, 34, lambda k, n, q=q: W.BLUE if k % 5 == 4 else W.TEAMS[(t + (q > 2)) % 3], normal=lambda p, mid=mid: p - mid[np.argmin(((mid - p) ** 2).sum(1))], taper=lambda s: 1.05 - 0.62 * s)
        w.part = "tooth"
        for at_, size in ((0.30, 46), (0.44, 118), (0.60, 40), (0.70, 44), (0.80, 40), (0.985, 92)):
            i = int(at_ * 39)
            g = W.unit(C[min(39, i + 1)] - C[max(0, i - 1)])
            inn = W.unit(-x * m - g * np.dot(-x * m, g))
            if at_ > 0.95:
                inn = W.unit(g + x * m * 0.75)
            p = C[i] + inn * 24 * (1 - 0.5 * at_)
            w.rod([p, p + inn * size * 0.55 + g * 5, p + inn * size + g * 17], 20, 18, 23, W.BLUE if size < 60 else W.TEAMS[(t + 1) % 3],
                  kind=lambda k, n, size=size: W.DANGER if size > 60 and k >= n - 2 else W.PLAIN, normal=o, taper=lambda s: 1 - 0.55 * s)


def legs(w, b):
    body, t = b.body, b.team
    for i, s in enumerate((0.33, 0.50, 0.63)):
        for m in (-1, 1):
            c, z, o, x = body.frame(s)
            hip = body.at(s, m * 2.05, 2)
            lean = (-0.65, 0.25, 0.85)[i]
            foot = W.unit(c + x * m * (430 + 40 * i) + z * lean * 300) * 440
            knee = (hip + foot) / 2 + x * m * 118 + o * 118 + z * lean * 60
            w.part = "leg"
            for a, e, r0, r1 in ((hip, knee, 27, 21), (knee, foot * (505 / 440), 20, 13)):
                g = W.unit(e - a)
                e1 = W.unit(np.cross(g, z))
                e2 = np.cross(g, e1)
                L = np.linalg.norm(e - a)
                n = max(4, int(L / 32))
                for k in range(n):
                    u = (k + 0.5) / n
                    r = r0 + (r1 - r0) * u
                    for q in range(4):
                        v = e1 * math.cos(q * math.pi / 2 + 0.6) + e2 * math.sin(q * math.pi / 2 + 0.6)
                        w.plate(a + g * L * u + v * r, v, g, (r * 1.45, 7, L / n * 0.86), W.BLUE if k in (0, n - 1) else W.TEAMS[(t + i + (a is knee)) % 3])
                if a is knee:
                    w.part = "spur"
                    for k in range(5):
                        p = a + g * L * (0.25 + 0.15 * k) + e1 * m * r0
                        w.rod([p, p + (e1 * m + g * 0.5) * 21, p + (e1 * m + g * 0.9) * 40], 9, 9, 19, W.TEAMS[(t + 2) % 3], normal=e2)
                    w.part = "leg"
            w.part = "toe"
            d = W.unit(foot)
            for h in (-1, 1):
                v = W.unit(x * m + z * h * 0.9)
                w.rod([d * 498, d * 470 + v * 34, d * 440 + v * 70], 12, 11, 24, W.BLUE, normal=d)
            w.sow(d * 446 + x * m * 60, d, W.CLIMB)


def bark(w):
    """The log they fight on: furrows of long bark plates, split at the ends, with beetle-bored holes between."""
    rng = np.random.default_rng(SEED)
    holes = D.scatter(rng, 17, 0.52)
    w.part = "bore"
    for i, d in enumerate(holes):
        w.ring(d * 440, d, 30, 15, 11, 10, lambda k, n, i=i: W.TEAMS[(i + (k > 4)) % 3], face="axis")
        w.ring(d * 447, d, 47, 9, 8, 14, W.BLUE, face="axis")
        w.sow(d * 440, d, (W.BED, W.BASKET)[i % 2])
    w.part = "bark"
    for k, line in enumerate(D.streams(D.wander(SEED + 2, 1.1), 0.092, step=0.05, seed=SEED)):
        line = np.array(line)
        for j in range(0, len(line) - 1):
            d = W.unit(line[j])
            if min(np.linalg.norm(d - h) for h in holes) < 0.145:
                continue
            run = (j + k * 3) % 8
            if run == 7:
                continue                                         # the splits between one plate and the next
            hump = math.sin(math.pi * (run + 0.7) / 7.4)
            across = np.cross(d, W.unit(line[j + 1] - line[j]))
            w.plate(d * (434 + 13 * hump), d + across * 0.30 * (-1) ** k, line[j + 1] - line[j], (12 + 21 * hump, 9, 20), W.BLUE if run == 0 else W.TEAMS[(k // 2) % 3])
    w.part = "chip"                                              # splinters thrown up by the feet
    for k in range(120):
        p = W.fibonacci(120)[k] * rng.uniform(500, 640)
        w.plate(p, rng.normal(size=3), rng.normal(size=3), (9, 5, 27), W.TEAMS[k * 3 // 120])


def leaves(w):
    """Oak leaves shaken loose by the fight, each lobed and veined, turning as they fall."""
    w.part = "leaf"
    rng = np.random.default_rng(SEED + 5)
    clear = [(b.body.at(s, 0, -40), 300) for b in PAIR for s in np.linspace(0, 1, 14)]
    n = 0
    for d in W.fibonacci(64):
        c = d * rng.uniform(690, 985)
        if min(np.linalg.norm(c - p) - g for p, g in clear) < 45 or n >= 17:
            continue
        z = W.unit(rng.normal(size=3))
        x, _y = W.tangent_pair(z)
        up = np.cross(z, x)
        size = (1.0, 1.35, 0.8)[n % 3]
        for i in range(11):
            t = (i + 0.5) / 11
            q = c + z * (t - 0.5) * 210 * size + up * 34 * math.sin(2.6 * t + n) * size
            w.plate(q, up, z, (8 * size, 7, 17 * size), W.BLUE)
            half = 74 * size * math.sin(math.pi * (0.10 + 0.86 * t)) ** 0.7 * (1.0 if i % 3 == 1 else 0.60)
            m_ = max(1, int(half / (21 * size)))
            for h in (-1, 1):
                for k in range(m_):
                    g = 6 * size + (k + 0.5) / m_ * half
                    w.plate(q + x * h * g + up * 0.0032 * g * g / size + z * g * 0.30, up - x * h * 0.006 * g, x * h + z * 0.30, (15.5 * size, 4, half / m_ * 0.86), W.TEAMS[(n + (k == m_ - 1)) % 3])
        w.sow(c + up * 26, up, (W.WATER, W.BASKET)[n % 2])
        n += 1


PAIR = (Beetle(1, 0, False), Beetle(-1, 1, True))


def build(w):
    first = 0
    for b in PAIR:
        first = first or len(w.c) * (b is PAIR[1])
        armour(w, b)
        jaws(w, b)
        legs(w, b)
    bark(w)
    leaves(w)
    log, one, two = W.TEAMS
    rival = lambda _at, i: one if i < first else two             # each beetle in one colour, so the fight is between two things
    D.paint(w, bark=log, bore=log, chip=log, leaf=log,
            **{part: rival for part in ("head", "collar", "waist", "belly", "back", "eye", "feeler", "case", "wing", "jaw", "tooth", "leg", "spur")})
    B.first(w, "tooth", "toe")
    B.plots(w, W.BED, 10, ('bark',), apart=95)
    B.plots(w, W.CLIMB, 8, ('bark',), apart=95)
    B.plots(w, W.LEDGE, 8, ('case', 'collar'), apart=95)


SHOTS = {
    "whole": {"pos": (_S * 1950 + TOP * 900 + _A * 350).tolist(), "target": (TOP * 60).tolist(), "fov": 58},
    "jaws": {"pos": (TOP * 1130 + _S * 620).tolist(), "target": (TOP * 730).tolist(), "fov": 74},
    "hall": {"pos": B.over(TOP, _A, 1.98, 560).tolist(), "target": B.over(TOP, _A, 1.1, 600).tolist(), "fov": 95},
    "wing": {"pos": (-_A * 1250 + _S * 900 + TOP * 350).tolist(), "target": (-_A * 700 + TOP * 60).tolist(), "fov": 72},
}
FLORA = [
    {"species": "ShelfStair", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Morel", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.8},
    {"species": "MossCampion", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.8},
    {"species": "MapLichen", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "BeardLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Beetle", "Charge"), ("Weaver", "Time"), ("Dragonfly", "Space"), ("Wisp", "Time"), ("Spore", "Time"))]
HIVES = []
