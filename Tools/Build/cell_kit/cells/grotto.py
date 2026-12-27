"""Eight round rooms joined by passages, their walls covered in shells laid by hand: fans, snails, stars and sand
dollars, no two rooms in the same colours.
"""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "grotto"
SEED = 233
NAME = "Shell Grotto"
DESCRIPTION = "Eight round rooms joined by passages, every wall set with shells. There are fans, snails, stars and sand dollars. Circle a room close to the wall to read it, then take a passage to the next, set in other colours."
ORIGIN = {
    "maker": "decorated by carrier crabs, which glue what they find to the walls of their rooms",
    "today": "the world lays the shells; Crayfish live here but carry nothing",
    "needs": "a crab that picks up a fallen prism and sets it in a wall",
}
D = np.array([W.unit(np.array(v, float)) for v in [(a, b, c) for a in (1, -1) for b in (1, -1) for c in (1, -1)]]) @ W.frame([0.2, 0.62, 0.76]).T
FAR, ROOM, PASS = 806.0, 262.0, 92.0
STARTS = ((8, 880, 195),)                                      # eight pilots have room here, for one pearl and a few stones


def build(w):
    for i, d in enumerate(D):
        c = d * FAR
        near = [D[j] for j in np.argsort(-(D @ d))[1:4]]
        doors = [d, -d] + [W.unit(n * FAR - c) for n in near]
        gap = [0.47, 0.42] + [0.40] * 3                        # how wide each opening is, as an angle from its middle
        ground, shell, second = (W.TEAMS[(i + k) % 3] for k in range(3))
        shut = lambda x, more=0.0: all(math.acos(np.clip(x @ e, -1, 1)) > g + more for e, g in zip(doors, gap))
        put = lambda x, lift, up, size, colour: w.plate(c + x * (ROOM - lift), -x, up, size, colour)
        w.part = "wall"
        e1, e2 = W.tangent_pair(d)                             # courses round the room, set back behind the shells
        for k in range(18):
            lat = math.pi * (k + 0.5) / 18
            many = max(5, round(math.tau * (ROOM + 26) * math.sin(lat) / 50))
            for q in range(many):
                f = math.tau * (q + 0.5 * (k % 2)) / many
                o = e1 * math.cos(f) + e2 * math.sin(f)
                x = d * math.cos(lat) + o * math.sin(lat)
                if shut(x, 0.07):
                    put(x, -26, d * math.sin(lat) - o * math.cos(lat), (math.tau * (ROOM + 26) * math.sin(lat) / many * 0.9, 9, 45), ground)
        w.part = "sill"
        for e, g in zip(doors, gap):
            w.ring(c + e * ROOM * math.cos(g), e, ROOM * math.sin(g) + 6, 17, 20, round(math.tau * ROOM * math.sin(g) / 40), W.BLUE)
        spots = [x for x in W.fibonacci(30) if shut(x, 0.27)]
        for m, x in enumerate(spots):
            u, v = W.tangent_pair(x)
            spin = 2.4 * m
            u, v = u * math.cos(spin) + v * math.sin(spin), -u * math.sin(spin) + v * math.cos(spin)
            at = lambda a, b: W.unit(x + (u * a + v * b) / ROOM)
            way = lambda f: u * math.cos(f) + v * math.sin(f)
            kind = m % 4
            if kind == 0:                                      # a fan: ribs from a hinge, longer in the middle
                w.part = "fan"
                for q in range(9):
                    f = (q - 4) * 0.27
                    for k in range(3):
                        r = 38 + 32 * k + 8 * math.cos(f * 1.3) * k
                        y = way(f) * r - u * 56
                        put(at(y @ u, y @ v), 6 + 5 * k, way(f), (r * 0.25, 11, 29), shell)
                put(at(-48, 0), 8, u, (38, 14, 24), W.BLUE)
            elif kind == 1:                                    # a snail: one spiral, its pieces growing as it goes
                w.part = "snail"
                f = 0.0
                for q in range(30):
                    r = 9 * math.exp(0.145 * f)
                    s = 0.62 * r + 5
                    put(at(math.cos(f) * r, math.sin(f) * r), 10 + 8 * (1 - q / 30), way(f + 1.4), (s, 12, max(9, 0.46 * r + 5)), second)
                    f += (0.52 * r + 10) / r if r > 14 else 0.9
                    if r > 92:
                        break
            elif kind == 2:                                    # a star: five arms, thinning, with a bead at each joint
                w.part = "star"
                for q in range(5):
                    f = math.tau * q / 5
                    for k in range(4):
                        r = 26 + 26 * k
                        y = way(f + 0.09 * k) * r
                        put(at(y @ u, y @ v), 12 - 2 * k, way(f), (33 - 7 * k, 16 - 2 * k, 23), shell)
                put(at(0, 0), 14, u, (22, 18, 22), W.BLUE)
            else:                                              # a sand dollar: three rings of tiles and a five petalled mark
                w.part = "dollar"
                for k, n in ((1, 6), (2, 11), (3, 16)):
                    for q in range(n):
                        f = math.tau * (q + 0.5 * k) / n
                        y = way(f) * 27 * k
                        put(at(y @ u, y @ v), 7 - k, way(f), (math.tau * 27 * k / n * 0.88, 11, 24), W.BLUE if k == 1 else second)
            if m % 3 == 0:
                y = at(104, 50)
                if shut(y, 0.1):
                    w.sow(c + y * (ROOM - 4), -y, (W.CLIMB, W.BASKET, W.BED)[m // 3 % 3])
        w.part = "pearl"                                       # a pearl hung over the inner door, to circle
        for k, n in ((-1, 5), (0, 8), (1, 5)):
            w.ring(c + d * (40 + 17 * k), d, 26 if k == 0 else 15, 15, 15, n, W.BLUE if k else second)
        for n in near:                                         # passages, each shared by two rooms
            j = int(np.argmax(D @ n))
            if j < i:
                continue
            a, b = c, n * FAR
            go = W.unit(b - a)
            p0, p1 = a + go * (ROOM * math.cos(0.40) + 20), b - go * (ROOM * math.cos(0.40) + 20)
            count = round(np.linalg.norm(p1 - p0) / 47)
            u, v = W.unit(np.cross(go, d)), W.unit(np.cross(go, np.cross(go, d)))
            w.part = "passage"
            for k in range(count):
                p = p0 + (p1 - p0) * (k + 0.5) / count
                r = PASS + 9 * math.cos(math.tau * k / count)
                for q in range(12):
                    f = math.tau * (q + 0.5 * (k % 2)) / 12
                    o = u * math.cos(f) + v * math.sin(f)
                    if k == count // 2 and q in (2, 3, 4):
                        continue
                    w.plate(p + o * r, o, go, (math.tau * r / 12 * 0.9, 11, 42), W.BLUE if k == count // 2 else W.TEAMS[(i + j) % 3])
    w.part = "beach"                                           # the core is a beach: ripples of sand and a tide line of blue
    for x in W.fibonacci(900):
        s = x @ D[0] * 9 + 0.7 * math.sin(5 * (x @ D[1])) + 0.5 * math.sin(7 * (x @ D[2]))
        g = W.unit(D[0] - x * (x @ D[0])) if abs(x @ D[0]) < 0.99 else W.tangent_pair(x)[0]
        f = s % 1
        w.plate(x * (468 + 9 * math.sin(math.tau * f)), W.unit(x + g * 0.35 * math.cos(math.tau * f)), g, (43, 10, 43), W.BLUE if f < 0.16 else (W.GOLD, W.JADE, W.RUBY)[int(s) % 3])
        if 0.5 < f < 0.6:
            w.sow(x * 480, x, W.LEDGE)
    Q.open_lane(w, STARTS)


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


_a = D[0]
_n = D[int(np.argsort(-(D @ _a))[1])]
_g = W.unit(_n - _a)
_s = np.cross(_a, _g)
SHOTS = {
    "whole": {"azimuth": 24, "elevation": 22, "radius": 1010, "distance": 1.0, "centreOrigin": True, "fov": 48},
    "room": eye(_a * FAR - _g * 200 + _s * 20, _a * FAR + _g * 200 - _s * 60, 100),
    "wall": eye(_a * (FAR + 40) - _s * 10 + _g * 60, _a * (FAR - 20) + _s * 250 - _g * 60, 88),
    "passage": eye((_a + _n) / 2 * FAR - _g * 170, (_a + _n) / 2 * FAR + _g * 400, 92),
}
PARTS = {"nucleus": "Nautilus", "cytoplasm": ("Tideline", "clumps"), "sky": "Cavemouth"}
FLORA = [
    {"species": "Anemone", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 0.7},
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 0.6},
    {"species": "GhostBells", "element": "Space", "count": 7, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.1},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crayfish", "Mass"), ("Crayfish", "Time"), ("Olm", "Space"), ("FanWorm", "Time"), ("Copepod", "Charge"))]
HIVES = []
