"""Twelve sea fans rooted on the core's shore, every one spread square across the same slow current. Six are alive.

Real sea fans turn their faces to the water, so here the fans stand across one swirl round the core: fly with the
current and each fan is a wall of lace with its gaps to pick; fly across it and they are blades to slalom.
A fan is grown, not drawn: twigs reach for free water in a plane (space colonisation) and every branch is as thick as
the twigs it carries. The six living ones are plants (SeaFan, Tools/Build/subject_figures.py, the same rule); the six old
ones between them are bare skeleton that smaller things have settled on. The shore is the rubble of older reefs, forked
sticks all rolled one way by the current, with feather stars standing on it and others swimming between the fans.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "seafans"
SEED = 71
NAME = "Sea Fans"
DESCRIPTION = "Twelve lace fans stand across one slow current. Pick a gap and dive through, or turn side on and slalom between them."
ORIGIN = {
    "maker": "a coral, which is a plant here: it lays mass outward along its own branches for as long as it is fed",
    "today": "the SeaFan species grows six of the fans at this cell's PlantScale; the six old ones are laid by the world",
    "needs": "a colony plant with no last size, so an old coral in a calm cell can become the cell",
}
STEP = 17.0
SWIRL = W.unit(np.array([0.35, 1.0, 0.25]))


def grow(rng, height, width, twigs=1250):
    """Nodes (x, y), parents and carried twigs of one fan, rooted at 0,0 and growing up y."""
    a = rng.uniform(-1.25, 1.25, twigs)
    r = np.sqrt(rng.uniform(0.05, 1, twigs))
    lobes = 1 + 0.10 * np.cos(5 * a + rng.uniform(0, 6))
    goal = np.column_stack([np.sin(a) * r * width / 2 * lobes, 90 + (np.cos(a) * r * lobes) * (height - 90)])
    pos, parent = [np.array([0.0, STEP * k]) for k in range(5)], [-1, 0, 1, 2, 3]
    # two windows a vessel can dive through, where no twig reaches
    for x, y in ((-0.22 * width, 0.56 * height), (0.20 * width, 0.74 * height)):
        goal = goal[np.hypot(goal[:, 0] - x, goal[:, 1] - y) > 68]
    live = np.ones(len(goal), bool)
    for _ in range(90):
        P = np.array(pos)
        d = np.linalg.norm(goal[live][:, None] - P[None], axis=2)
        if not live.any():
            break
        near = d.argmin(1)
        pulls = {}
        for g, n in zip(goal[live], near):
            pulls.setdefault(n, []).append(W.unit(g - P[n]))
        added = False
        for n, v in pulls.items():
            q = P[n] + W.unit(np.sum(v, axis=0) + rng.normal(size=2) * 0.08) * STEP
            if np.linalg.norm(np.array(pos) - q, axis=1).min() > STEP * 0.72:
                pos.append(q)
                parent.append(n)
                added = True
        P = np.array(pos)
        live &= np.linalg.norm(goal[:, None] - P[None], axis=2).min(1) > STEP * 0.95
        if not added:
            break
    kids = np.zeros(len(pos), int)
    for n in parent[1:]:
        kids[n] += 1
    load = np.where(kids == 0, 1.0, 0.0)
    for n in range(len(pos) - 1, 0, -1):
        load[parent[n]] += load[n]
    return np.array(pos), parent, load, kids


def fan(w, d, shape, dom, turn):
    P, parent, load, kids = shape
    across = W.unit(np.cross(SWIRL, d))                   # along the current
    side = np.cross(across, d) * math.cos(turn) + across * math.sin(turn)
    out = np.cross(side, d)
    root = d * 424

    def lay(p):
        x, y = p
        cup = 0.00042 * x * x + 24 * math.sin(y / 170.0 + turn * 3)
        return root + d * y + side * x + out * cup

    w.part = "branch"
    order = np.argsort(-load[1:], kind="stable") + 1        # the thick limbs first, so a twig yields to them
    for n in order:
        a, b = lay(P[parent[n]]), lay(P[n])
        t = 2.6 + 1.9 * load[n] ** 0.42
        tip = kids[n] == 0
        w.add((a + b) / 2, W.frame(b - a, out), (t, t * 0.62, np.linalg.norm(b - a) * 0.86), W.BLUE if tip and n % 2 else dom)
        if tip and n % 5 == 0:
            w.part = "polyp"
            z = W.unit(b - a)
            w.add(b + z * 6, W.frame(z, out), (3.2, 3.2, 3.2), W.BLUE, W.SHIELDED)
            w.part = "branch"
    holdfast(w, root, d, dom, 17)
    big = [n for n in range(5, len(P)) if load[n] > 5]
    for j, n in enumerate(big[::max(1, len(big) // 9)]):
        s = 1 if j % 2 else -1
        w.sow(lay(P[n]) + out * s * 9, W.unit(out * s + d * 0.35), W.CLIMB)
    tips = [n for n in range(len(P)) if kids[n] == 0]
    for n in sorted(tips, key=lambda n: -P[n][1])[:4]:
        w.sow(lay(P[n]) + d * 12, d, W.LEDGE)


def holdfast(w, root, d, dom, near):
    """Seven roots gripping the shore; `near` leaves room for a living fan's crystal."""
    w.part = "holdfast"
    u, v = W.tangent_pair(d)
    for k in range(7):
        o = u * math.cos(k * math.tau / 7) + v * math.sin(k * math.tau / 7)
        w.rod([root + o * r + d * (18 - 0.0022 * (r - 14) ** 2) for r in np.linspace(near, 82, 6)], 11, 6, 13, dom, normal=d,
              taper=lambda t: 1.1 - 0.6 * t)
        if k % 2:
            w.sow(root + o * 62 + d * 14, W.unit(d + o * 0.5), W.BED)


