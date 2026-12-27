"""The face of a star: three arcades of glowing loops, three ropes flung between dark spots, on a floor combed by its own field.

Every arch is a line of force, so it has two feet and never ends in the air. In an arcade the low loops lie slantwise and the
high ones square across, as they do on the Sun, so each arcade is three tunnels, one inside another, that twist past
each other. The whole cell turns onto itself by thirds, one third to a team.
"""
import math

import numpy as np

import detail
import world as W

KEY = "flare"
SEED = 137
NAME = "Solar Flare"
DESCRIPTION = "The face of a star, combed by its own field. Race through tunnels of glowing loops, one inside another, then climb a twisted rope of fire from dark spot to dark spot."
ORIGIN = {
    "maker": "a nucleus so full of charge that its lines of force broke out through the floor, and loose prisms lined up along them",
    "today": "an element is a number a crystal carries and has no reach; a nucleus has no field",
    "needs": "a field between two charged places that loose prisms can feel, and settle along",
}
FLOOR = 450.0
X, Y, Z = np.eye(3)
AXES = (X, Y, Z)
SHELLS = ((0.145, 86, 0.62, 13), (0.30, 215, 0.36, 17), (0.50, 420, 0.12, 22))      # half width, height, slant, breadth
HALF = 0.56                                                             # an arcade reaches this far each way, in radians
SPOTS = [-a for a in AXES]


def turned(v, axis, a):
    return v * math.cos(a) + np.cross(axis, v) * math.sin(a) + axis * (axis @ v) * (1 - math.cos(a))


class Arcade:
    def __init__(self, k):
        self.k, self.c, self.a = k, AXES[k], W.unit(AXES[(k + 1) % 3] * 0.9 - AXES[(k + 2) % 3] * 0.45)
        self.pole = np.cross(self.c, self.a)
        self.own, self.next, self.last = W.TEAMS[k], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]

    def loop(self, s, shell, t):
        """The point t (0..1) along the loop that stands s radians along the arcade."""
        half, high, slant, _b = SHELLS[shell]
        d = turned(self.c, self.pole, s + 0.05 * math.sin(3 * s + self.k))
        across = turned(self.pole, d, slant)
        swell = 0.62 + 0.38 * math.cos(s / HALF * math.pi / 2) + 0.07 * math.sin(17 * s + 2 * shell)
        a = math.pi * t
        x = half * (0.80 + 0.20 * swell) * math.cos(a) * (1 + 0.16 * math.sin(a))
        return (d * math.cos(x) + across * math.sin(x)) * (FLOOR + 6 + high * swell * math.sin(a) ** 0.85)

    def lay(self, w):
        for shell, (half, _h, _sl, wide) in enumerate(SHELLS):
            count = (21, 23, 17)[shell]
            for i in range(count):
                s = HALF * (2 * (i + 0.5) / count - 1)
                path = [self.loop(s, shell, t) for t in np.linspace(0.0, 1.0, 40)]
                dom = (self.next, self.own, self.own)[shell]
                if shell == 2 and i % 4 == 3:
                    dom = self.last
                hot = lambda j, n, dom=dom, i=i: W.BLUE if i % 3 == 0 and abs(j - n / 2) < 1 else dom
                w.part = f"loop{shell}"
                mid = self.loop(s, shell, 0.5) * 0.45
                w.rod(path, wide, 5 + shell, (21, 29, 35)[shell], hot, normal=lambda c, m=mid: c - m, taper=lambda t: 0.72 + 0.5 * math.sin(math.pi * t))
                if shell == 2 and i % 2:                                 # rain that slides back down the high loops
                    w.part = "bead"
                    for j, t in enumerate((0.18, 0.27, 0.36, 0.66, 0.75, 0.84)):
                        c = self.loop(s + 0.033, 2, t)
                        go = self.loop(s + 0.033, 2, t + 0.01) - self.loop(s + 0.033, 2, t - 0.01)
                        w.add(c, W.frame(go, c), (8, 8, 19 - j % 3 * 3), W.BLUE if j % 2 else self.own)
            for side in (0.0, 1.0):                                       # the bright ribbon the feet stand in
                w.part = "ribbon"
                path = [W.unit(self.loop(s, shell, side)) * (FLOOR - 1) for s in np.linspace(-HALF - 0.04, HALF + 0.04, 50)]
                w.rod(path, 15, 5, 24, lambda j, n, d=(self.next, self.own, self.own)[shell]: d if j % 5 else W.BLUE, normal=lambda c: c)


