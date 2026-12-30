"""One second of a great display, held still: eighteen shells open at once over the ground they were thrown from.

No two neighbours are of one kind. Some are round and even, some hang down in long hair, some are a ring with a ring across it, some
split and split again at their ends, and some are palms with a few thick fronds. Each still has the rising trail under it, which winds
down to its rack on the core.
"""
import math

import numpy as np

import detail
import world as W

KEY = "fireworks"
SEED = 293
NAME = "Fireworks"
DESCRIPTION = "Eighteen great bursts hanging in the air. Follow a rising trail up into the heart of one, out along a spark, and through the falling hair of the next."
ORIGIN = {
    "maker": "seed pods that go off all together, once, on the brightest night of the cell",
    "today": "a crystal bursts in a flash and leaves nothing standing (ECOSYSTEM 41.3.3)",
    "needs": "a burst whose sparks lay mass behind them as they fly, as a vessel lays its trail",
}
KINDS = ("peony", "willow", "saturn", "crossing", "palm", "double")


def spark(w, c, d, g, reach, fall, team, tip, wide=8, first=0.22, steps=11, power=1.0):
    """One spark: out from the middle, slowing, and falling towards the ground as it goes. Its trail is broken near the middle."""
    pts = []
    for t in np.linspace(first, 1, steps):
        pts.append(c + g * reach * (1 - (1 - t) ** 1.6) - d * fall * t ** (2.0 * power))
    pts = np.array(pts)
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        t = i / (len(pts) - 2)
        go = b - a
        size = wide * (0.45 + 0.75 * t)
        w.plate((a + b) / 2, W.unit(np.cross(go, np.cross(d, go) + 1e-6)), go, (size, size * 0.7, np.linalg.norm(go) * 0.80), tip if t > 0.86 else team)
    return pts[-1], W.unit(pts[-1] - pts[-2])


def burst(w, kind, c, size, own, other):
    d = W.unit(c)
    u, v = W.tangent_pair(d)
    w.part = kind
    if kind in ("peony", "double"):
        n = 46 if kind == "peony" else 34
        for i, g in enumerate(W.fibonacci(n)):
            end, go = spark(w, c, d, g, size, size * 0.16, own, W.BLUE, 9, 0.34, 7)
            w.plate(end + go * 12, d, go, (17, 17, 17), other)
        if kind == "double":
            for g in W.fibonacci(18):
                spark(w, c, d, g, size * 0.46, 6, other, other, 8, 0.3, 5)
    elif kind == "willow":
        for i, g in enumerate(W.fibonacci(38)):
            g = W.unit(g + d * 0.55)
            spark(w, c, d, g, size * 0.88, size * 1.05, own if i % 3 else other, W.BLUE, 8, 0.16, 14, 1.1)
    elif kind == "saturn":
        axis = W.unit(d * 0.55 + u * 0.7 + v * 0.3)
        a, b = W.tangent_pair(axis)
        for i, g in enumerate(W.fibonacci(26)):
            end, go = spark(w, c, d, g, size * 0.60, size * 0.08, own, own, 9, 0.36, 6)
            w.plate(end + go * 9, d, go, (14, 14, 14), W.BLUE)
        for i in range(30):
            g = a * math.cos(math.tau * i / 30) + b * math.sin(math.tau * i / 30)
            p = c + g * size
            w.plate(p, axis, g, (15, 9, 46), other)
            w.plate(p + g * 34, axis, g, (17, 13, 15), W.BLUE)
    elif kind == "crossing":
        for i, g in enumerate(W.fibonacci(20)):
            end, go = spark(w, c, d, g, size * 0.62, size * 0.10, own, own, 9, 0.26, 7)
            p, q = W.tangent_pair(go)
            for s in range(4):                                   # each spark breaks in four, crosswise
                h = p * math.cos(math.tau * s / 4 + i) + q * math.sin(math.tau * s / 4 + i)
                e2, g2 = spark(w, end, d, W.unit(h + go * 0.35), size * 0.40, size * 0.05, other, W.BLUE, 7, 0.2, 5)
                w.plate(e2 + g2 * 8, d, g2, (11, 11, 11), W.BLUE)
    else:
        for i in range(11):                                      # a palm: few fronds, thick, each fringed on both sides
            a = math.tau * i / 11
            g = W.unit(u * math.cos(a) + v * math.sin(a) + d * (0.95 if i % 2 else 0.4))
            pts = [c + g * size * 1.05 * (1 - (1 - t) ** 1.6) - d * size * 0.72 * t ** 2.2 for t in np.linspace(0.12, 1, 14)]
            for j in range(13):
                go = W.unit(pts[j + 1] - pts[j])
                side = W.unit(np.cross(go, d))
                long = np.linalg.norm(pts[j + 1] - pts[j])
                m = (pts[j] + pts[j + 1]) / 2
                w.plate(m, np.cross(side, go), go, (15 + 6 * math.sin(math.pi * j / 13), 9, long * 0.86), own)
                if j > 2:
                    for s in (-1, 1):
                        reach = 34 * math.sin(math.pi * (j - 1) / 13) + 8
                        w.plate(m + side * s * (13 + reach / 2) - d * 5, np.cross(side, go), side * s + go * 0.6, (7, 5, reach), other if j % 2 else W.BLUE)