def feather_star(w, at, up, size, dom, turn, lift, arms=10):
    """Ten feathered arms from one small cup. `lift` closes it from a flat star to a goblet."""
    u, v = W.tangent_pair(up)
    w.part = "feather star"
    for k in range(arms):
        a = turn + k * math.tau / arms
        o = u * math.cos(a) + v * math.sin(a)
        curl = 0.8 if k % 2 else 1.0
        p = [at + (o * math.sin(lift * s * 1.5 + 0.5) + up * (0.25 + 1.0 * s * lift)) * size * s * curl for s in np.linspace(0.12, 1, 6)]
        for j in range(5):
            z = p[j + 1] - p[j]
            across = W.unit(np.cross(up, z))
            wide = size * (0.10, 0.17, 0.19, 0.15, 0.09)[j]
            w.plate((p[j] + p[j + 1]) / 2, np.cross(z, across), z, (wide, 2.6, np.linalg.norm(z) * 0.84), W.BLUE if j == 4 or j == 1 else dom)


def rubble(w, d, go, size, dom, fork):
    """A dead stick of coral lying on the shore: one stem and one or two stubs, never quite flat."""
    side = np.cross(d, go)
    a, b = d * 431 - go * size * 0.5, d * (434 + size * 0.16) + go * size * 0.5
    w.part = "rubble"
    w.rod([a, b], 8, 6, size * 0.34, dom, normal=d, taper=lambda s: 1.15 - 0.4 * s)
    for k in range(fork):
        m = 1 if k else -1
        root = a + (b - a) * (0.42 + 0.22 * k)
        w.rod([root + side * m * 5, root + W.unit(go * 0.7 + side * m + d * 0.35) * size * 0.46], 6, 5, size * 0.2, dom, normal=d, taper=lambda s: 1 - 0.3 * s)