def spot(w, k, r=0.27):
    """A dark spot: a well with a rim, and round it fine threads that lean as the field leaves the floor."""
    d = SPOTS[k]
    u, v = W.tangent_pair(d)
    own, other = W.TEAMS[k], W.TEAMS[(k + 2) % 3]
    p = lambda a, far, h: (d * math.cos(far) + (u * math.cos(a) + v * math.sin(a)) * math.sin(far)) * (FLOOR + h)
    w.part = "spot"
    for i in range(42):
        a = math.tau * i / 42
        L = 0.72 + 0.28 * abs(math.sin(i * 2.1))
        path = [p(a + 0.5 * t, 0.10 + (r * L - 0.10) * t, 34 * (1 - t) ** 2 + 5) for t in np.linspace(0, 1, 9)]
        w.rod(path, 11, 5, 23, other if i % 3 == 0 else own if i % 3 == 1 else W.BLUE, normal=lambda c: c + d * 100, taper=lambda t: 0.5 + 0.7 * t)
    for j, (far, h, n) in enumerate(((0.088, 48, 14), (0.074, 76, 12), (0.066, 106, 11))):
        w.ring(d * (FLOOR + h) * math.cos(far), d, (FLOOR + h) * math.sin(far), 20, 5, n, W.BLUE if j == 2 else own)


def rope(w, k):
    """A rope of fire from spot to spot: seven strands wound round nothing, wide enough to fly inside."""
    a, b = SPOTS[k], SPOTS[(k + 1) % 3]
    out = W.unit(-np.cross(a, b))                                        # it bows away from the straight way over
    own, other = W.TEAMS[k], W.TEAMS[(k + 1) % 3]

    def spine(t):
        x = 0.03 + 0.94 * t
        d = W.unit(a * math.cos(x * math.pi / 2) + b * math.sin(x * math.pi / 2) + out * (-0.34 * math.sin(math.pi * x)))
        return d * (FLOOR + 118 + 505 * math.sin(math.pi * t) ** 0.62)
    P = [spine(t) for t in np.linspace(0, 1, 120)]
    girth = lambda t: 34 + 50 * math.sin(math.pi * t) ** 1.3
    w.part = "rope"
    for i in range(9):
        path = []
        for j, c in enumerate(P):
            t = j / 119
            z = W.unit(P[min(119, j + 1)] - P[max(0, j - 1)])
            n = W.unit(c - z * (c @ z))
            f = math.tau * (i / 9 + 1.15 * t)
            path.append(c + (n * math.cos(f) + np.cross(z, n) * math.sin(f)) * girth(t))
        core = np.array(P)
        w.rod(path, 17, 6, 34, W.BLUE if i % 3 == 2 else own if i % 3 == 0 else other,
              normal=lambda c: c - core[((core - c) ** 2).sum(1).argmin()], taper=lambda t: 0.6 + 0.6 * math.sin(math.pi * t))
    w.part = "lick"                                                      # flames that peel off its back
    for i in range(11):
        t = 0.12 + 0.76 * i / 10
        c, z = spine(t), W.unit(spine(t + 0.01) - spine(t - 0.01))
        n = W.unit(c - z * (c @ z))
        s = 1 if i % 2 else -1
        q = np.cross(z, n) * s
        g = girth(t) + 12
        path = [c + n * (g * math.cos(0.8 * x) + 46 * x) + q * (g * math.sin(0.8 * x) + 62 * x * x) + z * 70 * x * x for x in np.linspace(0, 1, 8)]
        w.rod(path, 13, 5, 19, own if i % 3 else other, normal=n, taper=lambda x: 1.15 - 0.95 * x)


def pull(d):
    """The way the field runs along the floor at d: out of every arcade, into every spot, and wound a little on the way."""
    v = sum((a - d * (a @ d)) * (1.0 / (1.02 - b * (a @ d) * b)) * -b for a, b in [(a, 1) for a in AXES] + [(a, -1) for a in SPOTS])
    return W.unit(v + 0.55 * np.cross(d, v))


