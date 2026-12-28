"""What is left when rain has taken away the rest of the country.

It was all one table of white stone once, as high as the tops. Rain is very slightly sour. It went down the cracks, and the cracks became lanes, and the
lanes became a river with hills standing about in it like people who have forgotten why they came. Every one is steepest at the foot, where the water licks it.
"""
import math

import numpy as np

import land
import world as W

KEY = "karst"
SEED = 1321
NAME = "Slightly Sour Rain"
DESCRIPTION = "Steep ribbed towers of stone with trees on their heads stand in crowds along a slow river, with mist lying between them in long flat scarves. Pole a raft's height above the water, thread the lanes, find the hill with a moon-shaped hole, and go through."
ORIGIN = {
    "maker": "a grazer that eats stone, a drop at a time, from the cracks outward",
    "today": "stone towers here are striped and bare (Badlands)",
    "needs": "a hill that is wider at the waist than at the foot",
}
H = W.frame([0.66, 0.51, 0.55], [0.7, -0.7, -0.2])
G0 = 456.0
RIVER = H[:, 1]


def stream(d):
    """How far from the middle of the river, in units along the ground. It goes all the way round, in slow bends."""
    e = math.atan2(d @ H[:, 2], d @ H[:, 0])
    return (math.asin(max(-1, min(1, d @ RIVER))) - 0.30 * math.sin(2 * e + 0.5) - 0.11 * math.sin(5 * e)) * G0


def layout():
    """Towers keep off the water and out of each other's way, and are tallest beside the river."""
    rng = np.random.default_rng(SEED)
    out = []
    for d in W.unit(rng.normal(size=(1600, 3))):
        off = abs(stream(d))
        if off < 92:
            continue
        R = rng.uniform(38, 70) * (1.12 if off < 220 else 0.92)
        if all(math.acos(max(-1, min(1, d @ q))) * G0 > R + s + 27 for q, s, *_ in out):
            tall = (rng.uniform(230, 520) if off < 230 else rng.uniform(130, 330)) * (0.75 + R / 200)
            out.append((d, R, tall, rng.uniform(0, math.tau), len(out)))
        if len(out) == 34:
            break
    return out


TOWERS = layout()
MOON = max(range(len(TOWERS)), key=lambda k: TOWERS[k][1] + 0.05 * TOWERS[k][2])


def tower(w, k):
    d, R, tall, t, _ = TOWERS[k]
    a, b = W.tangent_pair(d)
    x = a * math.cos(t) + b * math.sin(t)
    y = np.cross(d, x)
    hue, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    rng = np.random.default_rng(SEED + k)
    lean = 0.10 * rng.normal(size=2)
    lobes = [(rng.integers(2, 6), rng.uniform(0, math.tau), rng.uniform(0.04, 0.09)) for _ in range(3)]
    ribs = max(7, int(round(math.tau * R / 34)))                 # rain runs straight down, so the stone is in ribs, not in courses
    rows = max(4, int(round(tall / 44)))
    top = 0.50 + 0.12 * math.sin(2.1 * k)                        # where the trees begin

    def skin(f, e):                                              # undercut at the foot, full at the waist, drawn in to a rounded head
        p = 0.84 + 0.30 * math.sin(math.pi * min(1, f / 0.36) * 0.5) if f < 0.36 else 1.14 * math.sqrt(max(0.012, 1 - ((f - 0.36) / 0.66) ** 1.9))
        return R * p * (1 + sum(s * math.cos(n * e + q) for n, q, s in lobes))

    def at(f, e, out=0.0):
        r = skin(f, e) + out
        h = tall * f
        return d * (G0 - 6 + h) + x * (r * math.cos(e) + lean[0] * h) + y * (r * math.sin(e) + lean[1] * h)
    for i in range(ribs):
        e = math.tau * i / ribs
        o = x * math.cos(e) + y * math.sin(e)
        edge = top + 0.13 * math.sin(3 * e + k) + 0.05 * (i % 2)
        for j in range(rows):
            f = (j + 0.5) / rows
            c = at(f, e)
            r = skin(f, e)
            if k == MOON and math.hypot((f - 0.42) * tall, math.sin(e) * r) < 56:
                continue
            u = at(min(0.995, f + 0.45 / rows), e) - at(max(0, f - 0.45 / rows), e)
            m = np.cross(np.cross(d, o), u)
            m = W.unit(m) if m @ (o + 0.3 * d) > 0 else -W.unit(m)
            green = f > edge
            wide = math.tau * r / ribs
            if wide < 9 and i % 2:
                continue
            w.part = "leaf" if green else "stone"
            w.plate(c + m * (7 if green else 0), m, W.unit(u), (min(34, wide * (0.80 if wide >= 9 else 1.6)), 15 if green else 11, np.linalg.norm(u) / 0.9 * 0.93), hue if green else other if i % 6 == 2 else W.BLUE)
    if k == MOON:                                                # the inside of the hole
        w.part = "moon"
        for i in range(12):
            e = math.tau * i / 12
            for q in (-1, 0, 1):
                o = d * math.sin(e) + y * math.cos(e)
                w.plate(d * (G0 - 6 + tall * 0.42) + x * (lean[0] * tall * 0.42 + q * 30) + y * lean[1] * tall * 0.42 + o * 47, o, x, (23, 6, 27), other)
    for i in range(8):                                           # small trees holding on at the top, and one or two on ledges
        e = 0.9 * i * 2.4
        f = 0.62 + 0.33 * ((i * 0.618) % 1.0)
        c = at(f, e, 11)
        u = W.unit(d + 0.5 * (x * math.cos(e) + y * math.sin(e)))
        w.part = "tree"
        w.plate(c + u * 14, W.tangent_pair(u)[0], u, (5, 5, 15), W.BLUE)
        for q in range(3):
            w.plate(c + u * (25 + 9 * q), u, W.tangent_pair(u)[0], (34 - 9 * q, 6.5, 34 - 9 * q), W.TEAMS[(k + 2) % 3] if q == 1 else hue)
    w.sow(d * (G0 + tall + 4) + x * lean[0] * tall + y * lean[1] * tall, d, W.LEDGE)


