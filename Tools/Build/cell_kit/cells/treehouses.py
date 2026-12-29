"""Somebody lives up here: round houses built round the trunks of eight great trees, and no path on the ground at all.

Each house hugs its tree, with the trunk coming up through the floor and out through the roof. Stairs wind from one landing
to the next, bridges sag from tree to tree, and lamps hang under every eave because the wood is dark by afternoon.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "treehouses"
SEED = 641
NAME = "Treehouses"
DESCRIPTION = "A village that never touches the ground. Round houses built round great trunks, with winding stairs, sagging bridges and lamps under the eaves. Fly in at a window and out by the door."
ORIGIN = {
    "maker": "people who liked the trees enough to move in with them",
    "today": "a pilot builds walls, and never a room",
    "needs": "a house that grows a storey when crystals are brought to it, and lights its lamps for its own team",
}
N = 10


def lamp(w, p, d, dom, L=30):
    w.part = "cord"
    w.plate(p - d * L / 2, T.round_about(d, 0), d, (3.5, 3.5, L * 0.9), dom)
    c = p - d * (L + 15)
    w.part = "lamp"
    for i in range(6):
        o = T.round_about(d, i * math.tau / 6)
        w.plate(c + o * 11, o, d, (9.5, 4, 22), W.BLUE)
    w.plate(c + d * 14, d, T.round_about(d, 0), (19, 4, 19), dom)
    w.plate(c - d * 14, d, T.round_about(d, 0), (13, 4, 13), dom)


def house(w, axis, d, h, R, tall, dom, roof, door, k):
    """A round room with the tree up the middle: floor, wall with windows, shingled cone, eave, landing with a rail."""
    c = axis(h)
    x = T.round_about(d, 0.0)
    y = np.cross(d, x)
    o_ = lambda a: x * math.cos(a) + y * math.sin(a)
    D = R + 44                                                  # the landing reaches past the wall
    w.part = "floor"
    for r, m in ((R * 0.50, 9), (R * 0.82, 14), (R * 1.14, 20), (D - 12, 26)):
        for i in range(m):
            o = o_((i + 0.5 * (m % 2)) * math.tau / m)
            w.plate(c + o * r, d, np.cross(o, d), (R * 0.29, 7, r * math.tau / m * 0.90), dom)
    w.part = "strut"
    for i in range(8):
        o = o_(i * math.tau / 8)
        a, b = c - d * 96 + o * 44, c - d * 9 + o * (D - 26)
        w.rod([a, (a + b) / 2, b], 11, 9, 50, dom, normal=d)
    w.part = "wall"
    n, rows = 16, 5
    s = tall / rows
    for r in range(rows):
        for i in range(n):
            a = (i + 0.5) * math.tau / n
            near = abs((a - door + math.pi) % math.tau - math.pi)
            if near < 0.40 and r < 4:
                continue
            if r in (2, 3) and i % 4 == int(door * 3) % 4 and near > 0.6:
                continue                                        # a window
            o = o_(a)
            w.plate(c + o * R + d * (6 + s * (r + 0.5)), o, np.cross(o, d), (s * 0.90, 9, R * math.tau / n * 0.93), dom)
    w.part = "roof"
    tiers = 7
    for r in range(tiers):
        t = r / (tiers - 1)
        q = (R + 34) * (1 - t) + 40 * t
        m = max(9, int(q * math.tau / 34))
        for i in range(m):
            o = o_((i + 0.5 * (r % 2)) * math.tau / m)
            g = W.unit(-d * 0.74 + o * 0.68)
            w.plate(c + o * q + d * (tall + 2 + (R * 0.98) * t), np.cross(np.cross(g, d + 0.01 * o), g) * -1, g, (q * math.tau / m * 0.90, 5.5, R * 0.235), roof)
    w.part = "rail"
    m = 26
    for i in range(m):
        a = i * math.tau / m
        if abs((a - door + math.pi) % math.tau - math.pi) < 0.2:
            continue
        o = o_(a)
        w.plate(c + o * (D - 5) + d * 17, o, d, (5, 5, 25), dom)
        o2 = o_(a + math.pi / m)
        w.plate(c + o2 * (D - 5) + d * 33, d, np.cross(o2, d), (8, 5, D * math.tau / m * 0.94), roof)
    for i in range(6):
        lamp(w, c + o_(i * math.tau / 6 + door + 0.5) * (R + 24) + d * (tall - 7), d, roof, 20)
    return c, D


def build(w):
    feet = T.spread(N, 641, jitter=0.25)
    decks = []
    for i, d in enumerate(feet):
        wood = W.TEAMS[i % 3]
        x = T.round_about(d, 0.0)
        y = np.cross(d, x)
        lean = T.round_about(d, i * 2.0)
        axis = lambda h: d * (T.FLOOR + h) + lean * 26 * math.sin(h * 0.006 + i)
        w.part = "trunk"
        T.stem(w, [axis(h) for h in np.linspace(4, 610, 30)], lambda t: 38 - 12 * t + 30 * math.exp(-14 * t), 8, 42, wood, thick=9, stagger=0.5, furrow=0.10)
        w.part = "root"
        for z in range(6):
            o = T.round_about(d, z * math.tau / 6 + i)
            w.rod([T.ground(d, o, 62 + 24 * v, 30 - 5 * v) for v in range(5)], 24, 19, 30, wood, normal=W.unit, taper=lambda t: 1.1 - 0.6 * t)
        h1, h2 = 170 + 34 * math.sin(i * 2.3), 395 + 20 * math.sin(i * 1.7)
        door = i * 1.7
        home, roof = T.after(wood), T.after(wood, 2)
        c1, D1 = house(w, axis, d, h1, 86, 78, home, roof, door, i)
        c2, D2 = house(w, axis, d, h2, 66, 66, home, roof, door + 2.2, i + 1)
        decks.append((d, c1, D1, h1, home, roof, x, y))
        w.part = "stair"
        z, h = 0, 20.0
        while h < h2 - 16:                                      # one stair winds up outside the lower house to the upper
            t = h / h2
            r = 66 + 82 * math.exp(-((h - h1 - 40) / 88) ** 4)
            a = door + 0.7 + z
            o = x * math.cos(a) + y * math.sin(a)
            p = axis(h) + o * r
            w.plate(p, d, o, (19, 6, 38), roof)
            if h > 45:
                w.plate(p + o * 18 + d * 16, o, d, (4, 4, 24), roof)
            z += 23.0 / r
            h += 8.2
        rng = np.random.default_rng(1100 + i)
        goals = []
        for v in range(44):
            a, q = v * 2.39996, 205 * math.sqrt((v + 0.5) / 44)
            g = axis(655 - 0.25 * q + 24 * math.sin(v * 1.9)) + (x * math.cos(a) + y * math.sin(a)) * q
            goals.append(W.unit(g) * min(1122, np.linalg.norm(g)))
        tree = T.reach(rng, [axis(585), axis(610)], goals, 38, kill=1.1, hold=0.35)
        w.part = "bough"
        T.limbs(w, tree, lambda q: 7.5 + 3.2 * q ** 0.52, wood)
        w.part = "leaf"
        for v, (e, g) in enumerate(T.ends(tree)):
            for u in range(4):
                b = W.unit(T.round_about(d, u * math.pi / 2 + v) + d * 0.2 * math.sin(v))
                w.plate(e + b * 22, W.unit(d - b * 0.3), b, (20, 4, 33), wood)
        for v in range(3):
            b = T.ground(d, T.round_about(d, v * math.tau / 3 + i), 190, 2)
            w.sow(b, b, W.BED)
        w.sow(c1 - d * 14 + x * 70, -d, W.LEDGE)
    done = set()
    for i, (d, c, D, h, dom, roof, x, y) in enumerate(decks):   # bridges, each to the nearest trees
        for j in sorted(range(N), key=lambda j: -float(decks[j][0] @ d))[1:4]:
            if (min(i, j), max(i, j)) in done:
                continue
            done.add((min(i, j), max(i, j)))
            e, c2, D2, h2 = decks[j][:4]
            a = c + W.unit(np.cross(np.cross(d, e), d)) * (D + 10)
            b = c2 + W.unit(np.cross(np.cross(e, d), e)) * (D2 + 10)
            ang = math.acos(np.clip(W.unit(a) @ W.unit(b), -1, 1))
            if ang < 0.12:
                continue
            ra, rb = np.linalg.norm(a), np.linalg.norm(b)
            u, v = W.unit(a), W.unit(b)
            f = lambda t: W.unit(u * math.sin((1 - t) * ang) + v * math.sin(t * ang)) * max(436, ra + (rb - ra) * t - 46 * math.sin(math.pi * t))
            path = W.resample([f(t) for t in np.linspace(0, 1, 60)], 17)
            s = W.unit(np.cross(u, v))
            m = len(path) - 1
            for z in range(m + 1):
                p = path[z]
                up = W.unit(p)
                w.part = "plank"
                w.plate(p, up, s, (12.5, 5, 46), dom)
                if z % 3 == 1:
                    for q in (-1, 1):
                        w.part = "cord"
                        w.plate(p + s * q * 27 + up * 18, s, up, (4, 4, 30), roof)
            for q in (-1, 1):
                w.part = "cord"
                w.rod([p + s * q * 27 + W.unit(p) * 36 for p in path], 7, 5, 36, roof, normal=W.unit)
            if m > 12:
                lamp(w, path[m // 2] - W.unit(path[m // 2]) * 4, W.unit(path[m // 2]), dom, 22) if np.linalg.norm(path[m // 2]) > 500 else None
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, trunk=W.TEAMS[1], bough=W.TEAMS[1], root=W.TEAMS[1], strut=W.TEAMS[1], leaf=W.TEAMS[0], roof=W.TEAMS[0], floor=W.TEAMS[2], wall=W.TEAMS[2], stair=W.TEAMS[2], plank=W.TEAMS[2], rail=W.TEAMS[2], cord=W.TEAMS[2], lamp=W.TEAMS[2])


D0 = T.spread(N, 641, jitter=0.25)[4]
X0 = T.round_about(D0, 0.0)
Y0 = np.cross(D0, X0)
O0 = X0 * math.cos(6.8) + Y0 * math.sin(6.8)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "tree": {"pos": (D0 * 760 + O0 * 420).tolist(), "target": (D0 * 740).tolist(), "fov": 84},
    "door": {"pos": (D0 * 670 + O0 * 260).tolist(), "target": (D0 * 640).tolist(), "fov": 84},
    "village": {"pos": (D0 * 900 - O0 * 330).tolist(), "target": (D0 * 560 - O0 * 700).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Wheelitin", "membrane": "Mindthepiano", "cytoplasm": ("Woodcutting", "layers"), "sky": "Redwoods"}
FLORA = [
    {"species": "Frond", "element": "Mass", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "LanternCap", "element": "Charge", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Space", "count": 12, "cap": 18, "sites": W.BED, "scale": 1.0},
    {"species": "Ivy", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Firefly", "Charge"), ("Firefly", "Time"), ("BarnOwl", "Mass"), ("SugarGlider", "Space"), ("Silkmoth", "Time"), ("Stag", "Mass"), ("Flittermouse", "Time"))]
HIVES = [("Bee Hive", "Time")]