def filings(w):
    """The floor: threads that lie along the field, as iron filings do round a magnet, each a low arch of its own."""
    room = detail.Room(w)
    keep = lambda d: max(d @ s for s in SPOTS) > math.cos(0.24) or max(d @ a for a in AXES) > math.cos(0.05)
    for i, line in enumerate(detail.streams(pull, 0.074, 0.03, 22, 6, 2600, SEED, keep)):
        d = line[len(line) // 2]
        k = int(np.argmax([abs(d @ a) for a in AXES]))
        own = W.TEAMS[k if i % 5 else (k + 1) % 3]
        high = 4 + 15 * abs(math.sin(i * 2.3))
        n = len(line) - 1
        w.part = "filing"
        w.rod([p * (FLOOR + high * math.sin(math.pi * j / n)) for j, p in enumerate(line)], 17, 5, 31,
              lambda j, m, own=own: W.BLUE if i % 4 == 0 and j == m // 2 else own, normal=lambda c: c, taper=lambda t: 0.45 + 0.75 * math.sin(math.pi * t))
        up = d * (FLOOR + high)
        if i % 5 == 0 and room.free(up + d * 26, 14):
            w.sow(up + d * 6, d, W.BED if i % 2 else W.BASKET)
        elif i % 6 == 1:                                                 # spicules: jets as fine as grass
            w.part = "spicule"
            u, v = W.tangent_pair(d)
            for j in range(4):
                f = i + j * 1.7
                g = u * math.cos(f) + v * math.sin(f)
                tall = 46 + 44 * abs(math.sin(i * 1.3 + j))
                w.rod([up + d * (12 + tall * x) + g * (9 + 22 * x * x) for x in np.linspace(0, 1, 6)], 7, 4, 19, own if j % 2 else W.BLUE, normal=g, taper=lambda x: 1.2 - 0.9 * x)


def carpet(w):
    """Small loops of every size over the floor the arcades leave bare, each with its own slant."""
    rng = np.random.default_rng(SEED + 5)
    south = -W.unit(X + Y + Z)
    ok = lambda d: d @ south > 0.05 and d @ south < 0.93 and max(d @ s for s in SPOTS) < math.cos(0.36)
    for i, d in enumerate(detail.scatter(rng, 21, 0.30, ok)):
        k = int(np.argmin([d @ a for a in AXES]))
        u, v = W.tangent_pair(d)
        a = rng.uniform(0, math.pi)
        x, y = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
        half, high = rng.uniform(42, 74), rng.uniform(95, 260)
        w.part = "carpet"
        for j in range(5):
            o = j - 2
            path = [d * (FLOOR + 22 + high * (1 - 0.09 * o * o) * math.sin(math.pi * t) ** 0.8) + x * half * math.cos(math.pi * t) * (1 + 0.5 * math.sin(math.pi * t)) + y * (o * 21 + 26 * math.cos(math.pi * t))
                    for t in np.linspace(0, 1, 24)]
            mid = d * (FLOOR + 40)
            w.rod(path, 13, 5, 26, W.TEAMS[(k + (j == 2)) % 3] if j % 4 else W.BLUE, normal=lambda c, m=mid: c - m, taper=lambda t: 0.7 + 0.4 * math.sin(math.pi * t))


def burst(w):
    """Where the three ropes look down on one another the floor has blown open: the flare itself."""
    d = -W.unit(X + Y + Z)
    u, v = W.tangent_pair(d)
    w.part = "burst"
    for i in range(27):
        a = math.tau * i / 27
        g = u * math.cos(a) + v * math.sin(a)
        tall = (400, 230, 310)[i % 3] * (0.9 + 0.12 * math.sin(i * 1.7))
        f = lambda x: 0.55 * x + 0.35 * x ** 3
        path = [d * (FLOOR + 12 + tall * x * (1.25 - 0.5 * x ** 3)) + (g * math.cos(f(x)) + np.cross(d, g) * math.sin(f(x))) * (34 + 24 * x + 190 * x ** 2.6) for x in np.linspace(0, 1, 20)]
        w.rod(path, 14, 5, 26, W.TEAMS[(i // 3) % 3] if i % 9 else W.BLUE, normal=g, taper=lambda x: 0.7 + 0.7 * math.sin(math.pi * min(1, x * 1.15)) * (1 - 0.5 * x))


def build(w):
    A = [Arcade(k) for k in range(3)]
    for k in range(3):
        rope(w, k)
        spot(w, k)
    for a in A:
        a.lay(w)
    burst(w)
    carpet(w)
    filings(w)
    for a in A:
        for i in range(14):
            s = HALF * (2 * (i + 0.5) / 14 - 1)
            c = a.loop(s, 1 + i % 2, 0.5)
            w.sow(c * 1.02, W.unit(c), W.LEDGE if i % 2 else W.CLIMB)


def tunnel(k, s, shell, h, s2, h2, fov=88, side=0.5):
    a = Arcade(k)
    p = W.unit(a.loop(s, shell, side)) * (FLOOR + h)
    return {"pos": p.tolist(), "target": (W.unit(a.loop(s2, shell, 0.5)) * (FLOOR + h2)).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 20, "elevation": 30, "radius": 980, "distance": 1.0, "centreOrigin": True, "fov": 48},
    "arcade": tunnel(2, -0.86, 2, 330, 0.1, 190, 74),
    "tunnel": tunnel(0, -0.62, 1, 130, 0.25, 130),
    "rope": {"pos": (W.unit([-1, -0.12, 0.45]) * 760).tolist(), "target": (W.unit([-0.8, -0.8, 0.1]) * 830).tolist(), "fov": 86, "up": W.unit([-1, -0.12, 0.45]).tolist()},
    "burst": {"pos": (W.unit([-1, -0.62, -1.5]) * 900).tolist(), "target": (W.unit([-1, -1, -0.8]) * 640).tolist(), "fov": 84, "up": W.unit([-1, -0.62, -1.5]).tolist()},
}
PARTS = {"nucleus": "Linked", "membrane": "Potholers", "cytoplasm": ("Meteors", "rays"), "sky": "Volcanoes"}
FLORA = [
    {"species": "Anemone", "element": "Charge", "count": 12, "cap": 16, "sites": W.BED, "scale": 1.3},
    {"species": "Radiolarian", "element": "Space", "count": 6, "cap": 8, "sites": W.BASKET, "scale": 0.8},
    {"species": "Coral", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.2},
    {"species": "Frond", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Earthstar", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Charge"), ("Dragonfly", "Time"), ("Nettle", "Charge"), ("Salp", "Space"), ("Ray", "Mass"), ("Copepod", "Time"))]
HIVES = []
