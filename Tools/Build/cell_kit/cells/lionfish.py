"""One lionfish arched over the core, its two fins spread round it until the rays nearly meet on the far side.

Everything on it is a band: the body, the fins, the ray of every fin. The dorsal spines stand clear of each other and
sting. Under the fins, where a lionfish herds what it eats, a shoal of glass fish has run out of places to go.
"""
import math

import numpy as np

import bodies as B
import detail as D
import world as W

KEY = "lionfish"
SEED = 71
NAME = "Lionfish"
DESCRIPTION = "A banded hunter hangs over the core with its fins spread wide. Slalom the rays, skim the stripes of its side, and keep clear of the tall spines on its back."
PARTS = {"nucleus": "Seahorses", "membrane": "Netting", "cytoplasm": ("Copepod", "clumps"),
         "sky": "Veil"}
ORIGIN = {
    "maker": "a living lionfish, holding the shoal at the core between its two fins",
    "today": "a predator chases one prey at a time (ECOSYSTEM 21); none corners a shoal",
    "needs": "a hunter that spreads its fins to pen small creatures against the core, then takes them slowly",
}
TOP = W.unit(np.array([0.20, 0.93, -0.30]))
_A, _S = W.tangent_pair(TOP)                                     # _A: where it looks


def line(s):
    a = 1.02 - 2.12 * s
    return B.over(TOP, _A if a > 0 else -_A, abs(a), 742 + 26 * math.sin(math.pi * s))


FISH = B.Body(line, [(0, 30), (0.05, 70), (0.16, 122), (0.34, 138), (0.55, 104), (0.78, 50), (0.90, 27), (1, 24)],
              [(0, 34), (0.05, 92), (0.16, 176), (0.34, 214), (0.55, 176), (0.78, 88), (0.90, 50), (1, 58)])


def band(s):
    """Broad bands and narrow ones in pairs, closer together toward the tail."""
    x = 11.5 * s ** 0.86
    k, f = int(x), x % 1
    return W.BLUE if f > 0.80 else W.TEAMS[k % 3] if f < 0.56 else W.TEAMS[(k + 1) % 3]


