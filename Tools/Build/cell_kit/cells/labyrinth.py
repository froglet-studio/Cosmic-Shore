"""A maze with one true way. Its rooms cover a whole world in two storeys, and between any two rooms there is exactly one
road without a shortcut. The colours are the clue: violet walls lead to gold, gold to teal, and teal to a way down.
"""
import math

import numpy as np
from scipy.spatial import SphericalVoronoi

import quilt as Q
import world as W

KEY = "labyrinth"
SEED = 113
NAME = "Labyrinth"
DESCRIPTION = "A maze that covers a whole world, two storeys deep. The walls are the clue. Violet leads to gold, gold leads to teal, and teal leads to a shaft down to the storey below."
ORIGIN = {
    "maker": "built by wall builders that each closed a gap only when there was another way round it",
    "today": "the maze is laid by the world; no creature in the game builds a wall yet",
    "needs": "a builder that seals a doorway whenever the room behind it can still be reached",
}
LOW, HIGH = (476.0, 672.0), (716.0, 1000.0)                    # the foot and the top of the walls on each storey
DOOR = 74.0
STARTS = ((3, 600, 75), (6, 1120, 120), (8, 1120, 0), (9, 1120, 330))    # room for every number of pilots, for a few stones out of the walls


def rooms(n, turn):
    """The rooms of one storey: their middles, and every wall as (room, room, corner, corner)."""
    C = W.fibonacci(n) @ W.frame(turn).T
    for _ in range(12):                                        # let the rooms settle to an even size
        sv = SphericalVoronoi(C)
        sv.sort_vertices_of_regions()
        C = W.unit(np.array([sv.vertices[r].mean(0) for r in sv.regions]))
    sv = SphericalVoronoi(C)
    sv.sort_vertices_of_regions()
    of = {}
    for i, r in enumerate(sv.regions):
        for a, b in zip(r, r[1:] + r[:1]):
            of.setdefault((min(a, b), max(a, b)), []).append(i)
    return C, [(i[0], i[1], sv.vertices[a], sv.vertices[b]) for (a, b), i in of.items()], [sv.vertices[r] for r in sv.regions]


def carve(n, walls, roots, rng):
    """Open one door at a time, always out of the newest room, so that the roads wind: {wall: open}, and steps from a root."""
    beside = [[] for _ in range(n)]
    for k, (i, j, a, b) in enumerate(walls):
        if math.acos(np.clip(a @ b, -1, 1)) > 0.16:            # too short a wall has no room for a door
            beside[i].append((j, k))
            beside[j].append((i, k))
    steps, doors, trail = {r: 0 for r in roots}, set(), list(roots)
    while trail:
        at = trail[-1]
        free = [(j, k) for j, k in beside[at] if j not in steps]
        if not free:
            trail.pop()
            continue
        j, k = free[int(rng.integers(len(free)))]
        steps[j] = steps[at] + 1
        doors.add(k)
        trail.append(j)
    return doors, steps


def panel(w, a, b, low, high, colour, door, skip):
    """One wall between two corners, in courses, with a pale coping. A door leaves a pointed arch with a pale frame."""
    n = W.unit(np.cross(a, b))
    wide = math.acos(np.clip(a @ b, -1, 1))
    rows = round((high - low) / 58)
    h = (high - low) / rows
    foot = low + 104                                           # the middle of the doorway
    slerp = lambda t: (a * math.sin((1 - t) * wide) + b * math.sin(t * wide)) / math.sin(wide)
    for row in range(rows):
        r = low + h * (row + 0.5)
        many = max(1, round((wide * r - 16) / 62))
        for q in range(many):
            t = (q + 0.5) / many
            t = (t * (wide * r - 14) + 7) / (wide * r)
            d = slerp(t)
            p = d * r
            if door and math.hypot((t - 0.5) * wide * r, r - foot) < DOOR + 23:
                continue
            if skip(p):
                continue
            w.plate(p, n, d, ((wide * r - 14) / many * 0.9, 9, h * 0.9), colour)
    if door:
        c = slerp(0.5)
        w.ring(c * foot, n, DOOR + 2, 17, 13, 16, W.BLUE)
    many = max(1, round(wide * high / 74))
    for q in range(many):
        d = slerp((q + 0.5) / many)
        if not skip(d * (high + 9)):
            w.plate(d * (high + 9), d, np.cross(n, d), (24, 9, wide * high / many * 0.88), W.BLUE)


