"""The pipes inside a tree: tall dead tubes round the core, each held open its own way, with rings, a spring, a ladder or rows of small windows.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "nopumpnoengine"
SEED = 2083
NAME = "There Is No Pump"
DESCRIPTION = "There is a leaf up there that would like a drink, and it is forty metres up, and there is no pump. Nobody is carrying anything. Every one of these pipes was somebody, and they stood end to end, and took out the walls between them, and then they died on purpose, and left the door open. The core is a drop on its way. It is hanging from the drop above, and that one is hanging from the next, and right at the top the sun takes one off the end, and the whole string moves up. Fly in at the bottom. This one is held open with rings, and that one with a spring, and the old ones have rows of little windows. The other way, in the soft pipes, there is sugar coming down. You can hear it on a hot day. It clicks."
ORIGIN = {
    "maker": "a tree that has never once been downstairs for water",
    "today": "it is the first warm day, and every bud on it has woken up thirsty",
    "needs": "a stand of tall tunnels, all going the same way and no two walls alike",
}
WOOD, SAP, SUGAR = W.TEAMS
AX = W.unit([0.24, 0.93, -0.28])
E1, E2 = W.tangent_pair(AX)
UP = np.array([0.0, 1.0, 0.0])
WAYS = ("rings", "spring", "ladder", "windows", "net")


def ok(p, lo=446, hi=1140):
    return lo < np.linalg.norm(p) < hi


def vessel(w, a, dist, r, way, twist):
    """One pipe: open at both ends, bowed a little round the core, with the pattern that keeps it from closing."""
    base = E1 * math.cos(a) + E2 * math.sin(a)

    def centre(h):
        return base * (dist + 60 * (1 - (h / 900) ** 2)) + AX * h

    n = max(10, int(math.tau * r / 62))
    step = 62.0
    for i in range(-15, 16):
        h = i * step
        c = centre(h)
        g = W.unit(centre(h + 5) - centre(h - 5))
        u = W.unit(np.cross(g, base))
        v = np.cross(u, g)
        for j in range(n):
            f = math.tau * j / n
            d = u * math.cos(f) + v * math.sin(f)
            t = np.cross(g, d)
            p = c + d * r
            if not ok(p):
                continue
            arc = math.tau * r / n
            w.part = way
            if way == "rings":
                if i % 2 == 0:
                    w.plate(p, d, t, (30, 24, arc * 0.94), W.BLUE if i % 6 == 0 else WOOD)
            elif way == "spring":
                q = p + g * (twist * (f / math.tau - 0.5) * 124)
                if i % 2 == 0 and ok(q):
                    w.plate(q, d, t + g * twist * 124 / (math.tau * r), (28, 24, arc * 0.96), WOOD)
            elif way == "ladder":
                if j % 4 == 0:
                    w.plate(p, d, g, (30, 20, step * 0.94), WOOD)
                elif i % 2 == 0:
                    w.plate(p, d, t, (22, 18, arc * 0.93), W.BLUE)
            elif way == "windows":
                if (i % 2 or j % 2):
                    w.plate(p, d, g, (arc * 0.93, 13, step * 0.93), W.BLUE if j % 7 == 0 else WOOD)
            else:
                s = 1 if (i + j) % 2 else -1
                w.plate(p, d, g + t * s * arc / step, (20, 17, math.hypot(arc, step) * 0.86), WOOD)
    for i in range(-6, 7):                                                   # the water, a string of beads all holding on
        c = centre(i * 128.0 + 40 * math.sin(a * 5))
        if way in ("windows", "net", "rings") and ok(c, 470):
            for d in W.fibonacci(12):
                w.part = "drop"
                w.plate(c + d * r * 0.46, d, W.tangent_pair(d)[0], (r * 0.44, 12, r * 0.44), SAP if i % 3 else W.BLUE)


def soft(w, a, dist, r):
    """A soft pipe for the sugar, going down: living cells end to end with a sieve between each two, and crystals in it."""
    base = E1 * math.cos(a) + E2 * math.sin(a)
    n = 9
    for i in range(-10, 11):
        h = i * 84.0
        c = base * dist + AX * h
        pinch = 1.0 + 0.16 * math.cos(math.tau * i / 5)
        for j in range(n):
            f = math.tau * (j + 0.5 * (i % 2)) / n
            d = E1 * math.cos(f) + E2 * math.sin(f)
            p = c + d * r * pinch
            if ok(p) and j != (i // 5) % n:
                w.part = "soft"
                w.plate(p, d, AX, (math.tau * r / n * 0.90, 12, 78), SUGAR if i % 5 != 2 else W.BLUE)
        if i % 5 == 2:
            for k in range(7):
                q = c + (E1 * math.cos(k * 2.4) + E2 * math.sin(k * 2.4)) * r * 0.72 * math.sqrt(k / 7)
                if ok(q):
                    w.part = "sieve"
                    w.plate(q, AX, E1, (34, 14, 34), SUGAR)


def build(w):
    k = 0
    for ring, (dist, r, n) in enumerate(((655.0, 132.0, 7), (955.0, 108.0, 11))):
        for j in range(n):
            a = math.tau * (j + 0.5 * ring) / n + 0.35
            face = float((E1 * math.cos(a) + E2 * math.sin(a)) @ np.array([0, 0, 1.0]))
            if ring and face > 0.55 or not ring and face > 0.86:                                         # the front is open, to see in
                continue
            if ring and j % 3 == 1:
                soft(w, a, dist - 10, 78.0)
            else:
                vessel(w, a, dist, r, WAYS[(k * 2) % 5], 1 if k % 2 else -1)
                k += 1
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "rings", "spring", "ladder", "windows", "net", "drop", "sieve", "soft")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "up": eye(-AX * 960 + E1 * 260, AX * 500, 104, [0, 0, 1]),
    "whole": eye([140, 380, 1060], [0, -30, 0], 112),
    "down": eye(AX * 1060 + np.array([120, 0, 260]), [0, 0, 0], 108, [0, 0, -1]),
    "beside": eye([900, -260, 620], [-100, 60, 0], 106),
}
PARTS = {"nucleus": "Onlyawasher", "membrane": "Churchorgan", "cytoplasm": ("Catacomb", "pillars"), "sky": "Hollowtree"}
FLORA = [
    {"species": "Mistletoe", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Cicada", "Charge", 4), ("Giraffe", "Mass", 1), ("Weevil", "Time", 4), ("Swift", "Space", 3))]
HIVES = []