def body(w):
    w.part = "side"
    FISH.lay(w, 66, 40, lambda s, f, i, k: band(s + 0.012 * math.cos(2 * f)), first=0.015, last=0.985, stagger=0.5,
             skip=lambda s, f, i, k: s < 0.05 and abs(f) > 2.2)
    w.part = "face"
    for m in (-1, 1):                                            # eyes with a stripe through them, and frilled tentacles
        p, o = FISH.at(0.115, m * 0.95, 9), FISH.out(0.115, m * 0.95)
        for r, dom, n in ((34, W.TEAMS[1 + (m > 0)], 12), (20, W.BLUE, 8)):
            w.ring(p + o * (34 - r) * 0.5, o, r, 12, 8, n, dom, face="axis")
        w.add(p + o * 14, W.frame(o, TOP), (18, 18, 18), W.TEAMS[0])
        for s, f, L in ((0.075, 0.62, 150), (0.03, 1.5, 95), (0.05, 2.0, 80)):
            q, d = FISH.at(s, m * f, 5), W.unit(FISH.out(s, m * f) - FISH.frame(s)[1] * 0.35)
            w.rod(B.bezier([q, q + d * L * 0.6, q + d * L + FISH.frame(s)[1] * 40], 9), 15, 6, 21, lambda k, n: W.TEAMS[k % 3] if k % 2 else W.BLUE,
                  taper=lambda t: 1 - 0.5 * t)
    for k in range(9):                                           # the jaw, half open
        a = (k + 0.5) / 9 * math.pi - math.pi / 2
        c, z, o, b = FISH.frame(0.03)
        w.plate(c - o * (54 + 26 * math.cos(a)) + b * 58 * math.sin(a) - z * (46 * math.cos(a) + 8), o + z * 0.3, b * math.cos(a) + z * math.sin(a), (30, 7, 21), W.TEAMS[(k // 3) % 3])


def ray(w, P, wide, bands, turn, danger=0, normal=None):
    """One fin ray: a banded strap that thins toward its end."""
    P = np.asarray(P)
    w.rod(P, wide, 9, 29, lambda k, n: W.BLUE if (k * bands // n) % 2 else W.TEAMS[(turn + k * bands // n // 2) % 3],
          kind=lambda k, n: W.DANGER if k >= n - danger else W.PLAIN, normal=(lambda p: p) if normal is None else normal, taper=lambda t: 1.0 - 0.62 * t)


def fans(w):
    """The two great fins: fifteen rays a side, joined by skin near the body and loose beyond it."""
    for m in (-1, 1):
        root = FISH.at(0.30, m * 1.95, 4)
        d0 = W.unit(root)
        side = W.unit(_S * m * np.sign(np.dot(FISH.frame(0.3)[3], _S)))
        rays = []
        for k in range(15):
            u = k / 14
            a = -1.18 + 2.36 * u                                 # from forward to back
            go = side * math.cos(a) - _A * math.sin(a) - TOP * 0.25
            reach = 1.62 + 0.38 * math.sin(math.pi * u) - 0.10 * (k % 2)
            sway = 0.12 * math.sin(k * 1.9)

            def at(t, go=go, reach=reach, sway=sway, u=u):
                r0 = np.linalg.norm(root)
                r = r0 + (900 - r0) * math.sin(math.pi * min(1, t * 1.1)) ** 0.8 * (0.55 + 0.45 * math.sin(math.pi * u)) + 70 * t * t
                g = go + np.cross(d0, go) * (sway * t + 0.22 * (u - 0.5) * t)
                return B.over(d0, g, 0.05 + reach * t, r)
            rays.append(at)
            w.part = "ray"
            ray(w, [at(t) for t in np.linspace(0.02, 1, 60)], 25, 15, k)
            w.part = "flag"                                      # the feathered end every ray carries
            for t in np.linspace(0.66, 0.97, 6):
                p, q = at(t), at(t + 0.02)
                z = W.unit(q - p)
                x = np.cross(z, W.unit(p))
                for b in (-1, 1):
                    w.plate(p + x * b * 25 + z * 9, p, z + x * b * 0.8, (13, 4, 36), W.TEAMS[(k + (b > 0)) % 3])
            if k % 3 == 1:
                w.sow(at(0.62) * 1.02, W.unit(at(0.62)), W.LEDGE)
        w.part = "web"
        for k in range(14):
            web = 0.40 - 0.08 * (k % 2)
            n = 11
            for j in range(1, n):
                t = 0.02 + web * (j + 0.5) / n
                dt = web * 0.5 / n
                a, b = rays[k](t), rays[k + 1](t)
                gap = np.linalg.norm(b - a)
                if gap < 34:
                    continue
                y = (rays[k](t + dt) + rays[k + 1](t + dt) - rays[k](t - dt) - rays[k + 1](t - dt)) / 2
                p = (a + b) / 2 * 0.992
                parts = 2 if gap > 95 else 1
                for h in range(parts):
                    q = p + (b - a) * ((h + 0.5) / parts - 0.5) * (1 - 30 / gap)
                    w.plate(q, np.cross(b - a, y), y, ((gap - 30) / parts * 0.88, 4, np.linalg.norm(y) * 0.86),
                            W.BLUE if j % 4 == 3 else W.TEAMS[(j // 4 + k // 5) % 3])


def spines(w):
    w.part = "spine"
    for k in range(13):                                          # the dorsal spines: each its own mast, with a pennant behind it
        s = 0.17 + 0.043 * k
        c, z, o, b = FISH.frame(s)
        L = 235 * math.sin(math.pi * (0.24 + 0.60 * k / 12)) + 20
        p = FISH.at(s, 0, 2)
        P = B.bezier([p, p + o * L * 0.6 + b * 16 * (-1) ** k, p + o * L + z * 74 + b * 34 * (-1) ** k], 14)
        ray(w, P, 21, 7, k, danger=3, normal=b)
        for j in range(4):
            q = P[1 + 2 * j]
            w.plate(q + z * 21, b, P[2 + 2 * j] - q + z * 6, (24 - 4 * j, 4, 27), W.TEAMS[(k + j) % 3])
    w.part = "fin"                                               # the soft fins behind, and the tail
    end, z, o, b = FISH.frame(0.985)
    for name, n, base, spread, L in (("tail", 13, None, 1.25, 285), ("back", 9, 0.76, 0.55, 210), ("anal", 8, 0.74, 0.55, 200)):
        for k in range(n):
            a = (k / (n - 1) - 0.5) * 2 * spread
            if base is None:
                p, d = end + o * 44 * a, W.unit(z * math.cos(a) + o * math.sin(a))
            else:
                s = base + 0.012 * k
                sg = 1 if name == "back" else -1
                c, z1, o1, b1 = FISH.frame(s)
                p, d = FISH.at(s, 0 if sg > 0 else math.pi, 2), W.unit(o1 * sg + z1 * (0.55 + 0.9 * k / n))
            far = L * (0.86 + 0.14 * math.cos(2 * a))
            P = B.bezier([p, p + d * far * 0.6, p + d * far + b * 40 * math.sin(k * 0.9)], 12)
            ray(w, P, 21, 8, k // 2, normal=b)
    for m in (-1, 1):                                            # the two dark sails under the belly
        c, z, o, b = FISH.frame(0.40)
        p = FISH.at(0.40, m * 2.75, 2)
        for k in range(6):
            d = W.unit(-o * 0.34 + z * (0.45 + 0.16 * k) + b * m * (0.55 - 0.05 * k))
            P = [p + d * t * (215 - 9 * k) + W.unit(p) * 34 * math.sin(math.pi * t) for t in np.linspace(0, 1, 12)]
            ray(w, P, 23, 5, k // 2 + 1, normal=o)


def shoal(w):
    """The glass fish, packed into the last open water on the far side of the core."""
    w.part = "glassfish"
    rng = np.random.default_rng(SEED)
    way = -TOP
    placed = []
    for _ in range(6000):
        d = W.unit(way + rng.normal(0, 0.44, 3))
        r = rng.uniform(505, 790)
        p = d * r
        if any(np.linalg.norm(p - q) < 58 for q in placed):
            continue
        placed.append(p)
        if len(placed) == 170:
            break
    for i, p in enumerate(placed):
        d = W.unit(p)
        go = W.unit(np.cross(d, way) + 0.55 * np.cross(d, _A) + 0.3 * rng.normal(size=3))
        b = np.cross(go, d)
        k = int(3 * (math.atan2(np.dot(d, _A), np.dot(d, _S)) + math.pi) / math.tau) % 3
        w.plate(p, b, go, (20, 9, 38), W.TEAMS[k])
        w.plate(p - go * 28, b, go, (11, 5, 14), W.BLUE)
        for m in (-1, 1):
            w.plate(p - go * 42 + d * 8 * m, b, -go + d * 0.7 * m, (7, 4, 18), W.TEAMS[k])


def reef(w):
    """Cabbage coral: whorls of upright leaves, each a spiral that opens outward."""
    w.part = "whorl"
    rng = np.random.default_rng(SEED + 1)
    spots = D.scatter(rng, 40, 0.40)
    for i, d in enumerate(spots):
        x, y = W.tangent_pair(d)
        big = (1.0, 0.72, 1.25)[i % 3]
        n = int(26 * big)
        for k in range(n):
            t = k / n
            a = 2.2 * math.tau * t ** 0.72 + i
            r = (14 + 74 * t) * big
            v = x * math.cos(a) + y * math.sin(a)
            p = W.unit(d * 440 + v * r) * (447 + 15 * t * big)
            w.plate(p, v + d * 0.25, d + v * 0.45, ((10 + 13 * t) * big, 5, (23 + 17 * t) * big), W.BLUE if k % 6 == 5 else W.TEAMS[(i + (t > 0.5)) % 3])
        w.sow(d * 444, d, (W.CLIMB, W.BED)[i % 2])
    w.part = "bubble"                                            # breath caught under the fins
    for k in range(90):
        t = (k + 0.5) / 90
        a = 5.1 * math.tau * t
        p = (_A * math.cos(a) + _S * math.sin(a)) * (560 + 190 * math.sin(3.1 * a)) + TOP * (-420 + 760 * t)
        if 490 < np.linalg.norm(p) < 690:
            s = 9 + 7 * (k % 3)
            w.add(p, W.frame(W.unit(p), _A), (s, s, s), W.BLUE if k % 3 == 0 else W.TEAMS[(k // 9) % 3])
    for d in W.fibonacci(14):
        w.sow(d * 600, d, (W.BASKET, W.WATER)[int(d[1] > 0)])


def build(w):
    body(w)
    spines(w)
    fans(w)
    reef(w)
    shoal(w)
    B.plots(w, W.CLIMB, 12, ('whorl',), apart=95)
    B.plots(w, W.BASKET, 4, air=(560, 700))
    a, b, c = W.TEAMS
    D.paint(w, side=c, flag=c, fin=c, ray=b, web=b, spine=c, whorl=a, glassfish=a, bubble=a)


SHOTS = {
    "whole": {"pos": (_A * 1450 + _S * 1250 + TOP * 1000).tolist(), "target": (TOP * 60).tolist(), "fov": 60},
    "rays": {"pos": (_S * 930 + _A * 420 - TOP * 330).tolist(), "target": (_S * 560 - _A * 300 + TOP * 160).tolist(), "fov": 86},
    "shoal": {"pos": (-TOP * 560 + _A * 640).tolist(), "target": (-TOP * 620 - _A * 100 + _S * 90).tolist(), "fov": 86},
    "eye": {"pos": (_A * 1160 + _S * 330 + TOP * 420).tolist(), "target": FISH.at(0.2, 0.6).tolist(), "fov": 62},
}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.7},
    {"species": "BrainCoral", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Radiolarian", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.7},
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "BeardLichen", "element": "Time", "count": 5, "cap": 6, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Time"), ("Firefish", "Space"), ("Firefish", "Charge"), ("QuadFish", "Time"), ("Glasscud", "Charge"), ("Clawfish", "Mass"), ("Brittlestar", "Time"))]
HIVES = []