def mist(w):
    """Lying flat in long scarves that go the way the river goes, at two heights and no others."""
    for h, off, seed in ((120, 0.30, 0), (124, -0.34, 1), (232, 0.13, 2), (236, -0.12, 3)):
        run = []
        for z in range(420):
            e = math.tau * z / 420
            q = 0.30 * math.sin(2 * e + 0.5) + 0.11 * math.sin(5 * e) + off + 0.05 * math.sin(7 * e + seed)
            d = (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(q) + RIVER * math.sin(q)
            p = d * (G0 + h)
            shut = any(np.linalg.norm(p - q * (p @ q)) < R * 1.2 + 32 and p @ q > 0 and tall > h - 30 for q, R, tall, *_ in TOWERS)
            if not shut and math.sin(3 * e + 2 * seed) > -0.55:
                run.append(p)
            if (shut or z == 419 or math.sin(3 * e + 2 * seed) <= -0.55) and run:
                if len(run) > 9:
                    P = W.resample(np.array(run), 33)
                    for t in range(len(P) - 1):
                        m, g = (P[t] + P[t + 1]) / 2, W.unit(P[t + 1] - P[t])
                        n = W.unit(m)
                        full = math.sin(math.pi * (t + 0.5) / (len(P) - 1))
                        for v in (-1, 0, 1):
                            if abs(v) and full < 0.55:
                                continue
                            w.part = "mist"
                            w.plate(m + np.cross(n, g) * v * 17, n, g, (15, 4, 31), W.BLUE if v else W.TEAMS[(seed + 1) % 3])
                run = []


def water(w):
    """The river, long smooth plates of it, then reeds, then fields as flat as the river is."""
    for i, d in enumerate(W.fibonacci(2300) @ H.T):
        off = stream(d)
        if any(math.acos(max(-1, min(1, d @ q))) * G0 < R * 0.72 for q, R, *_ in TOWERS):
            continue
        s = np.cross(RIVER, d)
        g = 0.02
        e0, e1 = stream(W.unit(d + W.unit(s) * g)), stream(W.unit(d - W.unit(s) * g))
        up = W.unit(np.cross(d, W.unit(s)))
        along = W.unit(W.unit(s) - up * (e0 - e1) / (2 * g * G0) * (1 if stream(W.unit(d + up * g)) > off else -1))
        wet = abs(off) < 66
        w.part = "river" if wet else "field"
        if wet:
            hue = W.TEAMS[0] if abs(off) < 40 else W.BLUE
            w.plate(d * (G0 - 17), d, along, (24, 5, 31), hue)
        else:
            low = int(abs(off) / 30) == 5
            w.plate(d * (G0 - 12), d, along, (25, 6, 28), W.TEAMS[1 if off > 0 else 2] if low else W.BLUE)
        if i % 37 == 0:
            w.sow(d * (G0 - 8), d, W.WATER if wet else (W.BED, W.CLIMB)[(i // 37) % 2])


def rafts(w):
    """Seven poles lashed together, a man standing, a lamp, and a black bird that knows the job."""
    for k in range(7):
        e = math.tau * k / 7 + 0.35
        q = 0.30 * math.sin(2 * e + 0.5) + 0.11 * math.sin(5 * e)
        o = lambda e: H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
        d = o(e) * math.cos(q) + RIVER * math.sin(q)
        e2 = e + 0.02
        q2 = 0.30 * math.sin(2 * e2 + 0.5) + 0.11 * math.sin(5 * e2)
        g = W.unit(o(e2) * math.cos(q2) + RIVER * math.sin(q2) - d)
        g = W.unit(g - d * (g @ d))
        s = np.cross(d, g)
        c = d * (G0 - 5)
        hue, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        w.part = "raft"
        for j in range(-3, 4):
            w.rod([c + s * j * 8 - g * 42, c + s * j * 8 + g * 34, c + s * j * 8 + g * 52 + d * 11], 6.8, 6, 23, W.BLUE if j % 2 else hue, normal=d, fill=0.94)
        w.part = "man"
        f = c - g * 15 + d * 5
        for h, wide in ((9, 9), (24, 13), (38, 15)):
            w.plate(f + d * h, g, d, (wide, 9, 13.5), other if h > 20 else W.BLUE)
        w.plate(f + d * 51, g, d, (9, 9, 9), W.BLUE)
        w.plate(f + d * 59, d, g, (28, 4, 28), hue)
        w.plate(f + d * 64, d, g, (13, 5, 13), hue)
        w.rod([f + s * 13 + d * 82 - g * 12, f + s * 21 - d * 8 + g * 6], 3.5, 3.5, 23, W.BLUE, normal=g, fill=0.95)
        lamp = c + g * 47 + d * 48
        w.rod([c + g * 47 + d * 14, lamp], 3.5, 3.5, 17, W.BLUE, normal=s, fill=0.95)
        for i in range(6):
            a = math.tau * i / 6
            u = g * math.cos(a) + s * math.sin(a)
            w.plate(lamp + u * 9 + d * 10, u, d, (8.5, 3, 16), W.TEAMS[(k + 2) % 3])
        for z in (1, -1):                                        # the bird, drying its wings
            w.plate(c + g * 18 + s * z * 15 + d * 25, g, W.unit(s * z - d * 0.35), (11, 3, 20), other)
        w.plate(c + g * 18 + d * 20, g, d, (8, 7, 22), W.BLUE)
        w.plate(c + g * 22 + d * 36, s, W.unit(g + d * 0.5), (4, 4, 14), other)


def cranes(w):
    """A long loose line of birds going over."""
    for i in range(17):
        e = 0.14 * i
        a = RIVER * math.cos(0.75) + H[:, 0] * math.sin(0.75)
        x, y = W.tangent_pair(W.unit(a))
        d = W.unit(x * math.cos(e) + y * math.sin(e) + 0.05 * W.unit(a) * math.sin(1.7 * i))
        g = W.unit(np.cross(W.unit(a), d))
        s = np.cross(d, g)
        c = d * (1035 + 16 * math.sin(2.3 * i))
        flap = 0.55 * math.sin(1.9 * i)
        w.part = "bird"
        w.plate(c, d, g, (7, 6, 34), W.BLUE)
        w.plate(c + g * 27, d, g, (3.5, 3.5, 18), W.TEAMS[i % 3])
        for z in (1, -1):
            u = W.unit(s * z + d * flap)
            v = W.unit(s * z + d * (flap - 0.55))
            w.plate(c + u * 17, np.cross(g, u), u, (15, 3, 24), W.TEAMS[i % 3])
            w.plate(c + u * 30 + v * 13 - g * 4, np.cross(g, v), v, (10, 3, 24), W.BLUE if i % 2 else W.TEAMS[i % 3])


def build(w):
    for k in range(len(TOWERS)):
        tower(w, k)
    mist(w)
    rafts(w)
    cranes(w)
    water(w)
    land.first(w, "man", "raft", "moon", "tree", "leaf", "stone", "bird", "mist", "river", "field")


def river(e, h, on, look, fov=84):
    f = lambda e: (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(0.30 * math.sin(2 * e + 0.5) + 0.11 * math.sin(5 * e)) + RIVER * math.sin(0.30 * math.sin(2 * e + 0.5) + 0.11 * math.sin(5 * e))
    a = f(e)
    return {"pos": (a * (G0 + h)).tolist(), "target": (f(e + on) * (G0 + look)).tolist(), "fov": fov, "up": a.tolist()}


def moon(back=330):
    d, R, tall, t, _ = TOWERS[MOON]
    a, b = W.tangent_pair(d)
    x = a * math.cos(t) + b * math.sin(t)
    c = d * (G0 + tall * 0.42)
    return {"pos": (c + x * back + d * 25).tolist(), "target": c.tolist(), "fov": 74, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "river": river(0.10, 75, 0.55, 110),
    "raft": river(math.tau / 7 + 0.05, 55, 0.35, 40),
    "bend": river(2.6, 190, 0.6, 130),
    "high": river(4.2, 480, 0.7, 170),
    "moon": moon(),
}
PARTS = {"nucleus": "Basalt", "membrane": "Stalactites", "cytoplasm": ("Whelk", "streams"), "sky": "Intothewind"}
FLORA = [
    {"species": "Lotus", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
    {"species": "Cattail", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Barley", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Crane", "Time", 5), ("Dragonfly", "Space", 6), ("Hippo", "Mass", 3), ("Firefly", "Charge", 6))]
HIVES = []
