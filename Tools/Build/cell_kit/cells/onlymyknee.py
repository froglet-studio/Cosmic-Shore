"""Cartilage: bottle brushes on long strings packed round the core, ropes bending over through them, and builders living in pairs in little rooms.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "onlymyknee"
SEED = 2039
NAME = "It Always Makes That Noise"
DESCRIPTION = "It is only the knee. It is fine. It has made that noise since 1994. This is the inside of the slippery stuff on the end of the bone, and it is nearly all water, and it is slipperier than ice. The water would like to leave. The bottle brushes will not let it. Every one of them is pushing all the others away with every hair it has got, and they are all on strings, and there is no room, and that is what you are standing on. Fly in between them. When you stand up they get squashed. When you sit down they all have a big drink. The builders live two to a room, and nothing is ever delivered, and they have not seen anybody for years. Up the stairs, then. Oof. There it goes."
ORIGIN = {
    "maker": "two builders in a room with no door",
    "today": "somebody is about to sit down, and will make a different noise",
    "needs": "a wood where every tree is pushing every other tree away",
}
BRUSH, ROPE, BUILDER = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def ok(p, lo=446, hi=1140):
    return lo < np.linalg.norm(p) < hi


def brushes(w):
    """Four long strings winding round the core, and off each a row of brushes: a stem, and rings of bristles that shorten to the tip."""
    count = 0
    for k in range(4):
        n = W.unit([math.cos(k * 1.7) * 0.8, 0.55, math.sin(k * 1.7) * 0.8])
        u, v = W.tangent_pair(n)
        m = 44
        for i in range(m):
            a = math.tau * i / m
            R = 690 + 40 * math.sin(3 * a + k)
            p = (u * math.cos(a) + v * math.sin(a)) * R + n * 150 * math.sin(2 * a + k)
            q = (u * math.cos(a + 0.01) + v * math.sin(a + 0.01)) * (690 + 40 * math.sin(3 * a + 0.03 + k)) + n * 150 * math.sin(2 * a + 0.02 + k)
            g = W.unit(q - p)
            if ok(p):
                w.part = "string"
                w.plate(p, W.unit(p), g, (30, 20, 92), W.BLUE)
            if i % 4 == 2:
                s = 1 if (i // 4) % 2 else -1
                d = W.unit(np.cross(g, W.unit(p)) * s + W.unit(p) * 0.45)
                e1, e2 = W.tangent_pair(d)
                count += 1
                for j in range(7):
                    c = p + d * (45 + 40 * j)
                    if not ok(c, 470, 1120):
                        break
                    w.part = "stem"
                    w.plate(c, e1, d, (15, 15, 38), W.BLUE)
                    if j == 0:
                        continue
                    long = 78 * (1 - 0.07 * j) * (0.75 if j == 1 else 1)
                    for b in range(5):
                        f = math.tau * (b + 0.5 * (j % 2)) / 5
                        o = e1 * math.cos(f) + e2 * math.sin(f)
                        h = W.unit(o + d * 0.30)
                        z = c + h * (12 + long / 2)
                        if ok(z):
                            w.part = "bristle"
                            w.plate(z, d, h, (21, 15, long), BRUSH)


def ropes(w):
    """The ropes: bundles that come up from below, bend over near the top and go down again."""
    for k in range(7):
        f = math.tau * k / 7 + 0.2
        side = np.array([math.cos(f), 0.0, math.sin(f)])
        g0 = np.array([-math.sin(f), 0.0, math.cos(f)])
        n = 30
        last = None
        for i in range(n + 1):
            t = i / n
            x = 250 * math.cos(math.pi * t)
            y = -760 + 1330 * math.sin(math.pi * t) ** 0.6
            p = side * (850 + 40 * math.sin(math.pi * t)) * (1 if y < 200 else math.cos((y - 200) / 900)) + g0 * x + UP * y
            if last is not None:
                c, d = (p + last) / 2, p - last
                L = np.linalg.norm(d)
                e = W.unit(np.cross(d, side))
                for s in (-1, 1):
                    q = c + e * 24 * s
                    if ok(q):
                        w.part = "rope"
                        w.plate(q, side, d, (40, 22, L * 0.93), W.BLUE if i % 4 == 0 else ROPE)      # a pale band every so often, as the real ones have
            last = p


def builders(w):
    """Pairs of builders, each pair in one room: two round cells flattened where they touch, and a broken shell round both."""
    for c in ([640, 330, 420], [-560, 520, 330], [-430, -560, 480], [420, -620, 300], [-690, 60, -430], [330, 480, -640], [160, -460, -760]):
        c = np.array(c, float) * 0.98
        ax = W.unit(np.cross(c, [0.3, 1.0, 0.2]))
        for s in (-1, 1):
            for i, d in enumerate(W.fibonacci(34)):
                p = c + ax * s * 58 + d * 68
                if float((p - c) @ ax) * s > 12 and ok(p):
                    w.part = "cell"
                    w.plate(p, d, W.tangent_pair(d)[0], (34, 14, 34), W.BLUE if i % 9 == 0 else BUILDER)
        for i, d in enumerate(W.fibonacci(70)):
            p = c + d * 150 + ax * 45 * float(d @ ax)
            if float(d @ W.unit(np.array([0, 0.2, 1.0]))) < 0.35 and i % 5 and ok(p):
                w.part = "room"
                w.plate(p, d, W.tangent_pair(d)[0], (54, 8, 54), BUILDER)


def build(w):
    builders(w)
    brushes(w)
    ropes(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "cell", "room", "string", "rope", "stem", "bristle")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "room": eye([-60, 780, 780], [-160, 200, 0], 104),
    "brush": eye([60, 560, 640], [240, 60, -200], 104),
    "over": eye([200, 1100, 200], [0, 0, 0], 108, [0, 0, -1]),
    "whole": eye([-330, 260, 1060], [0, 0, 0], 112),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Mudflat", "cytoplasm": ("Drop", "layers"), "sky": "Tissue"}
FLORA = [
    {"species": "Banksia", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Grasshopper", "Time", 3), ("Tardigrade", "Mass", 4), ("Krill", "Space", 3), ("Hare", "Charge", 2))]
HIVES = []
