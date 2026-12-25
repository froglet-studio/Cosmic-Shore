"""One back tooth, with a door cut in the side.

The outside is the hardest thing an animal can make, and it is made once, by cells that die of it, before the tooth is ever seen. It is dead all through.
Inside that is a duller stuff full of fine straws, thousands to the pinhead, every one with a thread of something living in it. They all run in to the
middle, where there is a small soft room with a pulse, and a nerve that has only ever learned to say one thing.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "molar"
SEED = 1031
NAME = "This Might Pinch"
DESCRIPTION = "One back tooth as big as a world, with a door cut in its side and the core in the soft room at its heart. Fly up a root with the nerve and come out inside. The straws in the walls all point at you. Somebody has not been brushing, so there is another way in at the top."
ORIGIN = {
    "maker": "a mouth, once, before it had anything to bite",
    "today": "nothing in a cell is harder than anything else",
    "needs": "a shell that is laid down once and never mended, round something soft that can feel it wear",
}
STRAW, NERVE, ENAMEL = W.TEAMS
UP = np.array([0.0, 0.0, 1.0])
NECK = -285.0
DOOR = -math.pi / 2                                                       # the cut is on this side
CUSPS = ((370, 340, 235), (-380, 330, 215), (-360, -350, 225), (375, -345, 205))
HOLE = np.array([-60.0, 330.0])                                           # where the sugar got in


def square(q):
    return (abs(math.cos(q)) ** 3.4 + abs(math.sin(q)) ** 3.4) ** (-1 / 3.4)


def girth(q, z):
    """How far out the side of the crown stands."""
    t = (z - NECK) / 860
    return square(q) * (590 + 175 * math.sin(math.pi * min(max(t, 0), 1) ** 0.8) - 20 * t) * (1 + 0.022 * math.cos(4 * q + 0.4) + 0.02 * math.cos(2 * q))


def top(x, y):
    """The height of the biting face: four hills and the valleys between."""
    z = 505.0
    for a, b, h in CUSPS:
        z += h * math.exp(-((x - a) ** 2 + (y - b) ** 2) / (2 * 178 ** 2))
    return z - 46 * math.exp(-(x / 58) ** 2) - 40 * math.exp(-((y - 18) / 58) ** 2)


def away(q, more=0.0):
    """True at the door."""
    return abs((q - DOOR + math.pi) % math.tau - math.pi) < 0.72 + more


def inside(p):
    q = math.atan2(p[1], p[0])
    return NECK < p[2] < top(p[0], p[1]) and math.hypot(p[0], p[1]) < girth(q, p[2])


def build(w):
    rng = w.rng
    # the enamel: blocks stood on end, leaning one way in one band and the other way in the next, which is why it does not split
    def block(c, nrm, along, size, band):
        side = np.cross(nrm, along)
        w.plate(c, W.unit(nrm + side * (0.24 if band % 2 else -0.24)), along, (size * 0.90, 34, size * 0.94), W.BLUE if band % 4 == 1 else ENAMEL)

    w.part = "enamel"
    z = NECK + 20
    m = 0
    while z < 640:
        n = int(math.tau * girth(0.4, z) / 66)
        for i in range(n):
            q = math.tau * (i + 0.5 * (m % 2)) / n
            r = girth(q, z)
            x, y = r * math.cos(q), r * math.sin(q)
            if away(q) or z > top(x, y) - 20:
                continue
            h = 0.01
            a = np.array([girth(q + h, z) * math.cos(q + h) - x, girth(q + h, z) * math.sin(q + h) - y, 0.0])
            b = np.array([(girth(q, z + 5) - r) * math.cos(q), (girth(q, z + 5) - r) * math.sin(q), 5.0])
            block(np.array([x, y, z]), W.unit(np.cross(a, b)), W.unit(b), 66, m // 2)
        z += 62
        m += 1
    w.part = "bite"
    for i in range(-13, 14):
        for j in range(-13, 14):
            x, y = (i + 0.5 * (j % 2)) * 63, j * 60
            q = math.atan2(y, x)
            z = top(x, y)
            far = math.hypot(x, y)
            if far > girth(q, min(z, 640)) - 24 or (away(q, -0.12) and y < -400):
                continue
            rot = math.hypot(x - HOLE[0], y - HOLE[1])
            if rot < 118 + 14 * math.sin(5 * math.atan2(y - HOLE[1], x - HOLE[0])):
                continue
            nrm = W.unit(np.array([top(x - 6, y) - top(x + 6, y), top(x, y - 6) - top(x, y + 6), 12.0]))
            along = W.unit(np.array([0, 1.0, (top(x, y + 6) - top(x, y - 6)) / 12]))
            block(np.array([x, y, z]), nrm, along, 62, int(math.hypot(x - 380 * np.sign(x), y - 340 * np.sign(y)) // 62))
    w.part = "rot"                                                        # the hole: a ragged pit, going in
    for m in range(6):
        r = 132 - 9 * m
        for i in range(13):
            q = math.tau * (i + 0.5 * (m % 2)) / 13
            if rng.random() < 0.12 * m:
                continue
            o = np.array([math.cos(q), math.sin(q), 0.0])
            c = np.array([HOLE[0], HOLE[1], 0]) + o * (r + 9 * rng.normal())
            w.plate(c + UP * (top(c[0], c[1]) - 26 - 40 * m), W.unit(-o + 0.35 * rng.normal(size=3)), UP, (52, 13, 40), NERVE if (i + m) % 3 else W.BLUE)
    # the straws, from the soft room to the enamel, each with a slow bend in it
    ends = []
    for d in W.fibonacci(1150):
        q = math.atan2(d[1], d[0])
        if d[2] < -0.42 or away(q, 0.05) and math.hypot(d[0], d[1]) > 0.18:
            continue
        reach = 470.0
        while inside(d * (reach + 12)):
            reach += 12
        reach -= 46
        if reach < 560:
            continue
        p = d * reach
        if math.hypot(p[0] - HOLE[0], p[1] - HOLE[1]) < 150 and d[2] > 0:
            continue
        a, _b = W.tangent_pair(d)
        s = np.linspace(0, 1, 9)
        P = np.array([d * (506 + (reach - 506) * t) + UP * 26 * math.sin(math.tau * t) + a * 5 * math.sin(3 * t) for t in s])
        w.part = "straw"
        w.rod(P, 15, 15, 84, W.BLUE if len(ends) % 8 == 0 else STRAW, fill=0.93)
        ends.append(d)
    w.part = "wall"                                                       # and the row of cells that keeps them, round the room
    for k, d in enumerate(ends):
        if k % 2 == 0:
            w.plate(d * 482, d, W.unit(np.cross(d, UP + 0.01)), (27, 30, 27), NERVE if k % 6 else W.BLUE)
    for e in (-1, 1):                                                     # two roots, hollow, and the nerve coming up them
        def spine(t, e=e):
            return np.array([e * (318 + 70 * math.sin(math.pi * t * 0.62)), 30 * math.sin(3 * t), -318 - 668 * t])
        w.part = "root"
        rows = 15
        for m in range(rows):
            t = (m + 0.5) / rows
            r = 262 * (1 - t) ** 0.75 + 104
            c = spine(t)
            ax = W.unit(spine(t + 0.02) - spine(t - 0.02))
            a = W.unit(np.cross(ax, np.array([0, 1.0, 0])))
            b = np.cross(ax, a)
            n = int(math.tau * r / 60)
            for i in range(n):
                q = math.tau * (i + 0.5 * (m % 2)) / n
                o = a * math.cos(q) + b * math.sin(q)
                if o[1] < -0.70 and t < 0.62:                             # the door goes a little way down them too
                    continue
                w.plate(c + o * r, W.unit(o - ax * 0.12), ax, (56, 16, 47), STRAW if (i + 2 * m) % 5 else W.BLUE)
        w.part = "nerve"
        for k in range(7):
            g = math.tau * k / 7
            P = []
            for t in np.linspace(0.99, 0.0, 24):
                c = spine(t)
                P.append(c + np.array([math.cos(g + 4 * t), math.sin(g + 4 * t), 0]) * (262 * (1 - t) ** 0.75 + 104 - 34) * (1 - 0.35 * (1 - t) ** 6))    # against the wall, so there is room to come up
            u = W.unit(np.array([e * 0.75 + 0.42 * math.cos(g), 0.42 * math.sin(g) + 0.16, -0.55]))
            for s in np.linspace(0.12, 1, 16):                            # it climbs over the core and up into a horn under each hill
                goal = W.unit(np.array([CUSPS[(k + (0 if e > 0 else 1)) % 4][0], CUSPS[(k + (0 if e > 0 else 1)) % 4][1], 560.0]))
                P.append(W.unit(u * (1 - s) + goal * s + 0.10 * np.array([math.sin(5 * s + k), math.cos(4 * s + k), 0])) * (448 + 10 * math.sin(3 * s + k)))
            P = np.array(P)
            far = np.linalg.norm(P, axis=1)
            w.rod(P * (np.maximum(far, 446) / far)[:, None], 20, 18, 60, lambda i, n, k=k: W.BLUE if (i + 3 * k) % 9 == 0 else NERVE, fill=0.95, taper=lambda s: 1.25 - 0.6 * s)
    w.part = "gum"                                                        # the gum, drawn up round the neck
    for m in range(5):
        r0 = 640 + 74 * m
        n = int(math.tau * r0 / 80)
        for i in range(n):
            q = math.tau * (i + 0.5 * (m % 2)) / n
            if away(q, 0.10 - 0.02 * m):
                continue
            z = NECK - 30 - 150 * (m / 4) ** 1.6 + 26 * math.cos(4 * q) * (1 - m / 5)
            w.plate(np.array([math.cos(q) * r0 * square(q) ** 0.6, math.sin(q) * r0 * square(q) ** 0.6, z]), W.unit(np.array([math.cos(q), math.sin(q), 0]) * (0.15 + 0.16 * m) + UP),
                    np.array([-math.sin(q), math.cos(q), 0]), (74, 14, 74), W.BLUE if (i * 3 + m) % 11 == 0 else NERVE)
    k = 0
    for t in range(200):
        q = DOOR + 0.95 + (math.tau - 1.9) * ((t * 0.618) % 1)
        m = t % 3
        if m == 2:
            r0 = 760
            w.sow(np.array([math.cos(q) * r0, math.sin(q) * r0, NECK - 36]), UP, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
        else:
            z = (-150, 260)[m]
            r = girth(q, z) + 24
            w.sow(np.array([math.cos(q) * r, math.sin(q) * r, z]), np.array([math.cos(q), math.sin(q), 0]), (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
        k += 1
        if k == 24:
            break
    land.first(w, "nerve", "rot", "bite")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": list(up)}


SHOTS = {
    "whole": eye((-200, -1140, 190), (0, 0, -40), 98),
    "bite": eye((330, 480, 960), (-110, 150, 480), 100),
    "root": eye((345, 20, -940), (370, 10, -420), 108, (0, 1, 0)),
    "door": eye((330, -760, 330), (-160, 300, 130), 104),
}
PARTS = {"nucleus": "Bud", "membrane": "Mudflat", "cytoplasm": ("Drop", "clumps"), "sky": "Hearth"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Mass", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "StarMoss", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Space"), ("Wisp", "Charge"), ("Glasscud", "Mass"), ("Isopod", "Time"), ("Plume", "Charge"))]
HIVES = []