def build(w):
    rng = np.random.default_rng(SEED)
    skip = Q.lane(STARTS) if STARTS else lambda p: False
    Cl, Wl, Vl = rooms(32, [0.3, 0.8, 0.5])
    Ch, Wh, Vh = rooms(84, [0.7, -0.2, 0.68])
    wells = [int(i) for i in np.argsort(-(Ch @ (W.fibonacci(6) @ W.frame([0.1, 0.5, 0.86]).T).T), axis=0)[0]]
    doors, steps = carve(len(Ch), Wh, wells, rng)
    far = np.array([steps.get(i, 0) for i in range(len(Ch))])
    cuts = np.quantile(far, (1 / 3, 2 / 3))
    shade = lambda s: (W.JADE, W.GOLD, W.RUBY)[int(s > cuts[0]) + int(s > cuts[1])]
    ends = {i for i in range(len(Ch)) if sum(k in doors for k, x in enumerate(Wh) if i in x[:2]) == 1} - set(wells)
    w.part = "upper"
    for k, (i, j, a, b) in enumerate(Wh):
        panel(w, a, b, *HIGH, shade(min(far[i], far[j])), k in doors, skip)
    low_doors, low_steps = carve(len(Cl), Wl, [0], rng)
    cut2 = np.quantile(list(low_steps.values()), (1 / 3, 2 / 3))
    w.part = "lower"
    for k, (i, j, a, b) in enumerate(Wl):
        s = min(low_steps[i], low_steps[j])
        panel(w, a, b, *LOW, (W.JADE, W.GOLD, W.RUBY)[int(s > cut2[0]) + int(s > cut2[1])], k in low_doors, skip)
    w.part = "floor"                                           # flagstones in rings, one colour to a room, a round shaft in six
    r = 696.0
    for i, (c, V) in enumerate(zip(Ch, Vh)):
        u, v = W.tangent_pair(c)
        normals = [W.unit(np.cross(a, b)) for a, b in zip(V, np.roll(V, -1, 0))]
        normals = [m if m @ c > 0 else -m for m in normals]
        for ring in range(6):
            rad = ring * 52.0
            for q in range(max(1, round(math.tau * rad / 54))):
                f = math.tau * (q + 0.5 * (ring % 2)) / max(1, round(math.tau * rad / 54))
                t = rad / r
                o = u * math.cos(f) + v * math.sin(f)
                d = c * math.cos(t) + o * math.sin(t)
                room = min(m @ d for m in normals) * r
                if room < 24 or (i in wells and rad < 100) or skip(d * r):
                    continue
                w.plate(d * r, d, o - d * (o @ d), (47, 8, 47), shade(far[i]))
        if i in wells:
            w.ring(c * (r + 14), c, 92, 20, 16, 18, W.BLUE)
            for z in range(3):
                w.ring(c * (r - 34 - 30 * z), c, 92, 24, 8, 12, W.JADE)
        kind = (W.BED, W.LEDGE, W.BASKET)[i % 3]
        if i not in wells:
            w.sow(c * (r + 6), c, kind)
            w.sow(W.unit(c + 0.13 * u) * (r + 6), W.unit(c + 0.13 * u), W.CLIMB)
    w.part = "dome"                                            # a dead end is a room with a roof: ribs that meet at a pale boss
    for i in sorted(ends):
        c, V = Ch[i], Vh[i]
        top = c * 1106
        for k, x in enumerate(V):
            for t2, m in ((0.0, x), (0.5, W.unit(x + V[(k + 1) % len(V)]))):
                s = np.linspace(0, 1, 12)[:, None]
                a, b = m * 1020, W.unit(m + c * 0.8) * 1112
                arc = (1 - s) ** 2 * a + 2 * s * (1 - s) * b + s ** 2 * top
                w.rod(arc[:-1], 38, 9, 44, shade(far[i]), normal=W.unit, fill=0.86, taper=lambda t: 1 - 0.55 * t)
        w.ring(top, c, 26, 14, 14, 8, W.BLUE)
    w.part = "ground"
    for i, c in enumerate(W.fibonacci(520)):
        w.plate(c * 460, c, W.tangent_pair(c)[0], (68, 8, 68), (W.JADE, W.GOLD, W.RUBY)[int(np.argmax(Cl @ c)) % 3])
        if i % 4 == 0:
            w.sow(c * 466, c, (W.BED, W.LEDGE)[i // 4 % 2])


def eye(at, to, fov=84):
    return {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}


def _shots():
    C, walls, _ = rooms(84, [0.7, -0.2, 0.68])
    Cl, Wl, _ = rooms(32, [0.3, 0.8, 0.5])
    c = C[40]
    near = np.argsort(-(C @ c))
    a, b = C[near[1]], C[near[2]]
    return {
        "whole": {"azimuth": 24, "elevation": 22, "radius": 1010, "distance": 1.0, "centreOrigin": True, "fov": 48},
        "over": eye(c * 1080, W.unit(c + 0.8 * a - 0.2 * b) * 860, 90),
        "room": eye(W.unit(c + 0.10 * a) * 880, W.unit(c * 0.2 + b) * 800, 96),
        "below": eye(W.unit(Cl[12] + 0.05 * Cl[13]) * 590, W.unit(Cl[12] + 0.6 * Cl[17]) * 560, 96),
    }


SHOTS = _shots()
FLORA = [
    {"species": "LanternCap", "element": "Space", "count": 9, "cap": 12, "sites": W.BASKET, "scale": 1.3},
    {"species": "CaveFlower", "element": "Space", "count": 9, "cap": 12, "sites": W.CLIMB, "scale": 1.0},
    {"species": "TubeWorm", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 1.3},
    {"species": "StarMoss", "element": "Mass", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 1.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Beetle", "Charge"), ("Rootvole", "Time"), ("Wisp", "Space"), ("Glasscud", "Mass"))]
HIVES = []