def trail(w, c, size, own, other):
    """The way it came: a thread that winds up from the rack, thicker near the top."""
    w.part = "trail"
    d = W.unit(c)
    u, v = W.tangent_pair(d)
    top = np.linalg.norm(c) - size * 0.24
    if top < 520:
        return
    pts = [d * h + (u * math.cos(h / 26) + v * math.sin(h / 26)) * (17 * (1 - 0.55 * (h - 470) / (top - 470))) for h in np.linspace(476, top, int((top - 476) / 15))]
    w.rod(pts, 9, 7, 22, lambda i, n: W.BLUE if i % 3 == 0 else other, normal=lambda q: q)
    w.part = "rack"
    for i in range(7):                                           # six tubes round one
        g = np.zeros(3) if i == 6 else u * math.cos(math.tau * i / 6) + v * math.sin(math.tau * i / 6)
        w.ring(d * 456 + g * 40, d, 15, 34 if i < 6 else 46, 5, 6, own if i % 2 else other)
    w.sow(d * 452 + u * 74, d, W.CLIMB)


def ground(w):
    """The ground, lit from above: rings of light under every burst, in the burst's own colour."""
    w.part = "ground"
    C = np.array([W.unit(c) for c, *_ in SHELLS])
    for i, p in enumerate(W.fibonacci(1700)):
        near = np.arccos(np.clip(C @ p, -1, 1))
        k = int(near.argmin())
        if near[k] < 0.17:
            continue
        g = W.unit(np.cross(C[k], p))
        step = int(near[k] / 0.075)
        lit = step % 2 == 0
        w.plate(p * 439, p, g if lit else np.cross(g, p), (16 if lit else 7, 6, 29 if lit else 17), SHELLS[k][3] if lit else W.BLUE)
        if i % 37 == 0:
            w.sow(p * 446, p, W.BED)


def places():
    """Where the shells stand: well apart, some high, some low, no two neighbours of one kind."""
    out = []
    for i, d in enumerate(W.fibonacci(18)):
        d = W.unit(d + 0.12 * np.array([math.sin(3.1 * i), math.cos(5.3 * i), math.sin(7.7 * i)]))
        kind = KINDS[(i * 5) % 6]
        high = (905, 760, 850, 715, 890, 800)[i % 6] + (60 if kind == "willow" else 0)
        size = {"peony": 178, "willow": 190, "saturn": 170, "crossing": 200, "palm": 200, "double": 185}[kind]
        out.append((d * min(high, 1150 - size), size, kind) + (W.TEAMS[(i + i // 6) % 3],) * 2)   # one colour to a shell, its trail, its rack and the ground it lights
    return out


SHELLS = places()


def build(w):
    for c, size, kind, own, other in SHELLS:
        burst(w, kind, c, size, own, other)
        trail(w, c, size, own, other)
        d = W.unit(c)
        w.sow(c + d * 8, d, W.BASKET)
        w.sow(c + d * size * 0.5, d, W.LEDGE)
    ground(w)
    embers(w)


def embers(w):
    """Sparks from shells that have already gone out: short falling streaks."""
    w.part = "ember"
    room = detail.Room(w)
    rng = np.random.default_rng(SEED + 1)
    for i in range(420):
        d = W.unit(rng.normal(size=3))
        p = d * rng.uniform(520, 1090)
        if not room.free(p, 24, 10):
            continue
        slant = W.unit(-d + 0.35 * rng.normal(size=3))
        for s in range(3):
            w.plate(p + slant * 17 * s, np.cross(slant, d + 1e-3), slant, (7 - 1.6 * s, 5, 14), W.TEAMS[i % 3] if s else W.BLUE)


def by(k, side, up, look, fov=86):
    c, size = SHELLS[k][0], SHELLS[k][1]
    d = W.unit(c)
    u, v = W.tangent_pair(d)
    p = c + u * side * size + d * up * size
    return {"pos": p.tolist(), "target": (c + d * look * size).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "palm": by(next(i for i, s in enumerate(SHELLS) if s[2] == "palm"), 1.9, -0.2, 0),
    "willow": by(next(i for i, s in enumerate(SHELLS) if s[2] == "willow"), 1.7, -0.9, -0.3),
    "saturn": by(next(i for i, s in enumerate(SHELLS) if s[2] == "saturn"), 1.6, 0.5, 0),
    "heart": by(next(i for i, s in enumerate(SHELLS) if s[2] == "crossing"), 0.7, -1.2, 0.1, 92),
}
PARTS = {"nucleus": "Bessiewentfirst", "membrane": "Goldenallover", "cytoplasm": ("Fireworks", "rays"), "sky": "Doyouneedahand"}
FLORA = [
    {"species": "Haircap", "element": "Space", "count": 9, "cap": 13, "sites": W.BED, "scale": 0.9},
    {"species": "Marram", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Thistledown", "element": "Time", "count": 7, "cap": 10, "sites": W.BASKET, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Time"), ("Swift", "Charge"), ("Dragonfly", "Space"), ("Tern", "Time"), ("Flittermouse", "Charge"), ("Beetle", "Mass"))]
HIVES = []
