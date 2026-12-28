"""A rotifer at its dinner: a wheel animal, smaller than a grain of salt, holding on by its toes in a drop of water.

Two crowns of blades beat one after another, so that each looks like a wheel going round though nothing in it turns. They pull the water
over themselves in rolling hoops and everything in it down one throat, where a pair of toothed hammers waits. The body is clear as a
bottle, and the core is its stomach. Its foot holds a hollow green thread, and the thread runs all the way round.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "twowheels"
SEED = 751
NAME = "Two Wheels"
DESCRIPTION = "A wheel animal in a drop of water, clear as a bottle, with the core for its stomach. Corkscrew round the rim of a wheel with the current, dive down the throat between the hammers, or race inside the thread it holds on to."
ORIGIN = {
    "maker": "a drifting animal of a single drop, which finds one thread it likes and stays there to eat",
    "today": "grazers here go to their food; nothing brings its food to itself",
    "needs": "a grazer that stands still and draws loose shards, and slow vessels, towards its mouth",
}
GLASS, WHEEL, FOOD = W.TEAMS
F = W.frame([0.30, 0.90, 0.32], [0.90, -0.36, 0.23])
HUB = [(np.array([s * 372.0, -205.0, 690.0]), W.unit(np.array([s * 0.24, -0.93, 0.27]))) for s in (-1, 1)]      # they face the way the food comes from
RIM = 262.0
BODY = [(118, -640), (215, -590), (365, -485), (485, -330), (545, -140), (562, 40), (540, 210), (470, 350), (372, 455), (300, 540), (268, 610)]


def go(p):
    return F @ np.asarray(p, float)


def skin(r, a, z):
    """The coat bulges in eight long pleats, and leans a little to one side as it stands."""
    k = 1 + 0.035 * math.cos(8 * a) * math.sin(math.pi * np.clip((z + 640) / 1250, 0, 1))
    return go([r * k * math.cos(a), r * k * math.sin(a) + 20 * math.sin(z / 260), z])


def coat(w):
    """Two sets of ribs that cross in diamonds, a pale hoop where the coat can telescope, and panels only low down at the back."""
    P = W.resample(np.array([(r, 0.0, z) for r, z in BODY]), 12)
    n = 22
    turn = np.linspace(0, 1.25, len(P))
    for s in (1, -1):
        for j in range(n):
            pts = np.array([skin(r + 9 * s, math.tau * j / n + s * t, z) for (r, _, z), t in zip(P, turn)])
            w.part = "coat"
            w.rod(pts, 17, 7, 50, GLASS, normal=lambda c: c - F[:, 2] * (c @ F[:, 2]))
    w.part = "hoop"
    for at_, i in enumerate((14, 38, 66, 94)):
        if i >= len(P):
            continue
        r, _, z = P[i]
        m = round(math.tau * r / 58)
        for j in range(m):
            a = math.tau * (j + 0.5) / m
            c = skin(r + 28, a, z)
            t = skin(r + 28, a + 0.01, z) - skin(r + 28, a - 0.01, z)
            w.plate(c, c - F[:, 2] * (c @ F[:, 2]), t, (26, 8, 50), W.BLUE)
            if j % 5 == 1:
                w.sow(c + W.unit(c) * 9, W.unit(c - F[:, 2] * (c @ F[:, 2])), W.LEDGE if at_ % 2 else W.CLIMB)


def wheel(w, s):
    """A dish with a hole, and a crown of blades. The beat runs round the rim five times, so the blades lie down and stand up in waves."""
    hub, axis = HUB[s]
    x = W.unit(np.cross(axis, [0, 1.0, 0]))
    y = np.cross(axis, x)
    spin = 1 if s else -1
    at = lambda r, a, h: go(hub + (x * math.cos(a) + y * math.sin(a)) * r + axis * h)
    n = 56
    for ring_, (r, wide) in enumerate(((RIM - 38, 42), (RIM - 84, 46), (RIM - 130, 42))):
        m = round(math.tau * r / 50)
        w.part = "dish"
        for j in range(m):
            a = math.tau * (j + 0.5 * (ring_ % 2)) / m
            out = at(r + 2, a, 0.018 * (r + 2) ** 2 / 10) - at(r - 2, a, 0.018 * (r - 2) ** 2 / 10)
            t = at(r, a + 0.01, 0) - at(r, a - 0.01, 0)
            w.plate(at(r, a, 0.0018 * r * r - 90), np.cross(out, t), out, (math.tau * (r - wide / 2) / m * 0.94, 8, wide - 6), WHEEL)
    for j in range(n):
        a = math.tau * j / n
        beat = math.sin(5 * a)
        up, out = 0.22 + 0.42 * beat, 1.0 - 0.18 * abs(beat)
        base = at(RIM + 6, a, 34)
        o = go(x * math.cos(a) + y * math.sin(a))
        t = go(-x * math.sin(a) + y * math.cos(a)) * spin
        ax = go(axis)
        pts = [base + (o * out + ax * up) * 122 * q + t * 46 * q * q for q in np.linspace(0.04, 1, 7)]
        w.part = "blade"
        w.rod(pts, 27, 8, 38, WHEEL, normal=lambda c, ax=ax, t=t: ax + t * 0.35, taper=lambda q: 1.1 - 0.5 * q)
        w.plate(base - ax * 14 - o * 10, ax, t, (22, 11, 27), W.BLUE)
    w.part = "stalk"                                            # what holds the wheel up: a fan of struts gathering at the neck
    for j in range(13):
        a = math.tau * j / 13
        top = at(RIM - 135, a, -30)
        b = math.atan2((F.T @ top)[1], (F.T @ top)[0])
        low = skin(262, b, 604)
        if np.linalg.norm(top - low) < 520:
            w.rod([top * (1 - q) + low * q + go(axis) * -26 * math.sin(math.pi * q) for q in np.linspace(0.04, 0.96, 9)], 16, 8, 44, GLASS)
    w.sow(at(0, 0, -96), go(axis), W.BASKET)


def current(w, s):
    """The water itself: dashes rolling over the rim, down the outside, under and up again, winding round the whole wheel as they go."""
    hub, axis = HUB[s]
    x = W.unit(np.cross(axis, [0, 1.0, 0]))
    y = np.cross(axis, x)
    rng = np.random.default_rng(SEED + s)
    for k in range(3):
        for i in range(150):
            u = i / 150
            a = math.tau * (u + k / 3)
            b = math.tau * (7 * (u + k / 3) + k / 3)              # three strands, each a third of a roll behind the last
            r, h = RIM + 70 + 196 * math.cos(b), 30 + 176 * math.sin(b)
            f = lambda q: go(hub + (x * math.cos(a + q * math.tau) + y * math.sin(a + q * math.tau)) * (RIM + 70 + 196 * math.cos(b + 7 * q * math.tau)) + axis * (30 + 176 * math.sin(b + 7 * q * math.tau)))
            c = f(0)
            if np.linalg.norm(c) > 1140 or (F.T @ c)[0] * (1 if s else -1) < 70:
                continue
            w.part = "current"
            t = f(0.0015) - f(-0.0015)
            if i % 16 == 3:
                crumb(w, c, 15 + 6 * rng.random(), rng)
            elif i % 2 == 0:
                w.plate(c, go(hub + axis * 40) - c, t, (7, 5, 30), W.BLUE)


def crumb(w, c, r, rng):
    """A speck of food: a little hollow box of six plates."""
    w.part = "crumb"
    R = W.frame(rng.normal(size=3), rng.normal(size=3))
    for i in range(3):
        for s in (-1, 1):
            w.plate(c + R[:, i] * s * r, R[:, i], R[:, (i + 1) % 3], (r * 1.5, 6, r * 1.5), FOOD)


def throat(w):
    """From between the wheels down to the core: a funnel, and in its neck two hammers with teeth that meet."""
    w.part = "funnel"
    for k in range(5):
        r, z = 98 + 9 * k * k, 640 + 34 * k
        m = round(math.tau * r / 46)
        for j in range(m):
            a = math.tau * (j + 0.5 * (k % 2)) / m
            o = np.array([math.cos(a), math.sin(a), 0])
            w.plate(go(o * r + [0, 0, z]), go(o - np.array([0, 0, 0.55])), go(o * 0.55 + np.array([0, 0, 1])), (math.tau * r / m * 0.90, 7, 40), WHEEL if k % 2 else W.BLUE)
    for s in (-1, 1):
        w.part = "hammer"
        for k in range(7):                                      # a curved plate of seven ridges, toothed at the inner edge
            h = (k - 3) * 25
            c = np.array([s * (72 + 0.010 * h * h), h, 556 - 0.012 * h * h])
            w.plate(go(c + [s * 32, 0, 6]), go([0.25 * s, 0, 1]), go([s, 0, -0.25]), (21, 20, 66), FOOD)
            w.plate(go(c + [-s * 21, 0, -7]), go([0, 1, 0]), go([-s, 0, -0.5]), (13, 11, 30), W.BLUE)
        pts = [go([s * (118 + 96 * q), 26 * math.sin(3 * q), 548 - 30 * math.sin(math.pi * q) + 55 * q]) for q in np.linspace(0, 1, 8)]
        w.rod(pts, 26, 22, 34, FOOD)


def inside(w):
    """An egg waiting on one side, half made, and two clear sacs on the other."""
    for (c, r, stretch, dom, part) in ((np.array([40, -395, -330.0]), 98, 1.30, FOOD, "egg"), (np.array([-110, 385, -325.0]), 78, 1.2, WHEEL, "sac"), (np.array([170, 330, -400.0]), 62, 1.2, WHEEL, "sac")):
        w.part = part
        long = W.unit(np.array([c[0], c[1], 0]) * 0.4 + np.array([0, 0, 300.0]))
        n = round(12.6 * r * r * stretch / 1150)
        for g in W.fibonacci(n):
            p = g * r + long * (g @ long) * r * (stretch - 1)
            m = W.unit(g - long * (g @ long) * (1 - 1 / stretch))
            if part == "egg" and g @ W.unit([0.7, -0.4, 0.6]) > 0.66:
                continue
            w.plate(go(c + p), go(m), go(np.cross(m, long + [0.01, 0, 0])), (30, 8, 30), dom)
        if part == "egg":
            for q in range(5):
                m = W.unit(np.array([math.cos(q * 2.4), math.sin(q * 2.4), 0.7 * math.cos(q)]))
                w.plate(go(c + m * 34), go(m), go(np.cross(m, long)), (34, 20, 34), W.BLUE)


FOOT = W.resample(np.array([(0, 0, -628), (18, 0, -690), (85, 0, -752), (190, 0, -800), (310, 0, -828), (425, 0, -842), (520, 0, -846)], float), 11)


def foot(w):
    """Five sleeves, each sliding inside the one before, and two toes shut on the thread."""
    n = len(FOOT)
    for i in range(1, n - 1, 3):
        share = i / n
        sleeve = int(share * 5)
        r = 106 - 13 * sleeve - 6 * (share * 5 - sleeve)
        t = W.unit(FOOT[i + 1] - FOOT[i - 1])
        u = np.array([0, 1.0, 0])
        v = np.cross(t, u)
        last = int((i + 3) / n * 5) != sleeve
        m = max(7, round(math.tau * r / 44))
        w.part = "foot"
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            o = u * math.cos(a) + v * math.sin(a)
            w.plate(go(FOOT[i] + o * r), go(o), go(t), (math.tau * r / m * 0.88, 11 if last else 7, 30), W.BLUE if last else GLASS)
    for s in (-1, 1):
        w.part = "toe"
        pts = [go([520 + 210 * q, s * (30 + 78 * math.sin(math.pi * min(1, q * 1.1))), -846 + 118 * math.sin(math.pi * q) * 1.0]) for q in np.linspace(0, 1, 13)]
        w.rod(pts, 30, 22, 26, GLASS, taper=lambda q: 1.1 - 0.7 * q)


def thread(w):
    """A water weed: one long tube of cells right round the drop, each cell wound inside with a ribbon, and pale rings between the cells."""
    big, z, r = 640.0, -846.0, 74.0
    at = lambda a, b, k: go([(big + 30 * math.sin(3 * a) + k * math.cos(b)) * math.cos(a), (big + 30 * math.sin(3 * a) + k * math.cos(b)) * math.sin(a), z + 40 * math.sin(2 * a) - 0 + k * math.sin(b)])
    cells = 15
    for c in range(cells):
        a0 = math.tau * (c + 0.5) / cells
        w.part = "joint"
        for j in range(11):
            b = math.tau * j / 11
            w.plate(at(a0, b, r + 4), at(a0, b, r + 9) - at(a0, b, r - 1), at(a0 + 0.01, b, r) - at(a0 - 0.01, b, r), (39, 13, 17), W.BLUE)
        w.part = "weed"
        for j in range(9):
            for q in range(5):
                if (j * 2 + q + c) % 3 == 0:
                    continue
                a, b = a0 + math.tau / cells * (q + 0.72) / 5.4, math.tau * (j + 0.5 * (q % 2)) / 9
                w.plate(at(a, b, r), at(a, b, r + 5) - at(a, b, r - 5), at(a + 0.01, b, r) - at(a - 0.01, b, r), (43, 7, 44), FOOD)
        if c % 2:
            p = at(a0 + 0.2, -1.2, r + 9)
            w.sow(p, p - at(a0 + 0.2, -1.2, r), W.BED)
        else:
            p = at(a0 + 0.2, 1.9, r + 9)
            w.sow(p, p - at(a0 + 0.2, 1.9, r), W.WATER)


def drifting(w):
    """Food not caught yet, and hoops of bubbles, loose in the rest of the drop."""
    rng = np.random.default_rng(SEED + 9)
    kept = []
    for _ in range(4000):
        if len(kept) == 22:
            break
        c = W.unit(rng.normal(size=3)) * rng.uniform(690, 1100)
        q = F.T @ c
        if q[2] > 480 or q[1] < -520 or q[2] < -640 or any(np.linalg.norm(c - k) < 210 for k in kept):
            continue
        kept.append(c)
        crumb(w, c, float(rng.uniform(17, 34)), rng)


def build(w):
    for s in (0, 1):
        wheel(w, s)
    throat(w)
    coat(w)
    foot(w)
    thread(w)
    inside(w)
    for s in (0, 1):
        current(w, s)
    drifting(w)
    land.first(w, "hammer", "blade", "toe", "joint")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


SHOTS = {
    "whole": eye((150, -1140, 330), (0, 0, 150), 104),
    "wheel": eye((60, -660, 760), (390, -190, 690), 98),
    "throat": eye((0, -330, 960), (0, 0, 520), 96, (0, 1, 0)),
    "belly": eye((250, -400, 250), (-60, 120, -500), 98),
    "thread": eye((-560, -930, -500), (300, 200, -800), 92),
}
PARTS = {"nucleus": "Motorcycle", "membrane": "Onlysomuch", "cytoplasm": ("Copepod", "streams"), "sky": "Merrygorounds"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.3},
    {"species": "Sunflower", "element": "Space", "count": 5, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.3},
    {"species": "Dahlia", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rotifer", "Space"), ("Vorticella", "Time"), ("Midge", "Charge"), ("Backswimmer", "Mass"))]
HIVES = []