def shore(w, rng):
    room = D.Room(w)
    n = 0
    for d in D.scatter(rng, 70, 0.30):
        size = 48 + 34 * rng.random()
        if n < 30 and room.free(d * 490, 40, 40):
            w.part = "stalk"
            w.rod([d * 430, d * 452], 7, 7, 11, W.BLUE)
            feather_star(w, d * 452, d, size, W.TEAMS[n % 3], n, 0.55 + 0.5 * rng.random())
            n += 1
    room.see()
    tint = D.wander(8, 1.8)
    for k, d in enumerate(D.scatter(rng, 620, 0.074, tries=14000)):
        across = W.unit(np.cross(SWIRL, d))
        go = W.unit(across + np.cross(d, across) * rng.normal() * 0.45)
        size = 34 + 34 * rng.random() ** 1.5
        if room.free(d * 438, size * 0.36, 26):
            rubble(w, d, go, size, W.TEAMS[int(3 * (0.5 + 0.499 * tint(d)[0]))] if k % 6 == 0 else W.BLUE, 1 + (k % 3 == 1))
    room.see()
    n = 0
    for _ in range(600):
        d = W.unit(rng.normal(size=3))
        size = 34 + 30 * rng.random()
        p = d * rng.uniform(580, 1100)
        if n < 34 and room.free(p, size * 0.8 + 14):
            up = W.unit(np.cross(SWIRL, d) + d * rng.uniform(-0.3, 0.9))
            feather_star(w, p, up, size, W.TEAMS[n % 3], n * 1.3, 0.35 + 0.8 * rng.random())
            room.see()
            n += 1


def build(w):
    shapes = [grow(w.rng, h, s) for h, s in ((690, 640), (610, 700), (655, 560), (560, 620))]
    for i, d in enumerate(W.fibonacci(12)):
        if i % 2:
            w.sow(d * 424, d, W.WATER)
            holdfast(w, d * 424, d, W.TEAMS[i % 3], 46)
        else:
            fan(w, d, shapes[i // 2 % 4], W.TEAMS[i // 2 % 3], 0.32 * math.sin(i * 2.1))
    shore(w, np.random.default_rng(SEED))


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1000, "distance": 0.90, "centreOrigin": True, "fov": 48},
    "face": {"pos": [1120, 250, 560], "target": [420, 330, 260], "fov": 66},
    "slalom": {"pos": [-260, 760, 860], "target": [420, 60, 560], "fov": 74},
    "shore": {"pos": [90, 500, 330], "target": [-300, 400, 60], "fov": 84},
    "near": {"pos": [700, 210, 640], "target": [420, 420, 330], "fov": 72},
}
PARTS = {"nucleus": "Meander", "membrane": "Shoal", "cytoplasm": ("Minnow", "streams"), "sky": "Murk"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 6, "cap": 6, "sites": W.WATER, "scale": 5.0},
    {"species": "Coral", "element": "Time", "count": 14, "cap": 22, "sites": W.BED, "scale": 1.5},
    {"species": "Coral", "element": "Space", "count": 10, "cap": 16, "sites": W.BED, "scale": 1.4},
    {"species": "Rosette", "element": "Mass", "count": 12, "cap": 18, "sites": W.CLIMB, "scale": 1.4},
    {"species": "VeilLantern", "element": "Time", "count": 10, "cap": 16, "sites": W.CLIMB, "scale": 4.5},
    {"species": "Saxifrage", "element": "Charge", "count": 14, "cap": 20, "sites": W.CLIMB, "scale": 1.5},
    {"species": "GiantKelp", "element": "Time", "count": 12, "cap": 18, "sites": W.LEDGE, "scale": 4.0},
    {"species": "Tendril", "element": "Space", "count": 6, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4, **k} for s, e, k in (
    ("SpanishDancer", "Space", {"spec": "spanish_dancer"}), ("SpanishDancer", "Charge", {"spec": "spanish_dancer"}),
    ("Glasscud", "Time", {}), ("Ray", "Time", {}), ("Copepod", "Space", {}), ("Salp", "Mass", {}), ("Ammon", "Time", {}))]
HIVES = []
