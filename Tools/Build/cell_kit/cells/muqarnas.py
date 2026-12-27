"""Eight domes built from the inside out of little niches, tier hung below tier, with a point of stone hanging between every
two. Each tier closes in on the one before until only a star of sky is left at the top.
"""
import math

import numpy as np

import world as W

KEY = "muqarnas"
SEED = 227
NAME = "Honeycomb Domes"
DESCRIPTION = "Eight domes made of nothing but niches, tier hung below tier, with a drop of stone between every two. Dive through the star at the top, spiral down past a thousand hollows, and come out over a tiled floor."
ORIGIN = {
    "maker": "hung by wasps that build downward: each tier is begun from the points of the one above",
    "today": "Wasps in Paper Nest and hives lay flat combs; none builds a tier from another's points",
    "needs": "a hive that reads the hanging points of its last tier and starts the next one there",
}
D = np.array([W.unit(np.array(v, float)) for v in [(a, b, c) for a in (1, -1) for b in (1, -1) for c in (1, -1)]]) @ W.frame([0.31, 0.44, 0.84]).T
# each tier: how high, how wide, how many niches; the counts step down as an old mason's would
TIERS = ((566, 356, 16), (652, 338, 16), (738, 306, 16), (820, 264, 16), (896, 212, 12), (966, 156, 8), (1028, 104, 8))


def build(w):
    for i, d in enumerate(D):
        near = D[np.argsort(-(D @ d))[1]]
        u = W.unit(near - d * (near @ d))
        v = np.cross(d, u)
        team = lambda k: W.TEAMS[(i + k) % 3]
        for k, (h, r, many) in enumerate(TIERS):
            tall = (TIERS[k + 1][0] if k < 6 else 1070) - h
            r2 = TIERS[k + 1][1] if k < 6 else 100
            wide = math.tau * r / many
            deep = wide * 0.42
            panes = 4 if wide > 118 else 3 if wide > 90 else 2

            def wall(q, x, z):                                 # a point of hollow q: x across it 0 to 1, z up it 0 to 1
                f = math.tau * (q + 0.5 * (k % 2) + x - 0.5) / many
                back = r + (r2 - r) * z ** 2 + deep * math.sin(math.pi * x) ** 0.8 * (1 - 0.55 * z ** 2) + 9
                return d * (h + (tall - 10) * z) + (u * math.cos(f) + v * math.sin(f)) * back

            for q in range(many):
                f = math.tau * (q + 0.5 * (k % 2)) / many
                o = u * math.cos(f) + v * math.sin(f)
                w.part = "niche"                               # a hollow: a curved wall that leans in to a hood at the top
                for e in range(panes):
                    for lv in range(2):
                        x0, x1, z0, z1 = e / panes, (e + 1) / panes, lv / 2, (lv + 1) / 2
                        A, B, C, E = wall(q, x0, z0), wall(q, x1, z0), wall(q, x0, z1), wall(q, x1, z1)
                        across, up = (B + E - A - C) / 2, (C + E - A - B) / 2
                        n = W.unit(np.cross(across, up))
                        n = n if n @ o > 0 else -n
                        w.plate((A + B + C + E) / 4, n, up, (np.linalg.norm(across) * 0.84, 9, np.linalg.norm(up) * 0.88), team(k))
                w.part = "drop"                                # the point of stone that hangs between two hollows
                g = f + math.pi / many
                p = u * math.cos(g) + v * math.sin(g)
                for m in range(3):
                    z = 21 - 6 * m
                    w.plate(d * (h + 16 - m * 20) + p * (r - 12), p, d, (z, z, 18), W.BLUE if m < 2 else team(k + 1))
                if q % 4 == 2 and k in (1, 3, 5):
                    w.sow(d * (h + tall * 0.2) + o * (r + deep * 0.5), -o, (W.CLIMB, W.BASKET)[k // 2 % 2])
        w.part = "star"                                        # the star the light comes in by
        for q in range(16):
            f = math.tau * q / 16
            rr = 84 if q % 2 else 128
            r3 = 128 if q % 2 else 84
            a = u * math.cos(f) * rr + v * math.sin(f) * rr
            b = u * math.cos(f + math.tau / 16) * r3 + v * math.sin(f + math.tau / 16) * r3
            w.rod([d * 1084 + a, d * 1084 + b], 15, 15, 32, W.BLUE, normal=d)
        w.part = "rim"
        w.ring(d * 548, d, 372, 22, 17, 56, W.BLUE)
    w.part = "floor"                                           # tiles: an eight-pointed star under every dome
    for x in W.fibonacci(1250):
        dots = D @ x
        i = int(np.argmax(dots))
        d = D[i]
        near = D[np.argsort(-(D @ d))[1]]
        u = W.unit(near - d * (near @ d))
        q = x - d * dots[i]
        a = math.acos(np.clip(dots[i], -1, 1)) * 470
        f = math.atan2(q @ np.cross(d, u), q @ u)
        point = abs((f / (math.tau / 8)) % 1 - 0.5) * 2        # 1 on the points of the star, 0 between them
        edge = 92 + 92 * point
        o = W.unit(q) if a > 8 else u
        star = a < edge
        line = abs(a - edge) < 19
        w.plate(x * (478 if star else 468), x, o, (42, 10, 42), W.BLUE if line else W.TEAMS[(i + (0 if a < 60 else 1 if star else 2)) % 3])
        if line and int(a * 7) % 4 == 0:
            w.sow(x * 482, x, (W.BED, W.LEDGE)[int(a) % 2])


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


_a = D[0]
_b = D[int(np.argsort(-(D @ _a))[1])]
_s = np.cross(_a, W.unit(_b - _a * (_a @ _b)))
SHOTS = {
    "whole": {"azimuth": 24, "elevation": 22, "radius": 1010, "distance": 1.0, "centreOrigin": True, "fov": 48},
    "up": eye(_a * 548 + _s * 60, _a * 1060 - _s * 10, 100),
    "tier": eye(_a * 720 + _s * 150, _a * 800 - _s * 240, 92),
    "down": eye(_a * 1130 + _s * 30, _a * 500 - _s * 20, 94),
}
PARTS = {"nucleus": "Stargazers", "cytoplasm": ("Snowflake", "pillars"), "sky": "Nave"}
FLORA = [
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 0.6},
    {"species": "GhostBells", "element": "Space", "count": 9, "cap": 12, "sites": W.BASKET, "scale": 0.6},
    {"species": "TubeWorm", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.1},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Mass"), ("Flittermouse", "Time"), ("Harvestman", "Charge"), ("Wisp", "Space"), ("Beetle", "Time"))]
HIVES = []
